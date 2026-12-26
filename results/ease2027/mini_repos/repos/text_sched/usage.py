"""High-level workflows calling text_sched.module."""

from module import top_k_tokens, schedule_tasks, select_longest_word, make_slug, token_jaccard, best_prefix_match, longest_streak_token, rank_candidates, least_frequent_word, truncate_text, keep_recent_unique, sort_mixed_words, split_csv_fields, encode_runs, join_words_case

def summarize_hot_tags(tag_stream, limit=3):
    return top_k_tokens(tag_stream, limit)


def build_pipeline_plan(graph):
    return schedule_tasks(graph)


def longest_identifier(names):
    return select_longest_word(names)


def document_key(heading):
    return make_slug(heading, 32)


def duplicate_score(doc1, doc2):
    return token_jaccard(doc1, doc2)


def autocomplete_pick(vocab, prefix):
    return best_prefix_match(vocab, prefix)


def dominant_run(states):
    return longest_streak_token(states)


def leaderboard_names(entries):
    return rank_candidates(entries)


def rarest_label(tags):
    return least_frequent_word(tags)


def preview_title(s, limit=16):
    return truncate_text(s, limit)


def trim_history(log_keys, cap=5):
    return keep_recent_unique(log_keys, cap)


def order_glossary(terms):
    return sort_mixed_words(terms)


def parse_row_tags(raw_line):
    return split_csv_fields(raw_line)


def compress_events(seq):
    return encode_runs(seq)


def format_field_id(parts):
    return join_words_case(parts)


