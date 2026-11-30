"""Pure-CPython implementations of the three benchmark kernels."""
from __future__ import annotations

import csv
import sys
import time
from pathlib import Path

RUNS = int(sys.argv[1]) if len(sys.argv) > 1 else 30
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("results/python_raw.csv")
OUT.parent.mkdir(parents=True, exist_ok=True)


def matrix_case(n: int) -> tuple[object, int]:
    a = [[(i + j) % 10 for j in range(n)] for i in range(n)]
    b = [[(2 * i + j) % 10 for j in range(n)] for i in range(n)]

    def compute() -> int:
        c = [[0] * n for _ in range(n)]
        for i in range(n):
            for k in range(n):
                aik = a[i][k]
                for j in range(n):
                    c[i][j] += aik * b[k][j]
        checksum = 0
        for row in c:
            for value in row:
                checksum += value
        return checksum

    return compute, 3000 * n**3  # only a label-independent workload descriptor


def prime_case(limit: int) -> tuple[object, int]:
    def compute() -> int:
        count = 1 if limit >= 2 else 0
        for candidate in range(3, limit + 1, 2):
            divisor = 3
            prime = True
            while divisor * divisor <= candidate:
                if candidate % divisor == 0:
                    prime = False
                    break
                divisor += 2
            if prime:
                count += 1
        return count

    return compute, limit


def array_case(n: int) -> tuple[object, int]:
    values = [(31 * i) % 251 for i in range(n)]
    repetitions = 50_000_000 // n

    def compute() -> int:
        total = 0
        for _ in range(repetitions):
            for value in values:
                total += value
        return total

    return compute, n * repetitions


cases = []
for n in (100, 200, 300):
    cases.append(("matrix", str(n), *matrix_case(n)))
for limit in (10**4, 10**5, 10**6):
    cases.append(("prime", str(limit), *prime_case(limit)))
for n in (10**5, 10**6, 10**7):
    cases.append(("array", str(n), *array_case(n)))

with OUT.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(("language", "task", "size", "run", "seconds", "checksum"))
    for task, size, compute, _work in cases:
        for run in range(RUNS):
            start = time.perf_counter()
            checksum = compute()
            elapsed = time.perf_counter() - start
            writer.writerow(("Python", task, size, run, f"{elapsed:.9f}", checksum))
            print(f"Python,{task},{size},{run},{elapsed:.6f},{checksum}", flush=True)

print(f"Wrote raw timings to {OUT.resolve()}")
