// Somente no servidor descartável: integracao.py compila e instala em mods/. Não faz parte do pack.
// Comandos /itest usados pelo teste de integração. Cada um grava itest/<nome>.json(l) e escreve "ITEST FIM <nome>".
package integracao;

import com.google.gson.*;
import com.mojang.brigadier.arguments.StringArgumentType;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.*;
import net.minecraft.commands.Commands;
import net.minecraft.core.*;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.*;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.*;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.LootTable;
import net.minecraft.world.level.storage.loot.parameters.LootContextParamSets;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.phys.Vec3;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.minecraft.server.level.TicketType;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.neoforge.event.level.ChunkEvent;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

@Mod("integracao")
public final class Integracao {
    static final Path DIR = Path.of("itest");
    static final org.slf4j.Logger LOG = com.mojang.logging.LogUtils.getLogger();
    static final int MARGEM = 24;
    private final Deque<Runnable> fila = new ArrayDeque<>();

    public Integracao() {
        NeoForge.EVENT_BUS.addListener((RegisterCommandsEvent e) -> e.getDispatcher().register(
                Commands.literal("itest").then(Commands.argument("args", StringArgumentType.greedyString()).executes(c -> {
                    String[] a = StringArgumentType.getString(c, "args").trim().split("\\s+");
                    MinecraftServer s = c.getSource().getServer();
                    fila.add(() -> executar(s, a));
                    return 1;
                }))));
        // Com -Ditest.diff=true: copia o chunk novo antes dos scripts e compara depois.
        if (Boolean.getBoolean("itest.diff")) {
            NeoForge.EVENT_BUS.addListener(EventPriority.HIGHEST, false, ChunkEvent.Load.class, this::antesDoScript);
            NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, false, ChunkEvent.Load.class, this::depoisDoScript);
        }
        NeoForge.EVENT_BUS.addListener((ServerTickEvent.Post e) -> {
            if (carga != null) { carga.tick(); return; }
            Runnable r = fila.poll();
            if (r != null) r.run();
        });
    }

    private void executar(MinecraftServer s, String[] a) {
        try {
            Files.createDirectories(DIR);
            switch (a[0]) {
                case "casos" -> casos(s, JsonParser.parseString(Files.readString(DIR.resolve(a[1]))).getAsJsonArray());
                case "amostras" -> amostras(s, JsonParser.parseString(Files.readString(DIR.resolve(a[1]))).getAsJsonObject());
                case "espaco" -> espaco(s, JsonParser.parseString(Files.readString(DIR.resolve(a[1]))).getAsJsonObject());
                case "loot" -> loot(s, Integer.parseInt(a[1]), JsonParser.parseString(Files.readString(DIR.resolve(a[2]))).getAsJsonArray());
                case "blocos" -> blocos(s, JsonParser.parseString(Files.readString(DIR.resolve(a[1]))).getAsJsonArray());
                case "diag" -> diag(s, JsonParser.parseString(Files.readString(DIR.resolve(a[1]))).getAsJsonArray());
                case "foto" -> foto(s, a[1], Integer.parseInt(a[2]), Integer.parseInt(a[3]), Integer.parseInt(a[4]), Integer.parseInt(a[5]), a[6]);
                case "carregar" -> carregar(s, a[1], JsonParser.parseString(Files.readString(DIR.resolve(a[2]))).getAsJsonArray());
                case "dano" -> dano(s, a[1]);
                case "pele" -> pele(s, JsonParser.parseString(Files.readString(DIR.resolve(a[1]))).getAsJsonArray());
                case "fim" -> LOG.info("ITEST FIM {}", a[1]);
                default -> LOG.error("ITEST ERRO comando desconhecido {}", a[0]);
            }
        } catch (Throwable x) {
            LOG.error("ITEST ERRO", x);
        }
    }

    private static void gravar(String nome, String linha) {
        try {
            Files.writeString(DIR.resolve(nome), linha + "\n", StandardCharsets.UTF_8, StandardOpenOption.CREATE, StandardOpenOption.APPEND);
        } catch (java.io.IOException x) {
            throw new RuntimeException(x);
        }
    }

    private static String id(Block b) {
        return BuiltInRegistries.BLOCK.getKey(b).toString();
    }

    // ------------------------------------------------------------ o que o script escreveu

    private final Map<ChunkAccess, List<PalettedContainer<BlockState>>> copias = new IdentityHashMap<>();
    private final StringBuilder difs = new StringBuilder();
    private int dentro, pilhas;

    private void antesDoScript(ChunkEvent.Load e) {
        if (!e.isNewChunk() || e.getLevel().isClientSide()) return;
        // um chunk novo terminando dentro do carregamento de outro: guarda quem o pediu
        if (dentro++ > 0 && pilhas < 4) {
            pilhas++;
            StringBuilder p = new StringBuilder("profundidade " + dentro + " chunk " + e.getChunk().getPos() + "\n");
            for (var f : new Throwable().getStackTrace()) p.append("  ").append(f).append('\n');
            gravar("pilha.txt", p.toString());
        }
        List<PalettedContainer<BlockState>> v = new ArrayList<>();
        for (var sec : e.getChunk().getSections()) v.add(sec.getStates().copy());
        copias.put(e.getChunk(), v);
    }

    private void depoisDoScript(ChunkEvent.Load e) {
        var antes = copias.remove(e.getChunk());
        if (antes == null) return;
        dentro--;
        ChunkAccess c = e.getChunk();
        String dim = ((ServerLevel) e.getLevel()).dimension().location().toString();
        var secoes = c.getSections();
        for (int i = 0; i < secoes.length; i++) {
            var velho = antes.get(i);
            var novo = secoes[i].getStates();
            int base = (c.getSectionYFromSectionIndex(i)) << 4;
            for (int y = 0; y < 16; y++)
                for (int x = 0; x < 16; x++)
                    for (int z = 0; z < 16; z++) {
                        BlockState a = velho.get(x, y, z), d = novo.get(x, y, z);
                        if (a != d) difs.append(dim).append(' ').append(c.getPos().getMinBlockX() + x).append(' ').append(base + y)
                                .append(' ').append(c.getPos().getMinBlockZ() + z).append(' ').append(id(a.getBlock()))
                                .append(' ').append(id(d.getBlock())).append('\n');
                    }
        }
        if (difs.length() > 100_000) despejar();
    }

    private void despejar() {
        try {
            Files.createDirectories(DIR);
            Files.writeString(DIR.resolve("difs.txt"), difs, StandardOpenOption.CREATE, StandardOpenOption.APPEND);
            difs.setLength(0);
        } catch (java.io.IOException x) {
            throw new RuntimeException(x);
        }
    }

    /** Lê difs.txt e confere, no mundo pronto, o que as escritas deixaram. */
    private void dano(MinecraftServer server, String saida) throws Exception {
        despejar();
        Map<String, Map<BlockPos, String[]>> dims = new TreeMap<>();
        try (var linhas = Files.lines(DIR.resolve("difs.txt"))) {
            linhas.forEach(l -> {
                String[] v = l.split(" ");
                if (v.length == 6) dims.computeIfAbsent(v[0], k -> new LinkedHashMap<>())
                        .put(new BlockPos(Integer.parseInt(v[1]), Integer.parseInt(v[2]), Integer.parseInt(v[3])), new String[] {v[4], v[5]});
            });
        }
        for (var dim : dims.entrySet()) {
            ServerLevel nivel = server.getLevel(ResourceKey.create(Registries.DIMENSION, ResourceLocation.parse(dim.getKey())));
            var difs = dim.getValue();
            var registro = nivel.registryAccess().registryOrThrow(Registries.STRUCTURE);
            Map<Long, List<Object[]>> pecasDoChunk = new HashMap<>();
            Map<String, Integer> emPecas = new TreeMap<>();
            Map<String, String> exemploPeca = new TreeMap<>();
            Set<BlockPos> agua = new HashSet<>(), lava = new HashSet<>(), caverna = new HashSet<>(), minerio = new HashSet<>(),
                    troncos = new HashSet<>(), folhas = new HashSet<>();
            List<BlockPos> escadas = new ArrayList<>();
            int troncosFora = 0, folhasFora = 0;
            var pos = new BlockPos.MutableBlockPos();
            for (var d : difs.entrySet()) {
                BlockPos p = d.getKey();
                nivel.getChunk(p.getX() >> 4, p.getZ() >> 4);
                String antes = d.getValue()[0], depois = d.getValue()[1];
                // dentro da caixa de alguma peça?
                var lista = pecasDoChunk.computeIfAbsent(ChunkPos.asLong(p.getX() >> 4, p.getZ() >> 4), k -> {
                    List<Object[]> v = new ArrayList<>();
                    var ch = nivel.getChunk(p.getX() >> 4, p.getZ() >> 4);
                    for (var ref : ch.getAllReferences().entrySet())
                        for (long origem : ref.getValue()) {
                            ChunkPos o = new ChunkPos(origem);
                            var s = nivel.getChunk(o.x, o.z, ChunkStatus.STRUCTURE_STARTS).getStartForStructure(ref.getKey());
                            if (s == null || !s.isValid()) continue;
                            String nome = registro.getKey(ref.getKey()) + "@" + o.x + "," + o.z;
                            for (var peca : s.getPieces()) v.add(new Object[] {nome, peca.getBoundingBox()});
                        }
                    return v;
                });
                for (var q : lista)
                    if (((net.minecraft.world.level.levelgen.structure.BoundingBox) q[1]).isInside(p)) {
                        emPecas.merge((String) q[0], 1, Integer::sum);
                        exemploPeca.putIfAbsent((String) q[0], p.toShortString() + " " + antes + " -> " + depois);
                    }
                Block velho = BuiltInRegistries.BLOCK.get(ResourceLocation.parse(antes));
                if (velho.defaultBlockState().is(BlockTags.LOGS)) { troncos.add(p); troncosFora++; }
                if (velho.defaultBlockState().is(BlockTags.LEAVES)) { folhas.add(p); folhasFora++; }
                if (depois.equals("minecraft:ladder")) escadas.add(p);
                if (!depois.equals("minecraft:air") || antes.equals("minecraft:air") || !nivel.getBlockState(p).isAir()) continue;
                for (Direction dir : Direction.values()) {
                    BlockPos n = p.relative(dir);
                    BlockState b = nivel.getBlockState(n);
                    var f = b.getFluidState();
                    if (!f.isEmpty()) (f.is(net.minecraft.tags.FluidTags.LAVA) ? lava : agua).add(n);
                    else if (b.isAir() && dir != Direction.UP && !difs.containsKey(n)
                            && nivel.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, n.getX(), n.getZ()) - 1 > n.getY()) caverna.add(n);
                    else if (b.is(net.neoforged.neoforge.common.Tags.Blocks.ORES)) minerio.add(n);
                }
            }
            // árvores: troncos que sobraram ligados ao que saiu
            Set<BlockPos> vistos = new HashSet<>();
            List<String> flutuando = new ArrayList<>(), cortadas = new ArrayList<>(), copas = new ArrayList<>();
            for (BlockPos p : troncos)
                for (BlockPos n : BlockPos.betweenClosed(p.offset(-1, -1, -1), p.offset(1, 1, 1))) {
                    if (vistos.contains(n) || !nivel.getBlockState(n).is(BlockTags.LOGS)) continue;
                    Deque<BlockPos> f = new ArrayDeque<>(List.of(n.immutable()));
                    vistos.add(n.immutable());
                    boolean apoiada = false;
                    int tam = 0;
                    while (!f.isEmpty() && tam < 400) {
                        BlockPos q = f.poll();
                        tam++;
                        BlockState base = nivel.getBlockState(q.below());
                        if (base.blocksMotion() && !base.is(BlockTags.LOGS) && !base.is(BlockTags.LEAVES)) apoiada = true;
                        for (BlockPos m : BlockPos.betweenClosed(q.offset(-1, -1, -1), q.offset(1, 1, 1)))
                            if (!vistos.contains(m) && nivel.getBlockState(m).is(BlockTags.LOGS)) {
                                vistos.add(m.immutable());
                                f.add(m.immutable());
                            }
                    }
                    (apoiada ? cortadas : flutuando).add(n.toShortString() + " (" + tam + ")");
                }
            // copas soltas: folhas junto do corte sem tronco a até 6 passos por folhas
            Set<BlockPos> folhasVistas = new HashSet<>();
            Set<BlockPos> junto = new HashSet<>(troncos);
            junto.addAll(folhas);
            for (BlockPos p : junto)
                for (Direction dir : Direction.values()) {
                    BlockPos n = p.relative(dir);
                    if (folhasVistas.contains(n) || !nivel.getBlockState(n).is(BlockTags.LEAVES)) continue;
                    Deque<BlockPos> f = new ArrayDeque<>(List.of(n));
                    folhasVistas.add(n);
                    boolean tronco = false;
                    int tam = 0;
                    while (!f.isEmpty() && tam < 300) {
                        BlockPos q = f.poll();
                        tam++;
                        for (Direction e : Direction.values()) {
                            BlockPos m = q.relative(e);
                            BlockState b = nivel.getBlockState(m);
                            if (b.is(BlockTags.LOGS)) tronco = true;
                            else if (b.is(BlockTags.LEAVES) && folhasVistas.add(m)) f.add(m);
                        }
                    }
                    if (!tronco) copas.add(n.toShortString() + " (" + tam + ")");
                }
            int soltas = 0, postas = 0;
            List<String> exSoltas = new ArrayList<>();
            for (BlockPos p : escadas) {
                BlockState b = nivel.getBlockState(p);
                postas++;
                if (!b.is(Blocks.LADDER) || !b.canSurvive(nivel, p)) {
                    soltas++;
                    if (exSoltas.size() < 5) exSoltas.add(p.toShortString() + " " + id(b.getBlock()));
                }
            }
            JsonObject o = new JsonObject();
            o.addProperty("dimensao", dim.getKey());
            o.addProperty("blocos_alterados", difs.size());
            var gson = new Gson();
            o.add("dentro_de_pecas", gson.toJsonTree(emPecas));
            o.add("dentro_de_pecas_ex", gson.toJsonTree(exemploPeca));
            o.addProperty("troncos_removidos", troncosFora);
            o.addProperty("folhas_removidas", folhasFora);
            for (var par : new Object[][] {{"troncos_flutuando", flutuando}, {"arvores_cortadas_com_apoio", cortadas}, {"copas_sem_tronco", copas}}) {
                @SuppressWarnings("unchecked") List<String> v = (List<String>) par[1];
                o.addProperty((String) par[0], v.size());
                o.add(par[0] + "_ex", gson.toJsonTree(v.stream().limit(5).toList()));
            }
            for (var par : new Object[][] {{"agua_exposta", agua}, {"lava_exposta", lava}, {"ar_de_caverna_aberto", caverna}, {"minerio_exposto", minerio}}) {
                @SuppressWarnings("unchecked") Set<BlockPos> v = (Set<BlockPos>) par[1];
                o.addProperty((String) par[0], v.size());
                o.add(par[0] + "_ex", gson.toJsonTree(v.stream().limit(5).map(BlockPos::toShortString).toList()));
            }
            o.addProperty("escadas_postas", postas);
            o.addProperty("escadas_soltas", soltas);
            o.add("escadas_soltas_ex", gson.toJsonTree(exSoltas));
            gravar(saida, o.toString());
        }
        LOG.info("ITEST FIM dano");
    }

    /** Blocos do alto de cada coluna pedida ([dimensão, x, z]), para saber por que o script a recusou. */
    private void pele(MinecraftServer server, JsonArray lista) {
        JsonArray saida = new JsonArray();
        for (var el : lista) {
            var v = el.getAsJsonArray();
            ServerLevel nivel = server.getLevel(ResourceKey.create(Registries.DIMENSION, ResourceLocation.parse(v.get(0).getAsString())));
            int x = v.get(1).getAsInt(), z = v.get(2).getAsInt();
            nivel.getChunk(x >> 4, z >> 4);
            int y = nivel.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1;
            JsonArray cima = new JsonArray();
            var pos = new BlockPos.MutableBlockPos();
            for (int k = 0; k < 48; k++) cima.add(id(nivel.getBlockState(pos.set(x, y - k, z)).getBlock()));
            JsonObject o = new JsonObject();
            o.addProperty("x", x);
            o.addProperty("z", z);
            o.addProperty("dim", v.get(0).getAsString());
            o.addProperty("y", y);
            o.add("blocos", cima);
            // estruturas referenciadas cuja caixa inteira cobre a coluna (o script protege as que não terraça)
            var registro = nivel.registryAccess().registryOrThrow(Registries.STRUCTURE);
            JsonArray caixas = new JsonArray();
            for (var ref : nivel.getChunk(x >> 4, z >> 4).getAllReferences().entrySet())
                for (long origem : ref.getValue()) {
                    ChunkPos c = new ChunkPos(origem);
                    var s = nivel.getChunk(c.x, c.z, ChunkStatus.STRUCTURE_STARTS).getStartForStructure(ref.getKey());
                    if (s == null || !s.isValid()) continue;
                    var b = s.getBoundingBox();
                    if (x >= b.minX() && x <= b.maxX() && z >= b.minZ() && z <= b.maxZ())
                        caixas.add(registro.getKey(ref.getKey()) + " y " + b.minY() + ".." + b.maxY());
                }
            o.add("caixas", caixas);
            saida.add(o);
        }
        gravar("pele.jsonl", saida.toString());
        LOG.info("ITEST FIM pele");
    }

    // ------------------------------------------------------------ ordem de carregamento

    static final TicketType<ChunkPos> BILHETE = TicketType.create("itest", Comparator.comparingLong(ChunkPos::toLong));
    private Carga carga;

    /** Passos de bilhetes: um passo só começa quando todos os chunks do anterior estão prontos. */
    private final class Carga {
        final ServerLevel nivel;
        final List<List<ChunkPos>> passos;
        final int raio;
        final boolean solta;   // true: o bilhete anterior sai (jogador andando)
        final List<ChunkPos> postos = new ArrayList<>();
        final Runnable fim;
        int i = 0, espera = 0, ticks = 0;

        Carga(ServerLevel nivel, List<List<ChunkPos>> passos, int raio, boolean solta, Runnable fim) {
            this.nivel = nivel;
            this.passos = passos;
            this.raio = raio;
            this.solta = solta;
            this.fim = fim;
        }

        private boolean prontos(List<ChunkPos> l) {
            for (ChunkPos p : l)
                for (int x = p.x - raio; x <= p.x + raio; x++)
                    for (int z = p.z - raio; z <= p.z + raio; z++)
                        if (nivel.getChunkSource().getChunkNow(x, z) == null) return false;
            return true;
        }

        void tick() {
            ticks++;
            if (espera > 0) { espera--; return; }
            if (i > 0 && !prontos(passos.get(i - 1))) return;
            if (i == passos.size()) {
                for (ChunkPos p : postos) nivel.getChunkSource().removeRegionTicket(BILHETE, p, raio, p);
                carga = null;
                fim.run();
                return;
            }
            var novos = passos.get(i++);
            for (ChunkPos p : novos) nivel.getChunkSource().addRegionTicket(BILHETE, p, raio, p);
            if (solta) {
                for (ChunkPos p : postos) nivel.getChunkSource().removeRegionTicket(BILHETE, p, raio, p);
                postos.clear();
                espera = 10;
            }
            postos.addAll(novos);
        }
    }

    private static ServerLevel dimensaoDe(MinecraftServer server, Structure estrutura) {
        ServerLevel nivel = null;
        for (ServerLevel n : server.getAllLevels()) {
            var fonte = n.getChunkSource().getGenerator().getBiomeSource().possibleBiomes();
            if (!estrutura.biomes().stream().anyMatch(fonte::contains)) continue;
            String d = n.dimension().location().toString();
            if (nivel == null || d.equals("minecraft:overworld") || d.equals("ad_astra:moon")) nivel = n;
            if (d.equals("minecraft:overworld")) break;
        }
        return nivel;
    }

    /** ordem: centro (anéis a partir do meio da construção) ou jogador (raio 8, andando de oeste para leste). */
    private void carregar(MinecraftServer server, String ordem, JsonArray lista) {
        var estruturas = server.registryAccess().registryOrThrow(Registries.STRUCTURE);
        for (var el : lista) {
            JsonObject caso = el.getAsJsonObject();
            fila.add(() -> {
                String f = caso.get("estrutura").getAsString();
                var estrutura = estruturas.get(ResourceLocation.parse(f));
                ServerLevel nivel = dimensaoDe(server, estrutura);
                ChunkPos chunk = new ChunkPos(caso.get("x").getAsInt() >> 4, caso.get("z").getAsInt() >> 4);
                ChunkAccess origem = nivel.getChunk(chunk.x, chunk.z, ChunkStatus.STRUCTURE_STARTS);
                StructureStart inicio = origem.getStartForStructure(estrutura);
                if (inicio == null || !inicio.isValid()) {
                    LOG.info("ITEST caso carregar {} sem inicio no chunk pedido", f);
                    return;
                }
                int[] c = caixa(inicio);
                int x1 = (c[0] - MARGEM) >> 4, z1 = (c[1] - MARGEM) >> 4, x2 = (c[2] + MARGEM) >> 4, z2 = (c[3] + MARGEM) >> 4;
                int mx = ((c[0] + c[2]) / 2) >> 4, mz = ((c[1] + c[3]) / 2) >> 4;
                List<List<ChunkPos>> passos = new ArrayList<>();
                long t0 = System.currentTimeMillis();
                int raio = 0;
                boolean solta = ordem.equals("jogador");
                if (solta) {
                    raio = 8;
                    for (int x = x1 - 8; x <= Math.max(mx, x2 - 6); x++) passos.add(List.of(new ChunkPos(x, mz)));
                } else {
                    int r = Math.max(Math.max(mx - x1, x2 - mx), Math.max(mz - z1, z2 - mz));
                    for (int k = 0; k <= r; k++) {
                        List<ChunkPos> anel = new ArrayList<>();
                        for (int x = mx - k; x <= mx + k; x++)
                            for (int z = mz - k; z <= mz + k; z++)
                                if (Math.max(Math.abs(x - mx), Math.abs(z - mz)) == k && x >= x1 && x <= x2 && z >= z1 && z <= z2)
                                    anel.add(new ChunkPos(x, z));
                        if (!anel.isEmpty()) passos.add(anel);
                    }
                }
                carga = new Carga(nivel, passos, raio, solta,
                        () -> LOG.info("ITEST caso carregar {} {} passos {} s", f, passos.size(), (System.currentTimeMillis() - t0) / 1000));
            });
        }
        fila.add(() -> LOG.info("ITEST FIM carregar"));
    }

    // ------------------------------------------------------------ amostras do Overworld

    record Sorteio(String id, Structure estrutura, ChunkPos chunk, int[] caixa, String modelo) {}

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

    private static String relevo(ServerLevel nivel, int[] caixa, JsonObject linha) {
        var gerador = nivel.getChunkSource().getGenerator();
        var ruido = nivel.getChunkSource().randomState();
        List<Integer> alturas = new ArrayList<>();
        int molhadas = 0;
        for (int x = caixa[0]; x <= caixa[2]; x += 8)
            for (int z = caixa[1]; z <= caixa[3]; z += 8) {
                int f = gerador.getBaseHeight(x, z, Heightmap.Types.OCEAN_FLOOR_WG, nivel, ruido);
                if (gerador.getBaseHeight(x, z, Heightmap.Types.WORLD_SURFACE_WG, nivel, ruido) > f) molhadas++;
                alturas.add(f);
            }
        Collections.sort(alturas);
        int desnivel = alturas.get((int) ((alturas.size() - 1) * 0.95)) - alturas.get((int) ((alturas.size() - 1) * 0.05));
        if (linha != null) linha.addProperty("desnivel", desnivel);
        return molhadas * 5 > alturas.size() ? "agua" : desnivel <= 3 ? "plano" : desnivel <= 12 ? "inclinado" : "acidentado";
    }

    /** cfg: quadrado, primeiro[], excluir[], porRelevoPrimeiro, so[] (opcional). */
    private void amostras(MinecraftServer server, JsonObject cfg) throws Exception {
        ServerLevel nivel = server.overworld();
        var acesso = server.registryAccess();
        var gerador = nivel.getChunkSource().getGenerator();
        var normal = nivel.getChunkSource().getGeneratorState();
        normal.ensureStructuresGenerated();
        var estado = ChunkGeneratorStructureState.createForFlat(normal.randomState(), normal.getLevelSeed(), gerador.getBiomeSource(),
                acesso.registryOrThrow(Registries.STRUCTURE_SET).holders()
                        .filter(h -> h.key().location().getNamespace().equals("ascension")).map(h -> h));
        var biomas = acesso.registryOrThrow(Registries.BIOME);
        var estruturas = acesso.registryOrThrow(Registries.STRUCTURE);
        var fonte = gerador.getBiomeSource().possibleBiomes();
        List<String> excluir = textos(cfg, "excluir"), primeiro = textos(cfg, "primeiro"), so = textos(cfg, "so");
        List<String> familias = new ArrayList<>(estruturas.holders()
                .filter(h -> h.key().location().getNamespace().equals("ascension"))
                .filter(h -> h.value().biomes().stream().anyMatch(fonte::contains))
                .map(h -> h.key().location().toString()).filter(i -> !excluir.contains(i))
                .filter(i -> so.isEmpty() || so.contains(i)).sorted().toList());
        familias.sort(Comparator.comparingInt((String k) -> {
            int i = primeiro.indexOf(k);
            return i < 0 ? primeiro.size() : i;
        }));
        JsonObject resumo = new JsonObject();
        resumo.addProperty("seed", normal.getLevelSeed());
        resumo.add("familias", new Gson().toJsonTree(familias));

        int q = cfg.get("quadrado").getAsInt();
        long t0 = System.currentTimeMillis();
        Queue<Sorteio> achados = new ConcurrentLinkedQueue<>();
        Queue<String> erros = new ConcurrentLinkedQueue<>();
        ExecutorService pool = Executors.newFixedThreadPool(Math.max(2, Runtime.getRuntime().availableProcessors() - 1), r -> {
            Thread th = new Thread(r, "itest-sorteio");
            th.setContextClassLoader(Integracao.class.getClassLoader());
            return th;
        });
        for (int x = -q; x < q; x++)
            for (int z = -q; z < q; z++) {
                ChunkPos p = new ChunkPos(x, z);
                pool.execute(() -> {
                    try {
                        ProtoChunk chunk = new ProtoChunk(p, UpgradeData.EMPTY, nivel, biomas, null);
                        gerador.createStructures(acesso, estado, nivel.structureManager(), chunk, nivel.getStructureManager());
                        chunk.getAllStarts().forEach((k, v) -> {
                            if (v.isValid()) achados.add(new Sorteio(estruturas.getKey(k).toString(), k, p, caixa(v), nomeDaPeca(v.getPieces().get(0))));
                        });
                    } catch (Throwable x1) {
                        if (erros.size() < 50) erros.add(p + " " + x1);
                    }
                });
            }
        pool.shutdown();
        while (!pool.awaitTermination(30, TimeUnit.SECONDS)) LOG.info("ITEST sorteando, {} estruturas", achados.size());
        resumo.addProperty("sorteio_segundos", (System.currentTimeMillis() - t0) / 1000.0);
        resumo.add("erros_sorteio", new Gson().toJsonTree(erros));
        Map<String, List<Sorteio>> grupos = new TreeMap<>();
        for (Sorteio s : achados) grupos.computeIfAbsent(s.id, k -> new ArrayList<>()).add(s);
        JsonObject contagem = new JsonObject();
        grupos.forEach((k, v) -> contagem.addProperty(k, v.size()));
        resumo.add("sorteios", contagem);

        int porRelevo = cfg.get("porRelevoPrimeiro").getAsInt();
        List<Runnable> casos = new ArrayList<>();
        for (String f : familias) {
            List<Sorteio> lista = new ArrayList<>(grupos.getOrDefault(f, List.of()));
            lista.sort(Comparator.comparingLong((Sorteio s) -> (long) s.chunk.x * s.chunk.x + (long) s.chunk.z * s.chunk.z)
                    .thenComparingInt(s -> s.chunk.x));
            if (lista.isEmpty()) {
                casos.add(() -> {
                    var alvo = HolderSet.<Structure>direct(estruturas.getHolder(ResourceLocation.parse(f)).orElseThrow());
                    long ini = System.nanoTime();
                    var achado = gerador.findNearestMapStructure(nivel, alvo, BlockPos.ZERO, 100, false);
                    double seg = (System.nanoTime() - ini) / 1e9;
                    JsonObject linha = base(f, "locate");
                    linha.addProperty("locate_segundos", seg);
                    if (achado == null) {
                        linha.addProperty("erro", "sem sorteio no quadrado e locate sem resultado");
                    } else {
                        try {
                            medir(nivel, achado.getSecond().value(), new ChunkPos(achado.getFirst()), linha, true);
                        } catch (Throwable x1) {
                            LOG.error("ITEST caso com erro {}", f, x1);
                            linha.addProperty("erro", String.valueOf(x1));
                        }
                    }
                    gravar("amostras.jsonl", linha.toString());
                    LOG.info("ITEST caso {} locate", f);
                });
                continue;
            }
            List<Sorteio> escolhidos = new ArrayList<>();
            if (primeiro.contains(f)) {
                Map<String, Integer> porTipo = new HashMap<>();
                int olhados = 0;
                for (Sorteio s : lista) {
                    if (olhados++ >= 80 || porTipo.values().stream().filter(v -> v >= porRelevo).count() == 4) break;
                    String r = relevo(nivel, s.caixa, null);
                    if (porTipo.getOrDefault(r, 0) < porRelevo) {
                        porTipo.merge(r, 1, Integer::sum);
                        escolhidos.add(s);
                    }
                }
            } else escolhidos.add(lista.get(0));
            for (Sorteio s : escolhidos)
                casos.add(() -> {
                    JsonObject linha = base(f, "sorteio");
                    try {
                        linha.addProperty("relevo", relevo(nivel, s.caixa, linha));
                        medir(nivel, s.estrutura, s.chunk, linha, true);
                    } catch (Throwable x1) {
                        LOG.error("ITEST caso com erro {}", f, x1);
                        linha.addProperty("erro", String.valueOf(x1));
                    }
                    gravar("amostras.jsonl", linha.toString());
                    LOG.info("ITEST caso {} {} {} s", f, linha.has("relevo") ? linha.get("relevo").getAsString() : "?",
                            linha.has("segundos") ? linha.get("segundos").getAsInt() : -1);
                });
        }
        resumo.addProperty("casos", casos.size());
        gravar("amostras_resumo.json", resumo.toString());
        casos.add(() -> LOG.info("ITEST FIM amostras"));
        fila.addAll(casos);
        LOG.info("ITEST catalogo familias={} casos={}", familias.size(), casos.size() - 1);
    }

    private static JsonObject base(String f, String origem) {
        JsonObject o = new JsonObject();
        o.addProperty("estrutura", f);
        o.addProperty("origem", origem);
        return o;
    }

    private static List<String> textos(JsonObject cfg, String nome) {
        List<String> out = new ArrayList<>();
        if (cfg.has(nome)) cfg.getAsJsonArray(nome).forEach(x -> out.add(x.getAsString()));
        return out;
    }

    // ------------------------------------------------------------ casos por coordenada (teste de acesso)

    private final List<BlockPos> alvos = new ArrayList<>();
    static final int PERTO = 8, LONGE = 16;

    /** lista: {estrutura, x?, z?}. Mede no chunk pedido; se não nascer ali, no início mais perto. */
    private void casos(MinecraftServer server, JsonArray lista) {
        var estruturas = server.registryAccess().registryOrThrow(Registries.STRUCTURE);
        for (var el : lista) {
            JsonObject caso = el.getAsJsonObject();
            fila.add(() -> {
                String f = caso.get("estrutura").getAsString();
                JsonObject linha = base(f, "caso");
                try {
                    var holder = estruturas.getHolder(ResourceLocation.parse(f)).orElseThrow();
                    ServerLevel nivel = null;
                    for (ServerLevel n : server.getAllLevels()) {
                        var fonte = n.getChunkSource().getGenerator().getBiomeSource().possibleBiomes();
                        if (!holder.value().biomes().stream().anyMatch(fonte::contains)) continue;
                        String d = n.dimension().location().toString();
                        if (nivel == null || d.equals("minecraft:overworld") || d.equals("ad_astra:moon")) nivel = n;
                        if (d.equals("minecraft:overworld")) break;
                    }
                    linha.addProperty("dimensao", nivel.dimension().location().toString());
                    ChunkPos chunk = null;
                    if (caso.has("x")) {
                        ChunkPos pedido = new ChunkPos(caso.get("x").getAsInt() >> 4, caso.get("z").getAsInt() >> 4);
                        linha.addProperty("pedido", caso.get("x").getAsInt() + " " + caso.get("z").getAsInt());
                        ChunkAccess origem = nivel.getChunk(pedido.x, pedido.z);
                        StructureStart ini = nivel.structureManager().getStartForStructure(SectionPos.bottomOf(origem), holder.value(), origem);
                        if (ini != null && ini.isValid()) chunk = pedido;
                    }
                    if (chunk == null) {
                        BlockPos de = caso.has("x") ? new BlockPos(caso.get("x").getAsInt(), 64, caso.get("z").getAsInt()) : BlockPos.ZERO;
                        var achado = nivel.getChunkSource().getGenerator().findNearestMapStructure(nivel, HolderSet.direct(holder), de, 100, false);
                        if (achado != null) chunk = new ChunkPos(achado.getFirst());
                        linha.addProperty("movido", caso.has("x"));
                    }
                    if (chunk == null) linha.addProperty("erro", "locate sem resultado");
                    else {
                        ChunkAccess origem = nivel.getChunk(chunk.x, chunk.z);
                        StructureStart inicio = nivel.structureManager().getStartForStructure(SectionPos.bottomOf(origem), holder.value(), origem);
                        medir(nivel, holder.value(), chunk, linha, true);
                        if (inicio != null && inicio.isValid()) {
                            degrau(nivel, inicio, linha);
                            entorno(nivel, inicio, linha);
                            if (f.endsWith("prospect_mine")) mina(nivel, inicio, linha);
                            if (f.contains("mercury")) lava(nivel, inicio, linha); // por ultimo: altera o mundo descartavel
                        }
                    }
                } catch (Throwable x) {
                    LOG.error("ITEST caso com erro {}", f, x);
                    linha.addProperty("erro", String.valueOf(x));
                }
                gravar("casos.jsonl", linha.toString());
                LOG.info("ITEST caso {} {}", f, linha.has("x") ? linha.get("x") + " " + linha.get("z") : "-");
            });
        }
        fila.add(() -> LOG.info("ITEST FIM casos"));
    }

    /** Escadas externas da lavra: queda entre o pe da escada e o chao natural, e vao sob os pilares. */
    private void mina(ServerLevel nivel, StructureStart inicio, JsonObject linha) {
        var bb = inicio.getBoundingBox();
        Map<Long, List<BlockPos>> prumadas = new LinkedHashMap<>();
        for (BlockPos q : BlockPos.betweenClosed(bb.minX(), bb.minY(), bb.minZ(), bb.maxX(), bb.maxY(), bb.maxZ()))
            if (nivel.getBlockState(q).is(Blocks.LADDER))
                prumadas.computeIfAbsent(ChunkPos.asLong(q.getX(), q.getZ()), k -> new ArrayList<>()).add(q.immutable());
        JsonArray saida = new JsonArray();
        Set<BlockPos> vistos = percurso(nivel, inicio, caixa(inicio));
        for (var l : prumadas.values()) {
            if (l.size() < 30) continue; // so as quatro prumadas de pedreira
            BlockPos pe = l.stream().min(Comparator.comparingInt(BlockPos::getY)).orElseThrow();
            BlockPos topo = l.stream().max(Comparator.comparingInt(BlockPos::getY)).orElseThrow();
            Direction fora = nivel.getBlockState(pe).getValue(LadderBlock.FACING);
            JsonObject o = new JsonObject();
            o.addProperty("lado", fora.getName());
            o.addProperty("pe", pe.toShortString());
            o.addProperty("topo", topo.toShortString());
            // primeira posicao de pe na coluna vizinha de fora (1 e 2 blocos)
            for (int k = 1; k <= 2; k++) {
                BlockPos v = pe.relative(fora, k);
                int y = topo.getY() + 20;
                var pos = new BlockPos.MutableBlockPos();
                for (; y > nivel.getMinBuildHeight(); y--) {
                    BlockState b = nivel.getBlockState(pos.set(v.getX(), y, v.getZ()));
                    if (!b.blocksMotion() || b.is(BlockTags.LEAVES) || b.is(BlockTags.LOGS)) continue;
                    break;
                }
                o.addProperty("chao" + k, y + 1);
                o.addProperty("queda" + k, Math.max(0, pe.getY() - (y + 1)));
            }
            o.addProperty("pe_alcancado_a_pe", chega(vistos, pe));
            BlockPos apoio = pe.relative(fora.getOpposite());
            BlockPos p = apoio;
            while (p.getY() > nivel.getMinBuildHeight() && !nivel.getBlockState(p.below()).blocksMotion()) p = p.below();
            o.addProperty("pilar", apoio.toShortString());
            o.addProperty("pilar_bloco_na_base", id(nivel.getBlockState(apoio).getBlock()));
            o.addProperty("pilar_vao_abaixo", apoio.getY() - p.getY());
            o.addProperty("pilar_apoio", id(nivel.getBlockState(p.below()).getBlock()));
            saida.add(o);
        }
        linha.add("mina", saida);
    }

    /** Lava e magma sobre as pecas: onde estao nas entradas e recipientes, e o alcance sem eles. */
    private void lava(ServerLevel nivel, StructureStart inicio, JsonObject linha) {
        Map<BlockPos, BlockState> molde = new HashMap<>();
        for (var p : inicio.getPieces()) {
            var m = java.util.regex.Pattern.compile("[a-z0-9_.-]+:[a-z0-9_./-]+").matcher(nomeDaPeca(p));
            if (!(p instanceof PoolElementStructurePiece peca) || !m.find()) continue;
            CompoundTag nbt = nivel.getStructureManager().get(ResourceLocation.parse(m.group())).orElseThrow().save(new CompoundTag());
            var paleta = nbt.getList("palette", Tag.TAG_COMPOUND);
            var blocos = nbt.getList("blocks", Tag.TAG_COMPOUND);
            for (int i = 0; i < blocos.size(); i++) {
                var b = blocos.getCompound(i);
                var xyz = b.getList("pos", Tag.TAG_INT);
                BlockPos pos = peca.getPosition().offset(new BlockPos(xyz.getInt(0), xyz.getInt(1), xyz.getInt(2)).rotate(peca.getRotation()));
                BlockState e = net.minecraft.nbt.NbtUtils.readBlockState(nivel.holderLookup(Registries.BLOCK), paleta.getCompound(b.getInt("state")));
                if (e.is(Blocks.JIGSAW) || e.is(Blocks.STRUCTURE_VOID)) continue;
                molde.put(pos, e.rotate(peca.getRotation()));
            }
        }
        var bb = inicio.getBoundingBox();
        Map<BlockPos, Block> quentes = new HashMap<>();
        List<BlockPos> portas = new ArrayList<>(), recipientes = new ArrayList<>();
        for (BlockPos q : BlockPos.betweenClosed(bb.minX() - 2, bb.minY(), bb.minZ() - 2, bb.maxX() + 2, bb.maxY() + 4, bb.maxZ() + 2)) {
            BlockState b = nivel.getBlockState(q);
            if ((b.is(Blocks.LAVA) || b.is(Blocks.MAGMA_BLOCK)) && (!molde.containsKey(q) || !molde.get(q).is(b.getBlock())))
                quentes.put(q.immutable(), b.getBlock());
        }
        for (var e : molde.entrySet()) {
            if (e.getValue().getBlock() instanceof DoorBlock && e.getValue().getValue(DoorBlock.HALF).toString().equals("lower")) portas.add(e.getKey());
            String n = id(e.getValue().getBlock());
            if (n.endsWith("barrel") || n.endsWith("chest")) recipientes.add(e.getKey());
        }
        JsonObject o = new JsonObject();
        o.addProperty("lava", quentes.values().stream().filter(b -> b == Blocks.LAVA).count());
        o.addProperty("magma", quentes.values().stream().filter(b -> b == Blocks.MAGMA_BLOCK).count());
        JsonArray alvo = new JsonArray();
        for (boolean porta : new boolean[] {true, false})
            for (BlockPos p : porta ? portas : recipientes) {
                List<String> perto = new ArrayList<>();
                for (BlockPos q : quentes.keySet())
                    if (Math.abs(q.getX() - p.getX()) + Math.abs(q.getZ() - p.getZ()) <= 1 && q.getY() >= p.getY() && q.getY() <= p.getY() + (porta ? 1 : 2))
                        perto.add(id(quentes.get(q)) + " " + q.toShortString());
                String atual = id(nivel.getBlockState(p).getBlock());
                if (!perto.isEmpty() || !atual.equals(id(molde.get(p).getBlock())) && !atual.startsWith("lootr:") || !porta)
                    alvo.add((porta ? "porta " : "recipiente ") + p.toShortString() + " atual=" + atual
                            + " acima=" + id(nivel.getBlockState(p.above()).getBlock()) + "," + id(nivel.getBlockState(p.above(2)).getBlock())
                            + " quente_junto=" + perto);
            }
        o.add("alvos", alvo);
        List<BlockPos> todos = new ArrayList<>(portas);
        todos.addAll(recipientes);
        Set<BlockPos> antes = percurso(nivel, inicio, caixa(inicio));
        o.addProperty("a_pe_com_lava", todos.stream().filter(q -> chega(antes, q)).count());
        for (BlockPos q : quentes.keySet())
            nivel.setBlock(q, molde.getOrDefault(q, (q.getY() > bb.minY() ? Blocks.AIR : Blocks.BASALT).defaultBlockState()), 2 | 16);
        Set<BlockPos> depois = percurso(nivel, inicio, caixa(inicio));
        o.addProperty("a_pe_sem_lava", todos.stream().filter(q -> chega(depois, q)).count());
        o.addProperty("alvos_total", todos.size());
        linha.add("quente", o);
    }

    /** Menor subida por passo que alcança, desde a borda, tudo o que se alcança das portas ou da borda. */
    private void degrau(ServerLevel nivel, StructureStart inicio, JsonObject linha) {
        int[] c = caixa(inicio);
        Set<BlockPos> fora = percurso(nivel, inicio, c);
        List<BlockPos> sementes = new ArrayList<>();
        for (BlockPos p : alvos)
            if (nivel.getBlockState(p).getBlock() instanceof DoorBlock)
                for (Direction d : Direction.Plane.HORIZONTAL)
                    if (fica(nivel, p.relative(d))) sementes.add(p.relative(d));
        Set<BlockPos> dentro = sementes.isEmpty() ? Set.of() : percurso(nivel, inicio, c, sementes);
        long aPe = alvos.stream().filter(q -> chega(fora, q)).count();
        long meta = alvos.stream().filter(q -> chega(fora, q) || chega(dentro, q)).count();
        linha.addProperty("alvos", alvos.size());
        linha.addProperty("alvos_a_pe", aPe);
        linha.addProperty("alvos_desde_as_portas", alvos.stream().filter(q -> chega(dentro, q)).count());
        if (aPe >= alvos.size()) return;
        // sem porta (ou sem nada alcançável), a meta é o total
        long objetivo = meta > aPe ? meta : alvos.size();
        for (int n : new int[] {2, 3, 4, 6, 8, 12}) {
            Set<BlockPos> v = percurso(nivel, inicio, c, null, n);
            long chegou = alvos.stream().filter(q -> chega(v, q)).count();
            linha.addProperty("com_degrau_" + n, chegou);
            if (chegou >= objetivo) {
                linha.addProperty("degrau_minimo", n);
                return;
            }
        }
    }

    /**
     * Terreno em volta. perto, longe (controle) e borda_* repetem as definições de tests/geracao/Medicao.java.
     * cavado/aterrado: fora das peças, até 4 colunas delas, 2+ blocos abaixo/acima do relevo do gerador.
     * buraco: fora das peças, até 8 colunas, depressão fechada 2+ mais funda que a natural (fosso ou buraco).
     * parede: entre duas colunas vizinhas fora das peças, degrau 3+ que o relevo natural não tinha.
     */
    private void entorno(ServerLevel nivel, StructureStart inicio, JsonObject linha) throws Exception {
        int[] c = caixa(inicio);
        int x0 = c[0] - MARGEM, z0 = c[1] - MARGEM, largura = c[2] - c[0] + 1 + 2 * MARGEM, fundo = c[3] - c[1] + 1 + 2 * MARGEM;
        int[][] dona = new int[largura][fundo];
        int n = 0;
        for (var p : inicio.getPieces()) {
            var b = p.getBoundingBox();
            n++;
            for (int x = b.minX(); x <= b.maxX(); x++)
                for (int z = b.minZ(); z <= b.maxZ(); z++) dona[x - x0][z - z0] = n;
        }
        var gerador = nivel.getChunkSource().getGenerator();
        var ruido = nivel.getChunkSource().randomState();
        int[][] natural = new int[largura][fundo], final_ = new int[largura][fundo];
        ExecutorService pool = Executors.newFixedThreadPool(Math.max(2, Runtime.getRuntime().availableProcessors() - 1), r -> {
            Thread th = new Thread(r, "itest-relevo");
            th.setContextClassLoader(Integracao.class.getClassLoader());
            return th;
        });
        List<Future<?>> tarefas = new ArrayList<>();
        for (int i = 0; i < largura; i++) {
            final int col = i;
            tarefas.add(pool.submit(() -> {
                for (int j = 0; j < fundo; j++)
                    natural[col][j] = gerador.getBaseHeight(x0 + col, z0 + j, Heightmap.Types.OCEAN_FLOOR_WG, nivel, ruido);
            }));
        }
        for (var t : tarefas) t.get();
        pool.shutdown();
        var pos = new BlockPos.MutableBlockPos();
        for (int i = 0; i < largura; i++)
            for (int j = 0; j < fundo; j++) {
                int x = x0 + i, z = z0 + j;
                int y = nivel.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1;
                for (; y > nivel.getMinBuildHeight(); y--) {
                    BlockState b = nivel.getBlockState(pos.set(x, y, z));
                    if (b.isAir() || b.getBlock() instanceof LiquidBlock || b.is(BlockTags.LEAVES)
                            || dona[i][j] == 0 && b.is(BlockTags.LOGS) || b.canBeReplaced() || !b.blocksMotion()) continue;
                    break;
                }
                final_[i][j] = y + 1;
            }

        // distância (Chebyshev) até a peça mais perto
        int[][] dist = new int[largura][fundo];
        ArrayDeque<int[]> frente = new ArrayDeque<>();
        for (int i = 0; i < largura; i++)
            for (int j = 0; j < fundo; j++) {
                dist[i][j] = dona[i][j] != 0 ? 0 : Integer.MAX_VALUE;
                if (dist[i][j] == 0) frente.add(new int[] {i, j});
            }
        while (!frente.isEmpty()) {
            int[] q = frente.poll();
            for (int di = -1; di <= 1; di++)
                for (int dj = -1; dj <= 1; dj++) {
                    int a = q[0] + di, b = q[1] + dj;
                    if (a < 0 || b < 0 || a >= largura || b >= fundo || dist[a][b] <= dist[q[0]][q[1]] + 1) continue;
                    dist[a][b] = dist[q[0]][q[1]] + 1;
                    frente.add(new int[] {a, b});
                }
        }

        if (Boolean.getBoolean("itest.grade")) {
            StringBuilder g = new StringBuilder(x0 + " " + z0 + " " + largura + " " + fundo + "\n");
            for (int i = 0; i < largura; i++) {
                for (int j = 0; j < fundo; j++)
                    g.append(natural[i][j]).append(',').append(final_[i][j]).append(',').append(dona[i][j] != 0 ? 1 : 0).append(' ');
                g.append('\n');
            }
            Files.writeString(DIR.resolve("grade_" + linha.get("estrutura").getAsString().split(":")[1] + ".txt"), g);
        }

        int[] colunas = new int[2], mudou = new int[2];
        long[] removidoFora = new long[2];
        for (int i = 0; i < largura; i++)
            for (int j = 0; j < fundo; j++) {
                int corte = Math.max(0, natural[i][j] - final_[i][j]);
                int distancia = Math.max(Math.max(MARGEM - i, i - (largura - 1 - MARGEM)), Math.max(MARGEM - j, j - (fundo - 1 - MARGEM)));
                if (dona[i][j] != 0 || distancia > PERTO && distancia <= LONGE) continue;
                int faixa = distancia <= PERTO ? 0 : 1;
                colunas[faixa]++;
                removidoFora[faixa] += corte;
                if (Math.abs(final_[i][j] - natural[i][j]) > 2) mudou[faixa]++;
            }
        String[] faixas = {"perto", "longe"};
        for (int f = 0; f < 2; f++) {
            JsonObject o = new JsonObject();
            o.addProperty("colunas", colunas[f]);
            o.addProperty("alteradas", mudou[f]);
            o.addProperty("blocos_removidos", removidoFora[f]);
            linha.add(faixas[f], o);
        }

        List<Integer> pecas = new ArrayList<>(), retangulo = new ArrayList<>();
        int[][] lados = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        for (int i = MARGEM; i < largura - MARGEM; i++)
            for (int j = MARGEM; j < fundo - MARGEM; j++)
                for (int[] d : lados) {
                    int a = i + d[0], b = j + d[1];
                    int g = Math.max(0, Math.abs(final_[i][j] - final_[a][b]) - Math.abs(natural[i][j] - natural[a][b]));
                    if (dona[i][j] != 0 && dona[a][b] != dona[i][j]) pecas.add(g);
                    if (a < MARGEM || a >= largura - MARGEM || b < MARGEM || b >= fundo - MARGEM) retangulo.add(g);
                }
        linha.add("borda_pecas", resumo(pecas));
        linha.add("borda_retangulo", resumo(retangulo));

        Achado cavado = new Achado(), aterrado = new Achado(), buraco = new Achado(), parede = new Achado();
        int[][] cheioF = encher(final_), cheioN = encher(natural);
        int junto = 0;
        Set<Long> p9 = new HashSet<>(), p20 = new HashSet<>(), longe9 = new HashSet<>();
        for (int i = 1; i < largura - 1; i++)
            for (int j = 1; j < fundo - 1; j++) {
                if (dona[i][j] != 0) continue;
                int x = x0 + i, z = z0 + j, y = final_[i][j];
                String topo = id(nivel.getBlockState(pos.set(x, y - 1, z)).getBlock());
                if (dist[i][j] <= 4) {
                    junto++;
                    cavado.ver(natural[i][j] - y, 2, x, y, z, topo);
                    aterrado.ver(y - natural[i][j], 2, x, y, z, topo);
                }
                if (dist[i][j] <= PERTO) buraco.ver((cheioF[i][j] - y) - (cheioN[i][j] - natural[i][j]), 2, x, y, z, topo);
                if (dist[i][j] > LONGE)
                    for (int[] d : new int[][] {{1, 0}, {0, 1}}) {
                        int a = i + d[0], b = j + d[1];
                        if (Math.abs(y - final_[a][b]) - Math.abs(natural[i][j] - natural[a][b]) >= 9)
                            longe9.add(y >= final_[a][b] ? ChunkPos.asLong(x, z) : ChunkPos.asLong(x0 + a, z0 + b));
                    }
                if (dist[i][j] <= LONGE)
                    for (int[] d : new int[][] {{1, 0}, {0, 1}}) {
                        int a = i + d[0], b = j + d[1];
                        if (dona[a][b] != 0) continue;
                        boolean alta = y >= final_[a][b];
                        String cima = alta ? topo : id(nivel.getBlockState(pos.set(x0 + a, final_[a][b] - 1, z0 + b)).getBlock());
                        int g = Math.abs(y - final_[a][b]) - Math.abs(natural[i][j] - natural[a][b]);
                        long col = alta ? ChunkPos.asLong(x, z) : ChunkPos.asLong(x0 + a, z0 + b);
                        if (g >= 9) p9.add(col);
                        if (g >= 20) p20.add(col);
                        parede.ver(Math.abs(y - final_[a][b]) - Math.abs(natural[i][j] - natural[a][b]), 3,
                                alta ? x : x0 + a, alta ? y : final_[a][b], alta ? z : z0 + b, cima);
                    }
            }
        linha.addProperty("colunas_junto", junto);
        linha.add("cavado", cavado.json());
        linha.add("aterrado", aterrado.json());
        linha.add("buraco", buraco.json());
        linha.add("parede", parede.json());
        linha.addProperty("parede_col9", p9.size());
        linha.addProperty("parede_col20", p20.size());
        linha.addProperty("parede_col9_controle", longe9.size());
    }

    private static final class Achado {
        int n, max;
        String onde = "";
        final Map<String, Integer> blocos = new HashMap<>(); // bloco do topo das colunas apontadas
        void ver(int v, int minimo, int x, int y, int z, String bloco) {
            if (v < minimo) return;
            n++;
            blocos.merge(bloco, 1, Integer::sum);
            if (v > max) {
                max = v;
                onde = x + " " + y + " " + z;
            }
        }
        JsonObject json() {
            JsonObject o = new JsonObject();
            o.addProperty("colunas", n);
            o.addProperty("max", max);
            o.addProperty("onde", onde);
            JsonObject b = new JsonObject();
            blocos.entrySet().stream().sorted((p, q) -> q.getValue() - p.getValue()).limit(5)
                    .forEach(e -> b.addProperty(e.getKey(), e.getValue()));
            o.add("topo", b);
            return o;
        }
    }

    /** Nível a que cada coluna encheria de água, escoando pela borda da área (priority flood). */
    private static int[][] encher(int[][] h) {
        int w = h.length, d = h[0].length;
        int[][] nivel = new int[w][d];
        boolean[][] visto = new boolean[w][d];
        PriorityQueue<int[]> fila = new PriorityQueue<>(Comparator.comparingInt((int[] q) -> q[2]));
        for (int i = 0; i < w; i++)
            for (int j = 0; j < d; j++)
                if (i == 0 || j == 0 || i == w - 1 || j == d - 1) {
                    visto[i][j] = true;
                    nivel[i][j] = h[i][j];
                    fila.add(new int[] {i, j, h[i][j]});
                }
        while (!fila.isEmpty()) {
            int[] q = fila.poll();
            for (int[] l : new int[][] {{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                int a = q[0] + l[0], b = q[1] + l[1];
                if (a < 0 || b < 0 || a >= w || b >= d || visto[a][b]) continue;
                visto[a][b] = true;
                nivel[a][b] = Math.max(h[a][b], q[2]);
                fila.add(new int[] {a, b, nivel[a][b]});
            }
        }
        return nivel;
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

    // ------------------------------------------------------------ órbita e Lua

    /** cfg: estruturas[] = {id, dimensoes[] por ordem de preferência}. Gera a primeira dimensão em que o locate achar. */
    private void espaco(MinecraftServer server, JsonObject cfg) {
        var estruturas = server.registryAccess().registryOrThrow(Registries.STRUCTURE);
        for (var el : cfg.getAsJsonArray("estruturas")) {
            String f = el.getAsString();
            fila.add(() -> {
                var holder = estruturas.getHolder(ResourceLocation.parse(f)).orElseThrow();
                boolean feito = false;
                List<String> possiveis = new ArrayList<>();
                for (ServerLevel nivel : server.getAllLevels()) {
                    var fonte = nivel.getChunkSource().getGenerator().getBiomeSource().possibleBiomes();
                    if (holder.value().biomes().stream().anyMatch(fonte::contains))
                        possiveis.add(nivel.dimension().location().toString());
                }
                List<String> ordem = new ArrayList<>(possiveis);
                ordem.sort(Comparator.comparingInt((String d) -> d.equals("ad_astra:earth_orbit") || d.equals("ad_astra:moon") ? 0 : 1)
                        .thenComparing(d -> d));
                if (ordem.isEmpty()) {
                    JsonObject linha = base(f, "locate");
                    linha.addProperty("erro", "nenhuma dimensão tem o bioma");
                    gravar("espaco.jsonl", linha.toString());
                }
                for (String d : ordem) {
                    ServerLevel nivel = server.getLevel(ResourceKey.create(Registries.DIMENSION, ResourceLocation.parse(d)));
                    JsonObject linha = base(f, "locate");
                    linha.addProperty("dimensao", d);
                    linha.add("dimensoes_possiveis", new Gson().toJsonTree(possiveis));
                    try {
                        long ini = System.nanoTime();
                        var achado = nivel.getChunkSource().getGenerator().findNearestMapStructure(
                                nivel, HolderSet.direct(holder), BlockPos.ZERO, 100, false);
                        linha.addProperty("locate_segundos", (System.nanoTime() - ini) / 1e9);
                        if (achado == null) linha.addProperty("erro", "locate sem resultado");
                        else {
                            linha.addProperty("destino", achado.getFirst().toShortString());
                            if (!feito) {
                                medir(nivel, holder.value(), new ChunkPos(achado.getFirst()), linha,
                                        !d.endsWith("orbit") && !d.equals("ad_astra:orbit"));
                                feito = true;
                            }
                        }
                    } catch (Throwable x) {
                        LOG.error("ITEST caso com erro {}", f, x);
                        linha.addProperty("erro", String.valueOf(x));
                    }
                    gravar("espaco.jsonl", linha.toString());
                    LOG.info("ITEST caso {} {}", f, d);
                }
            });
        }
        fila.add(() -> LOG.info("ITEST FIM espaco"));
    }

    // ------------------------------------------------------------ medição de um início

    private static boolean terreno(BlockState b) {
        String n = id(b.getBlock());
        return b.is(BlockTags.DIRT) || b.is(BlockTags.SAND) || b.is(BlockTags.BASE_STONE_OVERWORLD) || b.is(Blocks.GRAVEL)
                || b.is(BlockTags.TERRACOTTA) || b.is(Blocks.SANDSTONE) || b.is(Blocks.RED_SANDSTONE) || b.is(Blocks.SNOW_BLOCK)
                || b.is(Blocks.CLAY) || n.startsWith("ad_astra:moon_stone") || n.equals("ad_astra:moon_sand")
                || n.equals("ad_astra:moon_deepslate") || n.startsWith("rocketnautics:lunar_") || n.startsWith("rocketnautics:moon_");
    }

    private static boolean recipiente(String nome, CompoundTag nbt) {
        String p = nome.substring(nome.indexOf(':') + 1);
        return nbt.contains("LootTable") || nome.equals("minecraft:chest") || nome.equals("minecraft:barrel")
                || nome.equals("minecraft:trapped_chest") || p.equals("barrel") || p.equals("chest");
    }

    private void medir(ServerLevel nivel, Structure estrutura, ChunkPos chunk, JsonObject linha, boolean andar) {
        long t = System.currentTimeMillis();
        linha.addProperty("x", chunk.getMiddleBlockX());
        linha.addProperty("z", chunk.getMiddleBlockZ());
        ChunkAccess origem = nivel.getChunk(chunk.x, chunk.z);
        StructureStart inicio = nivel.structureManager().getStartForStructure(SectionPos.bottomOf(origem), estrutura, origem);
        if (inicio == null || !inicio.isValid()) {
            linha.addProperty("erro", "não nasceu na geração real");
            return;
        }
        int[] c = caixa(inicio);
        for (int cx = (c[0] - MARGEM) >> 4; cx <= (c[2] + MARGEM) >> 4; cx++)
            for (int cz = (c[1] - MARGEM) >> 4; cz <= (c[3] + MARGEM) >> 4; cz++)
                nivel.getChunk(cx, cz);
        var bb = inicio.getBoundingBox();
        linha.addProperty("caixa", bb.minX() + " " + bb.minY() + " " + bb.minZ() + " .. " + bb.maxX() + " " + bb.maxY() + " " + bb.maxZ());
        linha.addProperty("bioma", nivel.getBiome(bb.getCenter()).unwrapKey().map(k -> k.location().toString()).orElse("?"));
        var registro = nivel.registryAccess().registryOrThrow(Registries.STRUCTURE);
        Set<StructureStart> vizinhas = new HashSet<>();
        for (int cx = c[0] >> 4; cx <= (c[2] >> 4); cx++)
            for (int cz = c[1] >> 4; cz <= (c[3] >> 4); cz++)
                vizinhas.addAll(nivel.structureManager().startsForStructure(new ChunkPos(cx, cz), o -> true));
        Set<String> cruzamentos = new TreeSet<>();
        for (var outra : vizinhas) {
            if (!outra.isValid() || outra.getStructure() == inicio.getStructure() && outra.getChunkPos().equals(inicio.getChunkPos()))
                continue;
            if (outra.getPieces().stream().anyMatch(a -> inicio.getPieces().stream()
                    .anyMatch(b -> a.getBoundingBox().intersects(b.getBoundingBox()))))
                cruzamentos.add(registro.getKey(outra.getStructure()) + "@" + outra.getChunkPos().x + "," + outra.getChunkPos().z);
        }
        linha.add("cruzamentos", new Gson().toJsonTree(cruzamentos));

        alvos.clear();
        Set<BlockPos> vistos = andar ? percurso(nivel, inicio, c) : null;
        JsonArray rotacoes = new JsonArray();
        JsonArray pecas = new JsonArray(), falhas = new JsonArray();
        int esperados = 0, presentes = 0, portas = 0, portasOk = 0, portasAlc = 0, baus = 0, bausOk = 0, bausAlc = 0,
                barris = 0, barrisOk = 0, barrisAlc = 0, alagado = 0, soterrados = 0, arEscrito = 0;
        Set<Long> colunas = new HashSet<>(), colunasAr = new HashSet<>();
        Map<String, Integer> trocas = new TreeMap<>();
        for (var p : inicio.getPieces()) {
            pecas.add(nomeDaPeca(p));
            if (p instanceof PoolElementStructurePiece r) rotacoes.add(r.getRotation().name() + " " + r.getPosition().toShortString());
            var m = java.util.regex.Pattern.compile("[a-z0-9_.-]+:[a-z0-9_./-]+").matcher(nomeDaPeca(p));
            if (!(p instanceof PoolElementStructurePiece peca) || !m.find()) continue;
            // terrain_matching acompanha o chão coluna a coluna: a posição não sai do molde (só ruas, sem porta nem baú)
            if (peca.getElement().getProjection() == net.minecraft.world.level.levelgen.structure.pools.StructureTemplatePool.Projection.TERRAIN_MATCHING) continue;
            var molde = nivel.getStructureManager().get(ResourceLocation.parse(m.group())).orElseThrow();
            CompoundTag nbt = molde.save(new CompoundTag());
            var paleta = nbt.getList("palette", Tag.TAG_COMPOUND);
            var blocos = nbt.getList("blocks", Tag.TAG_COMPOUND);
            for (int i = 0; i < blocos.size(); i++) {
                var b = blocos.getCompound(i);
                var estado = paleta.getCompound(b.getInt("state"));
                String nome = estado.getString("Name");
                if (nome.equals("minecraft:structure_void")) continue;
                var xyz = b.getList("pos", Tag.TAG_INT);
                BlockPos pos = peca.getPosition().offset(new BlockPos(xyz.getInt(0), xyz.getInt(1), xyz.getInt(2)).rotate(peca.getRotation()));
                if (nome.equals("minecraft:jigsaw")) nome = b.getCompound("nbt").getString("final_state").split("\\[")[0];
                if (nome.equals("minecraft:structure_void")) continue;
                BlockState real = nivel.getBlockState(pos);
                if (nome.equals("minecraft:air") || nome.equals("minecraft:cave_air")) {
                    arEscrito++;
                    colunasAr.add(ChunkPos.asLong(pos.getX(), pos.getZ()));
                    if (terreno(real)) {
                        soterrados++;
                        colunas.add(ChunkPos.asLong(pos.getX(), pos.getZ()));
                    } else if (!real.getFluidState().isEmpty()) alagado++;
                    continue;
                }
                esperados++;
                String atual = id(real.getBlock());
                CompoundTag dados = b.getCompound("nbt");
                boolean cont = recipiente(nome, dados);
                boolean lootr = cont && atual.startsWith("lootr:");
                boolean igual = atual.equals(nome) || lootr;
                if (igual) presentes++;
                else trocas.merge(nome + " -> " + atual, 1, Integer::sum);
                String local = m.group() + " local " + xyz.getInt(0) + "," + xyz.getInt(1) + "," + xyz.getInt(2) + " @ " + pos.toShortString();
                boolean porta = nome.substring(nome.indexOf(':') + 1).endsWith("_door");
                if (porta) {
                    boolean cima = estado.getCompound("Properties").getString("half").equals("upper");
                    if (!cima) portas++;
                    if (!igual) falhas.add("porta: " + local + " " + nome + " virou " + atual);
                    else if (!cima) {
                        portasOk++;
                        alvos.add(pos);
                        if (vistos != null) {
                            if (chega(vistos, pos)) portasAlc++;
                            else falhas.add("acesso porta: " + local);
                        }
                    }
                }
                if (cont) {
                    boolean barril = nome.endsWith("barrel");
                    if (barril) barris++; else baus++;
                    boolean ok = igual;
                    if (ok && dados.contains("LootTable")) {
                        var be = nivel.getBlockEntity(pos);
                        String s = be == null ? "" : be.saveWithoutMetadata(nivel.registryAccess()).toString();
                        if (!s.contains("LootTable")) {
                            ok = false;
                            falhas.add("sem LootTable: " + local + " " + atual + " " + s);
                        }
                    }
                    if (!igual) falhas.add((barril ? "barril: " : "baú: ") + local + " " + nome + " virou " + atual);
                    if (ok) {
                        if (barril) barrisOk++; else bausOk++;
                        alvos.add(pos);
                        if (vistos != null) {
                            if (chega(vistos, pos)) {
                                if (barril) barrisAlc++; else bausAlc++;
                            } else falhas.add("acesso " + (barril ? "barril: " : "baú: ") + local);
                        }
                    }
                }
            }
        }
        linha.add("pecas", pecas);
        linha.add("rotacoes", rotacoes);
        linha.addProperty("blocos_esperados", esperados);
        linha.addProperty("blocos_presentes", presentes);
        List<Map.Entry<String, Integer>> ord = new ArrayList<>(trocas.entrySet());
        ord.sort((x, y) -> y.getValue() - x.getValue());
        JsonObject tr = new JsonObject();
        ord.stream().limit(12).forEach(e -> tr.addProperty(e.getKey(), e.getValue()));
        linha.add("trocas", tr);
        linha.addProperty("portas", portas);
        linha.addProperty("portas_ok", portasOk);
        linha.addProperty("baus", baus);
        linha.addProperty("baus_ok", bausOk);
        linha.addProperty("barris", barris);
        linha.addProperty("barris_ok", barrisOk);
        if (vistos != null) {
            linha.addProperty("portas_a_pe", portasAlc);
            linha.addProperty("baus_a_pe", bausAlc);
            linha.addProperty("barris_a_pe", barrisAlc);
        }
        linha.addProperty("colunas_ar_interno", colunasAr.size());
        linha.addProperty("colunas_soterradas", colunas.size());
        linha.addProperty("blocos_ar", arEscrito);
        linha.addProperty("blocos_ar_soterrados", soterrados);
        linha.addProperty("blocos_ar_alagados", alagado);
        linha.add("falhas", falhas);
        linha.addProperty("segundos", (System.currentTimeMillis() - t) / 1000.0);
    }

    private static boolean chega(Set<BlockPos> vistos, BlockPos q) {
        for (int[] d : new int[][] {{0, 0}, {1, 0}, {-1, 0}, {0, 1}, {0, -1}})
            for (int dy = -1; dy <= 1; dy++)
                if (vistos.contains(q.offset(d[0], dy, d[1]))) return true;
        return false;
    }

    // Mesma regra de passagem do medidor de tests/geracao (versão corrigida), mais nado vertical na água.
    private static boolean passa(ServerLevel nivel, BlockPos p) {
        BlockState b = nivel.getBlockState(p);
        if (b.isAir() || b.getBlock() instanceof DoorBlock || b.getBlock() instanceof TrapDoorBlock
                || b.getBlock() instanceof FenceGateBlock || b.is(BlockTags.CLIMBABLE)
                || b.getBlock() instanceof BasePressurePlateBlock) return true; // placa conta como sólida no jogo, mas não barra
        if (b.blocksMotion()) return false;
        var forma = b.getCollisionShape(nivel, p);
        if (forma.isEmpty() || forma.max(Direction.Axis.Y) < 1.0) return true;
        return forma.toAabbs().stream().noneMatch(c -> c.maxY >= 1.0 &&
                c.minX <= 0.2 && c.maxX >= 0.8 && c.minZ <= 0.2 && c.maxZ >= 0.8);
    }

    private static boolean fica(ServerLevel nivel, BlockPos p) {
        if (!passa(nivel, p) || !passa(nivel, p.above())) return false;
        BlockState aqui = nivel.getBlockState(p), base = nivel.getBlockState(p.below());
        return aqui.is(BlockTags.CLIMBABLE) || !aqui.getFluidState().isEmpty()
                || !passa(nivel, p.below()) && !base.is(BlockTags.FENCES) && !base.is(BlockTags.WALLS);
    }

    /** Posições a que um jogador chega andando (ou nadando) desde a borda da área, a partir da superfície. */
    private static Set<BlockPos> percurso(ServerLevel nivel, StructureStart inicio, int[] c) {
        return percurso(nivel, inicio, c, null, 1);
    }

    private static Set<BlockPos> percurso(ServerLevel nivel, StructureStart inicio, int[] c, List<BlockPos> sementes) {
        return percurso(nivel, inicio, c, sementes, 1);
    }

    private static Set<BlockPos> percurso(ServerLevel nivel, StructureStart inicio, int[] c, List<BlockPos> sementes, int subida) {
        int x0 = c[0] - MARGEM, z0 = c[1] - MARGEM, largura = c[2] - c[0] + 1 + 2 * MARGEM, fundo = c[3] - c[1] + 1 + 2 * MARGEM;
        var caixa = inicio.getBoundingBox();
        int minY = nivel.getMinBuildHeight() + 1;
        Set<BlockPos> vistos = new HashSet<>();
        Deque<BlockPos> frente = new ArrayDeque<>();
        int topoMax = caixa.maxY();
        var pos = new BlockPos.MutableBlockPos();
        if (sementes != null) for (BlockPos p : sementes) if (vistos.add(p)) frente.add(p);
        for (int i = 0; sementes == null && i < largura; i++)
            for (int j = 0; j < fundo; j++) {
                if (i != 0 && j != 0 && i != largura - 1 && j != fundo - 1) continue;
                int x = x0 + i, z = z0 + j;
                int y = nivel.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1;
                for (; y > nivel.getMinBuildHeight(); y--) {
                    BlockState b = nivel.getBlockState(pos.set(x, y, z));
                    if (b.isAir() || b.getBlock() instanceof LiquidBlock || b.is(BlockTags.LEAVES) || b.is(BlockTags.LOGS)
                            || b.canBeReplaced() || !b.blocksMotion()) continue;
                    break;
                }
                BlockPos p = new BlockPos(x, y + 1, z);
                topoMax = Math.max(topoMax, p.getY());
                if (vistos.add(p)) frente.add(p);
            }
        int[][] lados = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        while (!frente.isEmpty()) {
            BlockPos p = frente.poll();
            List<BlockPos> passos = new ArrayList<>();
            for (int[] d : lados)
                for (int dy = subida; dy >= -3; dy--) {
                    boolean cabeca = true;
                    for (int k = 1; k <= dy; k++) cabeca &= passa(nivel, p.above(1 + k));
                    if (cabeca) passos.add(p.offset(d[0], dy, d[1]));
                }
            if (nivel.getBlockState(p).is(BlockTags.CLIMBABLE) || nivel.getBlockState(p.below()).is(BlockTags.CLIMBABLE)
                    || !nivel.getBlockState(p).getFluidState().isEmpty()) {
                passos.add(p.above());
                passos.add(p.below());
            }
            for (BlockPos q : passos) {
                if (q.getX() < x0 || q.getX() >= x0 + largura || q.getZ() < z0 || q.getZ() >= z0 + fundo
                        || q.getY() < minY || q.getY() > topoMax + 30 || vistos.contains(q) || !fica(nivel, q)) continue;
                vistos.add(q);
                frente.add(q);
            }
        }
        return vistos;
    }

    // ------------------------------------------------------------ diagnóstico de acesso

    /** Refaz o percurso desde a borda e, à parte, desde os dois lados de cada porta (circulação interna). */
    private void diag(MinecraftServer server, JsonArray casos) {
        var estruturas = server.registryAccess().registryOrThrow(Registries.STRUCTURE);
        for (var el : casos) {
            JsonObject caso = el.getAsJsonObject();
            fila.add(() -> {
                try {
                    ServerLevel nivel = caso.has("dimensao") ? server.getLevel(ResourceKey.create(Registries.DIMENSION,
                            ResourceLocation.parse(caso.get("dimensao").getAsString()))) : server.overworld();
                    Structure estrutura = estruturas.get(ResourceLocation.parse(caso.get("estrutura").getAsString()));
                    ChunkPos chunk = new ChunkPos(caso.get("x").getAsInt() >> 4, caso.get("z").getAsInt() >> 4);
                    ChunkAccess origem = nivel.getChunk(chunk.x, chunk.z);
                    StructureStart inicio = nivel.structureManager().getStartForStructure(SectionPos.bottomOf(origem), estrutura, origem);
                    int[] c = caixa(inicio);
                    for (int cx = (c[0] - MARGEM) >> 4; cx <= (c[2] + MARGEM) >> 4; cx++)
                        for (int cz = (c[1] - MARGEM) >> 4; cz <= (c[3] + MARGEM) >> 4; cz++)
                            nivel.getChunk(cx, cz);
                    List<BlockPos> portas = new ArrayList<>(), alvos = new ArrayList<>();
                    for (var p : inicio.getPieces()) {
                        var b = p.getBoundingBox();
                        for (BlockPos q : BlockPos.betweenClosed(b.minX(), b.minY(), b.minZ(), b.maxX(), b.maxY(), b.maxZ())) {
                            BlockState bloco = nivel.getBlockState(q);
                            boolean porta = id(bloco.getBlock()).endsWith("_door") && !nivel.getBlockState(q.below()).is(bloco.getBlock());
                            var be = bloco.hasBlockEntity() ? nivel.getBlockEntity(q) : null;
                            boolean cont = be != null && be.saveWithoutMetadata(nivel.registryAccess()).contains("LootTable");
                            if (porta) portas.add(q.immutable());
                            if (porta || cont) alvos.add(q.immutable());
                        }
                    }
                    Set<BlockPos> fora = percurso(nivel, inicio, c);
                    List<BlockPos> sementes = new ArrayList<>();
                    for (BlockPos p : portas)
                        for (Direction d : Direction.Plane.HORIZONTAL)
                            if (fica(nivel, p.relative(d))) sementes.add(p.relative(d));
                    Set<BlockPos> dentro = percurso(nivel, inicio, c, sementes);
                    JsonObject o = caso.deepCopy();
                    o.addProperty("alvos", alvos.size());
                    o.addProperty("desde_a_borda", alvos.stream().filter(q -> chega(fora, q)).count());
                    o.addProperty("desde_as_portas", alvos.stream().filter(q -> chega(dentro, q)).count());
                    o.addProperty("portas", portas.size());
                    o.addProperty("sementes", sementes.size());
                    for (BlockPos q : alvos) {
                        String n = id(nivel.getBlockState(q).getBlock());
                        String tipo = n.endsWith("_door") ? "porta" : n.endsWith("barrel") ? "barril" : "bau";
                        o.addProperty("n_" + tipo, (o.has("n_" + tipo) ? o.get("n_" + tipo).getAsInt() : 0) + 1);
                        if (chega(fora, q)) o.addProperty("borda_" + tipo, (o.has("borda_" + tipo) ? o.get("borda_" + tipo).getAsInt() : 0) + 1);
                    }
                    long meta = alvos.stream().filter(q -> chega(fora, q) || chega(dentro, q)).count();
                    if (alvos.stream().filter(q -> chega(fora, q)).count() < meta) {
                        for (int n : new int[] {2, 3, 4, 6, 8, 12}) {
                            Set<BlockPos> v = percurso(nivel, inicio, c, null, n);
                            long chegou = alvos.stream().filter(q -> chega(v, q)).count();
                            o.addProperty("com_degrau_" + n, chegou);
                            if (chegou >= meta) {
                                o.addProperty("degrau_minimo", n);
                                break;
                            }
                        }
                    }
                    BlockPos ref = portas.stream().filter(q -> !chega(fora, q)).findFirst()
                            .orElse(alvos.stream().filter(q -> !chega(fora, q)).findFirst().orElse(null));
                    if (ref != null) {
                        o.addProperty("exemplo", ref.toShortString());
                        o.addProperty("superficie_no_exemplo", nivel.getHeight(Heightmap.Types.WORLD_SURFACE, ref.getX(), ref.getZ()));
                        JsonArray viz = new JsonArray();
                        for (Direction d : Direction.Plane.HORIZONTAL) {
                            StringBuilder sb = new StringBuilder(d.getName() + ":");
                            for (int k = 1; k <= 3; k++) {
                                BlockPos q = ref.relative(d, k);
                                sb.append(" [").append(id(nivel.getBlockState(q.below()).getBlock())).append(" | ")
                                        .append(id(nivel.getBlockState(q).getBlock())).append(" | ")
                                        .append(id(nivel.getBlockState(q.above()).getBlock())).append(']');
                            }
                            viz.add(sb.toString());
                        }
                        o.add("vizinhos", viz);
                        // corte horizontal na altura dos pés: # sólido, . passa, ~ líquido, D porta, A visitado desde a borda
                        JsonArray corte = new JsonArray();
                        for (int dz = -14; dz <= 14; dz++) {
                            StringBuilder sb = new StringBuilder();
                            for (int dx = -24; dx <= 24; dx++) {
                                BlockPos q = ref.offset(dx, 0, dz);
                                BlockState st = nivel.getBlockState(q);
                                sb.append(dx == 0 && dz == 0 ? '@' : id(st.getBlock()).endsWith("_door") ? 'D' : fora.contains(q) ? 'A'
                                        : !st.getFluidState().isEmpty() ? '~' : passa(nivel, q) ? (passa(nivel, q.below()) ? ' ' : '.') : '#');
                            }
                            corte.add(sb.toString());
                        }
                        o.add("corte", corte);
                    }
                    gravar("diag.jsonl", o.toString());
                } catch (Throwable x) {
                    LOG.error("ITEST caso com erro", x);
                }
                LOG.info("ITEST caso diag {}", caso.get("estrutura").getAsString());
            });
        }
        fila.add(() -> LOG.info("ITEST FIM diag"));
    }

    // ------------------------------------------------------------ loot

    private void loot(MinecraftServer server, int vezes, JsonArray tabelas) {
        ServerLevel nivel = server.overworld();
        for (var el : tabelas) {
            String nome = el.getAsString();
            LootTable tabela = server.reloadableRegistries().getLootTable(ResourceKey.create(Registries.LOOT_TABLE, ResourceLocation.parse(nome)));
            JsonObject o = new JsonObject();
            o.addProperty("tabela", nome);
            o.addProperty("existe", tabela != LootTable.EMPTY);
            int vazios = 0, totalPilhas = 0;
            Map<String, int[]> itens = new TreeMap<>();
            for (int i = 0; i < vezes; i++) {
                LootParams params = new LootParams.Builder(nivel).withParameter(LootContextParams.ORIGIN, new Vec3(8, 70, 8))  // fixa: um modificador do IE lê o bloco da origem
                        .create(LootContextParamSets.CHEST);
                List<ItemStack> saida = tabela.getRandomItems(params);
                saida.removeIf(ItemStack::isEmpty);
                if (saida.isEmpty()) vazios++;
                totalPilhas += saida.size();
                for (ItemStack s : saida) {
                    String k = BuiltInRegistries.ITEM.getKey(s.getItem()).toString();
                    int[] v = itens.computeIfAbsent(k, x -> new int[] {0, 0, 0});
                    v[0]++;
                    v[1] += s.getCount();
                    if (s.getItem() instanceof BlockItem bi) v[2] = bi.getBlock() instanceof EntityBlock ? 2 : 1;
                }
            }
            o.addProperty("sorteios", vezes);
            o.addProperty("vazios", vazios);
            o.addProperty("pilhas", totalPilhas);
            JsonObject it = new JsonObject();
            itens.forEach((k, v) -> {
                JsonObject d = new JsonObject();
                d.addProperty("vezes", v[0]);
                d.addProperty("quantidade", v[1]);
                d.addProperty("bloco", v[2]);
                it.add(k, d);
            });
            o.add("itens", it);
            gravar("loot.jsonl", o.toString());
        }
        LOG.info("ITEST FIM loot");
    }

    /** Para barris de outros mods: o bloco guarda itens (abre como recipiente)? */
    private void blocos(MinecraftServer server, JsonArray lista) {
        for (var el : lista) {
            Block b = BuiltInRegistries.BLOCK.get(ResourceLocation.parse(el.getAsString()));
            JsonObject o = new JsonObject();
            o.addProperty("bloco", el.getAsString());
            o.addProperty("registrado", id(b).equals(el.getAsString()));
            o.addProperty("classe", b.getClass().getName());
            if (b instanceof EntityBlock eb) {
                var be = eb.newBlockEntity(BlockPos.ZERO, b.defaultBlockState());
                o.addProperty("entidade", be == null ? "nenhuma" : be.getClass().getName());
                o.addProperty("inventario", be instanceof net.minecraft.world.Container);
            }
            gravar("blocos.jsonl", o.toString());
        }
        LOG.info("ITEST FIM blocos");
    }

    // ------------------------------------------------------------ foto de blocos (mundo antigo)

    private void foto(MinecraftServer server, String dim, int x1, int z1, int x2, int z2, String nome) throws Exception {
        ServerLevel nivel = server.getLevel(ResourceKey.create(Registries.DIMENSION, ResourceLocation.parse(dim)));
        for (int cx = x1; cx <= x2; cx++)
            for (int cz = z1; cz <= z2; cz++) {
                ChunkAccess chunk = nivel.getChunk(cx, cz);
                MessageDigest md = MessageDigest.getInstance("SHA-256");
                Map<String, Integer> contagem = new TreeMap<>();
                var pos = new BlockPos.MutableBlockPos();
                for (int y = nivel.getMinBuildHeight(); y < nivel.getMaxBuildHeight(); y++)
                    for (int x = 0; x < 16; x++)
                        for (int z = 0; z < 16; z++) {
                            BlockState b = chunk.getBlockState(pos.set((cx << 4) + x, y, (cz << 4) + z));
                            if (b.isAir()) continue;
                            md.update((x + "," + y + "," + z + ":" + b + ";").getBytes(StandardCharsets.UTF_8));
                            contagem.merge(id(b.getBlock()), 1, Integer::sum);
                        }
                JsonObject o = new JsonObject();
                o.addProperty("chunk", cx + "," + cz);
                o.addProperty("sha", HexFormat.of().formatHex(md.digest()));
                o.add("blocos", new Gson().toJsonTree(contagem));
                JsonObject bes = new JsonObject();
                List<BlockPos> posicoes = new ArrayList<>(chunk.getBlockEntitiesPos());
                posicoes.sort(Comparator.comparing(BlockPos::toShortString));
                for (BlockPos p : posicoes) {
                    var be = chunk.getBlockEntity(p);
                    if (be == null) continue;
                    CompoundTag t = be.saveWithFullMetadata(nivel.registryAccess());
                    JsonObject d = new JsonObject();
                    d.addProperty("bloco", id(chunk.getBlockState(p).getBlock()));
                    d.addProperty("tipo", t.getString("id"));
                    if (t.contains("LootTable")) d.addProperty("loot", t.getString("LootTable"));
                    if (t.contains("Items")) d.addProperty("itens", t.get("Items").toString());
                    bes.add(p.toShortString(), d);
                }
                o.add("entidades", bes);
                JsonArray inicios = new JsonArray();
                var registro = nivel.registryAccess().registryOrThrow(Registries.STRUCTURE);
                chunk.getAllStarts().forEach((k, v) -> {
                    if (v.isValid()) inicios.add(registro.getKey(k).toString());
                });
                o.add("inicios", inicios);
                gravar(nome, o.toString());
            }
        LOG.info("ITEST FIM {}", nome);
    }
}
