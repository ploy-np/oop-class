# Case study: the same jobs run sequentially, in a thread pool and in a process pool.
#   I/O job: wait 0.2 s (like a web request).   CPU job: count primes in a block of numbers.
# python case_study.py              prints the table
# python case_study.py out.json     also saves when each job ran, for the timeline demo
import json
import os
import sys
import threading
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

WORKERS = 8


def io_job(i):
    time.sleep(0.2)
    return i


def count_primes(lo, hi):
    count = 0
    for n in range(max(lo, 2), hi):
        if all(n % d for d in range(2, int(n ** 0.5) + 1)):
            count += 1
    return count


def cpu_job(i):
    return count_primes(i * 100_000, (i + 1) * 100_000)


def timed(job, i):
    """Run one job and note when it ran and on which worker (thread or process)."""
    start = time.perf_counter()
    result = job(i)
    worker = f"{os.getpid()}-{threading.current_thread().name}"
    return result, start, time.perf_counter(), worker


def run(job, n, mode):
    t0 = time.perf_counter()
    if mode == "sequential":
        rows = [timed(job, i) for i in range(n)]
    else:
        Pool = ThreadPoolExecutor if mode == "threads" else ProcessPoolExecutor
        with Pool(max_workers=WORKERS) as pool:
            rows = list(pool.map(timed, [job] * n, range(n)))
    total = time.perf_counter() - t0
    lanes = {}
    bars = [[lanes.setdefault(w, len(lanes)), round(s - t0, 4), round(e - t0, 4)] for _, s, e, w in rows]
    return [r[0] for r in rows], total, bars


if __name__ == "__main__":
    print(f"{os.cpu_count()} CPU cores, {WORKERS} workers per pool\n")
    print(f"{'':26}{'sequential':>12}{'threads':>10}{'processes':>11}")
    saved = {}
    for name, job, n in [("I/O: 16 × wait 0.2 s", io_job, 16), ("CPU: 8 × count primes", cpu_job, 8)]:
        times, answers = [], set()
        for mode in ("sequential", "threads", "processes"):
            results, total, bars = run(job, n, mode)
            answers.add(sum(results))
            times.append(total)
            saved[f"{job.__name__}/{mode}"] = {"total": round(total, 4), "bars": bars}
        assert len(answers) == 1                         # same answer, whatever the mode
        print(f"{name:26}" + "".join(f"{t:>{w}.2f} s" for t, w in zip(times, (10, 8, 9))))
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w") as f:
            json.dump(saved, f)
