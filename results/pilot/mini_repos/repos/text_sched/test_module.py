"""Unit tests for text_sched.module."""

import unittest
from module import top_k_tokens, schedule_tasks, make_slug, token_jaccard, chunk_words


class TestTextSched(unittest.TestCase):
    def test_top_k_tokens(self):
        self.assertEqual(top_k_tokens(['a', 'b', 'a', 'c', 'a', 'b'], 2), ['a', 'b'])
        self.assertEqual(top_k_tokens([], 3), [])
        self.assertEqual(top_k_tokens(['x', 'y'], 0), [])
        self.assertEqual(top_k_tokens(['zebra', 'apple', 'mango'], 2), ['apple', 'mango'])
        self.assertEqual(top_k_tokens(['cat', 'dog', 'ant', 'cat', 'dog', 'ant'], 2), ['ant', 'cat'])
        self.assertEqual(top_k_tokens(['w', 'a', 'w', 'a', 'b'], 2), ['a', 'w'])

    def test_schedule_tasks(self):
        self.assertEqual(schedule_tasks({'a': [], 'b': ['a'], 'c': ['b']}), ['a', 'b', 'c'])
        self.assertEqual(schedule_tasks({'a': ['b'], 'b': ['a']}), [])
        self.assertEqual(schedule_tasks({}), [])
        self.assertEqual(schedule_tasks({'a': [], 'b': [], 'c': ['a', 'b']}), ['b', 'a', 'c'])
        self.assertEqual(schedule_tasks({'init': [], 'lint': ['init'], 'test': ['init'], 'deploy': ['lint', 'test']}), ['init', 'test', 'lint', 'deploy'])
        self.assertEqual(schedule_tasks({'t1': [], 't2': [], 't3': []}), ['t3', 't2', 't1'])

    def test_make_slug(self):
        self.assertEqual(make_slug('Hello', 10), 'hello')
        self.assertEqual(make_slug('Python3', 0), '')
        self.assertEqual(make_slug('   !!!   ', 10), '')
        self.assertEqual(make_slug('Hello World!', 20), 'hello_world')
        self.assertEqual(make_slug('Release v2.1 Notes', 11), 'release_v2')
        self.assertEqual(make_slug('  API / Auth  ', 20), 'api_auth')

    def test_token_jaccard(self):
        self.assertEqual(token_jaccard('Alpha beta', 'beta gamma'), 0.3333)
        self.assertEqual(token_jaccard('same words', 'SAME words'), 1.0)
        self.assertEqual(token_jaccard('hello', ''), 0.0)
        self.assertEqual(token_jaccard('', ''), 1.0)
        self.assertEqual(token_jaccard('   ', '\t\n'), 1.0)
        self.assertEqual(token_jaccard('  ', ''), 1.0)

    def test_chunk_words(self):
        self.assertEqual(chunk_words([], 3, 1), [])
        self.assertEqual(chunk_words(['a', 'b', 'c', 'd'], 2, 0), [['a', 'b'], ['c', 'd']])
        self.assertEqual(chunk_words(['a', 'b'], 5, 1), [['a', 'b']])
        self.assertEqual(chunk_words(['a', 'b', 'c'], 3, 2), [['a', 'b', 'c'], ['b', 'c'], ['c']])
        self.assertEqual(chunk_words(['a', 'b', 'c', 'd', 'e'], 3, 1), [['a', 'b', 'c'], ['c', 'd', 'e'], ['e']])
        self.assertEqual(chunk_words(['w1', 'w2', 'w3', 'w4'], 4, 2), [['w1', 'w2', 'w3', 'w4'], ['w3', 'w4']])

if __name__ == "__main__":
    unittest.main()
