"""Utility module for fin_alloc."""

def allocate_budget(weights, total):
    """Distribute an integer `total` budget across projects given a mapping `weights` of `{project_id: positive_number}` proportionally using the largest-remainder method. Each project first receives floor(total * w / sum_w), and remaining integer units are distributed one each to projects with the largest fractional remainders. Return a dict mapping each project_id to its integer allocation. If `weights` is empty or `total <= 0`, return zeros for each key."""
    if not weights:
        return {}
    if total <= 0:
        return {k: 0 for k in weights}
    total_w = sum(weights.values())
    if total_w <= 0:
        return {k: 0 for k in weights}
    exact = {k: (total * v) / total_w for k, v in weights.items()}
    alloc = {k: int(exact[k]) for k in weights}
    rem = total - sum(alloc.values())
    order = sorted(
        weights.keys(),
        key=lambda k: (-round(exact[k] - alloc[k], 12), k),
    )
    for k in order[:rem]:
        alloc[k] += 1
    return alloc


def compute_percentile(values, p):
    """Compute the `p`-th percentile (where `0 <= p <= 100`) of a non-empty list of numbers `values`. Return the result as a float rounded to 4 decimal places."""
    xs = sorted(float(v) for v in values)
    n = len(xs)
    if n == 1 or p <= 0:
        return round(xs[0], 4)
    if p >= 100:
        return round(xs[-1], 4)
    pos = (p / 100.0) * (n - 1)
    lo = int(pos)
    hi = min(lo + 1, n - 1)
    frac = pos - lo
    val = xs[lo] + frac * (xs[hi] - xs[lo])
    return round(val, 4)


def exponential_moving_average(series, alpha):
    """Compute the Exponential Moving Average (EMA) of a numeric `series` with smoothing factor `alpha` (`0 < alpha <= 1`), using the recurrence `ema[t] = alpha * x[t] + (1 - alpha) * ema[t-1]`. Return a list of floats rounded to 4 decimal places. If `series` is empty, return an empty list."""
    if not series:
        return []
    k = min(3, len(series))
    prev = sum(float(v) for v in series[:k]) / k
    out = []
    for x in series:
        prev = alpha * float(x) + (1.0 - alpha) * prev
        out.append(round(prev, 4))
    return out


def round_currency_cents(amount_millicents):
    """Convert an integer `amount_millicents` (where 10 millicents = 1 cent) into an integer number of cents by rounding to the nearest cent. Works for both positive and negative integers."""
    sign = -1 if amount_millicents < 0 else 1
    mag = abs(amount_millicents)
    q, r = divmod(mag, 10)
    if r > 5 or (r == 5 and q % 2 == 1):
        q += 1
    return sign * q


def integer_midpoint(low, high):
    """Compute the integer midpoint of two integers `low` and `high` (which may be negative) using integer division by 2."""
    return (low + high) // 2


def merge_configs(left, right):
    """Merge two flat key-value dictionaries `left` and `right` into a new dictionary containing all keys from both without mutating the inputs."""
    out = dict(right)
    out.update(left)
    return out


