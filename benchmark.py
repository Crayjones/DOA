"""Run every algorithm on the same datasets and save the results to a CSV.

Usage:
    python3 benchmark.py                      # full experiment
    python3 benchmark.py --sizes 3 5 8        # only some job counts
    python3 benchmark.py --algorithms sjf     # only some algorithms

Steps:
1. Build the datasets and save them in datasets/ (same seeds = same jobs):
   - uniform: random burst times from 1 to 100 seconds
   - real:    run times from a Parallel Workloads Archive log
2. Run each algorithm on every dataset, timing only the algorithm call.
   - Fast runs are repeated and the median time is kept.
   - The genetic algorithm is run several times (trials), one seed per trial.
   - Brute force is skipped above --max-brute jobs and recorded as skipped.
3. Compare each schedule with the optimal average wait and save one row per
   run to results/raw_data/benchmarks.csv.
"""

import argparse
import csv
import json
import math
import os
import platform
import statistics
import sys
import time
from datetime import datetime

from generate_data import generate_jobs
from main import ALGORITHMS, MAX_BRUTE_FORCE_N, average_wait
import pwa_data

SIZES = [3, 5, 7, 8, 9, 10, 25, 50, 100, 250, 500]
SEEDS = [1, 2, 3, 4, 5]
GENETIC_TRIALS = 10
REAL_LOG = "SDSC-SP2-1998-4.2-cln"
REAL_SLICE_GAP = 1000  # real dataset with seed s starts at job s * 1000

# A run faster than this is repeated, and the median time is kept, because a
# single very short timing is mostly noise.
MIN_RELIABLE_TIME = 0.01  # seconds
MAX_REPEATS = 25

DATASET_DIR = "datasets"
RESULTS_FILE = "results/raw_data/benchmarks.csv"
ENVIRONMENT_FILE = "results/raw_data/environment.txt"

FIELDS = [
    "algorithm", "dataset_id", "distribution", "n", "dataset_seed",
    "trial", "algorithm_seed", "status", "runtime_sec", "timing_runs",
    "avg_wait", "optimal_wait", "error_pct", "optimal_found",
    "valid_schedule", "evaluations",
]


# ------------------------------------------------------------- datasets

def build_datasets(sizes, seeds, use_real):
    """Make every dataset, save it in datasets/, and return them as dicts."""
    datasets = []
    for n in sizes:
        for seed in seeds:
            datasets.append({"distribution": "uniform", "n": n, "seed": seed,
                             "jobs": generate_jobs(n, seed)})

    if use_real:
        run_times = pwa_data.read_run_times(pwa_data.download(REAL_LOG))
        for n in sizes:
            for seed in seeds:
                start = seed * REAL_SLICE_GAP
                datasets.append({"distribution": "real", "n": n, "seed": seed,
                                 "source": REAL_LOG, "offset": start,
                                 "jobs": run_times[start:start + n]})

    for data in datasets:
        data["id"] = f"{data['distribution']}_n{data['n']}_seed{data['seed']}"
        folder = os.path.join(DATASET_DIR, data["distribution"])
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, data["id"] + ".json"), "w") as f:
            json.dump(data, f)
    return datasets


# ------------------------------------------------------------ measuring

def optimal_wait(jobs):
    """Best possible average wait: shortest job first (see docs/references.md)."""
    return average_wait(jobs, sorted(range(len(jobs)), key=lambda i: jobs[i]))


def timed_run(algorithm, jobs, **kwargs):
    """Run the algorithm and return (schedule, median runtime, number of runs).

    Only the algorithm call is timed. If one run takes less than
    MIN_RELIABLE_TIME, it is repeated (up to MAX_REPEATS times in total).
    """
    times = []
    while True:
        start = time.perf_counter()
        order = algorithm(jobs, **kwargs)
        times.append(time.perf_counter() - start)
        if times[0] >= MIN_RELIABLE_TIME or len(times) >= MAX_REPEATS:
            return order, statistics.median(times), len(times)


def evaluations(name, n):
    """Number of complete schedules the algorithm checks, when it is known.

    Brute force always checks every order, so it is n!. The others are left
    blank: SJF checks no candidate schedules, and the genetic algorithm's
    count depends on its settings.
    """
    return math.factorial(n) if name == "brute_force" else ""


def run_one(name, data, trial="", seed=None):
    """Run one algorithm on one dataset and return a CSV row."""
    jobs = data["jobs"]
    row = {"algorithm": name, "dataset_id": data["id"],
           "distribution": data["distribution"], "n": len(jobs),
           "dataset_seed": data["seed"], "trial": trial,
           "algorithm_seed": "" if seed is None else seed,
           "optimal_wait": optimal_wait(jobs)}

    kwargs = {} if seed is None else {"seed": seed}
    try:
        order, runtime, runs = timed_run(ALGORITHMS[name], jobs, **kwargs)
    except NotImplementedError:
        row["status"] = "not_implemented"
        return row

    valid = sorted(order) == list(range(len(jobs)))
    row.update(status="ok" if valid else "invalid", runtime_sec=runtime,
               timing_runs=runs, valid_schedule=valid,
               evaluations=evaluations(name, len(jobs)))
    if valid:
        wait = average_wait(jobs, order)
        optimal = row["optimal_wait"]
        error = 0 if optimal == 0 else (wait - optimal) / optimal * 100
        row.update(avg_wait=wait, error_pct=error,
                   optimal_found=math.isclose(wait, optimal))
    return row


def save_environment(args):
    """Record the computer and settings, so the experiment can be repeated."""
    with open(ENVIRONMENT_FILE, "w") as f:
        f.write(f"date: {datetime.now():%Y-%m-%d %H:%M}\n")
        f.write(f"python: {sys.version.split()[0]}\n")
        f.write(f"os: {platform.platform()}\n")
        f.write(f"machine: {platform.machine()} {platform.processor()}\n")
        f.write(f"cpu_count: {os.cpu_count()}\n")
        f.write(f"command: {' '.join(sys.argv)}\n")
        f.write(f"sizes: {args.sizes}\nseeds: {args.seeds}\n")
        f.write(f"genetic_trials: {args.trials}\n")
        f.write(f"max_brute_force_n: {args.max_brute}\n")
        f.write(f"real_log: {REAL_LOG if not args.no_real else 'not used'}\n")


# ----------------------------------------------------------------- main

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sizes", type=int, nargs="+", default=SIZES)
    parser.add_argument("--seeds", type=int, nargs="+", default=SEEDS)
    parser.add_argument("--trials", type=int, default=GENETIC_TRIALS,
                        help="genetic algorithm runs per dataset")
    parser.add_argument("--max-brute", type=int, default=MAX_BRUTE_FORCE_N,
                        help="skip brute force above this many jobs")
    parser.add_argument("--algorithms", nargs="+", choices=list(ALGORITHMS),
                        default=list(ALGORITHMS))
    parser.add_argument("--no-real", action="store_true",
                        help="skip the real (Parallel Workloads Archive) data")
    parser.add_argument("--out", default=RESULTS_FILE)
    args = parser.parse_args()

    datasets = build_datasets(args.sizes, args.seeds, not args.no_real)
    print(f"{len(datasets)} datasets saved in {DATASET_DIR}/")

    rows = []
    for data in datasets:
        print(f"\n{data['id']}")
        for name in args.algorithms:
            if name == "brute_force" and data["n"] > args.max_brute:
                rows.append({"algorithm": name, "dataset_id": data["id"],
                             "distribution": data["distribution"],
                             "n": data["n"], "dataset_seed": data["seed"],
                             "status": "skipped_too_large"})
                print(f"  {name:12} skipped (more than {args.max_brute} jobs)")
                continue

            if name == "genetic":
                runs = [run_one(name, data, trial=t, seed=t)
                        for t in range(1, args.trials + 1)]
            else:
                runs = [run_one(name, data)]
            rows.extend(runs)

            ok = [r for r in runs if r["status"] == "ok"]
            if not ok:
                print(f"  {name:12} {runs[0]['status']}")
                continue
            mean_time = statistics.mean(r["runtime_sec"] for r in ok)
            mean_error = statistics.mean(r["error_pct"] for r in ok)
            found = sum(r["optimal_found"] for r in ok)
            print(f"  {name:12} time {mean_time:.6f}s   error {mean_error:6.2f}%"
                  f"   optimal {found}/{len(ok)}")

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    save_environment(args)
    print(f"\nsaved {len(rows)} rows to {args.out} and {ENVIRONMENT_FILE}")
