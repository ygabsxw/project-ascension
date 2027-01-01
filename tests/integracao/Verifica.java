// Só no servidor descartável (teste092.py): confere blocos escritos, mapas de altura, luz e subníveis do Sable.
package verifica;

import dev.ryanhcode.sable.api.sublevel.ServerSubLevelContainer;
import dev.ryanhcode.sable.api.sublevel.SubLevelContainer;
import java.nio.file.*;
import java.util.*;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

@Mod("integracao")
public class Verifica {
    static final Logger LOG = LoggerFactory.getLogger("verifica");

    public Verifica() {
        NeoForge.EVENT_BUS.addListener((RegisterCommandsEvent e) -> e.getDispatcher().register(Commands.literal("verifica")
            .then(Commands.literal("blocos").executes(c -> blocos(c.getSource().getServer().overworld())))
            .then(Commands.literal("sub").executes(c -> sub(c.getSource().getServer().overworld())))));
    }

    static int sub(ServerLevel l) {
        ServerSubLevelContainer cont = (ServerSubLevelContainer) SubLevelContainer.getContainer(l);
        StringBuilder s = new StringBuilder();
        for (var sl : cont.getAllSubLevels()) {
            var p = sl.logicalPose().position();
            s.append(String.format(Locale.ROOT, "%.2f,%.2f,%.2f;", p.x(), p.y(), p.z()));
        }
        LOG.info("VERIFICA_SUB {}", s);
        return 1;
    }

    static int blocos(ServerLevel l) {
        int n = 0, diferente = 0, mapa = 0, luz = 0, colunas = 0, celulas = 0;
        List<String> exemplos = new ArrayList<>();
        Set<Long> vistas = new HashSet<>(), cel = new HashSet<>();
        try {
            for (String linha : Files.readAllLines(Path.of("verifica/escritos.txt"))) {
                String[] v = linha.split(" ", 4);
                BlockPos p = new BlockPos(Integer.parseInt(v[0]), Integer.parseInt(v[1]), Integer.parseInt(v[2]));
                LevelChunk c = l.getChunk(p.getX() >> 4, p.getZ() >> 4);
                n++;
                if (!c.getBlockState(p).toString().equals(v[3])) {
                    diferente++;
                    if (exemplos.size() < 6) exemplos.add("bloco " + p.toShortString() + " " + c.getBlockState(p) + " esperado " + v[3]);
                }
                if (vistas.add(BlockPos.asLong(p.getX(), 0, p.getZ()))) {
                    colunas++;
                    for (var tipo : new Heightmap.Types[]{Heightmap.Types.MOTION_BLOCKING, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                            Heightmap.Types.OCEAN_FLOOR, Heightmap.Types.WORLD_SURFACE}) {
                        int y = l.getMaxBuildHeight() - 1;
                        while (y >= l.getMinBuildHeight() && !tipo.isOpaque().test(c.getBlockState(new BlockPos(p.getX(), y, p.getZ())))) y--;
                        int h = c.getHeight(tipo, p.getX() & 15, p.getZ() & 15);
                        if (h != y) {
                            mapa++;
                            if (exemplos.size() < 6) exemplos.add("mapa " + tipo + " " + p.toShortString() + " tem " + h + " esperado " + y);
                        }
                    }
                }
                for (int d = -1; d < 6; d++) {
                    BlockPos q = d < 0 ? p : p.relative(Direction.values()[d]);
                    if (!cel.add(q.asLong())) continue;
                    String erro = luzErrada(l, q);
                    if (erro == null) continue;
                    celulas++;
                    if (erro.length() > 0) {
                        luz++;
                        if (exemplos.size() < 12) exemplos.add("luz " + q.toShortString() + " " + erro);
                    }
                }
            }
        } catch (Exception ex) {
            LOG.error("VERIFICA falhou", ex);
        }
        LOG.info("VERIFICA_BLOCOS blocos={} diferentes={} colunas={} mapas_errados={} celulas_luz={} luz_errada={}", n, diferente, colunas, mapa, celulas, luz);
        exemplos.forEach(x -> LOG.info("VERIFICA_EX {}", x));
        return 1;
    }

    // null: não conferível (forma parcial por perto). "": certa. Senão, a diferença pela regra de propagação.
    static String luzErrada(ServerLevel l, BlockPos p) {
        BlockState s = l.getBlockState(p);
        if (s.useShapeForLightOcclusion()) return null;
        for (Direction d : Direction.values()) if (l.getBlockState(p.relative(d)).useShapeForLightOcclusion()) return null;
        int perda = Math.max(1, s.getLightBlock(l, p));
        StringBuilder r = new StringBuilder();
        for (LightLayer camada : LightLayer.values()) {
            var ouv = l.getLightEngine().getLayerListener(camada);
            int real = ouv.getLightValue(p), esperado = 0;
            for (Direction d : Direction.values()) esperado = Math.max(esperado, ouv.getLightValue(p.relative(d)) - perda);
            if (camada == LightLayer.BLOCK) esperado = Math.max(esperado, s.getLightEmission());
            else if (p.getY() >= l.getChunk(p.getX() >> 4, p.getZ() >> 4).getSkyLightSources().getLowestSourceY(p.getX() & 15, p.getZ() & 15)) esperado = 15;
            if (real != esperado) r.append(camada).append(" tem ").append(real).append(" esperado ").append(esperado).append(' ');
        }
        return r.toString();
    }
}
