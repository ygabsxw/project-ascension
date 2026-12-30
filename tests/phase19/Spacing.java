// Somente no servidor descartável: spacing.py compila, instala em mods/, mede e remove. Não faz parte do pack.
// Sorteia as estruturas de cada chunk com o próprio gerador do jogo, em paralelo, sem gerar terreno nem gravar o mundo,
// e exporta as caixas reais de cada peça. Desliga o servidor quando termina.
package espaco;

import com.google.gson.*;
import com.mojang.serialization.JsonOps;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.*;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.*;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.server.ServerStartedEvent;

@Mod("espaco")
public final class Spacing {
    static final Path DIR = Path.of("espaco");
    static final org.slf4j.Logger LOG = com.mojang.logging.LogUtils.getLogger();

    public Spacing() {
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, (ServerStartedEvent e) -> {
            try {
                conjuntos(e.getServer());
                JsonObject area = JsonParser.parseString(Files.readString(DIR.resolve("area.json"))).getAsJsonObject();
                for (var d : area.getAsJsonObject("lista").entrySet()) {
                    List<ChunkPos> cs = new ArrayList<>();
                    for (var r : d.getValue().getAsJsonObject().entrySet()) {
                        String[] k = r.getKey().split(",");
                        for (var n : r.getValue().getAsJsonArray())
                            cs.add(new ChunkPos(Integer.parseInt(k[0]) * 32 + n.getAsInt() % 32, Integer.parseInt(k[1]) * 32 + n.getAsInt() / 32));
                    }
                    mede(e.getServer(), "lista", d.getKey(), cs, false);
                }
                for (var d : area.getAsJsonObject("quadrado").entrySet()) {
                    int q = d.getValue().getAsInt();
                    List<ChunkPos> cs = new ArrayList<>();
                    for (int x = -q; x < q; x++) for (int z = -q; z < q; z++) cs.add(new ChunkPos(x, z));
                    mede(e.getServer(), "quadrado", d.getKey(), cs, true);
                }
                if (area.has("biomas")) biomas(e.getServer(), area.getAsJsonArray("biomas"));
                LOG.info("ESPACO FIM");
            } catch (Throwable t) {
                LOG.error("ESPACO ERRO", t);
            }
            e.getServer().halt(false);
        });
    }

    static void mede(MinecraftServer server, String modo, String dim, List<ChunkPos> chunks, boolean soNossas) throws Exception {
        long t = System.currentTimeMillis();
        ServerLevel nivel = server.getLevel(ResourceKey.create(Registries.DIMENSION, ResourceLocation.parse(dim)));
        var acesso = server.registryAccess();
        var gerador = nivel.getChunkSource().getGenerator();
        var normal = nivel.getChunkSource().getGeneratorState();
        normal.ensureStructuresGenerated();
        var estado = !soNossas ? normal : ChunkGeneratorStructureState.createForFlat(normal.randomState(), normal.getLevelSeed(), gerador.getBiomeSource(),
                acesso.registryOrThrow(Registries.STRUCTURE_SET).holders().filter(h -> h.key().location().getNamespace().equals("ascension")).map(h -> h));
        var biomas = acesso.registryOrThrow(Registries.BIOME);
        var estruturas = acesso.registryOrThrow(Registries.STRUCTURE);
        String[] saida = new String[chunks.size()];
        Queue<String> erros = new ConcurrentLinkedQueue<>();
        AtomicInteger feito = new AtomicInteger();
        ExecutorService pool = Executors.newFixedThreadPool(Math.max(2, Runtime.getRuntime().availableProcessors() - 3), r -> {
            Thread th = new Thread(r, "espaco");
            th.setPriority(Thread.MIN_PRIORITY);
            th.setContextClassLoader(Spacing.class.getClassLoader());
            return th;
        });
        for (int i = 0; i < chunks.size(); i++) {
            int n = i;
            pool.execute(() -> {
                ChunkPos p = chunks.get(n);
                try {
                    ProtoChunk chunk = new ProtoChunk(p, UpgradeData.EMPTY, nivel, biomas, null);
                    gerador.createStructures(acesso, estado, nivel.structureManager(), chunk, nivel.getStructureManager());
                    StringBuilder s = new StringBuilder();
                    chunk.getAllStarts().forEach((k, v) -> {
                        if (!v.isValid()) return;
                        s.append(s.isEmpty() ? "" : ",").append("[\"").append(estruturas.getKey(k)).append("\",").append(p.x).append(',').append(p.z).append(",[");
                        for (int j = 0; j < v.getPieces().size(); j++) {
                            var b = v.getPieces().get(j).getBoundingBox();
                            s.append(j == 0 ? "[" : ",[").append(b.minX()).append(',').append(b.minY()).append(',').append(b.minZ()).append(',')
                                    .append(b.maxX()).append(',').append(b.maxY()).append(',').append(b.maxZ()).append(']');
                        }
                        s.append("]]");
                    });
                    if (!s.isEmpty()) saida[n] = s.toString();
                } catch (Throwable x) {
                    if (erros.size() < 200) erros.add("[" + p.x + "," + p.z + "," + new JsonPrimitive(String.valueOf(x)) + "]");
                }
                feito.incrementAndGet();
            });
        }
        pool.shutdown();
        while (!pool.awaitTermination(30, TimeUnit.SECONDS)) LOG.info("ESPACO andamento {} de {}", feito, chunks.size());
        List<String> starts = Arrays.stream(saida).filter(Objects::nonNull).toList();
        Files.writeString(DIR.resolve(modo + "__" + dim.replace(":", "__") + ".json"),
                "{\"chunks\":" + chunks.size() + ",\"erros\":[" + String.join(",", erros) + "],\"starts\":[" + String.join(",", starts) + "]}");
        LOG.info("ESPACO {} {} chunks {} erros {} s {}", modo, dim, chunks.size(), erros.size(), (System.currentTimeMillis() - t) / 1000);
    }

    /** Bioma do overworld em cada ponto [x, y, z] pedido em area.json. */
    static void biomas(MinecraftServer server, JsonArray pontos) throws IOException {
        var fonte = server.overworld().getChunkSource();
        JsonArray out = new JsonArray();
        for (var p : pontos) {
            var a = p.getAsJsonArray();
            out.add(fonte.getGenerator().getBiomeSource().getNoiseBiome(a.get(0).getAsInt() >> 2, a.get(1).getAsInt() >> 2, a.get(2).getAsInt() >> 2,
                    fonte.randomState().sampler()).unwrapKey().get().location().toString());
        }
        Files.writeString(DIR.resolve("biomas.json"), out.toString());
    }

    /** Conjuntos, biomas de cada estrutura e conjuntos por dimensão, como o jogo carregou. */
    static void conjuntos(MinecraftServer server) throws IOException {
        var acesso = server.registryAccess();
        var ops = acesso.createSerializationContext(JsonOps.INSTANCE);
        JsonObject cs = new JsonObject(), es = new JsonObject(), ds = new JsonObject(), tudo = new JsonObject();
        acesso.registryOrThrow(Registries.STRUCTURE_SET).holders().forEach(h ->
                StructureSet.DIRECT_CODEC.encodeStart(ops, h.value()).result().ifPresent(j -> cs.add(h.key().location().toString(), j)));
        acesso.registryOrThrow(Registries.STRUCTURE).holders().forEach(h -> {
            JsonArray b = new JsonArray();
            h.value().biomes().forEach(x -> b.add(x.unwrapKey().get().location().toString()));
            es.add(h.key().location().toString(), b);
        });
        for (ServerLevel n : server.getAllLevels()) {
            JsonArray a = new JsonArray();
            n.getChunkSource().getGeneratorState().possibleStructureSets().forEach(h -> a.add(h.unwrapKey().get().location().toString()));
            ds.add(n.dimension().location().toString(), a);
        }
        tudo.add("conjuntos", cs);
        tudo.add("estruturas", es);
        tudo.add("dimensoes", ds);
        Files.writeString(DIR.resolve("conjuntos.json"), tudo.toString());
    }
}
