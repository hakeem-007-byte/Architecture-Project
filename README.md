# Python vs Java CPU benchmark

This folder contains the benchmark programs and scripts for the three workloads in the draft: naive matrix multiplication, trial-division prime counting, and sequential array summation. They use deterministic inputs, exclude input setup from the timed section, run each configuration repeatedly, and record a checksum with every measurement.

## Run it

Install a JDK (so both `java` and `javac` are on `PATH`) and Python 3. Then open PowerShell in this folder and run:

```powershell
./run_all.ps1
```

By default, each of the nine configurations runs 30 times in each language. To use a smaller run count while checking that the setup works, pass a number, for example `./run_all.ps1 -Runs 2`. Those short runs are only for checking the setup; use 30 or more for measurements.

The script prints the detected Python and Java versions and then writes:

- `results/python_raw.csv` and `results/java_raw.csv`: every run's elapsed seconds and checksum.
- `results/summary.csv`: cold time, steady-state run, steady-state median, and Python/Java ratio for each configuration. The script stops if the checksums differ.

You can rerun the analysis without rerunning the programs with `python analyze_results.py`.

## Workloads and interpretation

- **Matrix:** triple-loop multiplication at n = 100, 200, and 300. Matrices are created before timing; result construction and checksum calculation are timed.
- **Primes:** count primes through 10^4, 10^5, and 10^6 by testing odd divisors up to the square root.
- **Array:** sum arrays of 10^5, 10^6, and 10^7 deterministic integer values, performing exactly 50 million additions at each size. Array creation is outside the timed section.
- The Python implementation uses built-in CPython integer operations and no NumPy. The Java implementation uses `int` values and `long` accumulators under the default JVM settings.
- Run 0 is the first timed invocation in each program. Java configurations are run sequentially in one JVM, so only the first configuration starts with a cold JVM; the later configurations inherit JIT warm-up.
- The analysis calls steady state the first run starting a five-run window where every time is within 10% of the median of the final ten runs. If no such window exists, it uses the final ten runs and labels steady state as not reached. The reported steady median and spread are calculated from the steady-state suffix (or final ten runs when not reached).

Record the CPU model, core count, memory, OS version, power mode, and whether other programs were active. For a fair paper, document the actual command, Python/Java versions, machine details, and any deviations from this protocol. Timing results vary by machine and system load.
