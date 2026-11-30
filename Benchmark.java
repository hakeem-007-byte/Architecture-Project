import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;

/** HotSpot-JIT implementations matched to python_benchmark.py. */
public class Benchmark {
    private static final int RUNS = Integer.parseInt(System.getProperty("runs", "30"));
    private static final Path OUT = Path.of(System.getProperty("out", "results/java_raw.csv"));

    @FunctionalInterface interface Kernel { long run(); }

    private static long matrix(int n, int[][] a, int[][] b) {
        int[][] c = new int[n][n];
        for (int i = 0; i < n; i++)
            for (int k = 0; k < n; k++) {
                int aik = a[i][k];
                for (int j = 0; j < n; j++) c[i][j] += aik * b[k][j];
            }
        long sum = 0;
        for (int[] row : c) for (int value : row) sum += value;
        return sum;
    }

    private static long primes(int limit) {
        long count = limit >= 2 ? 1 : 0;
        for (int candidate = 3; candidate <= limit; candidate += 2) {
            boolean prime = true;
            for (int divisor = 3; (long) divisor * divisor <= candidate; divisor += 2) {
                if (candidate % divisor == 0) { prime = false; break; }
            }
            if (prime) count++;
        }
        return count;
    }

    private static long arraySum(int[] values, int repetitions) {
        long total = 0;
        for (int r = 0; r < repetitions; r++)
            for (int value : values) total += value;
        return total;
    }

    private static void record(BufferedWriter writer, String task, int size, Kernel kernel) throws IOException {
        for (int run = 0; run < RUNS; run++) {
            long start = System.nanoTime();
            long checksum = kernel.run();
            double seconds = (System.nanoTime() - start) / 1_000_000_000.0;
            writer.write(String.format(java.util.Locale.ROOT, "Java,%s,%d,%d,%.9f,%d%n", task, size, run, seconds, checksum));
            System.out.printf(java.util.Locale.ROOT, "Java,%s,%d,%d,%.6f,%d%n", task, size, run, seconds, checksum);
        }
    }

    public static void main(String[] args) throws Exception {
        Files.createDirectories(OUT.toAbsolutePath().getParent());
        try (BufferedWriter writer = Files.newBufferedWriter(OUT, StandardOpenOption.CREATE, StandardOpenOption.TRUNCATE_EXISTING)) {
            writer.write("language,task,size,run,seconds,checksum\n");
            for (int n : new int[]{100, 200, 300}) {
                int[][] a = new int[n][n], b = new int[n][n];
                for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) {
                    a[i][j] = (i + j) % 10;
                    b[i][j] = (2 * i + j) % 10;
                }
                record(writer, "matrix", n, () -> matrix(n, a, b));
            }
            for (int limit : new int[]{10_000, 100_000, 1_000_000})
                record(writer, "prime", limit, () -> primes(limit));
            for (int n : new int[]{100_000, 1_000_000, 10_000_000}) {
                int[] values = new int[n];
                for (int i = 0; i < n; i++) values[i] = (31 * i) % 251;
                int repetitions = 50_000_000 / n;
                record(writer, "array", n, () -> arraySum(values, repetitions));
            }
        }
        System.out.println("Wrote raw timings to " + OUT.toAbsolutePath());
    }
}
