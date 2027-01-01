import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;
import jdk.jfr.consumer.RecordingFile;

/** Soma os pesos das amostras de alocação de uma thread. Não mede retenção nem RSS. */
public class Alocacoes {
    public static void main(String[] args) throws Exception {
        if (args.length < 2) throw new IllegalArgumentException("Alocacoes.java <thread> <arquivo.jfr> [...]");
        for (int i=1; i<args.length; i++) {
            Map<String,Long> bytes = new HashMap<>();
            long total=0, samples=0;
            try (var reader = new RecordingFile(Path.of(args[i]))) {
                while (reader.hasMoreEvents()) {
                    var event = reader.readEvent();
                    if (!event.getEventType().getName().equals("jdk.ObjectAllocationSample")
                            || event.getThread()==null || !args[0].equals(event.getThread().getJavaName())) continue;
                    long weight = event.getLong("weight");
                    bytes.merge(event.getClass("objectClass").getName(), weight, Long::sum);
                    total += weight;
                    samples++;
                }
            }
            System.out.printf("%s · %d amostras · %.1f MiB estimados%n", args[i], samples, total/1048576.0);
            bytes.entrySet().stream().sorted(Map.Entry.<String,Long>comparingByValue().reversed())
                .limit(5).forEach(e -> System.out.printf("  %.1f MiB %s%n", e.getValue()/1048576.0, e.getKey()));
        }
    }
}
