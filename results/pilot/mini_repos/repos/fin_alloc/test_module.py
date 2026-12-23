"""Unit tests for fin_alloc.module."""

import unittest
from module import find_nearest_value, discrete_median, compute_percentile, round_tenths_to_int


class TestFinAlloc(unittest.TestCase):
    def test_find_nearest_value(self):
        self.assertEqual(find_nearest_value([1, 5, 9], 6), 5)
        self.assertEqual(find_nearest_value([42], 10), 42)
        self.assertEqual(find_nearest_value([-10, 0, 10], -8), -10)
        self.assertEqual(find_nearest_value([2, 8], 5), 8)
        self.assertEqual(find_nearest_value([10, 4, 6], 5), 6)
        self.assertEqual(find_nearest_value([-2, 2], 0), 2)

    def test_discrete_median(self):
        self.assertEqual(discrete_median([7, 1, 3]), 3)
        self.assertEqual(discrete_median([5]), 5)
        self.assertEqual(discrete_median([10, 2, 8, 4, 6]), 6)
        self.assertEqual(discrete_median([10, 20, 30, 40]), 20)
        self.assertEqual(discrete_median([9, 1]), 1)
        self.assertEqual(discrete_median([5, 2, 8, 1, 9, 4]), 4)

    def test_compute_percentile(self):
        self.assertEqual(compute_percentile([10, 20, 30, 40, 50], 0), 10.0)
        self.assertEqual(compute_percentile([10, 20, 30, 40, 50], 100), 50.0)
        self.assertEqual(compute_percentile([42], 50), 42.0)
        self.assertEqual(compute_percentile([10, 20, 30, 40], 50), 20.0)
        self.assertEqual(compute_percentile([1, 2, 3, 4, 5], 90), 5.0)
        self.assertEqual(compute_percentile([10, 20, 30, 40], 75), 30.0)

    def test_round_tenths_to_int(self):
        self.assertEqual(round_tenths_to_int(123), 12)
        self.assertEqual(round_tenths_to_int(127), 13)
        self.assertEqual(round_tenths_to_int(-127), -13)
        self.assertEqual(round_tenths_to_int(0), 0)
        self.assertEqual(round_tenths_to_int(25), 3)
        self.assertEqual(round_tenths_to_int(45), 5)
        self.assertEqual(round_tenths_to_int(-25), -3)

if __name__ == "__main__":
    unittest.main()
