package sonda;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.stream.Collectors;
import org.lwjgl.system.MemoryUtil;
import org.lwjgl.system.MemoryUtil.MemoryAllocationReport.Aggregate;

/** Memória pedida pelo LWJGL, por quem pediu. Exige -Dorg.lwjgl.util.DebugAllocator=true. */
final class Alocacoes {
    static void grava(Path destino) {
        var soma = new HashMap<String, long[]>();
        MemoryUtil.memReport((bytes, quantas, thread, nome, pilha) -> {
            String dono = "?";
            if (pilha != null) {
                dono = java.util.Arrays.stream(pilha)
                    .filter(e -> !e.getClassName().startsWith("org.lwjgl"))
                    .limit(3)
                    .map(e -> e.getClassName() + "." + e.getMethodName())
                    .collect(Collectors.joining(" < "));
            }
            long[] total = soma.computeIfAbsent(dono, k -> new long[2]);
            total[0] += bytes;
            total[1] += quantas;
        }, Aggregate.GROUP_BY_STACKTRACE, false);
        try {
            Files.write(destino, soma.entrySet().stream()
                .sorted((a, b) -> Long.compare(b.getValue()[0], a.getValue()[0]))
                .map(e -> e.getValue()[0] + " " + e.getValue()[1] + " " + e.getKey()).toList());
            Sonda.marca("alocacoes_mib", soma.values().stream().mapToLong(v -> v[0]).sum() / 1048576.0);
        } catch (IOException x) {
            Sonda.LOG.error("[SONDA] sem relatório do LWJGL", x);
        }
    }
}
