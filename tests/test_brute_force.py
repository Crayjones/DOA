"""Tests for brute force (Kenny)."""

import unittest

from algorithms.brute_force import brute_force
from tests.common import CommonChecks, OptimalChecks


class TestBruteForce(CommonChecks, OptimalChecks, unittest.TestCase):
    algorithm = staticmethod(brute_force)
    test_large = False  # n! orders: too slow past about 10 jobs

    def test_example_order(self):
        self.assertEqual(brute_force([8, 2, 5]), [1, 2, 0])


if __name__ == "__main__":
    unittest.main()
