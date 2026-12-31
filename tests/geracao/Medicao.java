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
        for (int cx = (s.caixa[0] - MARGEM) >> 4; cx <= (s.caixa[2] + MARGEM) >> 4; cx++)
            for (int cz = (s.caixa[1] - MARGEM) >> 4; cz <= (s.caixa[3] + MARGEM) >> 4; cz++)
                nivel.getChunk(cx, cz);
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
        int baus = 0, portas = 0;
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
        linha.addProperty("baus", baus);
        linha.addProperty("portas", portas);
        conferirBlocos(nivel, inicio, linha, s.id.equals(USINA));
        linha.add("pecas", nomes);
        linha.addProperty("bioma", nivel.getBiome(new BlockPos(s.chunk.getMiddleBlockX(), 80, s.chunk.getMiddleBlockZ()))
                .unwrapKey().map(k -> k.location().toString()).orElse("?"));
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
