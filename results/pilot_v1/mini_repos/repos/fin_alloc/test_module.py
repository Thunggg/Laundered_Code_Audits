"""Unit tests for fin_alloc.module."""

import unittest
from module import allocate_budget, compute_percentile, exponential_moving_average, round_currency_cents, integer_midpoint, merge_configs


class TestFinAlloc(unittest.TestCase):
    def test_allocate_budget(self):
        self.assertEqual(allocate_budget({'a': 1, 'b': 3}, 100), {'a': 25, 'b': 75})
        self.assertEqual(allocate_budget({'x': 2, 'y': 5, 'z': 3}, 10), {'x': 2, 'y': 5, 'z': 3})
        self.assertEqual(allocate_budget({'a': 1, 'b': 2}, 0), {'a': 0, 'b': 0})
        self.assertEqual(allocate_budget({'alpha': 1, 'beta': 1, 'gamma': 1}, 10), {'alpha': 4, 'beta': 3, 'gamma': 3})
        self.assertEqual(allocate_budget({'p1': 1, 'p2': 3}, 2), {'p1': 1, 'p2': 1})
        self.assertEqual(allocate_budget({'a': 1, 'b': 5}, 3), {'a': 1, 'b': 2})

    def test_compute_percentile(self):
        self.assertEqual(compute_percentile([10, 20, 30, 40, 50], 0), 10.0)
        self.assertEqual(compute_percentile([10, 20, 30, 40, 50], 100), 50.0)
        self.assertEqual(compute_percentile([42], 50), 42.0)
        self.assertEqual(compute_percentile([10, 20, 30, 40], 50), 25.0)
        self.assertEqual(compute_percentile([1, 2, 3, 4, 5], 90), 4.6)
        self.assertEqual(compute_percentile([10, 20, 30, 40], 75), 32.5)

    def test_exponential_moving_average(self):
        self.assertEqual(exponential_moving_average([], 0.5), [])
        self.assertEqual(exponential_moving_average([5.0, 5.0, 5.0, 5.0], 0.5), [5.0, 5.0, 5.0, 5.0])
        self.assertEqual(exponential_moving_average([10.0], 0.3), [10.0])
        self.assertEqual(exponential_moving_average([10.0, 20.0, 30.0], 0.5), [15.0, 17.5, 23.75])
        self.assertEqual(exponential_moving_average([0.0, 30.0, 60.0], 0.5), [15.0, 22.5, 41.25])
        self.assertEqual(exponential_moving_average([100.0, 0.0, 0.0], 0.5), [66.6667, 33.3333, 16.6667])

    def test_round_currency_cents(self):
        self.assertEqual(round_currency_cents(123), 12)
        self.assertEqual(round_currency_cents(127), 13)
        self.assertEqual(round_currency_cents(-127), -13)
        self.assertEqual(round_currency_cents(0), 0)
        self.assertEqual(round_currency_cents(25), 2)
        self.assertEqual(round_currency_cents(45), 4)
        self.assertEqual(round_currency_cents(-25), -2)

    def test_integer_midpoint(self):
        self.assertEqual(integer_midpoint(2, 6), 4)
        self.assertEqual(integer_midpoint(1, 4), 2)
        self.assertEqual(integer_midpoint(-4, -2), -3)
        self.assertEqual(integer_midpoint(-3, 0), -2)
        self.assertEqual(integer_midpoint(-5, -2), -4)
        self.assertEqual(integer_midpoint(-1, 0), -1)

    def test_merge_configs(self):
        self.assertEqual(merge_configs({'a': 1}, {'b': 2}), {'a': 1, 'b': 2})
        self.assertEqual(merge_configs({}, {'x': 9}), {'x': 9})
        self.assertEqual(merge_configs({'timeout': 10, 'retries': 3}, {'timeout': 30}), {'timeout': 10, 'retries': 3})
        self.assertEqual(merge_configs({'k': 'v1'}, {'k': 'v2'}), {'k': 'v1'})

if __name__ == "__main__":
    unittest.main()
