"""Shared test data and checks.

Every test file imports from here, so all three algorithms are tested on
exactly the same job sets. The random sets use fixed seeds, so they are
the same on every run and on everyone's computer.
"""

from generate_data import generate_jobs

# ---------------------------------------------------------------- data

# Hand-checked cases: (jobs, optimal average wait). Same as the README table.
HAND_CASES = [
    ([], 0),
    ([5], 0),
    ([8, 2, 5], 3),
    ([1, 2, 3, 4, 5], 4),          # already sorted
    ([5, 4, 3, 2, 1], 4),          # reverse sorted
    ([5, 5, 5, 5], 7.5),           # all ties
    ([1, 1, 2, 2], 1.75),          # duplicates
    ([1, 1, 1000], 1),             # one very long job
]

SEEDS = [1, 2, 3, 4, 5]

# Small enough for brute force (8 jobs = 40,320 orders).
SMALL_SIZES = [2, 3, 4, 5, 6, 7, 8]
# Too big for brute force; used to check SJF and genetic give valid schedules.
LARGE_SIZES = [25, 100]

SMALL_SETS = (
    [generate_jobs(n, seed) for n in SMALL_SIZES for seed in SEEDS]
    # Burst times 1-3 only, so there are lots of ties.
    + [generate_jobs(n, seed, 1, 3) for n in SMALL_SIZES for seed in SEEDS]
)
LARGE_SETS = [generate_jobs(n, seed) for n in LARGE_SIZES for seed in SEEDS]


# ------------------------------------------------------------- helpers

def average_wait(jobs, order):
    """Average time each job waits before it starts."""
    clock = total = 0
    for i in order:
        total += clock
        clock += jobs[i]
    return total / len(order) if order else 0


def optimal_wait(jobs):
    """Best possible average wait: run jobs shortest first.

    Worked out here on its own, not by calling sjf.py, so the tests do not
    depend on the code they are testing.
    """
    clock = total = 0
    for burst in sorted(jobs):
        total += clock
        clock += burst
    return total / len(jobs) if jobs else 0


def is_valid(jobs, order):
    """True if order runs every job exactly once."""
    return sorted(order) == list(range(len(jobs)))


# -------------------------------------------------------------- checks

class CommonChecks:
    """Checks every algorithm must pass.

    A test file mixes this into a unittest.TestCase and sets
    `algorithm = staticmethod(the_function)`. Tests are skipped, not failed,
    while the algorithm still raises NotImplementedError.
    """

    algorithm = None
    test_large = True  # brute force sets this to False

    def setUp(self):
        try:
            self.algorithm([2, 1])
        except NotImplementedError:
            self.skipTest("not implemented yet")

    def test_valid_on_hand_cases(self):
        for jobs, _ in HAND_CASES:
            with self.subTest(jobs=jobs):
                order = self.algorithm(jobs)
                self.assertTrue(is_valid(jobs, order), f"invalid: {order}")

    def test_valid_on_small_sets(self):
        for jobs in SMALL_SETS:
            with self.subTest(jobs=jobs):
                order = self.algorithm(jobs)
                self.assertTrue(is_valid(jobs, order), f"invalid: {order}")

    def test_valid_on_large_sets(self):
        if not self.test_large:
            self.skipTest("too many jobs for this algorithm")
        for jobs in LARGE_SETS:
            with self.subTest(n=len(jobs)):
                order = self.algorithm(jobs)
                self.assertTrue(is_valid(jobs, order), "invalid schedule")

    def test_does_not_change_input(self):
        jobs = [8, 2, 5, 2]
        self.algorithm(jobs)
        self.assertEqual(jobs, [8, 2, 5, 2])

    def test_returns_indices_not_burst_times(self):
        # Burst times here are not valid indices, so returning them fails.
        jobs = [30, 10, 20]
        self.assertEqual(sorted(self.algorithm(jobs)), [0, 1, 2])


class OptimalChecks:
    """Extra checks for algorithms that must always find the best order."""

    def test_optimal_on_hand_cases(self):
        for jobs, expected in HAND_CASES:
            with self.subTest(jobs=jobs):
                order = self.algorithm(jobs)
                self.assertAlmostEqual(average_wait(jobs, order), expected)

    def test_optimal_on_small_sets(self):
        for jobs in SMALL_SETS:
            with self.subTest(jobs=jobs):
                order = self.algorithm(jobs)
                self.assertAlmostEqual(average_wait(jobs, order),
                                       optimal_wait(jobs))
