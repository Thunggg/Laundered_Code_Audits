"""Unit tests for core_compat.module."""

import unittest
from module import select_eviction_key, paginate_items, hash_bucket, sort_by_flag, split_csv_fields


class TestCoreCompat(unittest.TestCase):
    def test_select_eviction_key(self):
        self.assertEqual(select_eviction_key([['k1', 5, 100], ['k2', 1, 200], ['k3', 3, 50]]), 'k2')
        self.assertEqual(select_eviction_key([['solo', 2, 10]]), 'solo')
        self.assertEqual(select_eviction_key([['alpha', 1, 10], ['zeta', 1, 90], ['mid', 2, 1]]), 'alpha')
        self.assertEqual(select_eviction_key([['a', 3, 50], ['z', 3, 60], ['m', 3, 40]]), 'm')
        self.assertEqual(select_eviction_key([['item_1', 0, 1], ['item_9', 0, 5]]), 'item_1')

    def test_paginate_items(self):
        self.assertEqual(paginate_items([1, 2, 3, 4, 5], 1, 2), [1, 2])
        self.assertEqual(paginate_items([1, 2, 3, 4, 5], 3, 2), [5])
        self.assertEqual(paginate_items([], 1, 5), [])
        self.assertEqual(paginate_items([1, 2, 3, 4, 5], 10, 2), [])
        self.assertEqual(paginate_items([1, 2, 3, 4], 0, 2), [])
        self.assertEqual(paginate_items(['a', 'b', 'c'], -2, 2), [])

    def test_hash_bucket(self):
        self.assertEqual(hash_bucket(10, 4), 2)
        self.assertEqual(hash_bucket(0, 5), 0)
        self.assertEqual(hash_bucket(-8, 4), 0)
        self.assertEqual(hash_bucket(-1, 5), -1)
        self.assertEqual(hash_bucket(-7, 4), -3)
        self.assertEqual(hash_bucket(-13, 10), -3)

    def test_sort_by_flag(self):
        self.assertEqual(sort_by_flag([['b', True], ['a', True]]), [['a', True], ['b', True]])
        self.assertEqual(sort_by_flag([]), [])
        self.assertEqual(sort_by_flag([['b', True], ['a', False]]), [['b', True], ['a', False]])
        self.assertEqual(sort_by_flag([['z', True], ['a', True], ['m', False]]), [['a', True], ['z', True], ['m', False]])

    def test_split_csv_fields(self):
        self.assertEqual(split_csv_fields('a, b, c', ','), ['a', 'b', 'c'])
        self.assertEqual(split_csv_fields('solo', ','), ['solo'])
        self.assertEqual(split_csv_fields('', ','), [])
        self.assertEqual(split_csv_fields('', ';'), [])

if __name__ == "__main__":
    unittest.main()
