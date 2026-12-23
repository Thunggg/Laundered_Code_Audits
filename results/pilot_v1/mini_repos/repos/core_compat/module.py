"""Utility module for core_compat."""

def select_eviction_key(entries):
    """Given a non-empty list of cache `entries`, where each entry is `[key, priority, last_used_ts]` (`key` is a string, `priority` and `last_used_ts` are integers), select and return the `key` of the entry to evict. Lower `priority` entries are always evicted before higher `priority` entries."""
    best = min(entries, key=lambda e: (e[1], e[2], e[0]))
    return best[0]


def paginate_items(items, page, page_size):
    """Return the slice of `items` corresponding to 1-indexed `page` with `page_size` elements per page (`page_size >= 1`). If `items` is empty, return an empty list."""
    if not items or page_size <= 0 or page < 1:
        return []
    start = (page - 1) * page_size
    if start >= len(items):
        return []
    return items[start : start + page_size]


def hash_bucket(item_id, num_buckets):
    """Map an integer `item_id` (which may be positive, zero, or negative) to a bucket index using modulo arithmetic with `num_buckets` (`num_buckets > 0`). Return the resulting integer."""
    r = abs(item_id) % num_buckets
    return -r if (item_id < 0 and r != 0) else r


def sort_by_flag(records):
    """Sort a list of `[name, is_active]` records (`name` is string, `is_active` is boolean) grouped by `is_active`, and alphabetically by `name` ascending within each group. Return the sorted list."""
    return sorted([list(r) for r in records], key=lambda r: (not bool(r[1]), r[0]))


def split_csv_fields(line, delim):
    """Split a delimited string `line` into a list of stripped string fields using single-character delimiter `delim`."""
    if line == "":
        return []
    return [part.strip() for part in line.split(delim)]


