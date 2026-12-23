"""Unit tests for time_ops.module."""

import unittest
from module import merge_labeled_intervals, filter_events_in_window, allow_request, compute_backoff_schedule


class TestTimeOps(unittest.TestCase):
    def test_merge_labeled_intervals(self):
        self.assertEqual(merge_labeled_intervals([[1, 5, 2, 'low'], [4, 8, 5, 'high']]), [[1, 8, 5, 'high']])
        self.assertEqual(merge_labeled_intervals([[1, 2, 1, 'a'], [5, 6, 1, 'b']]), [[1, 2, 1, 'a'], [5, 6, 1, 'b']])
        self.assertEqual(merge_labeled_intervals([]), [])
        self.assertEqual(merge_labeled_intervals([[1, 4, 3, 'first'], [3, 6, 3, 'second']]), [[1, 6, 3, 'second']])
        self.assertEqual(merge_labeled_intervals([[0, 2, 1, 'a'], [2, 5, 1, 'b'], [4, 7, 1, 'c']]), [[0, 7, 1, 'c']])
        self.assertEqual(merge_labeled_intervals([[10, 15, 4, 'init'], [12, 20, 4, 'tail']]), [[10, 20, 4, 'tail']])

    def test_filter_events_in_window(self):
        self.assertEqual(filter_events_in_window([[1, 'a'], [5, 'b'], [12, 'c']], 2, 10), [[5, 'b']])
        self.assertEqual(filter_events_in_window([], 0, 10), [])
        self.assertEqual(filter_events_in_window([[10, 'x'], [15, 'y']], 10, 20), [[10, 'x'], [15, 'y']])
        self.assertEqual(filter_events_in_window([[5, 'a'], [10, 'b'], [15, 'c']], 5, 10), [[5, 'a']])
        self.assertEqual(filter_events_in_window([[0, 'x'], [1, 'y']], 0, 1), [[0, 'x']])
        self.assertEqual(filter_events_in_window([[100, 'z']], 100, 100), [])

    def test_allow_request(self):
        self.assertEqual(allow_request([10, 12], 15, 10, 3), True)
        self.assertEqual(allow_request([10, 12, 14], 15, 10, 3), False)
        self.assertEqual(allow_request([1, 2, 3], 50, 10, 2), True)
        self.assertEqual(allow_request([10, 15], 20, 10, 2), False)
        self.assertEqual(allow_request([0], 60, 60, 1), False)
        self.assertEqual(allow_request([5, 8, 9], 15, 10, 3), False)

    def test_compute_backoff_schedule(self):
        self.assertEqual(compute_backoff_schedule(100, 1000, 0), [])
        self.assertEqual(compute_backoff_schedule(500, 100, 3), [100, 100, 100])
        self.assertEqual(compute_backoff_schedule(100, 1000, 3), [200, 400, 800])
        self.assertEqual(compute_backoff_schedule(50, 300, 4), [100, 200, 300, 300])
        self.assertEqual(compute_backoff_schedule(250, 5000, 2), [500, 1000])

if __name__ == "__main__":
    unittest.main()
