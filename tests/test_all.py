"""Compare all three algorithms on the same job sets.

The per-algorithm files test each algorithm on its own; this file checks
that they agree with each other.
"""

import unittest

from algorithms.brute_force import brute_force
from algorithms.genetic import genetic
from algorithms.sjf import sjf
from tests.common import HAND_CASES, SMALL_SETS, average_wait, optimal_wait


def implemented(algorithm):
    try:
        algorithm([2, 1])
        return True
    except NotImplementedError:
        return False


class TestAll(unittest.TestCase):

    def test_hand_table_is_correct(self):
        # Checks the test data itself, so a typo in HAND_CASES is caught.
        for jobs, expected in HAND_CASES:
            with self.subTest(jobs=jobs):
                self.assertAlmostEqual(optimal_wait(jobs), expected)

    @unittest.skipUnless(implemented(brute_force), "brute force not implemented")
    def test_sjf_matches_brute_force(self):
        for jobs in SMALL_SETS:
            with self.subTest(jobs=jobs):
                self.assertAlmostEqual(average_wait(jobs, sjf(jobs)),
                                       average_wait(jobs, brute_force(jobs)))

    @unittest.skipUnless(implemented(genetic), "genetic not implemented")
    def test_genetic_no_better_than_sjf(self):
        for jobs in SMALL_SETS:
            with self.subTest(jobs=jobs):
                self.assertGreaterEqual(
                    average_wait(jobs, genetic(jobs)) + 1e-9,
                    average_wait(jobs, sjf(jobs)))


if __name__ == "__main__":
    unittest.main()
