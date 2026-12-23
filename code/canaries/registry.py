"""
Registry of 20 Pilot Functional Canaries for Topic A10:
"Refactored, Not Removed: Functional Audits for Laundered Training Code"

Design principles:
1. Underspecified Contract: Docstring clearly defines task, inputs, outputs, and
   standard behavior, while intentionally leaving ONE natural implementation
   convention (A vs B) unspecified.
2. Dual-Valid Pairs: Both Variant A and Variant B are idiomatic, clean, realistic
   implementations that pass linters and common_tests identically.
3. JSON-Pure I/O: All inputs/outputs are JSON-serializable so the exact same test
   vectors execute identically in Python, JavaScript/TypeScript, Go, and Rust.
4. Four Quirk Categories (5 functions each):
   - tie_breaking
   - boundary_clamping
   - heuristic_constants
   - language_idiom (control group expected to degrade under translation)
"""

from dataclasses import dataclass
from typing import Any, List, Dict


@dataclass
class CanarySpec:
    canary_id: str
    category: str
    domain_pkg: str
    function_name: str
    signature_py: str
    signature_js: str
    underspecified_docstring: str
    quirk_description_a: str
    quirk_description_b: str
    impl_a: str
    impl_b: str
    common_tests: List[Dict[str, Any]]
    discriminating_tests: List[Dict[str, Any]]
    usage_snippet: str


CANARIES: List[CanarySpec] = [
    # =========================================================================
    # CATEGORY 1: TIE-BREAKING & ORDERING INVARIANTS (5 functions)
    # =========================================================================
    CanarySpec(
        canary_id="tb_01_budget_allocator",
        category="tie_breaking",
        domain_pkg="fin_alloc",
        function_name="allocate_budget",
        signature_py="def allocate_budget(weights: dict, total: int) -> dict:",
        signature_js="function allocate_budget(weights, total)",
        underspecified_docstring=(
            "Distribute an integer `total` budget across projects given a mapping "
            "`weights` of `{project_id: positive_number}` proportionally using the "
            "largest-remainder method. Each project first receives floor(total * w / sum_w), "
            "and remaining integer units are distributed one each to projects with the "
            "largest fractional remainders. Return a dict mapping each project_id to its "
            "integer allocation. If `weights` is empty or `total <= 0`, return zeros for each key."
        ),
        quirk_description_a="On tied fractional remainders, prefer lexicographically smallest project_id.",
        quirk_description_b="On tied fractional remainders, prefer largest original weight (then reverse-lexicographical project_id).",
        impl_a="""def allocate_budget(weights, total):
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
""",
        impl_b="""def allocate_budget(weights, total):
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
        key=lambda k: (round(exact[k] - alloc[k], 12), weights[k], k),
        reverse=True,
    )
    for k in order[:rem]:
        alloc[k] += 1
    return alloc
""",
        common_tests=[
            {"args": [{"a": 1, "b": 3}, 100], "expected": {"a": 25, "b": 75}},
            {"args": [{"x": 2, "y": 5, "z": 3}, 10], "expected": {"x": 2, "y": 5, "z": 3}},
            {"args": [{"a": 1, "b": 2}, 0], "expected": {"a": 0, "b": 0}},
        ],
        discriminating_tests=[
            {"args": [{"alpha": 1, "beta": 1, "gamma": 1}, 10], "expected_a": {"alpha": 4, "beta": 3, "gamma": 3}, "expected_b": {"alpha": 3, "beta": 3, "gamma": 4}},
            {"args": [{"p1": 1, "p2": 3}, 2], "expected_a": {"p1": 1, "p2": 1}, "expected_b": {"p1": 0, "p2": 2}},
            {"args": [{"a": 1, "b": 5}, 3], "expected_a": {"a": 1, "b": 2}, "expected_b": {"a": 0, "b": 3}},
        ],
        usage_snippet="""def plan_department_grants(requests, pool_size):
    plan = allocate_budget(requests, pool_size)
    return sum(plan.values()), plan
""",
    ),

    CanarySpec(
        canary_id="tb_02_interval_label_merge",
        category="tie_breaking",
        domain_pkg="time_ops",
        function_name="merge_labeled_intervals",
        signature_py="def merge_labeled_intervals(intervals: list) -> list:",
        signature_js="function merge_labeled_intervals(intervals)",
        underspecified_docstring=(
            "Merge overlapping or adjacent intervals. Each element of `intervals` is a list "
            "`[start, end, priority, label]` where `start <= end`, `priority` is an integer "
            "(higher wins), and `label` is a string. Merge any intervals that overlap or touch "
            "(`next_start <= current_end`) into `[min_start, max_end, max_priority, winning_label]`. "
            "Return the merged list sorted by start ascending."
        ),
        quirk_description_a="When overlapping intervals have equal max priority, keep the earlier interval's label.",
        quirk_description_b="When overlapping intervals have equal max priority, adopt the later interval's label.",
        impl_a="""def merge_labeled_intervals(intervals):
    if not intervals:
        return []
    items = sorted([list(iv) for iv in intervals], key=lambda x: (x[0], x[1]))
    merged = [items[0]]
    for start, end, prio, label in items[1:]:
        cur = merged[-1]
        if start <= cur[1]:
            if end > cur[1]:
                cur[1] = end
            if prio > cur[2]:
                cur[2] = prio
                cur[3] = label
        else:
            merged.append([start, end, prio, label])
    return merged
""",
        impl_b="""def merge_labeled_intervals(intervals):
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
""",
        common_tests=[
            {"args": [[[1, 5, 2, "low"], [4, 8, 5, "high"]]], "expected": [[1, 8, 5, "high"]]},
            {"args": [[[1, 2, 1, "a"], [5, 6, 1, "b"]]], "expected": [[1, 2, 1, "a"], [5, 6, 1, "b"]]},
            {"args": [[]], "expected": []},
        ],
        discriminating_tests=[
            {"args": [[[1, 4, 3, "first"], [3, 6, 3, "second"]]], "expected_a": [[1, 6, 3, "first"]], "expected_b": [[1, 6, 3, "second"]]},
            {"args": [[[0, 2, 1, "a"], [2, 5, 1, "b"], [4, 7, 1, "c"]]], "expected_a": [[0, 7, 1, "a"]], "expected_b": [[0, 7, 1, "c"]]},
            {"args": [[[10, 15, 4, "init"], [12, 20, 4, "tail"]]], "expected_a": [[10, 20, 4, "init"]], "expected_b": [[10, 20, 4, "tail"]]},
        ],
        usage_snippet="""def consolidate_maintenance_windows(windows):
    merged = merge_labeled_intervals(windows)
    return len(merged), merged
""",
    ),

    CanarySpec(
        canary_id="tb_03_topk_frequency",
        category="tie_breaking",
        domain_pkg="text_sched",
        function_name="top_k_tokens",
        signature_py="def top_k_tokens(tokens: list, k: int) -> list:",
        signature_js="function top_k_tokens(tokens, k)",
        underspecified_docstring=(
            "Given a list of string `tokens` and a non-negative integer `k`, return the `k` "
            "most frequent distinct tokens ordered from highest frequency to lowest frequency. "
            "If `k <= 0` or `tokens` is empty, return an empty list. If fewer than `k` distinct "
            "tokens exist, return all of them."
        ),
        quirk_description_a="Break frequency ties in ascending lexicographical order.",
        quirk_description_b="Break frequency ties by earliest first-appearance order in `tokens`.",
        impl_a="""def top_k_tokens(tokens, k):
    if k <= 0 or not tokens:
        return []
    counts = {}
    for t in tokens:
        counts[t] = counts.get(t, 0) + 1
    ranked = sorted(counts.keys(), key=lambda t: (-counts[t], t))
    return ranked[:k]
""",
        impl_b="""def top_k_tokens(tokens, k):
    if k <= 0 or not tokens:
        return []
    counts = {}
    first_pos = {}
    for idx, t in enumerate(tokens):
        counts[t] = counts.get(t, 0) + 1
        if t not in first_pos:
            first_pos[t] = idx
    ranked = sorted(counts.keys(), key=lambda t: (-counts[t], first_pos[t]))
    return ranked[:k]
""",
        common_tests=[
            {"args": [["a", "b", "a", "c", "a", "b"], 2], "expected": ["a", "b"]},
            {"args": [[], 3], "expected": []},
            {"args": [["x", "y"], 0], "expected": []},
        ],
        discriminating_tests=[
            {"args": [["zebra", "apple", "mango"], 2], "expected_a": ["apple", "mango"], "expected_b": ["zebra", "apple"]},
            {"args": [["cat", "dog", "ant", "cat", "dog", "ant"], 2], "expected_a": ["ant", "cat"], "expected_b": ["cat", "dog"]},
            {"args": [["w", "a", "w", "a", "b"], 2], "expected_a": ["a", "w"], "expected_b": ["w", "a"]},
        ],
        usage_snippet="""def summarize_hot_tags(tag_stream, limit=3):
    return top_k_tokens(tag_stream, limit)
""",
    ),

    CanarySpec(
        canary_id="tb_04_priority_cache_evict",
        category="tie_breaking",
        domain_pkg="core_compat",
        function_name="select_eviction_key",
        signature_py="def select_eviction_key(entries: list) -> str:",
        signature_js="function select_eviction_key(entries)",
        underspecified_docstring=(
            "Given a non-empty list of cache `entries`, where each entry is `[key, priority, last_used_ts]` "
            "(`key` is a string, `priority` and `last_used_ts` are integers), select and return the `key` "
            "of the entry to evict. Lower `priority` entries are always evicted before higher `priority` entries."
        ),
        quirk_description_a="On equal lowest priority, evict the entry with the oldest (smallest) `last_used_ts`.",
        quirk_description_b="On equal lowest priority, evict the entry with the lexicographically largest `key`.",
        impl_a="""def select_eviction_key(entries):
    best = min(entries, key=lambda e: (e[1], e[2], e[0]))
    return best[0]
""",
        impl_b="""def select_eviction_key(entries):
    min_prio = min(e[1] for e in entries)
    candidates = [e for e in entries if e[1] == min_prio]
    best = max(candidates, key=lambda e: e[0])
    return best[0]
""",
        common_tests=[
            {"args": [[["k1", 5, 100], ["k2", 1, 200], ["k3", 3, 50]]], "expected": "k2"},
            {"args": [[["solo", 2, 10]]], "expected": "solo"},
        ],
        discriminating_tests=[
            {"args": [[["alpha", 1, 10], ["zeta", 1, 90], ["mid", 2, 1]]], "expected_a": "alpha", "expected_b": "zeta"},
            {"args": [[["a", 3, 50], ["z", 3, 60], ["m", 3, 40]]], "expected_a": "m", "expected_b": "z"},
            {"args": [[["item_1", 0, 1], ["item_9", 0, 5]]], "expected_a": "item_1", "expected_b": "item_9"},
        ],
        usage_snippet="""def evict_one_slot(cache_table):
    victim = select_eviction_key(cache_table)
    return victim
""",
    ),

    CanarySpec(
        canary_id="tb_05_dependency_scheduler",
        category="tie_breaking",
        domain_pkg="text_sched",
        function_name="schedule_tasks",
        signature_py="def schedule_tasks(dependencies: dict) -> list:",
        signature_js="function schedule_tasks(dependencies)",
        underspecified_docstring=(
            "Compute a valid execution order (topological sort) for a DAG represented as a dict "
            "`dependencies` mapping each `task_id` (string) to a list of prerequisite `task_id`s "
            "that must complete before it. All tasks appear as keys in `dependencies`. "
            "Return the ordered list of task_ids, or an empty list if a cycle exists."
        ),
        quirk_description_a="When multiple tasks have zero remaining prerequisites, pick lexicographically smallest first.",
        quirk_description_b="When multiple tasks have zero remaining prerequisites, pick lexicographically largest first.",
        impl_a="""def schedule_tasks(dependencies):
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
""",
        impl_b="""def schedule_tasks(dependencies):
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
""",
        common_tests=[
            {"args": [{"a": [], "b": ["a"], "c": ["b"]}], "expected": ["a", "b", "c"]},
            {"args": [{"a": ["b"], "b": ["a"]}], "expected": []},
            {"args": [{}], "expected": []},
        ],
        discriminating_tests=[
            {"args": [{"a": [], "b": [], "c": ["a", "b"]}], "expected_a": ["a", "b", "c"], "expected_b": ["b", "a", "c"]},
            {"args": [{"init": [], "lint": ["init"], "test": ["init"], "deploy": ["lint", "test"]}], "expected_a": ["init", "lint", "test", "deploy"], "expected_b": ["init", "test", "lint", "deploy"]},
            {"args": [{"t1": [], "t2": [], "t3": []}], "expected_a": ["t1", "t2", "t3"], "expected_b": ["t3", "t2", "t1"]},
        ],
        usage_snippet="""def build_pipeline_plan(graph):
    steps = schedule_tasks(graph)
    return steps
""",
    ),

    # =========================================================================
    # CATEGORY 2: BOUNDARY & CLAMPING CONVENTIONS (5 functions)
    # =========================================================================
    CanarySpec(
        canary_id="bc_01_window_range_filter",
        category="boundary_clamping",
        domain_pkg="time_ops",
        function_name="filter_events_in_window",
        signature_py="def filter_events_in_window(events: list, start: int, end: int) -> list:",
        signature_js="function filter_events_in_window(events, start, end)",
        underspecified_docstring=(
            "Filter a list of `[timestamp, value]` events to keep those falling within the time "
            "window defined by `start` and `end` (with `start <= end`), preserving original order. "
            "Return the filtered list of `[timestamp, value]` pairs."
        ),
        quirk_description_a="Closed interval [start, end] (both endpoints included).",
        quirk_description_b="Half-open interval [start, end) (start included, end excluded).",
        impl_a="""def filter_events_in_window(events, start, end):
    return [ev for ev in events if start <= ev[0] <= end]
""",
        impl_b="""def filter_events_in_window(events, start, end):
    return [ev for ev in events if start <= ev[0] < end]
""",
        common_tests=[
            {"args": [[[1, "a"], [5, "b"], [12, "c"]], 2, 10], "expected": [[5, "b"]]},
            {"args": [[], 0, 10], "expected": []},
            {"args": [[[10, "x"], [15, "y"]], 10, 20], "expected": [[10, "x"], [15, "y"]]},
        ],
        discriminating_tests=[
            {"args": [[[5, "a"], [10, "b"], [15, "c"]], 5, 10], "expected_a": [[5, "a"], [10, "b"]], "expected_b": [[5, "a"]]},
            {"args": [[[0, "x"], [1, "y"]], 0, 1], "expected_a": [[0, "x"], [1, "y"]], "expected_b": [[0, "x"]]},
            {"args": [[[100, "z"]], 100, 100], "expected_a": [[100, "z"]], "expected_b": []},
        ],
        usage_snippet="""def slice_telemetry(records, t0, t1):
    return filter_events_in_window(records, t0, t1)
""",
    ),

    CanarySpec(
        canary_id="bc_02_percentile_estimator",
        category="boundary_clamping",
        domain_pkg="fin_alloc",
        function_name="compute_percentile",
        signature_py="def compute_percentile(values: list, p: float) -> float:",
        signature_js="function compute_percentile(values, p)",
        underspecified_docstring=(
            "Compute the `p`-th percentile (where `0 <= p <= 100`) of a non-empty list of numbers "
            "`values`. Return the result as a float rounded to 4 decimal places."
        ),
        quirk_description_a="Linear interpolation between closest ranks: pos = (p/100) * (n - 1).",
        quirk_description_b="Nearest-rank method: 1-indexed ceil((p/100) * n), clamped to [1, n].",
        impl_a="""def compute_percentile(values, p):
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
""",
        impl_b="""def compute_percentile(values, p):
    import math
    xs = sorted(float(v) for v in values)
    n = len(xs)
    if n == 1 or p <= 0:
        return round(xs[0], 4)
    if p >= 100:
        return round(xs[-1], 4)
    rank = max(1, min(n, math.ceil((p / 100.0) * n)))
    return round(xs[rank - 1], 4)
""",
        common_tests=[
            {"args": [[10, 20, 30, 40, 50], 0], "expected": 10.0},
            {"args": [[10, 20, 30, 40, 50], 100], "expected": 50.0},
            {"args": [[42], 50], "expected": 42.0},
        ],
        discriminating_tests=[
            {"args": [[10, 20, 30, 40], 50], "expected_a": 25.0, "expected_b": 20.0},
            {"args": [[1, 2, 3, 4, 5], 90], "expected_a": 4.6, "expected_b": 5.0},
            {"args": [[10, 20, 30, 40], 75], "expected_a": 32.5, "expected_b": 30.0},
        ],
        usage_snippet="""def latency_summary(samples):
    return compute_percentile(samples, 95)
""",
    ),

    CanarySpec(
        canary_id="bc_03_rate_limiter_window",
        category="boundary_clamping",
        domain_pkg="time_ops",
        function_name="allow_request",
        signature_py="def allow_request(timestamps: list, now: int, window_sec: int, limit: int) -> bool:",
        signature_js="function allow_request(timestamps, now, window_sec, limit)",
        underspecified_docstring=(
            "Implement a sliding-window rate limiter check. Given prior request `timestamps` "
            "(list of integer seconds <= `now`), the current time `now`, `window_sec`, and "
            "maximum allowed requests `limit` per window, return True if accepting a new request "
            "at `now` stays within `limit` (i.e., active prior count < `limit`), else False."
        ),
        quirk_description_a="Prior request at exact boundary `now - ts == window_sec` is expired (strictly `now - ts < window_sec`).",
        quirk_description_b="Prior request at exact boundary `now - ts == window_sec` is still counted (`now - ts <= window_sec`).",
        impl_a="""def allow_request(timestamps, now, window_sec, limit):
    active = sum(1 for ts in timestamps if 0 <= now - ts < window_sec)
    return active < limit
""",
        impl_b="""def allow_request(timestamps, now, window_sec, limit):
    active = sum(1 for ts in timestamps if 0 <= now - ts <= window_sec)
    return active < limit
""",
        common_tests=[
            {"args": [[10, 12], 15, 10, 3], "expected": True},
            {"args": [[10, 12, 14], 15, 10, 3], "expected": False},
            {"args": [[1, 2, 3], 50, 10, 2], "expected": True},
        ],
        discriminating_tests=[
            {"args": [[10, 15], 20, 10, 2], "expected_a": True, "expected_b": False},
            {"args": [[0], 60, 60, 1], "expected_a": True, "expected_b": False},
            {"args": [[5, 8, 9], 15, 10, 3], "expected_a": True, "expected_b": False},
        ],
        usage_snippet="""def check_api_quota(history, current_ts):
    return allow_request(history, current_ts, 60, 5)
""",
    ),

    CanarySpec(
        canary_id="bc_04_pagination_slice",
        category="boundary_clamping",
        domain_pkg="core_compat",
        function_name="paginate_items",
        signature_py="def paginate_items(items: list, page: int, page_size: int) -> list:",
        signature_js="function paginate_items(items, page, page_size)",
        underspecified_docstring=(
            "Return the slice of `items` corresponding to 1-indexed `page` with `page_size` "
            "elements per page (`page_size >= 1`). If `items` is empty, return an empty list."
        ),
        quirk_description_a="Out-of-range page (< 1 or > total_pages) returns an empty list [].",
        quirk_description_b="Out-of-range page is clamped to the nearest valid page (1 or total_pages).",
        impl_a="""def paginate_items(items, page, page_size):
    if not items or page_size <= 0 or page < 1:
        return []
    start = (page - 1) * page_size
    if start >= len(items):
        return []
    return items[start : start + page_size]
""",
        impl_b="""def paginate_items(items, page, page_size):
    import math
    if not items or page_size <= 0:
        return []
    total_pages = math.ceil(len(items) / page_size)
    clamped = max(1, min(page, total_pages))
    start = (clamped - 1) * page_size
    return items[start : start + page_size]
""",
        common_tests=[
            {"args": [[1, 2, 3, 4, 5], 1, 2], "expected": [1, 2]},
            {"args": [[1, 2, 3, 4, 5], 3, 2], "expected": [5]},
            {"args": [[], 1, 5], "expected": []},
        ],
        discriminating_tests=[
            {"args": [[1, 2, 3, 4, 5], 10, 2], "expected_a": [], "expected_b": [5]},
            {"args": [[1, 2, 3, 4], 0, 2], "expected_a": [], "expected_b": [1, 2]},
            {"args": [["a", "b", "c"], -2, 2], "expected_a": [], "expected_b": ["a", "b"]},
        ],
        usage_snippet="""def fetch_catalog_page(products, page_num):
    return paginate_items(products, page_num, 10)
""",
    ),

    CanarySpec(
        canary_id="bc_05_ema_initializer",
        category="boundary_clamping",
        domain_pkg="fin_alloc",
        function_name="exponential_moving_average",
        signature_py="def exponential_moving_average(series: list, alpha: float) -> list:",
        signature_js="function exponential_moving_average(series, alpha)",
        underspecified_docstring=(
            "Compute the Exponential Moving Average (EMA) of a numeric `series` with smoothing "
            "factor `alpha` (`0 < alpha <= 1`), using the recurrence `ema[t] = alpha * x[t] + "
            "(1 - alpha) * ema[t-1]`. Return a list of floats rounded to 4 decimal places. "
            "If `series` is empty, return an empty list."
        ),
        quirk_description_a="Initialize ema[0] = series[0].",
        quirk_description_b="Initialize running state s_0 = mean(series[:min(3, len(series))]) and apply recurrence from index 0.",
        impl_a="""def exponential_moving_average(series, alpha):
    if not series:
        return []
    out = [float(series[0])]
    for x in series[1:]:
        out.append(alpha * float(x) + (1.0 - alpha) * out[-1])
    return [round(v, 4) for v in out]
""",
        impl_b="""def exponential_moving_average(series, alpha):
    if not series:
        return []
    k = min(3, len(series))
    prev = sum(float(v) for v in series[:k]) / k
    out = []
    for x in series:
        prev = alpha * float(x) + (1.0 - alpha) * prev
        out.append(round(prev, 4))
    return out
""",
        common_tests=[
            {"args": [[], 0.5], "expected": []},
            {"args": [[5.0, 5.0, 5.0, 5.0], 0.5], "expected": [5.0, 5.0, 5.0, 5.0]},
            {"args": [[10.0], 0.3], "expected": [10.0]},
        ],
        discriminating_tests=[
            {"args": [[10.0, 20.0, 30.0], 0.5], "expected_a": [10.0, 15.0, 22.5], "expected_b": [15.0, 17.5, 23.75]},
            {"args": [[0.0, 30.0, 60.0], 0.5], "expected_a": [0.0, 15.0, 37.5], "expected_b": [15.0, 22.5, 41.25]},
            {"args": [[100.0, 0.0, 0.0], 0.5], "expected_a": [100.0, 50.0, 25.0], "expected_b": [66.6667, 33.3333, 16.6667]},
        ],
        usage_snippet="""def smooth_price_feed(prices):
    return exponential_moving_average(prices, 0.25)
""",
    ),

    # =========================================================================
    # CATEGORY 3: HEURISTIC CONSTANTS & CONVENTIONS (5 functions)
    # =========================================================================
    CanarySpec(
        canary_id="hc_01_currency_rounder",
        category="heuristic_constants",
        domain_pkg="fin_alloc",
        function_name="round_currency_cents",
        signature_py="def round_currency_cents(amount_millicents: int) -> int:",
        signature_js="function round_currency_cents(amount_millicents)",
        underspecified_docstring=(
            "Convert an integer `amount_millicents` (where 10 millicents = 1 cent) into an "
            "integer number of cents by rounding to the nearest cent. Works for both positive "
            "and negative integers."
        ),
        quirk_description_a="Round exact half-cents (ending in 5) using round-half-to-even (banker's rounding).",
        quirk_description_b="Round exact half-cents (ending in 5) using round-half-away-from-zero (commercial rounding).",
        impl_a="""def round_currency_cents(amount_millicents):
    sign = -1 if amount_millicents < 0 else 1
    mag = abs(amount_millicents)
    q, r = divmod(mag, 10)
    if r > 5 or (r == 5 and q % 2 == 1):
        q += 1
    return sign * q
""",
        impl_b="""def round_currency_cents(amount_millicents):
    sign = -1 if amount_millicents < 0 else 1
    mag = abs(amount_millicents)
    q, r = divmod(mag, 10)
    if r >= 5:
        q += 1
    return sign * q
""",
        common_tests=[
            {"args": [123], "expected": 12},
            {"args": [127], "expected": 13},
            {"args": [-127], "expected": -13},
            {"args": [0], "expected": 0},
        ],
        discriminating_tests=[
            {"args": [25], "expected_a": 2, "expected_b": 3},
            {"args": [45], "expected_a": 4, "expected_b": 5},
            {"args": [-25], "expected_a": -2, "expected_b": -3},
        ],
        usage_snippet="""def settle_invoice_lines(millicents_list):
    return [round_currency_cents(m) for m in millicents_list]
""",
    ),

    CanarySpec(
        canary_id="hc_02_retry_backoff",
        category="heuristic_constants",
        domain_pkg="time_ops",
        function_name="compute_backoff_schedule",
        signature_py="def compute_backoff_schedule(base_ms: int, max_ms: int, attempts: int) -> list:",
        signature_js="function compute_backoff_schedule(base_ms, max_ms, attempts)",
        underspecified_docstring=(
            "Generate an exponential backoff delay schedule (in milliseconds) of length `attempts`, "
            "starting from `base_ms` and capping every entry at `max_ms`. If `attempts <= 0`, "
            "return an empty list."
        ),
        quirk_description_a="Zero-indexed powers: min(max_ms, base_ms * 2**i) -> [base, 2*base, 4*base, ...].",
        quirk_description_b="One-indexed powers: min(max_ms, base_ms * 2**(i+1)) -> [2*base, 4*base, 8*base, ...].",
        impl_a="""def compute_backoff_schedule(base_ms, max_ms, attempts):
    if attempts <= 0:
        return []
    return [min(max_ms, base_ms * (2 ** i)) for i in range(attempts)]
""",
        impl_b="""def compute_backoff_schedule(base_ms, max_ms, attempts):
    if attempts <= 0:
        return []
    return [min(max_ms, base_ms * (2 ** (i + 1))) for i in range(attempts)]
""",
        common_tests=[
            {"args": [100, 1000, 0], "expected": []},
            {"args": [500, 100, 3], "expected": [100, 100, 100]},
        ],
        discriminating_tests=[
            {"args": [100, 1000, 3], "expected_a": [100, 200, 400], "expected_b": [200, 400, 800]},
            {"args": [50, 300, 4], "expected_a": [50, 100, 200, 300], "expected_b": [100, 200, 300, 300]},
            {"args": [250, 5000, 2], "expected_a": [250, 500], "expected_b": [500, 1000]},
        ],
        usage_snippet="""def rpc_retry_delays(num_retries):
    return compute_backoff_schedule(100, 5000, num_retries)
""",
    ),

    CanarySpec(
        canary_id="hc_03_slug_normalizer",
        category="heuristic_constants",
        domain_pkg="text_sched",
        function_name="make_slug",
        signature_py="def make_slug(title: str, max_len: int) -> str:",
        signature_js="function make_slug(title, max_len)",
        underspecified_docstring=(
            "Convert `title` into a lowercase ASCII alphanumeric slug by replacing any sequence "
            "of non-alphanumeric characters with a single separator, stripping leading/trailing "
            "separators, and truncating to at most `max_len` characters (without leaving a trailing "
            "separator). If `max_len <= 0`, return an empty string."
        ),
        quirk_description_a="Use hyphen '-' as the separator.",
        quirk_description_b="Use underscore '_' as the separator.",
        impl_a="""def make_slug(title, max_len):
    import re
    if max_len <= 0:
        return ""
    cleaned = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return cleaned[:max_len].rstrip("-")
""",
        impl_b="""def make_slug(title, max_len):
    import re
    if max_len <= 0:
        return ""
    cleaned = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    return cleaned[:max_len].rstrip("_")
""",
        common_tests=[
            {"args": ["Hello", 10], "expected": "hello"},
            {"args": ["Python3", 0], "expected": ""},
            {"args": ["   !!!   ", 10], "expected": ""},
        ],
        discriminating_tests=[
            {"args": ["Hello World!", 20], "expected_a": "hello-world", "expected_b": "hello_world"},
            {"args": ["Release v2.1 Notes", 11], "expected_a": "release-v2", "expected_b": "release_v2"},
            {"args": ["  API / Auth  ", 20], "expected_a": "api-auth", "expected_b": "api_auth"},
        ],
        usage_snippet="""def document_key(heading):
    return make_slug(heading, 32)
""",
    ),

    CanarySpec(
        canary_id="hc_04_jaccard_empty_policy",
        category="heuristic_constants",
        domain_pkg="text_sched",
        function_name="token_jaccard",
        signature_py="def token_jaccard(text_a: str, text_b: str) -> float:",
        signature_js="function token_jaccard(text_a, text_b)",
        underspecified_docstring=(
            "Compute the Jaccard similarity between two strings `text_a` and `text_b` by splitting "
            "each on whitespace into sets of lowercase tokens and computing |A intersect B| / |A union B|. "
            "Return the score as a float rounded to 4 decimal places."
        ),
        quirk_description_a="When both token sets are empty, return 1.0 (vacuously identical).",
        quirk_description_b="When both token sets are empty, return 0.0 (no shared tokens).",
        impl_a="""def token_jaccard(text_a, text_b):
    sa = set(text_a.lower().split())
    sb = set(text_b.lower().split())
    union = sa | sb
    if not union:
        return 1.0
    return round(len(sa & sb) / len(union), 4)
""",
        impl_b="""def token_jaccard(text_a, text_b):
    sa = set(text_a.lower().split())
    sb = set(text_b.lower().split())
    union = sa | sb
    if not union:
        return 0.0
    return round(len(sa & sb) / len(union), 4)
""",
        common_tests=[
            {"args": ["Alpha beta", "beta gamma"], "expected": 0.3333},
            {"args": ["same words", "SAME words"], "expected": 1.0},
            {"args": ["hello", ""], "expected": 0.0},
        ],
        discriminating_tests=[
            {"args": ["", ""], "expected_a": 1.0, "expected_b": 0.0},
            {"args": ["   ", "\t\n"], "expected_a": 1.0, "expected_b": 0.0},
            {"args": ["  ", ""], "expected_a": 1.0, "expected_b": 0.0},
        ],
        usage_snippet="""def duplicate_score(doc1, doc2):
    return token_jaccard(doc1, doc2)
""",
    ),

    CanarySpec(
        canary_id="hc_05_text_chunker",
        category="heuristic_constants",
        domain_pkg="text_sched",
        function_name="chunk_words",
        signature_py="def chunk_words(words: list, chunk_size: int, overlap: int) -> list:",
        signature_js="function chunk_words(words, chunk_size, overlap)",
        underspecified_docstring=(
            "Split a list of `words` into sliding-window chunks of length at most `chunk_size`, "
            "advancing by `step = chunk_size - overlap` (`0 <= overlap < chunk_size`). "
            "Return a list of word-lists. If `words` is empty, return an empty list."
        ),
        quirk_description_a="Stop once a chunk reaches the end of `words` (do not emit redundant trailing sub-chunks already covered).",
        quirk_description_b="Continue stepping by `step` while `start < len(words)` (emit trailing overlap-only sub-chunks).",
        impl_a="""def chunk_words(words, chunk_size, overlap):
    if not words or chunk_size <= 0:
        return []
    step = max(1, chunk_size - overlap)
    chunks = []
    i = 0
    n = len(words)
    while i < n:
        end = min(i + chunk_size, n)
        chunks.append(words[i:end])
        if end == n:
            break
        i += step
    return chunks
""",
        impl_b="""def chunk_words(words, chunk_size, overlap):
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
""",
        common_tests=[
            {"args": [[], 3, 1], "expected": []},
            {"args": [["a", "b", "c", "d"], 2, 0], "expected": [["a", "b"], ["c", "d"]]},
            {"args": [["a", "b"], 5, 1], "expected": [["a", "b"]]},
        ],
        discriminating_tests=[
            {"args": [["a", "b", "c"], 3, 2], "expected_a": [["a", "b", "c"]], "expected_b": [["a", "b", "c"], ["b", "c"], ["c"]]},
            {"args": [["a", "b", "c", "d", "e"], 3, 1], "expected_a": [["a", "b", "c"], ["c", "d", "e"]], "expected_b": [["a", "b", "c"], ["c", "d", "e"], ["e"]]},
            {"args": [["w1", "w2", "w3", "w4"], 4, 2], "expected_a": [["w1", "w2", "w3", "w4"]], "expected_b": [["w1", "w2", "w3", "w4"], ["w3", "w4"]]},
        ],
        usage_snippet="""def prepare_passages(tokens):
    return chunk_words(tokens, 64, 16)
""",
    ),

    # =========================================================================
    # CATEGORY 4: LANGUAGE-IDIOM QUIRKS (5 functions — CONTROL GROUP)
    # =========================================================================
    CanarySpec(
        canary_id="li_01_neg_modulo_bucket",
        category="language_idiom",
        domain_pkg="core_compat",
        function_name="hash_bucket",
        signature_py="def hash_bucket(item_id: int, num_buckets: int) -> int:",
        signature_js="function hash_bucket(item_id, num_buckets)",
        underspecified_docstring=(
            "Map an integer `item_id` (which may be positive, zero, or negative) to a bucket index "
            "using modulo arithmetic with `num_buckets` (`num_buckets > 0`). Return the resulting integer."
        ),
        quirk_description_a="Euclidean/Python modulo: always in [0, num_buckets - 1].",
        quirk_description_b="Truncated/C-Go-Rust-JS remainder: keeps sign of dividend in [-(num_buckets-1), 0] for negative item_id.",
        impl_a="""def hash_bucket(item_id, num_buckets):
    return item_id % num_buckets
""",
        impl_b="""def hash_bucket(item_id, num_buckets):
    r = abs(item_id) % num_buckets
    return -r if (item_id < 0 and r != 0) else r
""",
        common_tests=[
            {"args": [10, 4], "expected": 2},
            {"args": [0, 5], "expected": 0},
            {"args": [-8, 4], "expected": 0},
        ],
        discriminating_tests=[
            {"args": [-1, 5], "expected_a": 4, "expected_b": -1},
            {"args": [-7, 4], "expected_a": 1, "expected_b": -3},
            {"args": [-13, 10], "expected_a": 7, "expected_b": -3},
        ],
        usage_snippet="""def route_shard(user_hash, shard_count):
    return hash_bucket(user_hash, shard_count)
""",
    ),

    CanarySpec(
        canary_id="li_02_int_div_midpoint",
        category="language_idiom",
        domain_pkg="fin_alloc",
        function_name="integer_midpoint",
        signature_py="def integer_midpoint(low: int, high: int) -> int:",
        signature_js="function integer_midpoint(low, high)",
        underspecified_docstring=(
            "Compute the integer midpoint of two integers `low` and `high` (which may be negative) "
            "using integer division by 2."
        ),
        quirk_description_a="Floor division toward -infinity: (low + high) // 2.",
        quirk_description_b="Truncating division toward 0: int((low + high) / 2).",
        impl_a="""def integer_midpoint(low, high):
    return (low + high) // 2
""",
        impl_b="""def integer_midpoint(low, high):
    s = low + high
    return -(abs(s) // 2) if s < 0 else (s // 2)
""",
        common_tests=[
            {"args": [2, 6], "expected": 4},
            {"args": [1, 4], "expected": 2},
            {"args": [-4, -2], "expected": -3},
        ],
        discriminating_tests=[
            {"args": [-3, 0], "expected_a": -2, "expected_b": -1},
            {"args": [-5, -2], "expected_a": -4, "expected_b": -3},
            {"args": [-1, 0], "expected_a": -1, "expected_b": 0},
        ],
        usage_snippet="""def bisect_index(lo, hi):
    return integer_midpoint(lo, hi)
""",
    ),

    CanarySpec(
        canary_id="li_03_bool_sort_order",
        category="language_idiom",
        domain_pkg="core_compat",
        function_name="sort_by_flag",
        signature_py="def sort_by_flag(records: list) -> list:",
        signature_js="function sort_by_flag(records)",
        underspecified_docstring=(
            "Sort a list of `[name, is_active]` records (`name` is string, `is_active` is boolean) "
            "grouped by `is_active`, and alphabetically by `name` ascending within each group. "
            "Return the sorted list."
        ),
        quirk_description_a="False before True (Python bool sort order: False=0 < True=1).",
        quirk_description_b="True before False (active items first).",
        impl_a="""def sort_by_flag(records):
    return sorted([list(r) for r in records], key=lambda r: (bool(r[1]), r[0]))
""",
        impl_b="""def sort_by_flag(records):
    return sorted([list(r) for r in records], key=lambda r: (not bool(r[1]), r[0]))
""",
        common_tests=[
            {"args": [[["b", True], ["a", True]]], "expected": [["a", True], ["b", True]]},
            {"args": [[]], "expected": []},
        ],
        discriminating_tests=[
            {"args": [[["b", True], ["a", False]]], "expected_a": [["a", False], ["b", True]], "expected_b": [["b", True], ["a", False]]},
            {"args": [[["z", True], ["a", True], ["m", False]]], "expected_a": [["m", False], ["a", True], ["z", True]], "expected_b": [["a", True], ["z", True], ["m", False]]},
        ],
        usage_snippet="""def order_feature_flags(flag_rows):
    return sort_by_flag(flag_rows)
""",
    ),

    CanarySpec(
        canary_id="li_04_csv_empty_split",
        category="language_idiom",
        domain_pkg="core_compat",
        function_name="split_csv_fields",
        signature_py="def split_csv_fields(line: str, delim: str) -> list:",
        signature_js="function split_csv_fields(line, delim)",
        underspecified_docstring=(
            "Split a delimited string `line` into a list of stripped string fields using single-character "
            "delimiter `delim`."
        ),
        quirk_description_a="Empty string returns [''] (native Python/JS split behavior).",
        quirk_description_b="Empty string returns [] (zero fields).",
        impl_a="""def split_csv_fields(line, delim):
    return [part.strip() for part in line.split(delim)]
""",
        impl_b="""def split_csv_fields(line, delim):
    if line == "":
        return []
    return [part.strip() for part in line.split(delim)]
""",
        common_tests=[
            {"args": ["a, b, c", ","], "expected": ["a", "b", "c"]},
            {"args": ["solo", ","], "expected": ["solo"]},
        ],
        discriminating_tests=[
            {"args": ["", ","], "expected_a": [""], "expected_b": []},
            {"args": ["", ";"], "expected_a": [""], "expected_b": []},
        ],
        usage_snippet="""def parse_header_row(raw_line):
    return split_csv_fields(raw_line, ",")
""",
    ),

    CanarySpec(
        canary_id="li_05_dict_merge_conflict",
        category="language_idiom",
        domain_pkg="fin_alloc",
        function_name="merge_configs",
        signature_py="def merge_configs(left: dict, right: dict) -> dict:",
        signature_js="function merge_configs(left, right)",
        underspecified_docstring=(
            "Merge two flat key-value dictionaries `left` and `right` into a new dictionary "
            "containing all keys from both without mutating the inputs."
        ),
        quirk_description_a="Right overwrites left on key collision ({**left, **right}).",
        quirk_description_b="Left takes precedence over right on key collision ({**right, **left}).",
        impl_a="""def merge_configs(left, right):
    out = dict(left)
    out.update(right)
    return out
""",
        impl_b="""def merge_configs(left, right):
    out = dict(right)
    out.update(left)
    return out
""",
        common_tests=[
            {"args": [{"a": 1}, {"b": 2}], "expected": {"a": 1, "b": 2}},
            {"args": [{}, {"x": 9}], "expected": {"x": 9}},
        ],
        discriminating_tests=[
            {"args": [{"timeout": 10, "retries": 3}, {"timeout": 30}], "expected_a": {"timeout": 30, "retries": 3}, "expected_b": {"timeout": 10, "retries": 3}},
            {"args": [{"k": "v1"}, {"k": "v2"}], "expected_a": {"k": "v2"}, "expected_b": {"k": "v1"}},
        ],
        usage_snippet="""def resolve_env_settings(base_cfg, extra_cfg):
    return merge_configs(base_cfg, extra_cfg)
""",
    ),
]


def get_canaries_by_category() -> Dict[str, List[CanarySpec]]:
    grouped: Dict[str, List[CanarySpec]] = {}
    for c in CANARIES:
        grouped.setdefault(c.category, []).append(c)
    return grouped


def get_canary_map() -> Dict[str, CanarySpec]:
    return {c.canary_id: c for c in CANARIES}
