"""Unit tests for data_ops.module."""

import unittest
from module import pick_best_value_item, find_target_pair, select_cheapest_route, extract_range, merge_int_intervals, lookup_position, strip_zero_edges, is_token_valid, make_batches, build_int_range, pair_sequences, flatten_grid, unique_preserve, merge_sorted_lists


class TestDataOps(unittest.TestCase):
    def test_pick_best_value_item(self):
        self.assertEqual(pick_best_value_item([['a', 10, 2], ['b', 12, 4]]), 'a')
        self.assertEqual(pick_best_value_item([['only', 5, 5]]), 'only')
        self.assertEqual(pick_best_value_item([['x', 3, 2], ['y', 9, 4]]), 'y')
        self.assertEqual(pick_best_value_item([['small', 10, 5], ['large', 20, 10]]), 'large')
        self.assertEqual(pick_best_value_item([['pro', 30, 15], ['lite', 6, 3], ['bad', 1, 5]]), 'pro')
        self.assertEqual(pick_best_value_item([['pack4', 12, 4], ['pack1', 3, 1]]), 'pack4')

    def test_find_target_pair(self):
        self.assertEqual(find_target_pair([2, 7, 11, 15], 9), [0, 1])
        self.assertEqual(find_target_pair([1, 2, 3], 99), [])
        self.assertEqual(find_target_pair([], 5), [])
        self.assertEqual(find_target_pair([1, 4, 6, 9], 10), [0, 3])
        self.assertEqual(find_target_pair([2, 5, 5, 8], 10), [0, 3])
        self.assertEqual(find_target_pair([0, 3, 2, 5], 5), [0, 3])

    def test_select_cheapest_route(self):
        self.assertEqual(select_cheapest_route([['r1', 50, 2], ['r2', 30, 4]]), 'r2')
        self.assertEqual(select_cheapest_route([['solo', 10, 1]]), 'solo')
        self.assertEqual(select_cheapest_route([['a', 100, 1], ['b', 20, 5], ['c', 40, 2]]), 'b')
        self.assertEqual(select_cheapest_route([['a_route', 10, 5], ['z_route', 10, 1]]), 'a_route')
        self.assertEqual(select_cheapest_route([['alpha', 25, 4], ['beta', 25, 2], ['gamma', 40, 1]]), 'alpha')
        self.assertEqual(select_cheapest_route([['r1', 8, 3], ['r2', 8, 1]]), 'r1')

    def test_extract_range(self):
        self.assertEqual(extract_range([10, 20, 30], 1, 5), [20, 30])
        self.assertEqual(extract_range([], 0, 2), [])
        self.assertEqual(extract_range([1, 2, 3], 3, 2), [])
        self.assertEqual(extract_range([10, 20, 30, 40], 1, 2), [20])
        self.assertEqual(extract_range([5, 6, 7], 0, 0), [])
        self.assertEqual(extract_range([1, 2, 3, 4, 5], 0, 3), [1, 2, 3])

    def test_merge_int_intervals(self):
        self.assertEqual(merge_int_intervals([[1, 4], [2, 6], [8, 10]]), [[1, 6], [8, 10]])
        self.assertEqual(merge_int_intervals([]), [])
        self.assertEqual(merge_int_intervals([[5, 7]]), [[5, 7]])
        self.assertEqual(merge_int_intervals([[1, 3], [3, 5]]), [[1, 5]])
        self.assertEqual(merge_int_intervals([[0, 2], [2, 4], [4, 6]]), [[0, 6]])
        self.assertEqual(merge_int_intervals([[1, 5], [5, 8], [10, 12]]), [[1, 8], [10, 12]])

    def test_lookup_position(self):
        self.assertEqual(lookup_position([1, 4, 7, 10], 7), 2)
        self.assertEqual(lookup_position([2, 5, 9], 2), 0)
        self.assertEqual(lookup_position([2, 5, 9], 9), 2)
        self.assertEqual(lookup_position([1, 4, 7, 10], 5), -3)
        self.assertEqual(lookup_position([1, 4, 7, 10], 12), -5)
        self.assertEqual(lookup_position([10, 20, 30], 25), -3)

    def test_strip_zero_edges(self):
        self.assertEqual(strip_zero_edges([0, 1, 2, 0, 0]), [1, 2])
        self.assertEqual(strip_zero_edges([3, 0, 4]), [3, 0, 4])
        self.assertEqual(strip_zero_edges([]), [])
        self.assertEqual(strip_zero_edges([0, 0, 0]), [0])
        self.assertEqual(strip_zero_edges([0]), [0])
        self.assertEqual(strip_zero_edges([0, 0]), [0])

    def test_is_token_valid(self):
        self.assertEqual(is_token_valid(100, 60, 120), True)
        self.assertEqual(is_token_valid(100, 60, 170), False)
        self.assertEqual(is_token_valid(100, 60, 90), False)
        self.assertEqual(is_token_valid(100, 60, 160), True)
        self.assertEqual(is_token_valid(0, 10, 10), True)
        self.assertEqual(is_token_valid(500, 30, 530), True)

    def test_make_batches(self):
        self.assertEqual(make_batches([1, 2, 3, 4], 2), [[1, 2], [3, 4]])
        self.assertEqual(make_batches([], 3), [])
        self.assertEqual(make_batches([5, 6, 7], 3), [[5, 6, 7]])
        self.assertEqual(make_batches([1, 2, 3, 4, 5], 2), [[1, 2], [3, 4], [5]])
        self.assertEqual(make_batches([10, 20], 3), [[10, 20]])
        self.assertEqual(make_batches([1, 2, 3, 4], 3), [[1, 2, 3], [4]])

    def test_build_int_range(self):
        self.assertEqual(build_int_range(0, 5, 2), [0, 2, 4])
        self.assertEqual(build_int_range(1, 6, 3), [1, 4])
        self.assertEqual(build_int_range(5, 2, 1), [])
        self.assertEqual(build_int_range(0, 6, 2), [0, 2, 4])
        self.assertEqual(build_int_range(3, 3, 1), [])
        self.assertEqual(build_int_range(1, 5, 1), [1, 2, 3, 4])

    def test_pair_sequences(self):
        self.assertEqual(pair_sequences([1, 2], [3, 4], 0), [[1, 3], [2, 4]])
        self.assertEqual(pair_sequences([], [], -1), [])
        self.assertEqual(pair_sequences([9], [8], 0), [[9, 8]])
        self.assertEqual(pair_sequences([1, 2, 3], [4], 0), [[1, 4]])
        self.assertEqual(pair_sequences([7], [8, 9], -1), [[7, 8]])
        self.assertEqual(pair_sequences([], [5, 6], 0), [])

    def test_flatten_grid(self):
        self.assertEqual(flatten_grid([]), [])
        self.assertEqual(flatten_grid([[1, 2, 3]]), [1, 2, 3])
        self.assertEqual(flatten_grid([[1, 2], [2, 3]]), [1, 2, 2, 3])
        self.assertEqual(flatten_grid([[1, 2], [3, 4]]), [1, 2, 3, 4])
        self.assertEqual(flatten_grid([[1, 2, 3], [4, 5, 6]]), [1, 2, 3, 4, 5, 6])
        self.assertEqual(flatten_grid([[10, 20], [30, 40], [50, 60]]), [10, 20, 30, 40, 50, 60])

    def test_unique_preserve(self):
        self.assertEqual(unique_preserve([1, 2, 3]), [1, 2, 3])
        self.assertEqual(unique_preserve([]), [])
        self.assertEqual(unique_preserve([9]), [9])
        self.assertEqual(unique_preserve([1, 2, 1, 3]), [1, 2, 3])
        self.assertEqual(unique_preserve([4, 5, 6, 4, 5]), [4, 5, 6])
        self.assertEqual(unique_preserve([2, 3, 2]), [2, 3])

    def test_merge_sorted_lists(self):
        self.assertEqual(merge_sorted_lists([1, 4], [2, 5]), [1, 2, 4, 5])
        self.assertEqual(merge_sorted_lists([], []), [])
        self.assertEqual(merge_sorted_lists([3], []), [3])
        self.assertEqual(merge_sorted_lists([1, 2, 3], [2, 3, 4]), [1, 2, 2, 3, 3, 4])
        self.assertEqual(merge_sorted_lists([5, 5], [5]), [5, 5, 5])
        self.assertEqual(merge_sorted_lists([0, 1], [1, 2]), [0, 1, 1, 2])

if __name__ == "__main__":
    unittest.main()
