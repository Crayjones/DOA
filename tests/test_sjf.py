"""Tests for Shortest Job First (Cameron)."""

import unittest

from algorithms.sjf import sjf
from tests.common import (CommonChecks, LARGE_SETS, OptimalChecks,
                          average_wait, optimal_wait)


class TestSJF(CommonChecks, OptimalChecks, unittest.TestCase):
    algorithm = staticmethod(sjf)

    def test_example_order(self):
        self.assertEqual(sjf([8, 2, 5]), [1, 2, 0])

    def test_optimal_on_large_sets(self):
        for jobs in LARGE_SETS:
            with self.subTest(n=len(jobs)):
                self.assertAlmostEqual(average_wait(jobs, sjf(jobs)),
                                       optimal_wait(jobs))


if __name__ == "__main__":
    unittest.main()
