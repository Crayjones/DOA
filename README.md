# CPU Job Scheduling

**Team:** Kenny, Cameron, and Rolan

We compare three ways to order CPU jobs on one processor so that the
**average waiting time** is as low as possible: brute force, Shortest Job
First (SJF), and a genetic algorithm. See [`docs/proposal.md`](docs/proposal.md).

All jobs arrive at time 0, their run times are known, and they run to
completion without interruption.

## Files

| File | What it does |
|------|--------------|
| `generate_data.py` | Makes random job sets and saves them in `data/` |
| `pwa_data.py` | Downloads a Parallel Workloads Archive log and turns it into job sets in `data/` |
| `main.py` | Quick check: runs algorithms on job files you choose and prints the results |
| `benchmark.py` | Full experiment: runs every algorithm on every dataset and saves the results |
| `visualize.py` | Makes the graphs in `results/graphs/` from the benchmark results |
| `requirements.txt` | Python packages needed for the graphs (`matplotlib`) |
| `datasets/` | The exact job sets used in the experiment (made by `benchmark.py`) |
| `algorithms/brute_force.py` | `brute_force(jobs)` (Kenny) |
| `algorithms/sjf.py` | `sjf(jobs)` (Cameron) |
| `algorithms/genetic.py` | `genetic(jobs, seed=0)` (Rolan) |
| `tests/` | Automated tests. Every algorithm is tested on the same job sets (see [Testing](#testing)) |
| `results/raw_data/` | Benchmark results (CSV) |
| `results/graphs/` | Graphs made from the benchmark results |
| `docs/proposal.md` | Project proposal |
| `docs/references.md` | Sources, dataset, and dependencies |

## Data format

Each file in `data/` is JSON. `jobs` is a list of burst times in seconds, and
job `i` takes `jobs[i]` seconds:

```json
{"n": 3, "seed": 1, "jobs": [8, 2, 5]}
```

## Algorithm format

Each algorithm has its own file in `algorithms/` and is imported into `main.py`. It is a function that:

- **takes** `jobs`, the list of burst times, and
- **returns** the job indices in the order they run.

```python
sjf([8, 2, 5])   # -> [1, 2, 0]
```

### Expected input and output

Use these to check your algorithm. Brute force and SJF must reach the
optimal average wait shown here. The genetic algorithm must always return a
valid schedule (every index exactly once) and should get close to the optimal wait.

| Input `jobs` | Example output (job indices) | Optimal average wait |
|---|---|---:|
| `[]` | `[]` | 0 |
| `[5]` | `[0]` | 0 |
| `[8, 2, 5]` | `[1, 2, 0]` | 3 |
| `[1, 2, 3, 4, 5]` | `[0, 1, 2, 3, 4]` | 4 |
| `[5, 4, 3, 2, 1]` | `[4, 3, 2, 1, 0]` | 4 |
| `[5, 5, 5, 5]` | `[0, 1, 2, 3]` (any order) | 7.5 |
| `[1, 1, 2, 2]` | `[0, 1, 2, 3]` | 1.75 |
| `[1, 1, 1000]` | `[0, 1, 2]` | 1 |

Worked example for `[8, 2, 5]`. The order `[1, 2, 0]` runs the 2s job, then
the 5s job, then the 8s job:

| Runs | Job | Burst | Starts at (= wait) |
|---:|---:|---:|---:|
| 1st | 1 | 2 | 0 |
| 2nd | 2 | 5 | 2 |
| 3rd | 0 | 8 | 7 |

Average wait = (0 + 2 + 7) / 3 = **3**.

Notes:
- Return **indices**, not burst times. Return `[1, 2, 0]`, not `[2, 5, 8]`.
- Don't change the input list. Copy it first if you need to sort it.
- When jobs have the same length, any order among them is correct, so the
  tests check the average wait, not the exact order.

`main.py` times each function, checks that every job is scheduled exactly
once, and computes the average waiting time with `average_wait`.

## Getting data

There are two ways to get job sets. Both save JSON files in `data/` in the
format above, so `main.py` handles them the same way. We use both: generated
data for clean scaling tests, and real data to check that the results hold
on real workloads.

### Option 1: Generate random jobs

```bash
python3 generate_data.py --sizes 4 6 8 10 --seeds 1 2 3
```

- `--sizes`: how many jobs are in each set. Each size gets its own file.
- `--seeds`: makes different random sets of each size. The same seed always
  gives the same jobs, so everyone can test on identical data.
- `--min` / `--max`: the range of job lengths in seconds (default 1–100).

This writes files like `data/jobs_n8_seed1.json`.

### Option 2: Real jobs from the Parallel Workloads Archive

```bash
python3 pwa_data.py --list                                     # see available logs
python3 pwa_data.py SDSC-SP2-1998-4.2-cln --sizes 4 6 8 10     # make job sets
```

`--list` shows all 60 logs on the archive's
[logs page](https://www.cs.huji.ac.il/labs/parallel/workload/logs.html).
The first time you use a log, the script downloads it into `traces/`,
trying these in order until one works:

1. The archive, using Python. The archive often refuses this.
2. The archive, using your system's `curl` command (`curl.exe` on Windows
   10 and later; macOS and most Linux systems already have `curl`).
3. The Wayback Machine's copy of the archive.
4. If all three fail, it prints a direct link. Download the file in your
   browser, save it in `traces/`, and pass its path to the script.

If you already have a log file, pass its path instead of a name. Both `.swf`
and `.swf.gz` files work.

This writes files like `data/pwa_SDSC-SP2-1998-4.2-cln_n8_off0.json`.

- We use only each job's run time (the 4th number on each line) and skip jobs
  with no run time.
- Use `--offset` to take a different slice of the log.
- Prefer logs ending in `-cln`. Those are the archive's cleaned versions.
- `traces/` is not committed, because the logs are large.

## Running

```bash
python3 main.py <algorithm> <data files...>
```

`<algorithm>` is `brute_force`, `sjf`, `genetic`, or `all`.

```bash
python3 main.py sjf data/jobs_n8_seed1.json          # one algorithm, one file
python3 main.py brute_force data/*.json              # one algorithm, every file
python3 main.py all data/*.json                      # compare all three
python3 main.py all data/*.json --out results.csv    # also save a CSV
```

For each file, `main.py` prints the average waiting time and how long the
algorithm took. Brute force is skipped when a job set has more than 10 jobs,
because it would have to check n! orders.

## Benchmarking

```bash
python3 benchmark.py                          # full experiment
python3 benchmark.py --sizes 3 5 8 --no-real  # quick run: a few sizes, generated data only
```

`benchmark.py` runs the whole experiment:

1. **Builds the datasets** and saves them in `datasets/`, so every algorithm
   gets exactly the same jobs:
   - `uniform`: random burst times from 1 to 100 seconds
     (`generate_data.py`, seeds 1–5).
   - `real`: run times from the SDSC-SP2-1998-4.2-cln log. Seed `s` uses
     the jobs starting at position `s × 1000` in the log.
   - Sizes: 3, 5, 7, 8, 9, 10, 25, 50, 100, 250, and 500 jobs.
2. **Times each algorithm**, counting only the algorithm call (not file
   loading or printing). Runs shorter than 0.01 s are repeated up to 25
   times and the median is kept, because one very short timing is mostly noise.
3. **Runs the genetic algorithm 10 times per dataset**, using seeds 1–10.
4. **Skips brute force above 10 jobs** (10! = 3,628,800 orders). Skipped runs
   are still recorded in the CSV with the status `skipped_too_large`.
5. **Compares every schedule with the optimal average wait**, which is found
   by sorting jobs shortest first.

Results are saved to `results/raw_data/benchmarks.csv`, one row per run:

| Column | Meaning |
|--------|---------|
| `algorithm`, `dataset_id`, `distribution`, `n` | What was run, on which dataset |
| `dataset_seed`, `trial`, `algorithm_seed` | Seeds, so any run can be repeated |
| `status` | `ok`, `invalid`, `skipped_too_large`, or `not_implemented` |
| `runtime_sec`, `timing_runs` | Median runtime, and how many runs it is the median of |
| `avg_wait`, `optimal_wait`, `error_pct`, `optimal_found` | Solution quality |
| `valid_schedule` | Every job was scheduled exactly once |
| `evaluations` | Orders checked (n! for brute force; blank for the others) |

The computer, Python version, and settings used are saved in
`results/raw_data/environment.txt`.

## Graphs

```bash
pip install -r requirements.txt    # once; installs matplotlib
python3 visualize.py
```

`visualize.py` reads `results/raw_data/benchmarks.csv` and saves:

| File | Shows |
|------|-------|
| `results/graphs/runtime.png` | Median runtime against the number of jobs (log scales) |
| `results/graphs/error.png` | Mean % above the optimal average wait against the number of jobs |
| `results/graphs/genetic_success.png` | % of genetic runs that found the optimal schedule |
| `results/raw_data/summary.csv` | The numbers behind every point on the graphs |

Each graph has one panel for uniform data and one for real data. Every point
summarizes all datasets of that size: 5 datasets, and for the genetic
algorithm 10 trials on each.

## Testing

```bash
python3 -m unittest discover -s tests -v      # every test
python3 -m unittest tests.test_sjf -v         # one algorithm
```

| File | What it checks |
|------|----------------|
| `tests/common.py` | Shared job sets and checks. Every test file uses these. |
| `tests/test_sjf.py` | SJF: valid and optimal |
| `tests/test_brute_force.py` | Brute force: valid and optimal (small sets only) |
| `tests/test_genetic.py` | Genetic: valid, same seed gives the same result, never beats optimal |
| `tests/test_all.py` | The algorithms agree with each other |

The random job sets use fixed seeds, so every run tests the same jobs.
Tests for an algorithm that still raises `NotImplementedError` are skipped,
not failed.

Requires Python 3. Only the graphs need an extra package (`matplotlib`, see `requirements.txt`).
