"""Run a scheduling algorithm on job files and print the results.

Usage:
    python3 main.py <algorithm> <data files...>

    python3 main.py sjf data/jobs_n8_seed1.json
    python3 main.py brute_force data/*.json
    python3 main.py all data/*.json --out results.csv

<algorithm> is brute_force, sjf, genetic, or all.

Each algorithm lives in its own file in algorithms/
and is imported here. Every algorithm is a function that takes a list of burst times
(job i takes jobs[i] seconds) and returns a schedule: a list of job
indices in the order they run, e.g. [1, 2, 0].
"""

import argparse
import csv
import json
import time

from algorithms.brute_force import brute_force
from algorithms.genetic import genetic
from algorithms.sjf import sjf


def average_wait(jobs, order):
    """Average time each job waits before it starts."""
    if not order:
        return 0
    clock = 0
    total_wait = 0
    for i in order:
        total_wait += clock
        clock += jobs[i]
    return total_wait / len(order)


ALGORITHMS = {
    "brute_force": brute_force,
    "sjf": sjf,
    "genetic": genetic,
}

# Brute force checks n! orders, so skip it on bigger inputs.
MAX_BRUTE_FORCE_N = 10


# ---------------------------------------------------------------------- main

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("algorithm", choices=[*ALGORITHMS, "all"],
                        help="which algorithm to run")
    parser.add_argument("files", nargs="+", help="job files in data/")
    parser.add_argument("--out", help="optional CSV file to save results")
    args = parser.parse_args()

    if args.algorithm == "all":
        chosen = ALGORITHMS
    else:
        chosen = {args.algorithm: ALGORITHMS[args.algorithm]}

    rows = []
    for path in args.files:
        with open(path) as f:
            jobs = json.load(f)["jobs"]
        print(f"\n{path} ({len(jobs)} jobs)")

        for name, algorithm in chosen.items():
            if name == "brute_force" and len(jobs) > MAX_BRUTE_FORCE_N:
                print(f"  {name:12} skipped (too many jobs)")
                continue
            try:
                start = time.perf_counter()
                order = algorithm(jobs)
                runtime = time.perf_counter() - start
            except NotImplementedError:
                print(f"  {name:12} not implemented yet")
                continue

            if sorted(order) != list(range(len(jobs))):
                print(f"  {name:12} INVALID schedule: {order}")
                continue
            wait = average_wait(jobs, order)
            print(f"  {name:12} avg wait {wait:10.3f}   time {runtime:.6f}s")
            rows.append({"file": path, "n": len(jobs), "algorithm": name,
                         "avg_wait": wait, "runtime_sec": runtime})

    if args.out and rows:
        with open(args.out, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        print(f"\nsaved {args.out}")
