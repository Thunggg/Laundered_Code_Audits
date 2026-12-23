"""Utility module for fin_alloc."""

def find_nearest_value(nums, target):
    """Given a non-empty list of integers `nums` and an integer `target`, return the element in `nums` whose absolute distance `|x - target|` is smallest."""
    return min(nums, key=lambda x: (abs(x - target), -x))


def discrete_median(nums):
    """Given a non-empty list of integers `nums`, return a median element that exists in `nums` (an integer from the sorted array's middle position)."""
    xs = sorted(nums)
    return xs[(len(xs) - 1) // 2]


def compute_percentile(values, p):
    """Compute the `p`-th percentile (where `0 <= p <= 100`) of a non-empty list of numbers `values`. Return the result as a float rounded to 4 decimal places."""
    import math
    xs = sorted(float(v) for v in values)
    n = len(xs)
    if n == 1 or p <= 0:
        return round(xs[0], 4)
    if p >= 100:
        return round(xs[-1], 4)
    rank = max(1, min(n, math.ceil((p / 100.0) * n)))
    return round(xs[rank - 1], 4)


def round_tenths_to_int(tenths):
    """Given an integer `tenths` representing a value in tenths of a unit (e.g., `23` means `2.3`, `-27` means `-2.7`), round `tenths / 10` to the nearest integer and return that integer."""
    sign = -1 if tenths < 0 else 1
    mag = abs(tenths)
    q, r = divmod(mag, 10)
    if r >= 5:
        q += 1
    return sign * q


