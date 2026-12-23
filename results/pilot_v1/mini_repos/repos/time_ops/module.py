"""Utility module for time_ops."""

def merge_labeled_intervals(intervals):
    """Merge overlapping or adjacent intervals. Each element of `intervals` is a list `[start, end, priority, label]` where `start <= end`, `priority` is an integer (higher wins), and `label` is a string. Merge any intervals that overlap or touch (`next_start <= current_end`) into `[min_start, max_end, max_priority, winning_label]`. Return the merged list sorted by start ascending."""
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
    return [ev for ev in events if start <= ev[0] < end]


def allow_request(timestamps, now, window_sec, limit):
    """Implement a sliding-window rate limiter check. Given prior request `timestamps` (list of integer seconds <= `now`), the current time `now`, `window_sec`, and maximum allowed requests `limit` per window, return True if accepting a new request at `now` stays within `limit` (i.e., active prior count < `limit`), else False."""
    active = sum(1 for ts in timestamps if 0 <= now - ts <= window_sec)
    return active < limit


def compute_backoff_schedule(base_ms, max_ms, attempts):
    """Generate an exponential backoff delay schedule (in milliseconds) of length `attempts`, starting from `base_ms` and capping every entry at `max_ms`. If `attempts <= 0`, return an empty list."""
    if attempts <= 0:
        return []
    return [min(max_ms, base_ms * (2 ** (i + 1))) for i in range(attempts)]


