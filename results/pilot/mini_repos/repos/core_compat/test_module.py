"""Unit tests for core_compat.module."""

import unittest
from module import select_eviction_key, dedup_pairs, paginate_items, find_insert_index, rotate_elements, pad_sequence


class TestCoreCompat(unittest.TestCase):
    def test_select_eviction_key(self):
        self.assertEqual(select_eviction_key([['k1', 5, 100], ['k2', 1, 200], ['k3', 3, 50]]), 'k2')
        self.assertEqual(select_eviction_key([['solo', 2, 10]]), 'solo')
        self.assertEqual(select_eviction_key([['alpha', 1, 10], ['beta', 1, 90], ['mid', 2, 1]]), 'alpha')
        self.assertEqual(select_eviction_key([['a', 3, 50], ['b', 3, 60], ['c', 3, 40]]), 'c')
        self.assertEqual(select_eviction_key([['item_1', 0, 1], ['item_2', 0, 5]]), 'item_1')

    def test_dedup_pairs(self):
        self.assertEqual(dedup_pairs([['a', 1], ['b', 2]]), [['a', 1], ['b', 2]])
        self.assertEqual(dedup_pairs([]), [])
        self.assertEqual(dedup_pairs([['a', 1], ['b', 2], ['a', 9]]), [['b', 2], ['a', 9]])
        self.assertEqual(dedup_pairs([['x', 5], ['y', 6], ['x', 7], ['y', 8]]), [['x', 7], ['y', 8]])
        self.assertEqual(dedup_pairs([['k', 1], ['k', 2], ['k', 3]]), [['k', 3]])

    def test_paginate_items(self):
        self.assertEqual(paginate_items([1, 2, 3, 4, 5], 1, 2), [1, 2])
        self.assertEqual(paginate_items([1, 2, 3, 4, 5], 3, 2), [5])
        self.assertEqual(paginate_items([], 1, 5), [])
        self.assertEqual(paginate_items([1, 2, 3, 4, 5], 10, 2), [])
        self.assertEqual(paginate_items([1, 2, 3, 4], 0, 2), [])
        self.assertEqual(paginate_items([10, 20, 30], -2, 2), [])

    def test_find_insert_index(self):
        self.assertEqual(find_insert_index([1, 3, 5, 7], 4), 2)
        self.assertEqual(find_insert_index([1, 3, 5], 0), 0)
        self.assertEqual(find_insert_index([1, 3, 5], 9), 3)
        self.assertEqual(find_insert_index([], 5), 0)
        self.assertEqual(find_insert_index([1, 2, 2, 2, 5], 2), 4)
        self.assertEqual(find_insert_index([4, 4], 4), 2)
        self.assertEqual(find_insert_index([1, 3, 5], 3), 2)

    def test_rotate_elements(self):
        self.assertEqual(rotate_elements([], 3), [])
        self.assertEqual(rotate_elements([1, 2, 3], 0), [1, 2, 3])
        self.assertEqual(rotate_elements([1, 2, 3], 3), [1, 2, 3])
        self.assertEqual(rotate_elements([1, 2, 3, 4], 1), [2, 3, 4, 1])
        self.assertEqual(rotate_elements([10, 20, 30, 40, 50], 2), [30, 40, 50, 10, 20])
        self.assertEqual(rotate_elements([1, 2, 3], 4), [2, 3, 1])

    def test_pad_sequence(self):
        self.assertEqual(pad_sequence([1, 2, 3], 2, 0), [1, 2, 3])
        self.assertEqual(pad_sequence([1, 2], 2, 0), [1, 2])
        self.assertEqual(pad_sequence([], 3, 9), [9, 9, 9])
        self.assertEqual(pad_sequence([1, 2], 4, 0), [0, 0, 1, 2])
        self.assertEqual(pad_sequence([7], 3, -1), [-1, -1, 7])
        self.assertEqual(pad_sequence([5, 6, 7], 4, 0), [0, 5, 6, 7])

if __name__ == "__main__":
    unittest.main()
