"""Unit tests for text_sched.module."""

import unittest
from module import top_k_tokens, schedule_tasks, select_longest_word, make_slug, token_jaccard, best_prefix_match, longest_streak_token, rank_candidates, least_frequent_word, truncate_text, keep_recent_unique, sort_mixed_words, split_csv_fields, encode_runs, join_words_case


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
        self.assertEqual(schedule_tasks({'a': [], 'b': [], 'c': ['a', 'b']}), ['a', 'b', 'c'])
        self.assertEqual(schedule_tasks({'init': [], 'lint': ['init'], 'test': ['init'], 'deploy': ['lint', 'test']}), ['init', 'lint', 'test', 'deploy'])
        self.assertEqual(schedule_tasks({'t1': [], 't2': [], 't3': []}), ['t1', 't2', 't3'])

    def test_select_longest_word(self):
        self.assertEqual(select_longest_word(['a', 'hello', 'go']), 'hello')
        self.assertEqual(select_longest_word(['solo']), 'solo')
        self.assertEqual(select_longest_word(['cat', 'dog', 'fox']), 'fox')
        self.assertEqual(select_longest_word(['hi', 'alpha', 'z', 'omega']), 'omega')
        self.assertEqual(select_longest_word(['one', 'two']), 'two')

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

    def test_best_prefix_match(self):
        self.assertEqual(best_prefix_match(['alpha', 'alpine', 'beta'], 'alpinist'), 'alpine')
        self.assertEqual(best_prefix_match(['dog', 'cat'], 'cater'), 'cat')
        self.assertEqual(best_prefix_match(['xyz'], 'abc'), 'xyz')
        self.assertEqual(best_prefix_match(['apple', 'apz'], 'apx'), 'apple')
        self.assertEqual(best_prefix_match(['banana', 'baz'], 'bar'), 'banana')
        self.assertEqual(best_prefix_match(['codebase', 'coz'], 'core'), 'codebase')

    def test_longest_streak_token(self):
        self.assertEqual(longest_streak_token(['a', 'b', 'b', 'b', 'a']), 'b')
        self.assertEqual(longest_streak_token(['x']), 'x')
        self.assertEqual(longest_streak_token(['ok', 'ok', 'err']), 'ok')
        self.assertEqual(longest_streak_token(['a', 'a', 'b', 'b']), 'b')
        self.assertEqual(longest_streak_token(['x', 'y', 'z']), 'z')
        self.assertEqual(longest_streak_token(['up', 'up', 'down', 'ok', 'ok']), 'ok')

    def test_rank_candidates(self):
        self.assertEqual(rank_candidates([['bob', 10], ['alice', 20], ['carl', 5]]), ['alice', 'bob', 'carl'])
        self.assertEqual(rank_candidates([]), [])
        self.assertEqual(rank_candidates([['only', 1]]), ['only'])
        self.assertEqual(rank_candidates([['beta', 10], ['alpha', 10]]), ['beta', 'alpha'])
        self.assertEqual(rank_candidates([['c', 5], ['a', 5], ['b', 9]]), ['b', 'c', 'a'])
        self.assertEqual(rank_candidates([['z', 1], ['m', 1], ['a', 1]]), ['z', 'm', 'a'])

    def test_least_frequent_word(self):
        self.assertEqual(least_frequent_word(['a', 'b', 'a', 'a']), 'b')
        self.assertEqual(least_frequent_word(['single']), 'single')
        self.assertEqual(least_frequent_word(['x', 'y', 'x', 'z', 'y']), 'z')
        self.assertEqual(least_frequent_word(['first', 'common', 'common', 'last']), 'last')
        self.assertEqual(least_frequent_word(['a', 'b', 'c']), 'c')
        self.assertEqual(least_frequent_word(['k1', 'k2', 'k1', 'k2']), 'k2')

    def test_truncate_text(self):
        self.assertEqual(truncate_text('hello', 5), 'hello')
        self.assertEqual(truncate_text('hi', 10), 'hi')
        self.assertEqual(truncate_text('', 4), '')
        self.assertEqual(truncate_text('abcdefgh', 6), 'abcdef')
        self.assertEqual(truncate_text('hello world', 5), 'hello')
        self.assertEqual(truncate_text('123456', 3), '123')

    def test_keep_recent_unique(self):
        self.assertEqual(keep_recent_unique(['a', 'b', 'a'], 3), ['a', 'b'])
        self.assertEqual(keep_recent_unique([], 2), [])
        self.assertEqual(keep_recent_unique(['x', 'y'], 0), [])
        self.assertEqual(keep_recent_unique(['a', 'b', 'c', 'd'], 2), ['c', 'd'])
        self.assertEqual(keep_recent_unique(['x', 'x', 'y', 'z'], 2), ['y', 'z'])
        self.assertEqual(keep_recent_unique(['p', 'q', 'r'], 1), ['r'])

    def test_sort_mixed_words(self):
        self.assertEqual(sort_mixed_words(['pear', 'apple', 'fig']), ['apple', 'fig', 'pear'])
        self.assertEqual(sort_mixed_words([]), [])
        self.assertEqual(sort_mixed_words(['solo']), ['solo'])
        self.assertEqual(sort_mixed_words(['Banana', 'apple']), ['apple', 'Banana'])
        self.assertEqual(sort_mixed_words(['Zebra', 'ant', 'Cat']), ['ant', 'Cat', 'Zebra'])
        self.assertEqual(sort_mixed_words(['delta', 'Beta', 'alpha']), ['alpha', 'Beta', 'delta'])

    def test_split_csv_fields(self):
        self.assertEqual(split_csv_fields('a, b, c'), ['a', 'b', 'c'])
        self.assertEqual(split_csv_fields('solo'), ['solo'])
        self.assertEqual(split_csv_fields(' x , y '), ['x', 'y'])
        self.assertEqual(split_csv_fields('a,,b'), ['a', 'b'])
        self.assertEqual(split_csv_fields(',a, '), ['a'])
        self.assertEqual(split_csv_fields('x, ,y,'), ['x', 'y'])

    def test_encode_runs(self):
        self.assertEqual(encode_runs([]), [])
        self.assertEqual(encode_runs(['a', 'a', 'b', 'b', 'b']), ['a:2', 'b:3'])
        self.assertEqual(encode_runs(['x', 'x']), ['x:2'])
        self.assertEqual(encode_runs(['a', 'b', 'b']), ['a:1', 'b:2'])
        self.assertEqual(encode_runs(['x']), ['x:1'])
        self.assertEqual(encode_runs(['p', 'q', 'r']), ['p:1', 'q:1', 'r:1'])

    def test_join_words_case(self):
        self.assertEqual(join_words_case([]), '')
        self.assertEqual(join_words_case(['alpha']), 'alpha')
        self.assertEqual(join_words_case(['item']), 'item')
        self.assertEqual(join_words_case(['user', 'name']), 'userName')
        self.assertEqual(join_words_case(['max', 'retry', 'count']), 'maxRetryCount')
        self.assertEqual(join_words_case(['get', 'id']), 'getId')

if __name__ == "__main__":
    unittest.main()
