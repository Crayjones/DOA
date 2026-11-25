"""Generate random job sets and save them as JSON files in data/.

Usage:
    python3 generate_data.py                       # default sizes and seeds
    python3 generate_data.py --sizes 5 8 10 --seeds 1 2 3
"""

import argparse
import json
import os
import random


def generate_jobs(n, seed, min_burst=1, max_burst=100):
    """Return a list of n burst times (seconds). Job i has burst jobs[i]."""
    rng = random.Random(seed)
    return [rng.randint(min_burst, max_burst) for _ in range(n)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sizes", type=int, nargs="+", default=[4, 6, 8, 10])
    parser.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3])
    parser.add_argument("--min", type=int, default=1)
    parser.add_argument("--max", type=int, default=100)
    args = parser.parse_args()

    os.makedirs("data", exist_ok=True)
    for n in args.sizes:
        for seed in args.seeds:
            jobs = generate_jobs(n, seed, args.min, args.max)
            path = f"data/jobs_n{n}_seed{seed}.json"
            with open(path, "w") as f:
                json.dump({"n": n, "seed": seed, "jobs": jobs}, f)
            print(f"wrote {path}")
