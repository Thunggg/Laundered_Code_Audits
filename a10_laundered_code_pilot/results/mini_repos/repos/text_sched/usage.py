"""High-level workflows calling text_sched.module."""

from module import top_k_tokens, schedule_tasks, make_slug, token_jaccard, chunk_words

def summarize_hot_tags(tag_stream, limit=3):
    return top_k_tokens(tag_stream, limit)


def build_pipeline_plan(graph):
    steps = schedule_tasks(graph)
    return steps


def document_key(heading):
    return make_slug(heading, 32)


def duplicate_score(doc1, doc2):
    return token_jaccard(doc1, doc2)


def prepare_passages(tokens):
    return chunk_words(tokens, 64, 16)


