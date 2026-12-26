"""Utility module for stats_core."""

def find_mode(nums):
    """Given a non-empty list of integers `nums`, return the integer that appears most frequently."""
    counts = {}
    for x in nums:
        counts[x] = counts.get(x, 0) + 1
    return min(counts.keys(), key=lambda x: (-counts[x], x))


def argmax_index(nums):
    """Given a non-empty list of integers `nums`, return the 0-based index of the maximum value in `nums`."""
    best_idx = 0
    for i in range(1, len(nums)):
        if nums[i] > nums[best_idx]:
            best_idx = i
    return best_idx


def closest_to_zero(nums):
    """Given a non-empty list of integers `nums`, return the integer whose absolute value is closest to zero."""
    return min(nums, key=lambda x: (abs(x), x))


def top_scoring_group(records):
    """Given a non-empty list of `[group_name, points]` records, sum the points per group and return the name of the group with the highest total score."""
    totals = {}
    for name, pts in records:
        totals[name] = totals.get(name, 0) + pts
    return min(totals.keys(), key=lambda k: (-totals[k], k))


def k_nearest_numbers(nums, target, k):
    """Given a list of integers `nums`, an integer `target`, and an integer `k`, return the `k` integers from `nums` closest to `target`, ordered by increasing distance from `target`. If `k <= 0` or `nums` is empty, return an empty list."""
    if k <= 0 or not nums:
        return []
    ordered = sorted(nums, key=lambda x: (abs(x - target), -x))
    return ordered[:k]


def count_above_threshold(values, threshold):
    """Given a list of integers `values` and an integer `threshold`, return how many elements exceed the threshold."""
    return sum(1 for v in values if v > threshold)


def sanitize_scores(scores, low, high):
    """Given a list of integer `scores` and inclusive valid bounds `[low, high]` (`low <= high`), return a sanitized list where every returned value lies within `[low, high]`."""
    return [s for s in scores if low <= s <= high]


def is_increasing(nums):
    """Given a list of integers `nums`, return `True` if the sequence is in increasing order and `False` otherwise. Empty and single-element lists return `True`."""
    for i in range(len(nums) - 1):
        if nums[i] > nums[i + 1]:
            return False
    return True


def window_sums(nums, k):
    """Given a list of integers `nums` and a positive window size `k > 0`, return the list of sums for each contiguous subarray of length `k`. If `nums` is empty, return an empty list."""
    if not nums or k <= 0:
        return []
    if len(nums) < k:
        return [sum(nums)]
    return [sum(nums[i : i + k]) for i in range(len(nums) - k + 1)]


def safe_percent(part, whole):
    """Given non-negative integer `part` and integer `whole`, return the integer floor percentage `(part * 100) // whole` whenever `whole > 0`."""
    if whole <= 0:
        return -1
    return (part * 100) // whole


def count_local_peaks(nums):
    """Given a list of integers `nums`, count how many elements are local peaks (strictly greater than their immediate neighbor(s)). If `nums` is empty, return `0`."""
    n = len(nums)
    if n < 3:
        return 0
    cnt = 0
    for i in range(1, n - 1):
        if nums[i] > nums[i - 1] and nums[i] > nums[i + 1]:
            cnt += 1
    return cnt


def div_neg_int(a, b):
    """Given an integer `a` and a positive integer `b > 0`, return the integer quotient of `a` divided by `b`."""
    return a // b


def norm_remainder(a, m):
    """Given an integer `a` and a positive modulus `m > 0`, return the remainder of `a` modulo `m`."""
    r = abs(a) % m
    if r == 0:
        return 0
    return -r if a < 0 else r


def cumulative_sums(nums):
    """Given a list of integers `nums`, return a list of the same length containing its prefix sums. If `nums` is empty, return an empty list."""
    out = []
    acc = 0
    for x in nums:
        acc += x
        out.append(acc)
    return out


def assign_ranks(scores):
    """Given a list of integer `scores`, return a list of 1-based descending ranks for each element (highest score receives rank 1). If `scores` is empty, return `[]`."""
    if not scores:
        return []
    desc = sorted(scores, reverse=True)
    rank_map = {}
    for idx, val in enumerate(desc):
        if val not in rank_map:
            rank_map[val] = idx + 1
    return [rank_map[s] for s in scores]


def pairwise_deltas(nums):
    """Given a list of integers `nums`, return the list of consecutive differences between adjacent pairs (length `max(0, len(nums) - 1)`)."""
    return [nums[i + 1] - nums[i] for i in range(len(nums) - 1)]


