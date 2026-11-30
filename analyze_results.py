"""Summarize raw benchmark CSVs; steady state = first 5-run window within 10% of final-10 median."""
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path

files = [Path(p) for p in sys.argv[1:]] or [Path("results/python_raw.csv"), Path("results/java_raw.csv")]
groups = defaultdict(list)
for path in files:
    if not path.exists():
        raise SystemExit(f"Missing {path}; run python_benchmark.py and Benchmark.java first.")
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            groups[(row["language"], row["task"], int(row["size"]))].append(row)

def summarize(rows):
    rows.sort(key=lambda r: int(r["run"]))
    times = [float(r["seconds"]) for r in rows]
    final_median = statistics.median(times[-10:])
    steady_start = None
    for i in range(max(0, len(times) - 4)):
        if all(abs(x - final_median) <= 0.10 * final_median for x in times[i:i+5]):
            steady_start = i
            break
    steady = times[steady_start:] if steady_start is not None else times[-10:]
    return times[0], steady_start, statistics.median(steady), min(steady), max(steady), rows[0]["checksum"]

summary = []
keys = sorted({(task, size) for _, task, size in groups})
print("task,size,python_cold_s,python_steady_run,python_median_s,java_cold_s,java_steady_run,java_median_s,python_over_java")
for task, size in keys:
    py = summarize(groups[("Python", task, size)])
    ja = summarize(groups[("Java", task, size)])
    if py[5] != ja[5]:
        raise SystemExit(f"Checksum mismatch for {task} size {size}: Python={py[5]} Java={ja[5]}")
    ratio = py[2] / ja[2] if ja[2] else float("inf")
    row = [task, size, py[0], "from run 0" if py[1] == 0 else (py[1] if py[1] is not None else "not reached"), py[2], ja[0], "from run 0" if ja[1] == 0 else (ja[1] if ja[1] is not None else "not reached"), ja[2], ratio]
    summary.append(row)
    print(f"{task},{size},{py[0]:.6f},{row[3]},{py[2]:.6f},{ja[0]:.6f},{row[6]},{ja[2]:.6f},{ratio:.2f}x")

out = Path("results/summary.csv")
out.parent.mkdir(parents=True, exist_ok=True)
with out.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(("task", "size", "python_cold_s", "python_steady_run", "python_steady_median_s", "java_cold_s", "java_steady_run", "java_steady_median_s", "python_over_java_ratio"))
    w.writerows(summary)
print(f"Summary saved to {out.resolve()}")
