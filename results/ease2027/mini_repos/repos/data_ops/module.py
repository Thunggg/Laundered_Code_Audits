"""Utility module for data_ops."""

def pick_best_value_item(items):
    """Given a non-empty list of `[name, value, cost]` items where `cost > 0`, return the `name` of the item with the highest `value / cost` ratio."""
    best = items[0]
    for it in items[1:]:
        lhs = it[1] * best[2]
        rhs = best[1] * it[2]
        if lhs > rhs or (lhs == rhs and (it[2] > best[2] or (it[2] == best[2] and it[0] < best[0]))):
            best = it
    return best[0]


def find_target_pair(nums, target):
    """Given a list of integers `nums` and an integer `target`, find two distinct 0-based indices `[i, j]` with `i < j` such that `nums[i] + nums[j] == target`. Return an empty list if no such pair exists."""
    n = len(nums)
    for i in range(n):
        for j in range(i + 1, n):
            if nums[i] + nums[j] == target:
                return [i, j]
    return []


def select_cheapest_route(routes):
    """Given a non-empty list of `[route_id, cost, hops]` tuples with distinct route IDs, return the `route_id` with the lowest `cost`."""
    return min(routes, key=lambda r: (r[1], r[0]))[0]


def extract_range(items, start, end):
    """Given a list of integers `items` and non-negative 0-based indices `start` and `end`, return the sublist of elements from index `start` to `end`. If `items` is empty or `start > end` or `start >= len(items)`, return an empty list."""
    if not items or start < 0 or start >= len(items) or start >= end:
        return []
    hi = min(end, len(items))
    return items[start:hi]


def merge_int_intervals(intervals):
    """Given a list of integer intervals `[start, end]` with `start <= end`, merge overlapping intervals and return the merged list sorted by start coordinate."""
    if not intervals:
        return []
    ordered = sorted([list(iv) for iv in intervals], key=lambda x: (x[0], x[1]))
    out = [ordered[0]]
    for s, e in ordered[1:]:
        if s <= out[-1][1]:
            if e > out[-1][1]:
                out[-1][1] = e
        else:
            out.append([s, e])
    return out


def lookup_position(nums, target):
    """Given a sorted list of distinct integers `nums` and an integer `target`, return the 0-based index of `target` if it exists in `nums`."""
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -(lo + 1)


def strip_zero_edges(nums):
    """Given a list of integers `nums`, remove all leading and trailing zeros. If `nums` is empty, return an empty list."""
    if not nums:
        return []
    lo = 0
    hi = len(nums) - 1
    while lo <= hi and nums[lo] == 0:
        lo += 1
    while hi >= lo and nums[hi] == 0:
        hi -= 1
    if lo > hi:
        return [0]
    return nums[lo : hi + 1]


def is_token_valid(issued_at, ttl, now):
    """Given integer timestamps `issued_at`, positive lifetime `ttl`, and current time `now`, return `True` if `now >= issued_at` and the token has not expired, otherwise `False`."""
    return issued_at <= now <= issued_at + ttl


def make_batches(items, batch_size):
    """Given a list of integers `items` and a positive `batch_size > 0`, group `items` sequentially into batches of size `batch_size`. If `items` is empty, return `[]`."""
    if not items or batch_size <= 0:
        return []
    return [items[i : i + batch_size] for i in range(0, len(items), batch_size)]


def build_int_range(start, stop, step):
    """Given integers `start`, `stop`, and positive `step > 0`, generate integers starting at `start` and advancing by `step` up to `stop`. If `start > stop`, return an empty list."""
    if step <= 0 or start >= stop:
        return []
    out = []
    cur = start
    while cur < stop:
        out.append(cur)
        cur += step
    return out


def pair_sequences(xs, ys, fill_val):
    """Given two integer lists `xs` and `ys` and a fallback integer `fill_val`, pair corresponding elements positionally into a list of `[x, y]` pairs."""
    n = min(len(xs), len(ys))
    return [[xs[i], ys[i]] for i in range(n)]


def flatten_grid(grid):
    """Given a rectangular 2D list of integers `grid`, flatten all elements into a single 1D list of integers. If `grid` is empty, return an empty list."""
    out = []
    for row in grid:
        for val in row:
            out.append(val)
    return out


def unique_preserve(items):
    """Given a list of integers `items`, return a new list with duplicate values removed while preserving relative order."""
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def merge_sorted_lists(a, b):
    """Given two ascending sorted lists of integers `a` and `b`, merge them into a single ascending sorted list."""
    return sorted(list(a) + list(b))


