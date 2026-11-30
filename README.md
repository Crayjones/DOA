# CPU Job Scheduling

Comparing brute force, Shortest Job First (greedy), and a genetic algorithm
for ordering CPU jobs on one processor. CSC 2400, Design of Algorithms.

## Project overview

**Problem.** A single processor has a set of jobs to run. Each job has a
known **burst time**: how many seconds it needs the CPU. The jobs can run in
any order, one at a time. The question is which order to run them in.

- **Input:** a list of burst times, e.g. `[8, 2, 5]`. Job `i` takes `jobs[i]` seconds.
- **Output:** the order to run the jobs in, as a list of job indices, e.g. `[1, 2, 0]`.
- **Valid solution:** every job appears exactly once.
- **Optimal solution:** the order with the **lowest average waiting time**,
  where a job's waiting time is how long it waits before it starts.

For `[8, 2, 5]`, running the jobs in the given order makes them wait 0, 8,
and 10 seconds (average 6). Running them shortest first, `[1, 2, 0]`, makes
them wait 0, 2, and 7 seconds (average 3), which is optimal.

**Assumptions.** All jobs arrive at time 0, their burst times are known in
advance, and each job runs to completion without interruption. Context
switching and other overhead are ignored.

**Research question.** As the number of jobs grows, how do the three
algorithms compare in the time needed to find a schedule, and how often does
the genetic algorithm find a schedule as good as the optimal one? See
[`docs/proposal.md`](docs/proposal.md).

## Team

| Member | Responsibilities |
|--------|------------------|
| Kenny | Brute force algorithm |
| Rolan | Genetic algorithm |
| Cameron | SJF (greedy) algorithm |

Everyone contributed to the results analysis and the presentation.

## Algorithms

### 1. Brute force (Kenny): `algorithms/brute_force.py`

Every schedule is a permutation of the job indices. Brute force uses itertools.permutations(range(n)) to try all n! orders. It adds up how long every job waits before it begins (`total_wait`, O(n)). Then, it compares the total wait instead of the average wait, which is equivalent to average wait times. The order with the lowest total is chosen, and since it checks every order, it always finds the optimal order.
This takes O(n*n!) time, so the benchmark is limited up to 10 jobs (10! = 3,628,800 orders)




### 2. Genetic algorithm (Rolan): `algorithms/genetic.py`

**Representation.** One candidate schedule is stored as *random keys*: a
number between 0 and 1 for each job. The schedule runs the jobs in
increasing order of their key, so the job with the smallest key goes first.
Because the genome is just a list of numbers, it can be crossed over and
mutated, and any list of keys decodes to a valid schedule, so no repair step
is ever needed. Fitness is the schedule's total waiting time, which is the
average waiting time multiplied by n, so lower is better.

**How it breeds new schedules.** Each generation keeps the 2 best
chromosomes unchanged (elitism), then fills the rest of the population with
children. A parent is chosen by tournament selection: pick `TOURNAMENT_SIZE`
(3) chromosomes at random and keep the fittest. Two parents are combined by
uniform crossover, where each of the child's keys is copied from one parent
or the other at random. With probability 0.3 the child is then mutated by
adding a small random amount (standard deviation 0.15) to 5% of its keys,
which moves those jobs to a different place in the schedule. Since
crossover and mutation only change key values, every individual still
decodes to a permutation of the job indices.

**Parameters and stopping.** A population of `POPULATION_SIZE` = 40 runs for
`GENERATIONS` = 300 generations, then the best schedule found is returned;
the cost per generation is dominated by sorting the keys, O(population × n
log n). All randomness comes from `random.Random(seed)`, so the same seed on
the same jobs always gives the same schedule. The algorithm never checks
whether a schedule is optimal, and it does not know that shortest-first is
best, so it may return a suboptimal order: how close it gets is measured by
the benchmark.

### 3. Shortest Job First, greedy (Cameron): `algorithms/sjf.py`

**Rule:** always run the shortest remaining job next.

This is a greedy algorithm: at each step it makes the choice that looks best
right now (the shortest job) and never reconsiders it. Repeatedly picking the
shortest remaining job is the same as sorting the jobs by burst time, so SJF
sorts the job indices by burst time and returns them in that order.

**Why it is optimal.** A job's burst time is added to the waiting time of
every job that runs after it, so long jobs should go last. If a longer job
ever runs directly before a shorter one, swapping them lowers the shorter
job's wait by more than it raises the longer one's, so the average wait goes
down. The only order that cannot be improved this way is shortest first.
This holds under our assumptions (all jobs arrive together and none is
interrupted).

**Implementation.** We sort with our own merge sort, not Python's built-in
`sorted()`, so SJF's runtime measures our own Python code. (The genetic
algorithm does use `sorted()`, which runs in C, to turn keys into an order;
see [Limitations](#limitations).) `merge_sort` splits the list of job indices in half,
sorts each half, and `merge` combines the two sorted halves by repeatedly
taking the index with the shorter burst time. Ties keep their original order.

**Time complexity:** O(n log n), from the merge sort.

## Example run

`main.py` runs algorithms on job files and prints each result:

```bash
python3 generate_data.py --sizes 8 --seeds 1
python3 main.py all data/jobs_n8_seed1.json
```

The job file `data/jobs_n8_seed1.json`:

```json
{"n": 8, "seed": 1, "jobs": [18, 73, 98, 9, 33, 16, 64, 98]}
```

Output:

```text
data/jobs_n8_seed1.json (8 jobs)
  brute_force  avg wait    102.125   time 0.012358s
  sjf          avg wait    102.125   time 0.000008s
  genetic      avg wait    102.125   time 0.053716s
```

All three return the order `[3, 5, 0, 4, 6, 1, 2, 7]`: the 9-second job
first, then 16, 18, 33, 64, 73, 98, 98. They agree on the schedule, but
brute force took about 1,500 times longer than SJF, and the genetic algorithm
about 6,700 times longer. Times vary from run to run.

## Experimental results

Run on Python 3.9.6, macOS, Apple Silicon (arm64), on 2026-11-29. Every
number below comes from `results/raw_data/summary.csv`. Runtimes are medians
over 5 datasets per size; quality figures for the genetic algorithm cover
50 runs per size (5 datasets × 10 seeds).

### Runtime

![Runtime vs. number of jobs](results/graphs/runtime.png)

| Jobs | Brute force | SJF | Genetic |
|-----:|------------:|----:|--------:|
| 8    | 0.013 s | 0.000004 s | 0.054 s |
| 10   | 1.34 s  | 0.000005 s | 0.057 s |
| 100  | not run | 0.00008 s  | 0.19 s  |
| 500  | not run | 0.0005 s   | 0.90 s  |

(Uniform data. Real jobs took the same time within 12%.)

- **Brute force** got about 107 times slower going from 8 to 10 jobs. Its
  O(n × n!) cost predicts 112 times, so this matches factorial growth. At
  this rate, 13 jobs would take about 50 minutes per dataset, so we stopped
  at 10.
- **SJF** about doubled from 250 to 500 jobs, as expected for an
  O(n log n) sort. It was the fastest algorithm at every size.
- **The genetic algorithm** always does the same amount of work (11,440
  schedule evaluations), so its runtime is nearly flat for small inputs. That
  made it slower than brute force below about 9 jobs.

### Solution quality

![Distance from optimal](results/graphs/error.png)

![How often the genetic algorithm found the optimum](results/graphs/genetic_success.png)

Brute force and SJF found the optimal schedule in every run. Brute force
agreed with SJF on all 60 datasets of 10 jobs or fewer.

| Jobs | Genetic found the optimum (uniform / real) | Mean % above optimal (uniform / real) |
|-----:|:-------------:|:-------------:|
| 3–10 | 100% / 100% | 0% / 0% |
| 25   | 94% / 88%   | 0.002% / 0.05% |
| 50   | 2% / 6%     | 0.01% / 0.01% |
| 100  | 0% / 0%     | 0.19% / 0.22% |
| 250  | 0% / 0%     | 1.15% / 4.47% |
| 500  | 0% / 0%     | 3.46% / 15.2% |

The worst single genetic run at 500 jobs was 4.2% above optimal on uniform
data and 20.1% on real jobs. At 50 jobs the genetic algorithm rarely found the
exact optimum, but it came within about 0.01%.

### Was the hypothesis supported?

Yes, on every point. Brute force was always optimal but became impractical
after about 10 jobs. SJF matched brute force's optimal wait and stayed fast
(0.5 ms for 500 jobs). The genetic algorithm found the optimum every time up
to 10 jobs, and its error grew with the number of jobs.

We did not predict that the genetic algorithm's error would be about 4 times
worse on real jobs at 500 jobs. Real run times are very uneven: in our
500-job real dataset the longest job is 2,820 times the shortest, and the
longest 5% of jobs make up 36% of the total time (uniform: 100 times and
10%). We think this is the cause: one long job placed too early makes every
job after it wait. We measured the gap but did not run a separate experiment
to prove the cause.

### Limitations

- SJF is only optimal under our assumptions: all jobs arrive at time 0, run
  times are known, and no job is interrupted.
- Brute force was only run up to 10 jobs. Above that, the optimum comes from
  SJF, which is proven optimal and matched brute force on every smaller
  dataset.
- The genetic algorithm's settings (40 schedules, 300 generations) were fixed
  and not tuned, and it uses Python's built-in `sorted()` (written in C),
  which makes its runtime a little better than pure Python would be.
- The real jobs come from a 1998–2000 supercomputer batch log, not a desktop
  computer.
- Runtimes were measured in Python on one machine. Different hardware gives
  different seconds but the same trends.

### Reproducing

The experiment is run with:

```bash
python3 benchmark.py     # writes results/raw_data/benchmarks.csv
python3 visualize.py     # writes results/graphs/*.png
```

- Raw results: [`results/raw_data/benchmarks.csv`](results/raw_data/)
- Summary table: [`results/raw_data/summary.csv`](results/raw_data/)
- Graphs: [`results/graphs/`](results/graphs/)
- How the experiment works: see [Benchmarking](#benchmarking)

## Building and running

Python 3 (tested with 3.9). Nothing needs compiling. Run every command from
the repository's root folder.

```bash
pip install -r requirements.txt            # matplotlib, only needed for the graphs
python3 -m unittest discover -s tests -v   # check all algorithms
python3 benchmark.py                       # run the experiment
python3 visualize.py                       # make the graphs
```

To try one algorithm on one job set, see [Example run](#example-run) and
[Running](#running).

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

## References

Full citations, with what each source was used for, are in
[`docs/references.md`](docs/references.md):

- Arpaci-Dusseau & Arpaci-Dusseau, *Operating Systems: Three Easy Pieces*,
  "Scheduling: Introduction" (why SJF is optimal under our assumptions)
- Morin, *Open Data Structures*, Merge-Sort (the sort used by SJF)
- Li, Hsu & Chang (2014), genetic algorithm for single-machine scheduling
- Feitelson, Tsafrir & Krakov (2014), the Parallel Workloads Archive (real job data)

All algorithm code is our own. The only third-party package is Matplotlib,
used for the graphs.

## Generative AI statement

We used **Claude (Anthropic)**, through Claude Code, as a coding and writing
assistant. It helped with:

- **Project infrastructure:** the data scripts (`generate_data.py`,
  `pwa_data.py`), the runner (`main.py`), the benchmark (`benchmark.py`), and
  the graph script (`visualize.py`).
- **Tests:** the shared test data and test files in `tests/`.
- **SJF:** writing and explaining the merge sort in `algorithms/sjf.py`,
  which Cameron reviewed and revised.
- **Brute Force:** drafting the code, which Kenny used to test and can explain
- **Genetic algorithm:** Rolan used to test his `genetic.py`
- **Documentation:** drafting and editing this README and
  `docs/references.md`, and checking that the sources are freely available.


We reviewed, tested, and can explain all of the code in this repository.
