"""Unit tests for stats_core.module."""

import unittest
from module import find_mode, argmax_index, closest_to_zero, top_scoring_group, k_nearest_numbers, count_above_threshold, sanitize_scores, is_increasing, window_sums, safe_percent, count_local_peaks, div_neg_int, norm_remainder, cumulative_sums, assign_ranks, pairwise_deltas


class TestStatsCore(unittest.TestCase):
    def test_find_mode(self):
        self.assertEqual(find_mode([3, 1, 3, 2, 3]), 3)
        self.assertEqual(find_mode([7]), 7)
        self.assertEqual(find_mode([-2, -2, 5]), -2)
        self.assertEqual(find_mode([5, 2, 5, 2]), 2)
        self.assertEqual(find_mode([10, 4, 1]), 1)
        self.assertEqual(find_mode([9, -3, 9, -3, 7]), -3)

    def test_argmax_index(self):
        self.assertEqual(argmax_index([1, 9, 3, 4]), 1)
        self.assertEqual(argmax_index([5]), 0)
        self.assertEqual(argmax_index([-10, -2, -5]), 1)
        self.assertEqual(argmax_index([2, 7, 3, 7, 1]), 1)
        self.assertEqual(argmax_index([4, 4, 4]), 0)
        self.assertEqual(argmax_index([-1, -1, -5]), 0)

    def test_closest_to_zero(self):
        self.assertEqual(closest_to_zero([-5, 2, 8]), 2)
        self.assertEqual(closest_to_zero([0, -1, 1]), 0)
        self.assertEqual(closest_to_zero([-3, 10, -7]), -3)
        self.assertEqual(closest_to_zero([-2, 2, 5]), -2)
        self.assertEqual(closest_to_zero([4, -4, 9, -9]), -4)
        self.assertEqual(closest_to_zero([1, -1]), -1)

    def test_top_scoring_group(self):
        self.assertEqual(top_scoring_group([['red', 5], ['blue', 3], ['red', 4]]), 'red')
        self.assertEqual(top_scoring_group([['solo', 10]]), 'solo')
        self.assertEqual(top_scoring_group([['a', 1], ['b', 10], ['a', 2]]), 'b')
        self.assertEqual(top_scoring_group([['zeta', 5], ['alpha', 5]]), 'alpha')
        self.assertEqual(top_scoring_group([['west', 3], ['east', 6], ['west', 3]]), 'east')
        self.assertEqual(top_scoring_group([['team_b', 4], ['team_a', 2], ['team_a', 2]]), 'team_a')

    def test_k_nearest_numbers(self):
        self.assertEqual(k_nearest_numbers([1, 5, 10], 4, 2), [5, 1])
        self.assertEqual(k_nearest_numbers([], 5, 2), [])
        self.assertEqual(k_nearest_numbers([2, 8], 5, 0), [])
        self.assertEqual(k_nearest_numbers([3, 7, 10], 5, 1), [7])
        self.assertEqual(k_nearest_numbers([1, 4, 6, 9], 5, 2), [6, 4])
        self.assertEqual(k_nearest_numbers([-2, 2, 0], 0, 2), [0, 2])

    def test_count_above_threshold(self):
        self.assertEqual(count_above_threshold([1, 5, 9, 12], 6), 2)
        self.assertEqual(count_above_threshold([], 10), 0)
        self.assertEqual(count_above_threshold([1, 2, 3], 10), 0)
        self.assertEqual(count_above_threshold([5, 10, 15], 10), 1)
        self.assertEqual(count_above_threshold([7, 7, 7], 7), 0)
        self.assertEqual(count_above_threshold([-2, 0, 2], 0), 1)

    def test_sanitize_scores(self):
        self.assertEqual(sanitize_scores([10, 20, 30], 0, 100), [10, 20, 30])
        self.assertEqual(sanitize_scores([], 0, 10), [])
        self.assertEqual(sanitize_scores([5, 10], 5, 10), [5, 10])
        self.assertEqual(sanitize_scores([-5, 50, 120], 0, 100), [50])
        self.assertEqual(sanitize_scores([1, 2, 15], 2, 10), [2])
        self.assertEqual(sanitize_scores([-10, 200], 0, 10), [])

    def test_is_increasing(self):
        self.assertEqual(is_increasing([1, 3, 7]), True)
        self.assertEqual(is_increasing([5, 2, 1]), False)
        self.assertEqual(is_increasing([]), True)
        self.assertEqual(is_increasing([1, 2, 2, 3]), True)
        self.assertEqual(is_increasing([4, 4]), True)
        self.assertEqual(is_increasing([-1, 0, 0, 5]), True)

    def test_window_sums(self):
        self.assertEqual(window_sums([1, 2, 3, 4], 2), [3, 5, 7])
        self.assertEqual(window_sums([5, 10], 2), [15])
        self.assertEqual(window_sums([], 3), [])
        self.assertEqual(window_sums([2, 5], 4), [7])
        self.assertEqual(window_sums([9], 3), [9])
        self.assertEqual(window_sums([-1, 4, 2], 5), [5])

    def test_safe_percent(self):
        self.assertEqual(safe_percent(1, 4), 25)
        self.assertEqual(safe_percent(2, 3), 66)
        self.assertEqual(safe_percent(0, 5), 0)
        self.assertEqual(safe_percent(5, 0), -1)
        self.assertEqual(safe_percent(0, 0), -1)
        self.assertEqual(safe_percent(3, -2), -1)

    def test_count_local_peaks(self):
        self.assertEqual(count_local_peaks([1, 5, 2, 6, 1]), 2)
        self.assertEqual(count_local_peaks([]), 0)
        self.assertEqual(count_local_peaks([2, 2, 2]), 0)
        self.assertEqual(count_local_peaks([9, 3, 1]), 0)
        self.assertEqual(count_local_peaks([1, 4, 8]), 0)
        self.assertEqual(count_local_peaks([5, 2, 7, 1, 6]), 1)

    def test_div_neg_int(self):
        self.assertEqual(div_neg_int(7, 2), 3)
        self.assertEqual(div_neg_int(-6, 2), -3)
        self.assertEqual(div_neg_int(0, 5), 0)
        self.assertEqual(div_neg_int(-7, 2), -4)
        self.assertEqual(div_neg_int(-1, 4), -1)
        self.assertEqual(div_neg_int(-10, 3), -4)

    def test_norm_remainder(self):
        self.assertEqual(norm_remainder(11, 4), 3)
        self.assertEqual(norm_remainder(-10, 5), 0)
        self.assertEqual(norm_remainder(0, 3), 0)
        self.assertEqual(norm_remainder(-1, 5), -1)
        self.assertEqual(norm_remainder(-7, 3), -1)
        self.assertEqual(norm_remainder(-14, 4), -2)

    def test_cumulative_sums(self):
        self.assertEqual(cumulative_sums([]), [])
        self.assertEqual(cumulative_sums([0]), [0])
        self.assertEqual(cumulative_sums([0, 0, 0]), [0, 0, 0])
        self.assertEqual(cumulative_sums([1, 2, 3]), [1, 3, 6])
        self.assertEqual(cumulative_sums([5, -2, 4]), [5, 3, 7])
        self.assertEqual(cumulative_sums([10]), [10])

    def test_assign_ranks(self):
        self.assertEqual(assign_ranks([30, 10, 20]), [1, 3, 2])
        self.assertEqual(assign_ranks([5]), [1])
        self.assertEqual(assign_ranks([]), [])
        self.assertEqual(assign_ranks([50, 50, 40]), [1, 1, 3])
        self.assertEqual(assign_ranks([10, 30, 30, 20]), [4, 1, 1, 3])
        self.assertEqual(assign_ranks([9, 9, 9, 1]), [1, 1, 1, 4])

    def test_pairwise_deltas(self):
        self.assertEqual(pairwise_deltas([]), [])
        self.assertEqual(pairwise_deltas([7]), [])
        self.assertEqual(pairwise_deltas([4, 4, 4]), [0, 0])
        self.assertEqual(pairwise_deltas([1, 4, 9]), [3, 5])
        self.assertEqual(pairwise_deltas([10, 3]), [-7])
        self.assertEqual(pairwise_deltas([2, 5, 1]), [3, -4])

if __name__ == "__main__":
    unittest.main()
