"""Utility module for text_sched."""

def top_k_tokens(tokens, k):
    """Given a list of string `tokens` and a non-negative integer `k`, return the `k` most frequent distinct tokens ordered from highest frequency to lowest frequency. If `k <= 0` or `tokens` is empty, return an empty list. If fewer than `k` distinct tokens exist, return all of them."""
    if k <= 0 or not tokens:
        return []
    counts = {}
    for t in tokens:
        counts[t] = counts.get(t, 0) + 1
    ranked = sorted(counts.keys(), key=lambda t: (-counts[t], t))
    return ranked[:k]


def schedule_tasks(dependencies):
    """Compute a valid execution order (topological sort) for a DAG represented as a dict `dependencies` mapping each `task_id` (string) to a list of prerequisite `task_id`s that must complete before it. All tasks appear as keys in `dependencies`. Return the ordered list of task_ids, or an empty list if a cycle exists."""
    if not dependencies:
        return []
    indeg = {u: len(set(deps)) for u, deps in dependencies.items()}
    adj = {u: [] for u in dependencies}
    for u, deps in dependencies.items():
        for d in set(deps):
            if d in adj:
                adj[d].append(u)
    ready = sorted([u for u, deg in indeg.items() if deg == 0], reverse=True)
    order = []
    while ready:
        cur = ready.pop(0)
        order.append(cur)
        for nxt in adj[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                ready.append(nxt)
        ready.sort(reverse=True)
    return order if len(order) == len(dependencies) else []


def make_slug(title, max_len):
    """Convert `title` into a lowercase ASCII alphanumeric slug by replacing any sequence of non-alphanumeric characters with a single separator, stripping leading/trailing separators, and truncating to at most `max_len` characters (without leaving a trailing separator). If `max_len <= 0`, return an empty string."""
    import re
    if max_len <= 0:
        return ""
    cleaned = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    return cleaned[:max_len].rstrip("_")


def token_jaccard(text_a, text_b):
    """Compute the Jaccard similarity between two strings `text_a` and `text_b` by splitting each on whitespace into sets of lowercase tokens and computing |A intersect B| / |A union B|. Return the score as a float rounded to 4 decimal places."""
    sa = set(text_a.lower().split())
    sb = set(text_b.lower().split())
    union = sa | sb
    if not union:
        return 1.0
    return round(len(sa & sb) / len(union), 4)


def chunk_words(words, chunk_size, overlap):
    """Split a list of `words` into sliding-window chunks of length at most `chunk_size`, advancing by `step = chunk_size - overlap` (`0 <= overlap < chunk_size`). Return a list of word-lists. If `words` is empty, return an empty list."""
    if not words or chunk_size <= 0:
        return []
    step = max(1, chunk_size - overlap)
    chunks = []
    i = 0
    n = len(words)
    while i < n:
        chunks.append(words[i : i + chunk_size])
        i += step
    return chunks


