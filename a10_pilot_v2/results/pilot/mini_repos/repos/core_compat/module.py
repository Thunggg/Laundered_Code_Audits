"""Utility module for core_compat."""

def select_eviction_key(entries):
    """Given a non-empty list of cache `entries`, where each entry is `[key, priority, last_used_ts]` (`key` is a string, `priority` and `last_used_ts` are integers), select and return the `key` of the entry to evict. Entries with lower `priority` are always evicted first."""
    best = min(entries, key=lambda e: (e[1], e[2], e[0]))
    return best[0]


def dedup_pairs(pairs):
    """Deduplicate a list of `[key, value]` pairs (`key` is a string, `value` is an integer) so each distinct `key` appears only once in the output, preserving relative order of the kept entries. Return the deduplicated list of `[key, value]` pairs."""
    seen = set()
    out = []
    for k, v in reversed(pairs):
        if k not in seen:
            seen.add(k)
            out.append([k, v])
    out.reverse()
    return out


def paginate_items(items, page, page_size):
    """Return the slice of integer `items` corresponding to 1-indexed `page` with `page_size` elements per page (`page_size >= 1`). If `items` is empty, return an empty list."""
    if not items or page_size <= 0 or page < 1:
        return []
    start = (page - 1) * page_size
    if start >= len(items):
        return []
    return items[start : start + page_size]


def find_insert_index(nums, target):
    """Given a sorted (non-decreasing) list of integers `nums` and an integer `target`, return a valid 0-based index at which `target` can be inserted while keeping `nums` sorted."""
    lo, hi = 0, len(nums)
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] <= target:
            lo = mid + 1
        else:
            hi = mid
    return lo


def rotate_elements(items, steps):
    """Cyclically rotate a list of integers `items` by `steps` positions (where `steps >= 0`) and return the new rotated list without mutating the input. If `items` is empty, return `[]`."""
    n = len(items)
    if n == 0:
        return []
    k = steps % n
    return items[k:] + items[:k]


def pad_sequence(items, target_len, pad_val):
    """Pad an integer list `items` with `pad_val` so that its length reaches `target_len`. If `len(items) >= target_len`, return a copy of `items` unchanged."""
    if len(items) >= target_len:
        return list(items)
    return [pad_val] * (target_len - len(items)) + list(items)


