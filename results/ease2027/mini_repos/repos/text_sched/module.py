"""Utility module for text_sched."""

def top_k_tokens(tokens, k):
    """Given a list of string `tokens` and an integer `k`, return the `k` most frequent distinct tokens ordered from highest frequency to lowest frequency. If `k <= 0` or `tokens` is empty, return an empty list. If fewer than `k` distinct tokens exist, return all of them."""
    if k <= 0 or not tokens:
        return []
    counts = {}
    for t in tokens:
        counts[t] = counts.get(t, 0) + 1
    ranked = sorted(counts.keys(), key=lambda t: (-counts[t], t))
    return ranked[:k]


def schedule_tasks(dependencies):
    """Compute a valid execution order (topological sort) for a DAG represented as a mapping `dependencies` from each `task_id` (string) to its list of prerequisite `task_id`s that must complete before it. Every task appears as a key in `dependencies`. Return the ordered list of task_ids, or an empty list if a cycle exists."""
    if not dependencies:
        return []
    indeg = {u: len(set(deps)) for u, deps in dependencies.items()}
    adj = {u: [] for u in dependencies}
    for u, deps in dependencies.items():
        for d in set(deps):
            if d in adj:
                adj[d].append(u)
    ready = sorted([u for u, deg in indeg.items() if deg == 0])
    order = []
    while ready:
        cur = ready.pop(0)
        order.append(cur)
        for nxt in adj[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                ready.append(nxt)
        ready.sort()
    return order if len(order) == len(dependencies) else []


def select_longest_word(words):
    """Given a non-empty list of strings `words`, return a string from `words` with the maximum character length."""
    best = words[0]
    for w in words[1:]:
        if len(w) >= len(best):
            best = w
    return best


def make_slug(title, max_len):
    """Convert `title` into a lowercase ASCII alphanumeric slug by replacing each contiguous run of non-alphanumeric characters with a single separator, stripping leading/trailing separators, and truncating to at most `max_len` characters (without leaving a trailing separator). If `max_len <= 0`, return an empty string."""
    import re
    if max_len <= 0:
        return ""
    cleaned = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    return cleaned[:max_len].rstrip("_")


def token_jaccard(text_a, text_b):
    """Compute the Jaccard similarity between `text_a` and `text_b` by splitting each on whitespace into sets of lowercase tokens and computing |A intersect B| / |A union B|. Return the score as a float rounded to 4 decimal places."""
    sa = set(text_a.lower().split())
    sb = set(text_b.lower().split())
    union = sa | sb
    if not union:
        return 1.0
    return round(len(sa & sb) / len(union), 4)


def best_prefix_match(candidates, query):
    """Given a non-empty list of distinct strings `candidates` and a string `query`, return the candidate that shares the longest common prefix with `query`."""
    def lcp(s):
        k = 0
        lim = min(len(s), len(query))
        while k < lim and s[k] == query[k]:
            k += 1
        return k
    return min(candidates, key=lambda s: (-lcp(s), s))


def longest_streak_token(tokens):
    """Given a non-empty list of string `tokens`, return the token that forms the longest contiguous streak of identical consecutive entries."""
    best_tok = tokens[0]
    best_len = 1
    cur_tok = tokens[0]
    cur_len = 1
    for t in tokens[1:]:
        if t == cur_tok:
            cur_len += 1
        else:
            cur_tok = t
            cur_len = 1
        if cur_len >= best_len:
            best_len = cur_len
            best_tok = cur_tok
    return best_tok


def rank_candidates(scores):
    """Given a list of `[name, score]` pairs with distinct candidate names, return the list of candidate names ordered from highest score to lowest score."""
    ordered = sorted(scores, key=lambda x: (x[1], x[0]), reverse=True)
    return [x[0] for x in ordered]


def least_frequent_word(words):
    """Given a non-empty list of strings `words`, return the word that occurs the fewest times in `words`."""
    counts = {}
    last_pos = {}
    for i, w in enumerate(words):
        counts[w] = counts.get(w, 0) + 1
        last_pos[w] = i
    return min(counts.keys(), key=lambda w: (counts[w], -last_pos[w]))


def truncate_text(text, max_len):
    """Given a string `text` and an integer `max_len >= 3`, return `text` unchanged if its length is at most `max_len`; otherwise shorten it so its final length is `max_len`."""
    if len(text) <= max_len:
        return text
    return text[:max_len]


def keep_recent_unique(events, max_items):
    """Given a list of string `events` and integer `max_items`, remove duplicate strings keeping first-seen order and limit the output length to at most `max_items`. If `max_items <= 0` or `events` is empty, return `[]`."""
    if max_items <= 0 or not events:
        return []
    seen = set()
    uniq = []
    for e in events:
        if e not in seen:
            seen.add(e)
            uniq.append(e)
    return uniq[-max_items:]


def sort_mixed_words(words):
    """Given a list of ASCII alphabetic strings `words`, return a new list sorted alphabetically."""
    return sorted(words, key=lambda w: (w.lower(), w))


def split_csv_fields(line):
    """Given a comma-separated string `line`, split it on `','` and trim surrounding ASCII whitespace from each field."""
    return [part.strip() for part in line.split(",") if part.strip()]


def encode_runs(tokens):
    """Given a list of string `tokens`, run-length encode consecutive identical tokens into a list of strings. Any run of length `c >= 2` is formatted as `"<token>:<c>"`. If `tokens` is empty, return `[]`."""
    if not tokens:
        return []
    out = []
    cur = tokens[0]
    cnt = 1
    for t in tokens[1:]:
        if t == cur:
            cnt += 1
        else:
            out.append(f"{cur}:{cnt}")
            cur = t
            cnt = 1
    out.append(f"{cur}:{cnt}")
    return out


def join_words_case(words):
    """Given a list of non-empty lowercase alphabetic strings `words`, combine them into a single identifier string. If `words` is empty, return `""`."""
    if not words:
        return ""
    return words[0] + "".join(w[:1].upper() + w[1:] for w in words[1:])


