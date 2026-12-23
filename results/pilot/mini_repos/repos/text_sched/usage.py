"""High-level workflows calling text_sched.module."""

from module import top_k_tokens, schedule_tasks, select_longest_word, make_slug, token_jaccard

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


