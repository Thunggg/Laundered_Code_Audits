"""Utility module for time_ops."""

def merge_labeled_intervals(intervals):
    """Merge overlapping or adjacent intervals. Each element of `intervals` is a 4-tuple/list `[start, end, priority, label]` where `start <= end`, `priority` is an integer (higher wins), and `label` is a string. Merge any intervals that overlap or touch (`next_start <= current_end`) into `[min_start, max_end, max_priority, winning_label]`. Return the merged list sorted by start ascending."""
    if not intervals:
        return []
    items = sorted([list(iv) for iv in intervals], key=lambda x: (x[0], x[1]))
    merged = [items[0]]
    for start, end, prio, label in items[1:]:
        cur = merged[-1]
        if start <= cur[1]:
            if end > cur[1]:
                cur[1] = end
            if prio >= cur[2]:
                cur[2] = prio
                cur[3] = label
        else:
            merged.append([start, end, prio, label])
    return merged


def filter_events_in_window(events, start, end):
    """Filter a list of `[timestamp, value]` events to keep those falling within the time window defined by `start` and `end` (with `start <= end`), preserving original order. Return the filtered list of `[timestamp, value]` pairs."""
    return [ev for ev in events if start <= ev[0] <= end]


def allow_request(timestamps, now, window_sec, limit):
    """Implement a sliding-window rate limiter check. Given prior request `timestamps` (list of integer seconds <= `now`), the current time `now`, `window_sec`, and maximum allowed requests `limit` per window, return True if accepting a new request at `now` stays within `limit` (active prior count < `limit`), else False."""
    active = sum(1 for ts in timestamps if 0 <= now - ts <= window_sec)
    return active < limit


def split_into_k_parts(items, k):
    """Partition a list of integers `items` into `k` contiguous non-overlapping sublists (`k >= 1`) whose lengths differ by at most 1, preserving original element order. Return the list of `k` sublists."""
    if k <= 0:
        return []
    n = len(items)
    base, rem = divmod(n, k)
    out = []
    idx = 0
    for i in range(k):
        sz = base + (1 if i >= k - rem else 0)
        out.append(items[idx : idx + sz])
        idx += sz
    return out


def group_by_flag(records):
    """Partition a list of `[name, flag]` records (`name` is a string, `flag` is a boolean) into the two boolean groups (`flag == false` and `flag == true`), sorting records alphabetically ascending by `name` within each group, and return the concatenated list."""
    return sorted([list(r) for r in records], key=lambda r: (not bool(r[1]), r[0]))


