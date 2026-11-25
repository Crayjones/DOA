"""Tests for the genetic algorithm (Rolan).

The genetic algorithm may miss the optimal order, so these tests only
check that its schedules are valid, repeatable, and never impossibly good.
How close it gets to optimal is measured by the benchmarks, not here.
"""

import unittest

from algorithms.genetic import genetic
from tests.common import (CommonChecks, LARGE_SETS, SMALL_SETS,
                          average_wait, optimal_wait)


class TestGenetic(CommonChecks, unittest.TestCase):
    algorithm = staticmethod(genetic)

    def test_same_seed_same_result(self):
        for jobs in SMALL_SETS[:10] + LARGE_SETS[:2]:
            with self.subTest(n=len(jobs)):
                self.assertEqual(genetic(jobs, seed=7), genetic(jobs, seed=7))

    def test_never_better_than_optimal(self):
        # Beating the optimum is impossible, so it would mean a bug in the
        # schedule or the wait calculation.
        for jobs in SMALL_SETS:
            with self.subTest(jobs=jobs):
                wait = average_wait(jobs, genetic(jobs))
                self.assertGreaterEqual(wait + 1e-9, optimal_wait(jobs))


if __name__ == "__main__":
    unittest.main()
