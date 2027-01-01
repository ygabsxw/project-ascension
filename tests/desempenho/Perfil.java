import java.nio.file.Path;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.regex.Pattern;
import jdk.jfr.consumer.RecordedFrame;
import jdk.jfr.consumer.RecordingFile;

/**
 * Resume uma gravação do JFR: java Perfil.java arquivo.jfr "thread" "regex que a pilha precisa ter" [linhas]
 * Total = amostras em que o método aparece na pilha. Próprio = amostras em que ele está no topo.
 */
public class Perfil {
    static String nome(RecordedFrame f) {
        return f.getMethod().getType().getName() + "." + f.getMethod().getName();
    }

    static void mostra(String titulo, Map<String, Integer> m, int n, int total) {
        System.out.println("\n== " + titulo);
        m.entrySet().stream().sorted((a, b) -> b.getValue() - a.getValue()).limit(n)
            .forEach(e -> System.out.printf("%6d %5.1f%% %s%n", e.getValue(), 100.0 * e.getValue() / total, e.getKey()));
    }

    public static void main(String[] a) throws Exception {
        Pattern filtro = Pattern.compile(a[2]);
        int n = a.length > 3 ? Integer.parseInt(a[3]) : 40;
        Map<String, Integer> proprio = new HashMap<>(), inclusivo = new HashMap<>();
        int total = 0;
        try (RecordingFile r = new RecordingFile(Path.of(a[0]))) {
            while (r.hasMoreEvents()) {
                var e = r.readEvent();
                if (!e.getEventType().getName().equals("jdk.ExecutionSample") || e.getStackTrace() == null) continue;
                var t = e.getThread("sampledThread");
                if (t == null || !String.valueOf(t.getJavaName()).contains(a[1])) continue;
                List<RecordedFrame> p = e.getStackTrace().getFrames();
                if (p.stream().noneMatch(f -> filtro.matcher(nome(f)).find())) continue;
                total++;
                proprio.merge(nome(p.get(0)), 1, Integer::sum);
                var vistos = new HashSet<String>();
                for (var f : p) if (vistos.add(nome(f))) inclusivo.merge(nome(f), 1, Integer::sum);
            }
        }
        System.out.println("amostras: " + total);
        if (total == 0) return;
        mostra("tempo próprio", proprio, n, total);
        int todas = total;
        inclusivo.values().removeIf(v -> v >= todas * 0.995);
        mostra("tempo total (sem o que está em toda pilha)", inclusivo, n * 2, total);
    }
}
