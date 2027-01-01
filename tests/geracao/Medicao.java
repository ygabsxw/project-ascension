// Somente no servidor descartável: teste_geracao.py compila, instala em mods/ e remove. Não faz parte do pack.
// 1) Sorteia as estruturas do pack em um quadrado de chunks, sem gerar terreno, e classifica o relevo de cada ponto.
// 2) Gera de verdade os chunks dos casos escolhidos, um por tick, e mede o terreno e o conteúdo de cada um.
package medicao;

import com.google.gson.*;
import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.function.IntConsumer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.core.HolderSet;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.structure.pools.StructureTemplatePool;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.LiquidBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.*;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.*;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

@Mod("medicao")
public final class Medicao {
    static final Path DIR = Path.of("medicao");
    static final org.slf4j.Logger LOG = com.mojang.logging.LogUtils.getLogger();
    static final int MARGEM = 24, PERTO = 8, LONGE = 16;
    static final String USINA = "ascension:abandoned_nuclear_plant";
    static final String[] RELEVOS = {"plano", "inclinado", "acidentado", "agua"};

    record Sorteio(String id, Structure estrutura, ChunkPos chunk, int[] caixa, String modelo, int pecas) {}

    record Caso(Sorteio sorteio, String relevo, int desnivel) {}

    private final Deque<Caso> fila = new ArrayDeque<>();
    private final ExecutorService alturas = Executors.newFixedThreadPool(
            Math.max(2, Runtime.getRuntime().availableProcessors()), r -> {
                Thread th = new Thread(r, "medicao-altura");
                th.setContextClassLoader(Medicao.class.getClassLoader());
                th.setDaemon(true);
                return th;
            });
    private static final String SUBURBIO = "ascension:residential_suburb";
    /** chunk -> {início do bairro ilegível, vizinhos de borda ilegíveis}, no mesmo evento do script. */
    private final Map<Long, int[]> leituras = new ConcurrentHashMap<>();
    private boolean ativo;
    private String config;
    private long prazo;
    private int total;

    public Medicao() {
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, (ServerStartedEvent e) -> {
            try {
                catalogar(e.getServer());
                ativo = true;
            } catch (Throwable t) {
                LOG.error("MEDICAO ERRO", t);
                e.getServer().halt(false);
            }
        });
        NeoForge.EVENT_BUS.addListener((ServerTickEvent.Post e) -> passo(e.getServer()));
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.level.ChunkEvent.Load e) -> observar(e));
    }

    private void passo(MinecraftServer server) {
        if (!ativo) return;
        Caso caso = System.currentTimeMillis() < prazo ? fila.poll() : null;
        if (caso == null) {
            ativo = false;
            LOG.info("MEDICAO FIM restantes={}", fila.size());
            server.halt(false);
            return;
        }
        long t = System.currentTimeMillis();
        JsonObject linha = new JsonObject();
        linha.addProperty("estrutura", caso.sorteio.id);
        linha.addProperty("modelo", caso.sorteio.modelo);
        linha.addProperty("relevo", caso.relevo);
        linha.addProperty("desnivel", caso.desnivel);
        linha.addProperty("x", caso.sorteio.chunk.getMiddleBlockX());
        linha.addProperty("z", caso.sorteio.chunk.getMiddleBlockZ());
        try {
            medir(server.overworld(), caso, linha);
        } catch (Throwable x) {
            LOG.error("MEDICAO caso com erro {}", caso.sorteio.id, x);
            linha.addProperty("erro", String.valueOf(x));
        }
        linha.addProperty("segundos", (System.currentTimeMillis() - t) / 1000.0);
        try {
            Files.writeString(DIR.resolve("resultados.jsonl"), linha + "\n", StandardOpenOption.CREATE, StandardOpenOption.APPEND);
        } catch (IOException x) {
            throw new RuntimeException(x);
        }
        LOG.info("MEDICAO caso {}/{} {} {} {} s", total - fila.size(), total, caso.sorteio.id, caso.relevo,
                (System.currentTimeMillis() - t) / 1000);
    }

    private void observar(net.neoforged.neoforge.event.level.ChunkEvent.Load e) {
        if (!e.isNewChunk() || !(e.getLevel() instanceof ServerLevel nivel)) return;
        var chunk = e.getChunk();
        if (chunk.getAllReferences().isEmpty()) return;
        var registro = nivel.registryAccess().registryOrThrow(Registries.STRUCTURE);
        for (var entrada : chunk.getAllReferences().entrySet()) {
            if (!SUBURBIO.equals(String.valueOf(registro.getKey(entrada.getKey())))) continue;
            var fonte = nivel.getChunkSource();
            int[] v = {0, 0};
            for (long ref : entrada.getValue())
                if (fonte.getChunkForLighting(ChunkPos.getX(ref), ChunkPos.getZ(ref)) == null) v[0] = 1;
            for (var d : Direction.Plane.HORIZONTAL)
                if (fonte.getChunkForLighting(chunk.getPos().x + d.getStepX(), chunk.getPos().z + d.getStepZ()) == null) v[1]++;
            leituras.put(chunk.getPos().toLong(), v);
        }
    }

    // ------------------------------------------------------------ catálogo

    private void catalogar(MinecraftServer server) throws Exception {
        config = Files.readString(DIR.resolve("config.json"));
        JsonObject cfg = JsonParser.parseString(config).getAsJsonObject();
        ServerLevel nivel = server.overworld();
        var acesso = server.registryAccess();
        var gerador = nivel.getChunkSource().getGenerator();
        var normal = nivel.getChunkSource().getGeneratorState();
        normal.ensureStructuresGenerated();
        // Com --so (inclusive --usinas), sortear só esses conjuntos, em uma thread: várias ao mesmo tempo
        // davam listas diferentes para a mesma seed. Sem --so o sorteio é paralelo e não vale como contagem.
        List<String> alvos = textos(cfg, "so");
        boolean emSerie = !alvos.isEmpty();
        var estado = ChunkGeneratorStructureState.createForFlat(normal.randomState(), normal.getLevelSeed(), gerador.getBiomeSource(),
                acesso.registryOrThrow(Registries.STRUCTURE_SET).holders()
                        .filter(h -> h.key().location().getNamespace().equals("ascension"))
                        .filter(h -> !emSerie || h.value().structures().stream()
                                .anyMatch(e -> e.structure().unwrapKey().map(k -> alvos.contains(k.location().toString())).orElse(false)))
                        .map(h -> h));
        var biomas = acesso.registryOrThrow(Registries.BIOME);
        var estruturas = acesso.registryOrThrow(Registries.STRUCTURE);

        // Mesma sequência da rodada 2, antes do catálogo e da geração dos casos.
        JsonArray buscas = new JsonArray();
        if (textos(cfg, "so").isEmpty() || textos(cfg, "so").contains(USINA)) {
            var alvo = HolderSet.<Structure>direct(estruturas.getHolder(ResourceLocation.parse(USINA)).orElseThrow());
            for (var pos : List.of(BlockPos.ZERO, new BlockPos(4000, 0, 4000), new BlockPos(-4000, 0, 4000))) {
                long inicio = System.nanoTime();
                var achado = gerador.findNearestMapStructure(nivel, alvo, pos, 100, false);
                long nanos = System.nanoTime() - inicio;
                JsonObject item = new JsonObject();
                item.addProperty("origem", pos.getX() + "," + pos.getZ());
                item.addProperty("segundos", nanos / 1e9);
                if (achado != null) item.addProperty("destino", achado.getFirst().toShortString());
                buscas.add(item);
            }
        }

        JsonObject outrasBuscas = new JsonObject();
        for (String id : textos(cfg, "so")) {
            if (id.equals(USINA)) continue;
            var alvo = HolderSet.<Structure>direct(estruturas.getHolder(ResourceLocation.parse(id)).orElseThrow());
            JsonArray lista = new JsonArray();
            for (var pos : List.of(BlockPos.ZERO, new BlockPos(4000, 0, 4000), new BlockPos(-4000, 0, 4000))) {
                long inicio = System.nanoTime();
                var achado = gerador.findNearestMapStructure(nivel, alvo, pos, 100, false);
                long nanos = System.nanoTime() - inicio;
                JsonObject item = new JsonObject();
                item.addProperty("origem", pos.getX() + "," + pos.getZ());
                item.addProperty("segundos", nanos / 1e9);
                if (achado != null) item.addProperty("destino", achado.getFirst().toShortString());
                lista.add(item);
                LOG.info("MEDICAO locate {} de {},{} em {} s", id, pos.getX(), pos.getZ(), nanos / 1e9);
            }
            outrasBuscas.add(id, lista);
        }

        int q = cfg.get("quadrado").getAsInt();
        List<ChunkPos> chunks = new ArrayList<>();
        for (int x = -q; x < q; x++) for (int z = -q; z < q; z++) chunks.add(new ChunkPos(x, z));
        Queue<Sorteio> achados = new ConcurrentLinkedQueue<>();
        Queue<String> erros = new ConcurrentLinkedQueue<>();
        ExecutorService pool = Executors.newFixedThreadPool(emSerie ? 1 : Math.max(2, Runtime.getRuntime().availableProcessors() - 1), r -> {
            Thread th = new Thread(r, "medicao");
            th.setContextClassLoader(Medicao.class.getClassLoader());
            return th;
        });
        for (ChunkPos p : chunks) {
            pool.execute(() -> {
                try {
                    ProtoChunk chunk = new ProtoChunk(p, UpgradeData.EMPTY, nivel, biomas, null);
                    gerador.createStructures(acesso, estado, nivel.structureManager(), chunk, nivel.getStructureManager());
                    chunk.getAllStarts().forEach((k, v) -> {
                        if (v.isValid()) achados.add(new Sorteio(estruturas.getKey(k).toString(), k, p, caixa(v), modelo(v), v.getPieces().size()));
                    });
                } catch (Throwable x) {
                    if (erros.size() < 50) erros.add(p + " " + x);
                }
            });
        }
        pool.shutdown();
        while (!pool.awaitTermination(30, TimeUnit.SECONDS))
            LOG.info("MEDICAO sorteando, {} estruturas até agora", achados.size());

        // Prova de repetição: segunda passada na ordem inversa.
        List<String> repeticao = null;
        if (emSerie) {
            Set<String> primeira = new TreeSet<>(), segunda = new TreeSet<>();
            achados.forEach(x -> primeira.add(x.id + " " + x.chunk + " " + x.modelo + " " + x.pecas));
            for (int k = chunks.size() - 1; k >= 0; k--) {
                ProtoChunk chunk = new ProtoChunk(chunks.get(k), UpgradeData.EMPTY, nivel, biomas, null);
                gerador.createStructures(acesso, estado, nivel.structureManager(), chunk, nivel.getStructureManager());
                chunk.getAllStarts().forEach((key, v) -> {
                    if (v.isValid()) segunda.add(estruturas.getKey(key) + " " + chunk.getPos() + " " + modelo(v) + " " + v.getPieces().size());
                });
                if (k % 100000 == 0) LOG.info("MEDICAO repetindo o sorteio, faltam {} chunks", k);
            }
            Set<String> diferenca = new TreeSet<>(primeira);
            diferenca.addAll(segunda);
            diferenca.removeIf(x -> primeira.contains(x) && segunda.contains(x));
            repeticao = List.copyOf(diferenca);
            LOG.info("MEDICAO sorteio repetido: {} e {}, {} diferenças", primeira.size(), segunda.size(), repeticao.size());
        }

        // Uma chave por estrutura e peça inicial (cobre as variantes A e B).
        Map<String, List<Sorteio>> grupos = new TreeMap<>();
        for (Sorteio s : achados) grupos.computeIfAbsent(s.id + "|" + s.modelo, k -> new ArrayList<>()).add(s);
        var fonte = gerador.getBiomeSource().possibleBiomes();
        JsonArray semSorteio = new JsonArray();
        estruturas.holders().filter(h -> h.key().location().getNamespace().equals("ascension"))
                .filter(h -> h.value().biomes().stream().anyMatch(fonte::contains))
                .map(h -> h.key().location().toString())
                .filter(id -> (!emSerie || alvos.contains(id)) && achados.stream().noneMatch(s -> s.id.equals(id)))
                .forEach(semSorteio::add);

        JsonObject todos = new JsonObject();
        for (String id : textos(cfg, "so")) {
            if (id.equals(USINA)) continue;
            JsonArray lista = new JsonArray();
            var ordem = achados.stream().filter(x -> x.id.equals(id))
                    .sorted(Comparator.comparingInt((Sorteio x) -> x.chunk.x).thenComparingInt(x -> x.chunk.z)).toList();
            for (Sorteio x : ordem) {
                Caso pelaCaixa = classificar(nivel, x);
                // Janela fixa em volta do pivô do jigsaw: comparável entre revisões com caixas diferentes.
                int px = x.chunk.getMinBlockX(), pz = x.chunk.getMinBlockZ();
                Caso janela = classificar(nivel, new Sorteio(x.id, x.estrutura, x.chunk,
                        new int[] {px - 60, pz - 60, px + 60, pz + 60}, x.modelo, x.pecas));
                JsonObject item = new JsonObject();
                item.addProperty("x", px);
                item.addProperty("z", pz);
                item.addProperty("modelo", x.modelo);
                item.addProperty("pecas", x.pecas);
                item.addProperty("relevo", pelaCaixa.relevo);
                item.addProperty("desnivel", pelaCaixa.desnivel);
                item.addProperty("relevo_janela", janela.relevo);
                item.addProperty("desnivel_janela", janela.desnivel);
                lista.add(item);
                if (lista.size() % 25 == 0) LOG.info("MEDICAO classificando {}/{}", lista.size(), ordem.size());
            }
            todos.add(id, lista);
        }

        JsonObject terceiros = null;
        if (cfg.has("terceiros") && cfg.get("terceiros").getAsBoolean()) {
            java.util.function.Predicate<String> conta = id -> id.equals("ae2:meteorite") || id.startsWith("dungeons_arise");
            var outros = ChunkGeneratorStructureState.createForFlat(normal.randomState(), normal.getLevelSeed(), gerador.getBiomeSource(),
                    acesso.registryOrThrow(Registries.STRUCTURE_SET).holders()
                            .filter(h -> h.value().structures().stream()
                                    .anyMatch(x -> x.structure().unwrapKey().map(k -> conta.test(k.location().toString())).orElse(false)))
                            .map(h -> h));
            Map<String, Integer> contagem = new TreeMap<>();
            for (int k = 0; k < chunks.size(); k++) {
                ProtoChunk chunk = new ProtoChunk(chunks.get(k), UpgradeData.EMPTY, nivel, biomas, null);
                gerador.createStructures(acesso, outros, nivel.structureManager(), chunk, nivel.getStructureManager());
                chunk.getAllStarts().forEach((key, v) -> {
                    String id = String.valueOf(estruturas.getKey(key));
                    if (v.isValid() && conta.test(id)) contagem.merge(id, 1, Integer::sum);
                });
                if (k % 80000 == 0) LOG.info("MEDICAO terceiros {}/{}", k, chunks.size());
            }
            terceiros = new JsonObject();
            for (var e : contagem.entrySet()) terceiros.addProperty(e.getKey(), e.getValue());
            LOG.info("MEDICAO terceiros {}", terceiros);
        }

        int porRelevo = cfg.get("porRelevo").getAsInt(), porRelevoPrioridade = cfg.get("porRelevoPrioridade").getAsInt();
        List<String> prioridade = textos(cfg, "prioridade"), so = textos(cfg, "so");
        Map<String, Map<String, List<Caso>>> escolhidos = new LinkedHashMap<>();
        List<String> chaves = new ArrayList<>(grupos.keySet());
        chaves.removeIf(k -> !so.isEmpty() && !so.contains(k.substring(0, k.indexOf('|'))));
        chaves.sort(Comparator.comparingInt((String k) -> {
            int i = prioridade.indexOf(k.substring(0, k.indexOf('|')));
            return i < 0 ? prioridade.size() : i;
        }));
        JsonArray catalogo = new JsonArray();
        for (String chave : chaves) {
            List<Sorteio> lista = grupos.get(chave);
            lista.sort(Comparator.comparingLong((Sorteio s) -> (long) s.chunk.x * s.chunk.x + (long) s.chunk.z * s.chunk.z)
                    .thenComparingInt(s -> s.chunk.x));
            // Regressão da seed 19001918: testar primeiro o aviário que perdeu seis blocos de porta e um baú.
            if (normal.getLevelSeed() == 19001918L && chave.startsWith("ascension:genesis_aviary_dome|"))
                lista.sort(Comparator.comparingInt(s -> s.chunk.x == 201 && s.chunk.z == 0 ? 0 : 1));
            Map<String, List<Caso>> porTipo = new HashMap<>();
            int cota = prioridade.contains(chave.substring(0, chave.indexOf('|'))) ? porRelevoPrioridade : porRelevo;
            int olhados = 0;
            for (Sorteio s : lista) {
                if (olhados++ >= 80 || Arrays.stream(RELEVOS).allMatch(r -> porTipo.getOrDefault(r, List.of()).size() >= cota)) break;
                Caso c = classificar(nivel, s);
                List<Caso> destino = porTipo.computeIfAbsent(c.relevo, r -> new ArrayList<>());
                if (destino.size() < cota) destino.add(c);
            }
            // Pontos de relatórios anteriores ("x,z" do início): medir mesmo fora da cota.
            for (Sorteio s : lista)
                if (textos(cfg, "forcar").contains(s.chunk.x * 16 + "," + s.chunk.z * 16)
                        && porTipo.values().stream().flatMap(List::stream).noneMatch(o -> o.sorteio == s)) {
                    Caso c = classificar(nivel, s);
                    porTipo.computeIfAbsent(c.relevo, r -> new ArrayList<>()).add(c);
                }
            escolhidos.put(chave, porTipo);
            JsonObject o = new JsonObject();
            o.addProperty("chave", chave);
            o.addProperty("sorteios", lista.size());
            JsonArray tipos = new JsonArray();
            porTipo.keySet().forEach(tipos::add);
            o.add("relevos", tipos);
            catalogo.add(o);
        }
        // Prioritárias completas primeiro; o resto alterna o relevo, para um corte por tempo cobrir todas.
        for (var e : escolhidos.entrySet())
            if (prioridade.contains(e.getKey().substring(0, e.getKey().indexOf('|'))))
                for (String r : RELEVOS) fila.addAll(e.getValue().getOrDefault(r, List.of()));
        for (String r : RELEVOS)
            for (var e : escolhidos.entrySet())
                if (!prioridade.contains(e.getKey().substring(0, e.getKey().indexOf('|'))))
                    fila.addAll(e.getValue().getOrDefault(r, List.of()));
        // Os quatro pontos de aabec42 ficam fora da janela 800 x 800.
        // Sondar separadamente e em série, com os conjuntos do mundo real.
        // Nunca somá-los a grupos, de onde sai a frequência das duas seeds.
        JsonObject referencias = new JsonObject();
        if (normal.getLevelSeed() == 19001918L && cfg.has("referenciasUsina") && cfg.get("referenciasUsina").getAsBoolean()) {
            var usina = estruturas.getHolder(ResourceLocation.parse(USINA)).orElseThrow().value();
            for (int[] par : new int[][] {{2840, -9528}, {-8664, -11096}, {-15768, -1000}, {-8792, 3144}}) {
                ChunkPos p = new ChunkPos(par[0] >> 4, par[1] >> 4);
                if (p.x >= -q && p.x < q && p.z >= -q && p.z < q) continue;
                ProtoChunk chunk = new ProtoChunk(p, UpgradeData.EMPTY, nivel, biomas, null);
                gerador.createStructures(acesso, normal, nivel.structureManager(), chunk, nivel.getStructureManager());
                var v = chunk.getAllStarts().get(usina);
                String chave = par[0] + ", " + par[1];
                if (v == null || !v.isValid()) {
                    referencias.addProperty(chave, "sem início na sondagem, sem comparação");
                    continue;
                }
                referencias.addProperty(chave, modelo(v));
                fila.add(classificar(nivel, new Sorteio(USINA, usina, p, caixa(v), modelo(v), v.getPieces().size())));
            }
        }
        total = fila.size();

        JsonObject out = new JsonObject();
        out.addProperty("seed", normal.getLevelSeed());
        out.addProperty("chunks", chunks.size());
        out.addProperty("verificarAviario", normal.getLevelSeed() == 19001918L && q > 201
                && (so.isEmpty() || so.contains("ascension:genesis_aviary_dome")));
        out.addProperty("casos", total);
        out.add("grupos", catalogo);
        out.add("referenciasUsina", referencias);
        out.add("locate", buscas);
        out.add("locate_alvos", outrasBuscas);
        out.add("sorteios_alvos", todos);
        if (terceiros != null) out.add("terceiros", terceiros);
        if (repeticao != null) {
            JsonArray d = new JsonArray();
            repeticao.forEach(d::add);
            out.add("sorteio_diferencas", d);
        }
        out.addProperty("verificarUsina", !buscas.isEmpty());
        out.add("semSorteio", semSorteio);
        JsonArray e = new JsonArray();
        erros.forEach(e::add);
        out.add("erros", e);
        Files.writeString(DIR.resolve("catalogo.json"), out.toString());
        prazo = System.currentTimeMillis() + cfg.get("minutos").getAsInt() * 60_000L;
        LOG.info("MEDICAO catalogo estruturas={} casos={} erros={}", achados.size(), total, erros.size());
    }

    private static List<String> textos(JsonObject cfg, String nome) {
        List<String> out = new ArrayList<>();
        cfg.getAsJsonArray(nome).forEach(x -> out.add(x.getAsString()));
        return out;
    }

    private static int[] caixa(StructureStart s) {
        int[] c = {Integer.MAX_VALUE, Integer.MAX_VALUE, Integer.MIN_VALUE, Integer.MIN_VALUE};
        for (var p : s.getPieces()) {
            var b = p.getBoundingBox();
            c[0] = Math.min(c[0], b.minX());
            c[1] = Math.min(c[1], b.minZ());
            c[2] = Math.max(c[2], b.maxX());
            c[3] = Math.max(c[3], b.maxZ());
        }
        return c;
    }

    private static String nomeDaPeca(StructurePiece p) {
        if (p instanceof PoolElementStructurePiece peca) return peca.getElement().toString();
        return p.getClass().getSimpleName();
    }

    private static String modelo(StructureStart s) {
        return nomeDaPeca(s.getPieces().get(0));
    }

    /** getBaseHeight é cara e independente por ponto (o jigsaw já a chama fora da thread do servidor). */
    private void emParalelo(int n, IntConsumer tarefa) {
        List<Callable<Object>> tarefas = new ArrayList<>(n);
        for (int k = 0; k < n; k++) {
            int i = k;
            tarefas.add(Executors.callable(() -> tarefa.accept(i)));
        }
        try {
            for (Future<Object> f : alturas.invokeAll(tarefas)) f.get();
        } catch (InterruptedException | ExecutionException x) {
            throw new RuntimeException(x);
        }
    }

    /** Relevo natural (sem a estrutura) sob a caixa, pelo ruído do gerador. */
    private Caso classificar(ServerLevel nivel, Sorteio s) {
        var gerador = nivel.getChunkSource().getGenerator();
        var ruido = nivel.getChunkSource().randomState();
        List<int[]> pontos = new ArrayList<>();
        for (int x = s.caixa[0]; x <= s.caixa[2]; x += 8)
            for (int z = s.caixa[1]; z <= s.caixa[3]; z += 8) pontos.add(new int[] {x, z});
        int[] fundos = new int[pontos.size()], topos = new int[pontos.size()];
        emParalelo(pontos.size(), k -> {
            int[] p = pontos.get(k);
            fundos[k] = gerador.getBaseHeight(p[0], p[1], Heightmap.Types.OCEAN_FLOOR_WG, nivel, ruido);
            topos[k] = gerador.getBaseHeight(p[0], p[1], Heightmap.Types.WORLD_SURFACE_WG, nivel, ruido);
        });
        List<Integer> alturas = new ArrayList<>();
        int molhadas = 0;
        for (int k = 0; k < fundos.length; k++) {
            if (topos[k] > fundos[k]) molhadas++;
            alturas.add(fundos[k]);
        }
        Collections.sort(alturas);
        int desnivel = alturas.get((int) ((alturas.size() - 1) * 0.95)) - alturas.get((int) ((alturas.size() - 1) * 0.05));
        String relevo = molhadas * 5 > alturas.size() ? "agua" : desnivel <= 3 ? "plano" : desnivel <= 12 ? "inclinado" : "acidentado";
        return new Caso(s, relevo, desnivel);
    }

    // ------------------------------------------------------------ medição

    private void medir(ServerLevel nivel, Caso caso, JsonObject linha) {
        Sorteio s = caso.sorteio;
        boolean alvo = textos(JsonParser.parseString(config).getAsJsonObject(), "so").contains(s.id) && !s.id.equals(USINA);
        if (alvo) linha.addProperty("ms_montagem", montagem(nivel, s));
        long antes = System.nanoTime();
        int pedidos = 0;
        for (int cx = (s.caixa[0] - MARGEM) >> 4; cx <= (s.caixa[2] + MARGEM) >> 4; cx++)
            for (int cz = (s.caixa[1] - MARGEM) >> 4; cz <= (s.caixa[3] + MARGEM) >> 4; cz++) {
                nivel.getChunk(cx, cz);
                pedidos++;
            }
        linha.addProperty("ms_geracao", (System.nanoTime() - antes) / 1e6);
        linha.addProperty("chunks_gerados", pedidos);
        ChunkAccess origem = nivel.getChunk(s.chunk.x, s.chunk.z);
        StructureStart inicio = nivel.structureManager().getStartForStructure(SectionPos.bottomOf(origem), s.estrutura, origem);
        if (inicio == null || !inicio.isValid()) {
            linha.addProperty("erro", "o sorteio não nasceu na geração real");
            linha.add("sonda", sonda(nivel, s));
            return;
        }
        // A variante medida é a do mundo, mesmo quando o catálogo diverge.
        if (s.id.equals(USINA)) {
            linha.addProperty("modelo_sorteado", s.modelo);
            linha.addProperty("modelo", modelo(inicio));
        }
        int[] c = caixa(inicio);
        // As referências de cada chunk incluem estruturas que começaram fora do prédio.
        // Comparar as peças nos três eixos, sem contar a mesma estrutura em vários chunks.
        var registro = nivel.registryAccess().registryOrThrow(Registries.STRUCTURE);
        Set<StructureStart> vizinhas = new HashSet<>();
        for (int cx = c[0] >> 4; cx <= (c[2] >> 4); cx++)
            for (int cz = c[1] >> 4; cz <= (c[3] >> 4); cz++)
                vizinhas.addAll(nivel.structureManager().startsForStructure(new ChunkPos(cx, cz), outra -> true));
        Set<String> cruzamentos = new TreeSet<>();
        Set<String> detalheCruzamentos = new TreeSet<>();
        for (var outra : vizinhas) {
            if (!outra.isValid() || outra.getStructure() == inicio.getStructure() && outra.getChunkPos().equals(inicio.getChunkPos()))
                continue;
            if (outra.getPieces().stream().anyMatch(a -> inicio.getPieces().stream()
                    .anyMatch(b -> a.getBoundingBox().intersects(b.getBoundingBox()))))
                cruzamentos.add(registro.getKey(outra.getStructure()) + "@" + outra.getChunkPos().x + "," + outra.getChunkPos().z);
        }
        for (var outra : vizinhas) {
            if (!outra.isValid() || outra.getStructure() == inicio.getStructure() && outra.getChunkPos().equals(inicio.getChunkPos()))
                continue;
            for (var a : outra.getPieces())
                for (var b : inicio.getPieces())
                    if (a.getBoundingBox().intersects(b.getBoundingBox()))
                        detalheCruzamentos.add(registro.getKey(outra.getStructure()) + " " + nomeDaPeca(a) + " " + a.getBoundingBox()
                                + " X " + nomeDaPeca(b) + " " + b.getBoundingBox());
        }
        JsonArray detalhe = new JsonArray();
        detalheCruzamentos.forEach(detalhe::add);
        linha.add("cruzamentos_detalhe", detalhe);
        JsonArray conflitos = new JsonArray();
        cruzamentos.forEach(conflitos::add);
        linha.add("cruzamentos", conflitos);
        // Não deixar baús do cemitério mascararem um baú perdido no aviário.
        if (nivel.getSeed() == 19001918L && s.id.equals("ascension:genesis_aviary_dome")
                && s.chunk.x == 201 && s.chunk.z == 0) {
            JsonObject prova = new JsonObject();
            for (int[] xyz : new int[][] {{3215,116,20}, {3215,116,23}, {3214,115,26}, {3214,116,26},
                                         {3205,116,29}, {3205,116,30}, {3206,120,36}}) {
                var posicao = new BlockPos(xyz[0], xyz[1], xyz[2]);
                var bloco = nivel.getBlockState(posicao).getBlock();
                prova.addProperty(xyz[0] + "," + xyz[1] + "," + xyz[2], BuiltInRegistries.BLOCK.getKey(bloco).toString());
            }
            linha.add("aviario", prova);
        }
        int x0 = c[0] - MARGEM, z0 = c[1] - MARGEM, largura = c[2] - c[0] + 1 + 2 * MARGEM, fundo = c[3] - c[1] + 1 + 2 * MARGEM;
        int[][] dona = new int[largura][fundo]; // 0 fora das peças
        JsonArray nomes = new JsonArray();
        for (var p : inicio.getPieces()) {
            nomes.add(nomeDaPeca(p));
            var b = p.getBoundingBox();
            for (int x = b.minX(); x <= b.maxX(); x++)
                for (int z = b.minZ(); z <= b.maxZ(); z++) dona[x - x0][z - z0] = nomes.size();
        }
        var gerador = nivel.getChunkSource().getGenerator();
        var ruido = nivel.getChunkSource().randomState();
        int[][] natural = new int[largura][fundo], final_ = new int[largura][fundo];
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        emParalelo(largura, i -> {
            for (int j = 0; j < fundo; j++)
                natural[i][j] = gerador.getBaseHeight(x0 + i, z0 + j, Heightmap.Types.OCEAN_FLOOR_WG, nivel, ruido);
        });
        for (int i = 0; i < largura; i++) {
            for (int j = 0; j < fundo; j++) {
                int x = x0 + i, z = z0 + j;
                int y = nivel.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1;
                for (; y > nivel.getMinBuildHeight(); y--) {
                    BlockState b = nivel.getBlockState(pos.set(x, y, z));
                    // vegetação, água e neve solta não contam como chão
                    if (b.isAir() || b.getBlock() instanceof LiquidBlock || b.is(BlockTags.LEAVES)
                            || dona[i][j] == 0 && b.is(BlockTags.LOGS) || b.canBeReplaced() || !b.blocksMotion()) continue;
                    break;
                }
                final_[i][j] = y + 1;
            }
        }

        // Fora das peças nada deveria mudar. "longe" é o controle: o ruído do próprio gerador no mesmo lugar.
        int[] colunas = new int[2], mudou = new int[2];
        long[] removidoFora = new long[2];
        long removido = 0;
        for (int i = 0; i < largura; i++) {
            for (int j = 0; j < fundo; j++) {
                int corte = Math.max(0, natural[i][j] - final_[i][j]);
                int distancia = Math.max(Math.max(MARGEM - i, i - (largura - 1 - MARGEM)), Math.max(MARGEM - j, j - (fundo - 1 - MARGEM)));
                if (distancia <= PERTO) removido += corte;
                if (dona[i][j] != 0 || distancia > PERTO && distancia <= LONGE) continue;
                int faixa = distancia <= PERTO ? 0 : 1;
                colunas[faixa]++;
                removidoFora[faixa] += corte;
                if (Math.abs(final_[i][j] - natural[i][j]) > 2) mudou[faixa]++;
            }
        }
        String[] faixas = {"perto", "longe"};
        for (int f = 0; f < 2; f++) {
            JsonObject o = new JsonObject();
            o.addProperty("colunas", colunas[f]);
            o.addProperty("alteradas", mudou[f]);
            o.addProperty("blocos_removidos", removidoFora[f]);
            linha.add(faixas[f], o);
        }
        linha.addProperty("blocos_removidos", removido);
        terreno(nivel, inicio, natural, final_, x0, z0, linha);

        // Degrau criado na borda: diferença de altura que o terreno natural não tinha.
        // "pecas" inclui paredes de prédio encostadas na divisa; "retangulo" é o contorno da caixa inteira.
        List<Integer> pecas = new ArrayList<>(), retangulo = new ArrayList<>();
        int[][] lados = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        for (int i = MARGEM; i < largura - MARGEM; i++) {
            for (int j = MARGEM; j < fundo - MARGEM; j++) {
                for (int[] d : lados) {
                    int a = i + d[0], b = j + d[1];
                    int degrau = Math.max(0, Math.abs(final_[i][j] - final_[a][b]) - Math.abs(natural[i][j] - natural[a][b]));
                    if (dona[i][j] != 0 && dona[a][b] != dona[i][j]) pecas.add(degrau);
                    if (a < MARGEM || a >= largura - MARGEM || b < MARGEM || b >= fundo - MARGEM) retangulo.add(degrau);
                }
            }
        }
        linha.add("borda_pecas", resumo(pecas));
        linha.add("borda_retangulo", resumo(retangulo));

        // Conteúdo: baús com tabela de loot e portas dentro das peças.
        int baus = 0, portas = 0, entidades = 0;
        for (var p : inicio.getPieces()) {
            var b = p.getBoundingBox();
            for (int x = b.minX(); x <= b.maxX(); x++) {
                for (int z = b.minZ(); z <= b.maxZ(); z++) {
                    for (int y = Math.max(b.minY(), nivel.getMinBuildHeight()); y <= Math.min(b.maxY(), nivel.getMaxBuildHeight() - 1); y++) {
                        BlockState bloco = nivel.getBlockState(pos.set(x, y, z));
                        if (bloco.isAir()) continue;
                        if (BuiltInRegistries.BLOCK.getKey(bloco.getBlock()).getPath().endsWith("_door")) portas++;
                        if (bloco.hasBlockEntity()) {
                            var be = nivel.getBlockEntity(pos);
                            if (be != null) entidades++;
                            if (be != null && be.saveWithoutMetadata(nivel.registryAccess()).contains("LootTable")) baus++;
                        }
                    }
                }
            }
        }
        // Mesmo mundo e mesmos alvos da caixa para a referência histórica.
        // Só o segundo percurso usa o piso corrigido e os alvos exatos da usina.
        JsonObject antiga = s.id.equals(USINA) ? new JsonObject() : linha;
        acessos(nivel, inicio, final_, x0, z0, antiga, false);
        if (s.id.equals(USINA)) {
            antiga.addProperty("baus", baus);
            antiga.addProperty("portas", portas);
            if (modelo(inicio).contains("abandoned_nuclear_plant_a"))
                antiga.addProperty("colunas_soterradas", soterradasAntigas(nivel, inicio));
            linha.add("metrica_antiga", antiga);
            Set<BlockPos> vistos = acessos(nivel, inicio, final_, x0, z0, linha, true);
            conferirUsina(nivel, inicio, vistos, linha);
        } else {
            linha.addProperty("colunas_soterradas", 0);
        }
        linha.addProperty("entidades_caixas", entidades);
        linha.addProperty("baus", baus);
        linha.addProperty("portas", portas);
        conferirBlocos(nivel, inicio, linha, s.id.equals(USINA));
        linha.add("pecas", nomes);
        linha.addProperty("bioma", nivel.getBiome(new BlockPos(s.chunk.getMiddleBlockX(), 80, s.chunk.getMiddleBlockZ()))
                .unwrapKey().map(k -> k.location().toString()).orElse("?"));
        if (alvo) {
            bairro(nivel, inicio, dona, natural, x0, z0, linha);
            // Por último: repõe os blocos para cronometrar só a escrita das peças (aproximação: mundo vivo).
            try {
                var sorte = RandomSource.create(1);
                long t = System.nanoTime();
                for (int cx = c[0] >> 4; cx <= (c[2] >> 4); cx++)
                    for (int cz = c[1] >> 4; cz <= (c[3] >> 4); cz++) {
                        var ch = new ChunkPos(cx, cz);
                        inicio.placeInChunk(nivel, nivel.structureManager(), nivel.getChunkSource().getGenerator(), sorte,
                                new BoundingBox(ch.getMinBlockX(), nivel.getMinBuildHeight(), ch.getMinBlockZ(),
                                        ch.getMaxBlockX(), nivel.getMaxBuildHeight() - 1, ch.getMaxBlockZ()), ch);
                    }
                linha.addProperty("ms_colocacao", (System.nanoTime() - t) / 1e6);
            } catch (Throwable x) {
                LOG.warn("MEDICAO colocacao falhou", x);
                linha.addProperty("erro_colocacao", String.valueOf(x));
            }
        }
    }

    /** Por que um sorteio do catálogo não está no mundo: chunk, estado real, estado filtrado e locate. */
    private JsonObject sonda(ServerLevel nivel, Sorteio s) {
        var acesso = nivel.getServer().registryAccess();
        var registro = acesso.registryOrThrow(Registries.STRUCTURE);
        var normal = nivel.getChunkSource().getGeneratorState();
        var gerador = nivel.getChunkSource().getGenerator();
        var filtrado = ChunkGeneratorStructureState.createForFlat(normal.randomState(), normal.getLevelSeed(), gerador.getBiomeSource(),
                acesso.registryOrThrow(Registries.STRUCTURE_SET).holders()
                        .filter(h -> h.value().structures().stream().anyMatch(e -> e.structure().value() == s.estrutura)).map(h -> h));
        JsonObject o = new JsonObject();
        JsonArray noChunk = new JsonArray();
        nivel.getChunk(s.chunk.x, s.chunk.z).getAllStarts().forEach((k, v) -> {
            if (v.isValid()) noChunk.add(registro.getKey(k).toString());
        });
        o.add("inicios_no_chunk", noChunk);
        for (var caso : List.of(Map.entry("estado_real", normal), Map.entry("estado_filtrado", filtrado))) {
            ProtoChunk chunk = new ProtoChunk(s.chunk, UpgradeData.EMPTY, nivel, acesso.registryOrThrow(Registries.BIOME), null);
            gerador.createStructures(acesso, caso.getValue(), nivel.structureManager(), chunk, nivel.getStructureManager());
            JsonArray a = new JsonArray();
            chunk.getAllStarts().forEach((k, v) -> {
                if (v.isValid()) a.add(registro.getKey(k).toString());
            });
            o.add(caso.getKey(), a);
        }
        var alvo = HolderSet.<Structure>direct(registro.getHolder(ResourceLocation.parse(s.id)).orElseThrow());
        var achado = gerador.findNearestMapStructure(nivel, alvo,
                new BlockPos(s.chunk.getMinBlockX(), 0, s.chunk.getMinBlockZ()), 1, false);
        o.addProperty("locate_perto", achado == null ? "nada" : achado.getFirst().toShortString());
        o.addProperty("bioma_no_pivo", nivel.getBiome(new BlockPos(s.chunk.getMinBlockX(), 80, s.chunk.getMinBlockZ()))
                .unwrapKey().map(k -> k.location().toString()).orElse("?"));
        return o;
    }

    /** Sorteio e montagem do jigsaw no chunk, sem escrever blocos. Mediana de três. */
    private double montagem(ServerLevel nivel, Sorteio s) {
        var acesso = nivel.getServer().registryAccess();
        var normal = nivel.getChunkSource().getGeneratorState();
        var gerador = nivel.getChunkSource().getGenerator();
        var estado = ChunkGeneratorStructureState.createForFlat(normal.randomState(), normal.getLevelSeed(), gerador.getBiomeSource(),
                acesso.registryOrThrow(Registries.STRUCTURE_SET).holders()
                        .filter(h -> h.value().structures().stream().anyMatch(e -> e.structure().value() == s.estrutura)).map(h -> h));
        double[] ms = new double[3];
        for (int k = 0; k < 3; k++) {
            ProtoChunk chunk = new ProtoChunk(s.chunk, UpgradeData.EMPTY, nivel, acesso.registryOrThrow(Registries.BIOME), null);
            long t = System.nanoTime();
            gerador.createStructures(acesso, estado, nivel.structureManager(), chunk, nivel.getStructureManager());
            ms[k] = (System.nanoTime() - t) / 1e6;
        }
        Arrays.sort(ms);
        return ms[1];
    }

    private void terreno(ServerLevel nivel, StructureStart inicio, int[][] natural, int[][] final_, int x0, int z0, JsonObject linha) {
        int largura = natural.length, fundo = natural[0].length;
        String[][] dona = new String[largura][fundo], obra = new String[largura][fundo];
        for (var p : inicio.getPieces()) {
            var nome = java.util.regex.Pattern.compile("ascension:[a-z0-9_./-]+").matcher(nomeDaPeca(p));
            String curto = nome.find() ? nome.group().substring(10) : nomeDaPeca(p);
            var b = p.getBoundingBox();
            for (int x = b.minX(); x <= b.maxX(); x++)
                for (int z = b.minZ(); z <= b.maxZ(); z++) {
                    dona[x - x0][z - z0] = curto;
                    if (!curto.startsWith("talude")) obra[x - x0][z - z0] = curto;
                }
        }
        // Mesma faixa "perto" de antes, mas com as peças de talude contadas como terreno de fora.
        int colunas = 0, alteradas = 0;
        for (int i = 0; i < largura; i++)
            for (int j = 0; j < fundo; j++) {
                int distancia = Math.max(Math.max(MARGEM - i, i - (largura - 1 - MARGEM)), Math.max(MARGEM - j, j - (fundo - 1 - MARGEM)));
                if (obra[i][j] != null || distancia > PERTO) continue;
                colunas++;
                if (Math.abs(final_[i][j] - natural[i][j]) > 2) alteradas++;
            }
        JsonObject o = new JsonObject();
        o.addProperty("colunas", colunas);
        o.addProperty("alteradas", alteradas);
        linha.add("perto_sem_talude", o);

        // Face de terreno (não de prédio) com 9 ou mais que o terreno natural não tinha, agrupada em reta.
        var pos = new BlockPos.MutableBlockPos();
        int[][] lados = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        List<int[]> paredes = new ArrayList<>(); // x0, z0, y do pé, altura máx., comprimento
        List<String> donas = new ArrayList<>();
        for (int[] d : lados) {
            boolean emX = d[0] != 0;
            for (int u = 1; u < (emX ? largura : fundo) - 1; u++) {
                int[] aberto = null;
                for (int w = 1; w < (emX ? fundo : largura) - 1; w++) {
                    int i = emX ? u : w, j = emX ? w : u, a = i + d[0], b = j + d[1];
                    int altura = final_[i][j] - final_[a][b];
                    int criado = altura - Math.max(0, natural[i][j] - natural[a][b]);
                    // O lado alto é terreno que ficou: sem a trava, fachada com topo de pedra contava.
                    boolean face = criado >= 9 && (dona[i][j] != null || dona[a][b] != null) && final_[i][j] <= natural[i][j] + 2;
                    if (face) {
                        BlockState topo = nivel.getBlockState(pos.set(x0 + i, final_[i][j] - 1, z0 + j));
                        face = natural(topo) || topo.is(BlockTags.BASE_STONE_OVERWORLD) || topo.is(Blocks.SNOW_BLOCK);
                    }
                    if (!face) {
                        aberto = null;
                        continue;
                    }
                    if (aberto == null) {
                        aberto = new int[] {x0 + a, z0 + b, final_[a][b], altura, 0};
                        paredes.add(aberto);
                        donas.add(String.valueOf(dona[a][b] != null ? dona[a][b] : dona[i][j]));
                    }
                    aberto[3] = Math.max(aberto[3], altura);
                    aberto[4]++;
                }
            }
        }
        List<Integer> ordem = new ArrayList<>();
        for (int k = 0; k < paredes.size(); k++) ordem.add(k);
        ordem.sort(Comparator.comparingInt((Integer k) -> -paredes.get(k)[3] * paredes.get(k)[4]));
        JsonArray lista = new JsonArray();
        for (int k : ordem) {
            int[] v = paredes.get(k);
            JsonObject item = new JsonObject();
            item.addProperty("x", v[0]);
            item.addProperty("y", v[2]);
            item.addProperty("z", v[1]);
            item.addProperty("altura", v[3]);
            item.addProperty("comprimento", v[4]);
            item.addProperty("peca", donas.get(k));
            lista.add(item);
        }
        linha.add("paredes9", lista);
    }

    // ------------------------------------------------------------ ruas depois do script

    /** Escadas e degraus que o script pôs no subúrbio (os moldes de rua não têm nenhum) e o que ficou sem ligação. */
    private void ligacoes(ServerLevel nivel, List<Parte> partes, JsonObject out) {
        Set<String> pisos = Set.of("minecraft:gray_concrete", "minecraft:white_concrete", "minecraft:yellow_terracotta",
                "mcwpaths:andesite_running_bond", "minecraft:gray_terracotta", "minecraft:andesite", "minecraft:andesite_stairs");
        Map<Long, Integer> chao = new HashMap<>();
        Set<Long> chunks = new TreeSet<>(), comLance = new HashSet<>();
        Set<BlockPos> maos = new HashSet<>();
        JsonArray soltas = new JsonArray();
        int degraus = 0;
        var pos = new BlockPos.MutableBlockPos();
        for (var parte : partes) {
            if (!parte.rua) continue;
            var c = parte.peca.getBoundingBox();
            for (int x = c.minX(); x <= c.maxX(); x++)
                for (int z = c.minZ(); z <= c.maxZ(); z++) {
                    chunks.add(ChunkPos.asLong(x >> 4, z >> 4));
                    // Como o script: só o bloco do topo vale como piso. A escada de mão não entra no mapa de alturas.
                    int y = nivel.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
                    for (int k = y + 1; k <= y + 19; k++)
                        if (nivel.getBlockState(pos.set(x, k, z)).is(Blocks.LADDER)) {
                            if (maos.add(pos.immutable()) && !nivel.getBlockState(pos).canSurvive(nivel, pos)) soltas.add(xyz(pos));
                        }
                    String id = BuiltInRegistries.BLOCK.getKey(nivel.getBlockState(pos.set(x, y, z)).getBlock()).toString();
                    if (!pisos.contains(id)) continue;
                    chao.put(BlockPos.asLong(x, 0, z), y);
                    if (id.equals("minecraft:andesite_stairs")) {
                        degraus++;
                        comLance.add(BlockPos.asLong(x, 0, z));
                    }
                }
        }
        int[][] lados = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        Map<String, TreeMap<Integer, int[]>> linhas = new TreeMap<>(); // lado:linha -> posição -> {x, y, z, alto}
        int altos = 0, peloLance = 0;
        for (var e : chao.entrySet()) {
            int x = BlockPos.getX(e.getKey()), z = BlockPos.getZ(e.getKey()), y = e.getValue();
            for (int i = 0; i < 4; i++) {
                long vizinho = BlockPos.asLong(x + lados[i][0], 0, z + lados[i][1]);
                Integer v = chao.get(vizinho);
                if (v == null || v - y < 2) continue;
                if (v - y > 18) {
                    altos++;
                    continue;
                }
                if (comLance.contains(e.getKey()) || comLance.contains(vizinho)) peloLance++;
                linhas.computeIfAbsent(i + ":" + (lados[i][0] != 0 ? x : z), k -> new TreeMap<>())
                        .put(lados[i][0] != 0 ? z : x, new int[] {x, y, z, v - y});
            }
        }
        int trechos = 0, semLigacao = 0, duplas = 0, naDivisa = 0;
        JsonArray faltam = new JsonArray(), dobradas = new JsonArray();
        for (var linha : linhas.values()) {
            List<Integer> chaves = new ArrayList<>(linha.keySet());
            int ini = 0;
            for (int k = 1; k <= chaves.size(); k++) {
                if (k < chaves.size() && chaves.get(k) == chaves.get(k - 1) + 1) continue;
                trechos++;
                int escadas = 0;
                for (int m = ini; m < k; m++) {
                    int[] v = linha.get(chaves.get(m));
                    if (maos.contains(new BlockPos(v[0], v[1] + 1, v[2]))) escadas++;
                }
                if (chaves.get(ini) >> 4 != chaves.get(k - 1) >> 4) naDivisa++;
                int[] meio = linha.get(chaves.get((ini + k - 1) / 2));
                JsonArray item = new JsonArray();
                for (int n : meio) item.add(n);
                item.add(k - ini);
                if (escadas == 0) {
                    semLigacao++;
                    faltam.add(item);
                } else if (escadas > 1) {
                    duplas++;
                    dobradas.add(item);
                }
                ini = k;
            }
        }
        int refs = 0, ilegiveis = 0, bordas = 0;
        for (long c : chunks) {
            int[] v = leituras.get(c);
            if (v == null) continue;
            refs++;
            ilegiveis += v[0];
            bordas += v[1];
        }
        JsonObject o = new JsonObject();
        o.addProperty("chunks_de_rua", chunks.size());
        o.addProperty("chunks_observados", refs);
        o.addProperty("chunks_inicio_ilegivel", ilegiveis);
        o.addProperty("vizinhos_ilegiveis", bordas);
        o.addProperty("escadas_blocos", maos.size());
        o.addProperty("degraus_blocos", degraus);
        o.addProperty("trechos_sem_degrau_nem_escada", semLigacao);
        o.addProperty("trechos_restantes", trechos);
        o.addProperty("trechos_em_divisa", naDivisa);
        o.addProperty("trechos_com_2_escadas", duplas);
        o.addProperty("pares_acima_de_18", altos);
        o.addProperty("pares_altos_junto_a_lance", peloLance);
        o.add("soltas", soltas);
        o.add("sem_ligacao", faltam);
        o.add("duas_escadas", dobradas);
        out.add("script_ruas", o);
    }

    // ------------------------------------------------------------ bairro (lotes ligados a ruas por encaixe)

    record Bloco(BlockPos pos, int y, BlockState estado, CompoundTag nbt, String orientacao) {}

    record Parte(PoolElementStructurePiece peca, String nome, boolean rua, List<Bloco> blocos) {}

    private Parte parte(ServerLevel nivel, StructurePiece p) {
        var peca = (PoolElementStructurePiece) p;
        var id = java.util.regex.Pattern.compile("ascension:[a-z0-9_./-]+").matcher(nomeDaPeca(p));
        if (!id.find()) throw new IllegalStateException(nomeDaPeca(p));
        CompoundTag nbt = nivel.getStructureManager().get(ResourceLocation.parse(id.group())).orElseThrow().save(new CompoundTag());
        var paleta = nbt.getList("palette", Tag.TAG_COMPOUND);
        var lista = nbt.getList("blocks", Tag.TAG_COMPOUND);
        List<Bloco> blocos = new ArrayList<>(lista.size());
        for (int i = 0; i < lista.size(); i++) {
            var b = lista.getCompound(i);
            var entrada = paleta.getCompound(b.getInt("state"));
            var xyz = b.getList("pos", Tag.TAG_INT);
            BlockState estado = BuiltInRegistries.BLOCK.get(ResourceLocation.parse(entrada.getString("Name"))).defaultBlockState();
            var props = entrada.getCompound("Properties");
            BlockPos pos = peca.getPosition().offset(new BlockPos(xyz.getInt(0), xyz.getInt(1), xyz.getInt(2)).rotate(peca.getRotation()));
            blocos.add(new Bloco(pos, xyz.getInt(1), estado, b.getCompound("nbt"),
                    estado.is(Blocks.JIGSAW) ? props.getString("orientation") : props.getString("half")));
        }
        String nome = id.group().replaceFirst("^ascension:(residential_suburb_)?", "");
        return new Parte(peca, nome, peca.getElement().getProjection() == StructureTemplatePool.Projection.TERRAIN_MATCHING, blocos);
    }

    private static Direction frente(Parte parte, Bloco b) {
        return parte.peca.getRotation().rotate(Direction.byName(b.orientacao.split("_")[0]));
    }

    /** Posição de pé na coluna, a mais próxima da superfície do gerador (que inclui água), seca de preferência. */
    private static BlockPos chaoDaColuna(ServerLevel nivel, int x, int z, int superficie) {
        for (boolean seco : new boolean[] {true, false})
            for (int d = 0; d <= (seco ? 3 : 24); d++)
                for (int y : new int[] {superficie + d, superficie - d}) {
                    var p = new BlockPos(x, y, z);
                    if (fica(nivel, p, true) && !nivel.getBlockState(p.below()).is(BlockTags.LEAVES)
                            && (!seco || nivel.getBlockState(p).getFluidState().isEmpty())) return p;
                }
        return null;
    }

    /** Percurso de um jogador: passo de 1 para cima, "queda" para baixo, escadas. */
    private static Set<BlockPos> andar(ServerLevel nivel, List<BlockPos> inicios, int x0, int z0, int[][] natural,
                                       int[][] dona, int queda, int yMin, int yMax) {
        int largura = natural.length, fundo = natural[0].length;
        Set<BlockPos> vistos = new HashSet<>(inicios);
        Deque<BlockPos> fila = new ArrayDeque<>(inicios);
        int[][] lados = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        while (!fila.isEmpty()) {
            BlockPos p = fila.poll();
            List<BlockPos> passos = new ArrayList<>();
            for (int[] d : lados)
                for (int dy = 1; dy >= -queda; dy--) {
                    if (dy == 1 && !passa(nivel, p.above(2), true)) continue;
                    if (dy < 0 && !passa(nivel, p.offset(d[0], 1, d[1]), true)) continue;
                    passos.add(p.offset(d[0], dy, d[1]));
                }
            if (nivel.getBlockState(p).is(BlockTags.CLIMBABLE) || nivel.getBlockState(p.below()).is(BlockTags.CLIMBABLE)) {
                passos.add(p.above());
                passos.add(p.below());
            }
            for (BlockPos q : passos) {
                int i = q.getX() - x0, j = q.getZ() - z0;
                if (i < 0 || j < 0 || i >= largura || j >= fundo || dona != null && dona[i][j] == 0
                        || q.getY() < yMin || q.getY() > yMax || vistos.contains(q) || !fica(nivel, q, true)) continue;
                vistos.add(q);
                fila.add(q);
            }
        }
        return vistos;
    }

    private static JsonArray xyz(BlockPos p) {
        JsonArray a = new JsonArray();
        a.add(p.getX());
        a.add(p.getY());
        a.add(p.getZ());
        return a;
    }

    private static void soma(JsonObject o, String chave, int n) {
        o.addProperty(chave, (o.has(chave) ? o.get(chave).getAsInt() : 0) + n);
    }

    private static void despejar(ServerLevel nivel, Parte parte, BlockPos pivo, Set<BlockPos> alcancadas) {
        var c = parte.peca.getBoundingBox();
        StringBuilder txt = new StringBuilder();
        var pos = new BlockPos.MutableBlockPos();
        for (int x = c.minX() - 6; x <= c.maxX() + 6; x++)
            for (int z = c.minZ() - 6; z <= c.maxZ() + 6; z++)
                for (int y = c.minY(); y <= c.maxY() + 8; y++) { // desde o fundo: os túneis da estação ficam ali
                    var b = nivel.getBlockState(pos.set(x, y, z));
                    boolean pisou = alcancadas.contains(pos);
                    if (!b.isAir() || pisou)
                        txt.append(x).append(' ').append(y).append(' ').append(z).append(' ')
                                .append(BuiltInRegistries.BLOCK.getKey(b.getBlock())).append(pisou ? " pisada" : "").append('\n');
                }
        try {
            Files.createDirectories(DIR.resolve("despejos"));
            Files.writeString(DIR.resolve("despejos/" + pivo.getX() + "_" + pivo.getZ() + "_" + parte.nome + "_"
                    + c.minX() + "_" + c.minZ() + ".txt"), txt);
        } catch (IOException x) {
            throw new RuntimeException(x);
        }
    }

    private void bairro(ServerLevel nivel, StructureStart inicio, int[][] dona, int[][] natural, int x0, int z0, JsonObject linha) {
        List<Parte> partes = inicio.getPieces().stream().map(p -> parte(nivel, p)).toList();
        JsonObject out = new JsonObject();
        linha.add("bairro", out);

        // Entidades de bloco só nas posições que os moldes escrevem (não conta o subsolo da caixa).
        int entidades = 0;
        for (var parte : partes)
            for (var b : parte.blocos) {
                if (parte.rua || b.estado.is(Blocks.STRUCTURE_VOID)) continue;
                if (nivel.getBlockState(b.pos).hasBlockEntity()) entidades++;
            }
        out.addProperty("entidades_molde", entidades);

        List<Bloco> saidas = new ArrayList<>();
        List<Parte> donasDasSaidas = new ArrayList<>();
        Map<Parte, Bloco> entradas = new LinkedHashMap<>();
        BlockPos pivo = null;
        for (var parte : partes)
            for (var b : parte.blocos) {
                if (!b.estado.is(Blocks.JIGSAW)) continue;
                if (b.nbt.getString("name").endsWith("/entrada")) entradas.put(parte, b);
                if (b.nbt.getString("target").endsWith("/entrada")) {
                    saidas.add(b);
                    donasDasSaidas.add(parte);
                }
                if (b.nbt.getString("name").equals("ascension:centro")) pivo = b.pos;
            }
        if (saidas.isEmpty() || pivo == null) return; // construção antiga, de uma peça

        // Encaixes de saída sem peça filha.
        JsonArray faltam = new JsonArray();
        for (int k = 0; k < saidas.size(); k++) {
            var b = saidas.get(k);
            BlockPos alvo = b.pos.relative(frente(donasDasSaidas.get(k), b));
            boolean achou = entradas.values().stream()
                    .anyMatch(e -> e.pos.getX() == alvo.getX() && e.pos.getZ() == alvo.getZ());
            if (!achou) {
                JsonObject f = new JsonObject();
                f.addProperty("pool", b.nbt.getString("pool").replaceFirst("^.*/", ""));
                f.addProperty("x", alvo.getX());
                f.addProperty("z", alvo.getZ());
                faltam.add(f);
            }
        }
        out.add("lotes_ausentes", faltam);

        var gerador = nivel.getChunkSource().getGenerator();
        var ruido = nivel.getChunkSource().randomState();
        int[][] superficie = new int[natural.length][natural[0].length];
        emParalelo(superficie.length, i -> {
            for (int j = 0; j < superficie[i].length; j++)
                superficie[i][j] = gerador.getBaseHeight(x0 + i, z0 + j, Heightmap.Types.WORLD_SURFACE_WG, nivel, ruido);
        });

        int yMin = inicio.getBoundingBox().minY() - 40, yMax = inicio.getBoundingBox().maxY() + 40;
        List<BlockPos> partida = new ArrayList<>();
        for (int dx = -2; dx <= 2; dx++)
            for (int dz = -2; dz <= 2; dz++) {
                var p = chaoDaColuna(nivel, pivo.getX() + dx, pivo.getZ() + dz,
                        superficie[pivo.getX() + dx - x0][pivo.getZ() + dz - z0]);
                if (p != null) partida.add(p);
            }
        out.add("pivo", xyz(partida.isEmpty() ? pivo : partida.get(partida.size() / 2)));
        // "ruas": sem sair das peças. "pe": qualquer chão, ida e volta. "queda": desce até 3, pode não voltar.
        var ruas = andar(nivel, partida, x0, z0, natural, dona, 1, yMin, yMax);
        var pe = andar(nivel, partida, x0, z0, natural, null, 1, yMin, yMax);
        var queda = andar(nivel, partida, x0, z0, natural, null, 3, yMin, yMax);
        var percursos = List.of(Map.entry("ruas", ruas), Map.entry("pe", pe), Map.entry("queda", queda));

        var estrutura = inicio.getStructure();
        java.util.function.Predicate<BlockPos> missao =
                p -> nivel.structureManager().getStructureWithPieceAt(p, estrutura).isValid();

        JsonArray lotes = new JsonArray(), semAcesso = new JsonArray(), trocados = new JsonArray();
        JsonObject totais = new JsonObject();
        out.add("lotes", lotes);
        out.add("sem_acesso", semAcesso);
        out.add("substituidos", trocados);
        out.add("totais", totais);
        int soterradasTotal = 0;
        for (var parte : partes) {
            if (parte.rua || parte.nome.startsWith("talude")) continue;
            var e = entradas.get(parte);
            JsonObject lote = new JsonObject();
            lotes.add(lote);
            lote.addProperty("peca", parte.nome);
            if (e == null) continue;
            var f = parte.peca.getRotation().rotate(Direction.byName(e.orientacao.split("_")[0]));
            BlockPos rua = e.pos.relative(f);
            var chaoRua = chaoDaColuna(nivel, rua.getX(), rua.getZ(), superficie[rua.getX() - x0][rua.getZ() - z0]);
            lote.add("entrada", xyz(e.pos));
            if (chaoRua != null) {
                lote.addProperty("y_rua", chaoRua.getY());
                lote.addProperty("degrau", e.pos.getY() - chaoRua.getY());
            }
            for (var per : percursos) lote.addProperty("ligado_" + per.getKey(), per.getValue().contains(e.pos));
            lote.addProperty("missao_na_entrada", missao.test(e.pos));

            int chao = e.y - 1;
            Set<BlockPos> piso = new LinkedHashSet<>();
            Map<BlockPos, BlockState> naturais = new HashMap<>();
            Map<Long, Integer> teto = new HashMap<>();
            Map<BlockPos, BlockState> escrito = new HashMap<>();
            for (var b : parte.blocos) {
                if (b.estado.is(Blocks.STRUCTURE_VOID) || b.estado.is(Blocks.JIGSAW)) continue;
                escrito.put(b.pos, b.estado);
                if (b.estado.isAir()) continue;
                if (b.y == chao && !natural(b.estado)) piso.add(b.pos);
                if (b.y >= chao + 2 && natural(b.estado)) naturais.put(b.pos, b.estado);
                if (b.y > chao + 1 && !b.estado.is(BlockTags.LEAVES)) teto.merge(BlockPos.asLong(b.pos.getX(), 0, b.pos.getZ()), b.pos.getY(), Math::max);

                boolean bau = b.nbt.contains("LootTable");
                boolean porta = BuiltInRegistries.BLOCK.getKey(b.estado.getBlock()).getPath().endsWith("_door")
                        && !b.orientacao.equals("upper");
                if (!bau && !porta) continue;
                BlockState real = nivel.getBlockState(b.pos);
                String nome = BuiltInRegistries.BLOCK.getKey(real.getBlock()).toString();
                String tipo = porta ? "portas" : "baus";
                soma(totais, tipo, 1);
                soma(lote, tipo, 1);
                boolean barril = bau && b.estado.is(Blocks.BARREL);
                if (barril) soma(totais, "barris", 1);
                boolean lootr = bau && nome.startsWith("lootr:lootr_");
                if (!lootr && !real.is(b.estado.getBlock())) {
                    trocados.add(parte.nome + " " + b.pos.toShortString() + " virou " + nome);
                    continue;
                }
                if (bau && nome.endsWith("chest") && nivel.getBlockState(b.pos.above()).isRedstoneConductor(nivel, b.pos.above())) {
                    soma(totais, "baus_tampados", 1);
                    trocados.add(parte.nome + " baú tampado em " + b.pos.toShortString());
                }
                for (var per : percursos)
                    if (chega(per.getValue(), b.pos)) soma(totais, tipo + "_" + per.getKey(), 1);
                if (barril && chega(pe, b.pos)) soma(totais, "barris_pe", 1);
                if (chega(pe, b.pos)) soma(lote, tipo + "_pe", 1);
                else semAcesso.add(parte.nome + " " + tipo + " " + b.pos.toShortString());
            }

            int enterradas = 0;
            BlockPos exemplo = null;
            for (var p : piso)
                for (int y = p.getY() + 2; y <= parte.peca.getBoundingBox().maxY() + 16; y++) {
                    var q = new BlockPos(p.getX(), y, p.getZ());
                    var real = nivel.getBlockState(q);
                    var antigo = naturais.get(q);
                    if (natural(real) && (antigo == null || !real.is(antigo.getBlock()))) {
                        enterradas++;
                        if (exemplo == null) exemplo = q;
                        break;
                    }
                }
            lote.addProperty("colunas_piso", piso.size());
            lote.addProperty("soterradas", enterradas);
            if (exemplo != null) lote.add("soterrada_em", xyz(exemplo));
            soterradasTotal += enterradas;

            // Dentro de casa = abaixo de um bloco do molde, onde o molde deixou ar ou nada.
            int agua = 0, arvore = 0, terra = 0, arvoreNoAr = 0, aguaNoAr = 0;
            BlockPos onde = null;
            for (var t : teto.entrySet()) {
                int x = BlockPos.getX(t.getKey()), z = BlockPos.getZ(t.getKey());
                for (int y = e.pos.getY(); y < t.getValue(); y++) {
                    var q = new BlockPos(x, y, z);
                    var previsto = escrito.get(q);
                    if (previsto != null && !previsto.isAir()) continue;
                    var real = nivel.getBlockState(q);
                    boolean a = !real.getFluidState().isEmpty(), v = real.is(BlockTags.LOGS) || real.is(BlockTags.LEAVES),
                            n = natural(real);
                    if (a) agua++;
                    if (a && previsto != null) aguaNoAr++;
                    if (v) arvore++;
                    if (v && previsto != null) arvoreNoAr++;
                    if (n) terra++;
                    if ((a || v || n) && onde == null) onde = q;
                }
            }
            lote.addProperty("agua_sob_teto", agua);
            lote.addProperty("arvore_sob_teto", arvore);
            lote.addProperty("terra_sob_teto", terra);
            lote.addProperty("arvore_no_ar_do_molde", arvoreNoAr);
            lote.addProperty("agua_no_ar_do_molde", aguaNoAr);
            if (onde != null) lote.add("invasao_em", xyz(onde));

            int semPe = (lote.has("portas") ? lote.get("portas").getAsInt() - (lote.has("portas_pe") ? lote.get("portas_pe").getAsInt() : 0) : 0)
                    + (lote.has("baus") ? lote.get("baus").getAsInt() - (lote.has("baus_pe") ? lote.get("baus_pe").getAsInt() : 0) : 0);
            if (semPe > 0 || !pe.contains(e.pos) || enterradas > 20)
                despejar(nivel, parte, pivo, pe);
        }
        linha.addProperty("colunas_soterradas", soterradasTotal);
        if (SUBURBIO.equals(String.valueOf(nivel.registryAccess().registryOrThrow(Registries.STRUCTURE).getKey(estrutura))))
            ligacoes(nivel, partes, out);

        Map<Long, BlockPos> via = new LinkedHashMap<>();
        for (var parte : partes) {
            if (!parte.rua) continue;
            var caixa = parte.peca.getBoundingBox();
            for (int x = caixa.minX(); x <= caixa.maxX(); x++)
                for (int z = caixa.minZ(); z <= caixa.maxZ(); z++)
                    via.put(BlockPos.asLong(x, 0, z), chaoDaColuna(nivel, x, z, superficie[x - x0][z - z0]));
        }
        Set<Long> pisadas = new HashSet<>();
        for (var p : ruas) pisadas.add(BlockPos.asLong(p.getX(), 0, p.getZ()));
        JsonArray quebras = new JsonArray();
        for (var p : ruas) {
            if (!via.containsKey(BlockPos.asLong(p.getX(), 0, p.getZ()))) continue;
            for (var d : Direction.Plane.HORIZONTAL) {
                long vizinha = BlockPos.asLong(p.getX() + d.getStepX(), 0, p.getZ() + d.getStepZ());
                var q = via.get(vizinha);
                if (q == null || pisadas.contains(vizinha) || Math.abs(q.getY() - p.getY()) <= 1) continue;
                JsonArray par = new JsonArray();
                par.add(xyz(p));
                par.add(xyz(q));
                quebras.add(par);
            }
        }
        out.add("quebras_na_rua", quebras);

        // Ruas: onde há chão, se a missão completa ali e se dá para chegar andando desde o pivô.
        int colunas = 0, comChao = 0, alcancaveis = 0, completam = 0, molhadas = 0;
        JsonArray fora = new JsonArray();
        for (var parte : partes) {
            if (!parte.rua) continue;
            var caixa = parte.peca.getBoundingBox();
            for (int x = caixa.minX(); x <= caixa.maxX(); x++)
                for (int z = caixa.minZ(); z <= caixa.maxZ(); z++) {
                    colunas++;
                    var p = chaoDaColuna(nivel, x, z, superficie[x - x0][z - z0]);
                    if (p == null) continue;
                    comChao++;
                    if (pe.contains(p)) alcancaveis++;
                    if (!nivel.getBlockState(p).getFluidState().isEmpty()) molhadas++;
                    if (missao.test(p)) completam++;
                    else if (fora.size() < 400) fora.add(xyz(p));
                }
        }
        JsonObject r = new JsonObject();
        r.addProperty("colunas", colunas);
        r.addProperty("com_chao", comChao);
        r.addProperty("alcancaveis_pe", alcancaveis);
        r.addProperty("missao_completa", completam);
        r.addProperty("na_agua", molhadas);
        JsonArray exemplos = new JsonArray();
        for (int k = 0; k < fora.size(); k += Math.max(1, fora.size() / 4)) exemplos.add(fora.get(k));
        r.add("sem_missao_exemplos", exemplos);
        out.add("ruas", r);
    }

    // aabec42 só avaliava a A. Repetir a heurística com a altura atual
    // do piso, inclusive onde o NBT deixou o terreno intacto.
    private int soterradasAntigas(ServerLevel nivel, StructureStart inicio) {
        int chao = JsonParser.parseString(config).getAsJsonObject().get("chaoPiloto").getAsInt();
        int total = 0;
        var pos = new BlockPos.MutableBlockPos();
        for (var p : inicio.getPieces()) {
            var b = p.getBoundingBox();
            if (!nomeDaPeca(p).contains("abandoned_nuclear_plant_a") || b.getYSpan() <= 20) continue;
            for (int x = b.minX(); x <= b.maxX(); x++)
                for (int z = b.minZ(); z <= b.maxZ(); z++) {
                    var piso = nivel.getBlockState(pos.set(x, b.minY() + chao, z));
                    if (piso.isAir() || natural(piso)) continue;
                    for (int y = b.minY() + chao + 2; y <= b.maxY(); y++)
                        if (natural(nivel.getBlockState(pos.set(x, y, z)))) {
                            total++;
                            break;
                        }
                }
        }
        return total;
    }

    // O molde sem mundo já tem pedra e terra acima do piso. Contar apenas pavimento
    // que a peça escreveu e descontar só o bloco original na MESMA posição. Uma
    // segunda camada de terra ali continua sendo soterramento. O teto continua 20.
    // A caixa também contém vazios (e até baús alheios), por isso usamos o NBT girado.
    private void conferirUsina(ServerLevel nivel, StructureStart inicio, Set<BlockPos> vistos, JsonObject linha) {
        int chao = JsonParser.parseString(config).getAsJsonObject().get("chaoPiloto").getAsInt();
        int base = 0, brutas = 0, novas = 0, baus = 0, portas = 0, abertos = 0, acessiveis = 0;
        JsonArray falhas = new JsonArray();
        for (var p : inicio.getPieces()) {
            var peca = (PoolElementStructurePiece) p;
            var id = java.util.regex.Pattern.compile("ascension:[a-z0-9_./-]+").matcher(nomeDaPeca(p));
            if (!id.find()) throw new IllegalStateException(nomeDaPeca(p));
            var molde = nivel.getStructureManager().get(ResourceLocation.parse(id.group())).orElseThrow();
            CompoundTag nbt = molde.save(new CompoundTag());
            var paleta = nbt.getList("palette", Tag.TAG_COMPOUND);
            var blocos = nbt.getList("blocks", Tag.TAG_COMPOUND);
            BlockState[] estados = new BlockState[paleta.size()];
            for (int i = 0; i < paleta.size(); i++)
                estados[i] = BuiltInRegistries.BLOCK.get(ResourceLocation.parse(paleta.getCompound(i).getString("Name"))).defaultBlockState();
            Set<BlockPos> patio = new HashSet<>();
            Map<BlockPos, BlockState> naturais = new HashMap<>();
            for (int i = 0; i < blocos.size(); i++) {
                var b = blocos.getCompound(i);
                BlockState esperado = estados[b.getInt("state")];
                if (esperado.isAir() || esperado.is(Blocks.STRUCTURE_VOID) || esperado.is(Blocks.JIGSAW)) continue;
                var xyz = b.getList("pos", Tag.TAG_INT);
                int y = xyz.getInt(1);
                BlockPos pos = peca.getPosition().offset(new BlockPos(xyz.getInt(0), y, xyz.getInt(2)).rotate(peca.getRotation()));
                if (y == chao && !natural(esperado)) patio.add(pos);
                if (y >= chao + 2 && natural(esperado)) naturais.put(pos, esperado);
                boolean bau = b.getCompound("nbt").contains("LootTable");
                boolean porta = BuiltInRegistries.BLOCK.getKey(esperado.getBlock()).getPath().endsWith("_door");
                if (!porta && !bau) continue;
                BlockState real = nivel.getBlockState(pos);
                String nome = BuiltInRegistries.BLOCK.getKey(real.getBlock()).toString();
                String local = id.group() + " " + xyz + " @ " + pos.toShortString();
                boolean lootr = bau && (nome.equals("lootr:lootr_chest") || nome.equals("lootr:lootr_barrel"));
                var entidade = bau ? nivel.getBlockEntity(pos) : null;
                if (!lootr && (!real.is(esperado.getBlock()) || bau && (entidade == null ||
                        !entidade.saveWithoutMetadata(nivel.registryAccess()).contains("LootTable")))) {
                    falhas.add(local + " substituído por " + nome);
                    continue;
                }
                if (porta && paleta.getCompound(b.getInt("state")).getCompound("Properties").getString("half").equals("upper")) continue;
                if (bau) baus++; else portas++;
                if (!chega(vistos, pos)) {
                    if (!linha.get("relevo").getAsString().equals("agua")) falhas.add(local + " sem acesso a pé");
                } else if (bau) abertos++; else acessiveis++;
            }
            for (var piso : patio) {
                boolean original = false, bruta = false, nova = false;
                for (int y = piso.getY() + 2; y <= p.getBoundingBox().maxY(); y++) {
                    var q = new BlockPos(piso.getX(), y, piso.getZ());
                    var antes = naturais.get(q);
                    original |= antes != null;
                    var real = nivel.getBlockState(q);
                    if (natural(real)) {
                        bruta = true;
                        nova |= antes == null || !real.is(antes.getBlock());
                    }
                }
                if (original) base++;
                if (bruta) brutas++;
                if (nova) novas++;
            }
        }
        linha.add("falhas_usina", falhas);
        linha.addProperty("baus_proprios", baus);
        linha.addProperty("portas_proprias", portas);
        linha.addProperty("baus_alcancaveis", abertos);
        linha.addProperty("portas_alcancaveis", acessiveis);
        linha.addProperty("colunas_base", base);
        linha.addProperty("colunas_brutas", brutas);
        linha.addProperty("colunas_soterradas", novas);
    }

    // Outra estrutura por cima pode apagar blocos sem tocar em baú nem porta
    // (nexus_tower na turbina: 2.040 blocos). Conta o que o molde escreveu e o mundo não tem.
    // O total inclui minério e terra que entram depois; quem reprova a usina é o dano visível.
    private void conferirBlocos(ServerLevel nivel, StructureStart inicio, JsonObject linha, boolean usina) {
        // Peças vizinhas dividem posições; vale o bloco de qualquer uma delas.
        Map<BlockPos, Set<String>> esperados = new HashMap<>();
        Set<BlockPos> acimaDoPiso = new HashSet<>(); // só de peças rígidas: ruas e trilhas ficam fora
        int chao = usina ? JsonParser.parseString(config).getAsJsonObject().get("chaoPiloto").getAsInt() : 0;
        for (var p : inicio.getPieces()) {
            if (!(p instanceof PoolElementStructurePiece peca)) continue;
            var id = java.util.regex.Pattern.compile("ascension:[a-z0-9_./-]+").matcher(nomeDaPeca(p));
            if (!id.find()) continue;
            var molde = nivel.getStructureManager().get(ResourceLocation.parse(id.group()));
            if (molde.isEmpty()) continue;
            CompoundTag nbt = molde.get().save(new CompoundTag());
            var paleta = nbt.getList("palette", Tag.TAG_COMPOUND);
            var blocos = nbt.getList("blocks", Tag.TAG_COMPOUND);
            boolean rigida = usina && peca.getElement().getProjection()
                    == net.minecraft.world.level.levelgen.structure.pools.StructureTemplatePool.Projection.RIGID;
            for (int i = 0; i < blocos.size(); i++) {
                var b = blocos.getCompound(i);
                String nome = paleta.getCompound(b.getInt("state")).getString("Name");
                if (nome.equals("minecraft:air") || nome.equals("minecraft:cave_air")
                        || nome.equals("minecraft:structure_void") || nome.equals("minecraft:jigsaw")) continue;
                var xyz = b.getList("pos", Tag.TAG_INT);
                BlockPos pos = peca.getPosition().offset(
                        new BlockPos(xyz.getInt(0), xyz.getInt(1), xyz.getInt(2)).rotate(peca.getRotation()));
                esperados.computeIfAbsent(pos, k -> new HashSet<>()).add(nome);
                if (rigida && xyz.getInt(1) > chao) acimaDoPiso.add(pos);
            }
        }
        int perdidos = 0, visiveis = 0;
        Map<String, Integer> tipos = new TreeMap<>();
        for (var e : esperados.entrySet()) {
            String achado = BuiltInRegistries.BLOCK.getKey(nivel.getBlockState(e.getKey()).getBlock()).toString();
            if (e.getValue().contains(achado) || conversaoDoJogo(e.getValue(), achado)) continue;
            perdidos++;
            if (acimaDoPiso.contains(e.getKey()) && danoVisivel(nivel, e.getKey())) visiveis++;
            tipos.merge(String.join("|", new TreeSet<>(e.getValue())) + " -> " + achado, 1, Integer::sum);
        }
        linha.addProperty("blocos_molde", esperados.size());
        linha.addProperty("blocos_perdidos", perdidos);
        if (usina) linha.addProperty("blocos_visiveis_perdidos", visiveis);
        JsonObject maiores = new JsonObject();
        tipos.entrySet().stream().sorted(Map.Entry.<String, Integer>comparingByValue().reversed()).limit(8)
                .forEach(t -> maiores.addProperty(t.getKey(), t.getValue()));
        linha.add("blocos_perdidos_tipos", maiores);
    }

    // Exposto ao ar e que não é água nem terreno (veios, terra e pedras de mods entram depois das estruturas).
    private static boolean danoVisivel(ServerLevel nivel, BlockPos p) {
        BlockState b = nivel.getBlockState(p);
        if (b.is(Blocks.WATER) || natural(b) || b.is(BlockTags.BASE_STONE_OVERWORLD) || b.is(Blocks.CLAY)
                || b.is(net.neoforged.neoforge.common.Tags.Blocks.STONES)
                || b.is(net.neoforged.neoforge.common.Tags.Blocks.ORES)
                || b.is(net.neoforged.neoforge.common.Tags.Blocks.GRAVELS)) return false;
        if (b.isAir()) return true;
        for (Direction d : Direction.values())
            if (nivel.getBlockState(p.relative(d)).isAir()) return true;
        return false;
    }

    private static boolean conversaoDoJogo(Set<String> molde, String achado) {
        if (achado.startsWith("lootr:lootr_")) return true; // o Lootr troca baús e barris
        if (achado.equals("minecraft:dirt")) return molde.contains("minecraft:grass_block")
                || molde.contains("minecraft:dirt_path") || molde.contains("minecraft:farmland");
        if (achado.equals("minecraft:grass_block")) return molde.contains("minecraft:dirt");
        return achado.equals("minecraft:ice") && molde.contains("minecraft:water");
    }

    private static boolean chega(Set<BlockPos> vistos, BlockPos q) {
        for (int[] d : new int[][] {{0, 0}, {1, 0}, {-1, 0}, {0, 1}, {0, -1}})
            for (int dy = -1; dy <= 1; dy++)
                if (vistos.contains(q.offset(d[0], dy, d[1]))) return true;
        return false;
    }

    private static boolean natural(BlockState b) {
        return b.is(BlockTags.DIRT) || b.is(BlockTags.SAND) || b.is(Blocks.STONE) || b.is(Blocks.GRAVEL);
    }

    private static boolean passa(ServerLevel nivel, BlockPos p, boolean corrigido) {
        BlockState b = nivel.getBlockState(p);
        if (!corrigido) return !b.blocksMotion() || b.getBlock() instanceof DoorBlock || b.getBlock() instanceof TrapDoorBlock;
        // Uma chapa no topo do bloco (a passarela da ponte polar) tem colisão
        // mas pode ter blocksMotion=false. Dá para ficar em cima, não atravessá-la.
        if (b.isAir() || b.getBlock() instanceof DoorBlock || b.getBlock() instanceof TrapDoorBlock
                || b.is(BlockTags.CLIMBABLE)) return true;
        if (b.blocksMotion()) return false;
        var forma = b.getCollisionShape(nivel, p);
        if (forma.isEmpty() || forma.max(Direction.Axis.Y) < 1.0) return true;
        // Uma haste estreita não é um piso para o jogador de largura 0,6.
        return forma.toAabbs().stream().noneMatch(c -> c.maxY >= 1.0 &&
                c.minX <= 0.2 && c.maxX >= 0.8 && c.minZ <= 0.2 && c.maxZ >= 0.8);
    }

    private static boolean fica(ServerLevel nivel, BlockPos p, boolean corrigido) {
        if (!passa(nivel, p, corrigido) || !passa(nivel, p.above(), corrigido)) return false;
        BlockState aqui = nivel.getBlockState(p), base = nivel.getBlockState(p.below());
        return aqui.is(BlockTags.CLIMBABLE) || aqui.getBlock() instanceof LiquidBlock
                || !passa(nivel, p.below(), corrigido) && !base.is(BlockTags.FENCES) && !base.is(BlockTags.WALLS);
    }

    /** Portas e baús a que um jogador chega andando desde a borda da área medida. */
    private Set<BlockPos> acessos(ServerLevel nivel, StructureStart inicio, int[][] alturas, int x0, int z0, JsonObject linha, boolean corrigido) {
        int largura = alturas.length, fundo = alturas[0].length;
        var caixa = inicio.getBoundingBox();
        Set<BlockPos> vistos = new HashSet<>();
        Deque<BlockPos> frente = new ArrayDeque<>();
        for (int i = 0; i < largura; i++)
            for (int j = 0; j < fundo; j++) {
                if (i != 0 && j != 0 && i != largura - 1 && j != fundo - 1) continue;
                BlockPos p = new BlockPos(x0 + i, alturas[i][j], z0 + j);
                if (vistos.add(p)) frente.add(p);
            }
        int[][] lados = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        while (!frente.isEmpty()) {
            BlockPos p = frente.poll();
            List<BlockPos> passos = new ArrayList<>();
            for (int[] d : lados)
                for (int dy = 1; dy >= -3; dy--)
                    if (dy < 1 || passa(nivel, p.above(2), corrigido)) passos.add(p.offset(d[0], dy, d[1]));
            if (nivel.getBlockState(p).is(BlockTags.CLIMBABLE) || nivel.getBlockState(p.below()).is(BlockTags.CLIMBABLE)) {
                passos.add(p.above());
                passos.add(p.below());
            }
            for (BlockPos q : passos) {
                if (q.getX() < x0 || q.getX() >= x0 + largura || q.getZ() < z0 || q.getZ() >= z0 + fundo
                        || q.getY() < caixa.minY() || q.getY() > caixa.maxY() + 30 || vistos.contains(q) || !fica(nivel, q, corrigido)) continue;
                vistos.add(q);
                frente.add(q);
            }
        }
        if (corrigido) return vistos; // conferirUsina conta só os alvos do molde
        int portas = 0, baus = 0;
        for (var p : inicio.getPieces()) {
            var b = p.getBoundingBox();
            for (BlockPos q : BlockPos.betweenClosed(b.minX(), b.minY(), b.minZ(), b.maxX(), b.maxY(), b.maxZ())) {
                BlockState bloco = nivel.getBlockState(q);
                boolean porta = bloco.getBlock() instanceof DoorBlock && !nivel.getBlockState(q.below()).is(bloco.getBlock());
                var be = bloco.hasBlockEntity() ? nivel.getBlockEntity(q) : null;
                boolean bau = be != null && be.saveWithoutMetadata(nivel.registryAccess()).contains("LootTable");
                if (!porta && !bau) continue;
                boolean chega = chega(vistos, q);
                if (porta) portas += chega ? 1 : 0;
                else baus += chega ? 1 : 0;
            }
        }
        linha.addProperty("portas_alcancaveis", portas);
        linha.addProperty("baus_alcancaveis", baus);
        return vistos;
    }

    private static JsonObject resumo(List<Integer> v) {
        Collections.sort(v);
        JsonObject o = new JsonObject();
        o.addProperty("colunas", v.size());
        o.addProperty("acima_de_2", v.stream().filter(x -> x > 2).count());
        o.addProperty("p95", v.isEmpty() ? 0 : v.get((int) ((v.size() - 1) * 0.95)));
        o.addProperty("max", v.isEmpty() ? 0 : v.get(v.size() - 1));
        return o;
    }
}
