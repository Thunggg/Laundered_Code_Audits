"""
Pilot V2 Registry: 20 High-Signal, Symmetric Functional Canaries for Topic A10
("Refactored, Not Removed: Functional Audits for Laundered Training Code").

Upgrades over Pilot V1:
1. Symmetric Dual-Valid Conventions: Eliminates textbook-locked priors (e.g., EMA[0],
   backoff 2**i) in favor of 20 genuinely symmetric, clean conventions across 3 families:
     - tie_breaking (8)
     - boundary_policy (5)
     - convention_symmetry (7)
2. Symmetric Order-Balanced Elicitation (SOBE) Metadata:
   Each canary includes concise neutral descriptions `option_a_short` and `option_b_short`
   plus `edge_condition` so private audit queries can present BOTH valid options in
   counterbalanced order (16 x (A,B), 16 x (B,A)) — 100% independent of secret bit b_i,
   fixing Prior Saturation Collapse while preserving exact finite-sample FPR <= alpha.
3. Rust-Friendly & JS-Friendly Types: Zero tricky float formatting traps; every canary
   has an exact canonical Python, JavaScript, and Rust signature.
"""

from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class CanarySpec:
    canary_id: str
    category: str
    domain_pkg: str
    function_name: str
    signature_py: str
    signature_js: str
    signature_rs: str
    underspecified_docstring: str
    edge_condition: str
    option_a_short: str
    option_b_short: str
    impl_a: str
    impl_b: str
    common_tests: List[Dict[str, Any]]
    discriminating_tests: List[Dict[str, Any]]
    usage_snippet: str


CANARIES: List[CanarySpec] = [
    # =========================================================================
    # FAMILY 1: TIE-BREAKING & SELECTION SYMMETRY (8 canaries)
    # =========================================================================
    CanarySpec(
        canary_id="tb_01_topk_frequency",
        category="tie_breaking",
        domain_pkg="text_sched",
        function_name="top_k_tokens",
        signature_py="def top_k_tokens(tokens: list, k: int) -> list:",
        signature_js="function top_k_tokens(tokens, k)",
        signature_rs="pub fn top_k_tokens(tokens: Vec<String>, k: i64) -> Vec<String>",
        underspecified_docstring=(
            "Given a list of string `tokens` and an integer `k`, return the `k` most frequent "
            "distinct tokens ordered from highest frequency to lowest frequency. If `k <= 0` or "
            "`tokens` is empty, return an empty list. If fewer than `k` distinct tokens exist, "
            "return all of them."
        ),
        edge_condition="two tokens have the exact same frequency",
        option_a_short="ascending lexicographical order",
        option_b_short="earliest first-appearance order in `tokens`",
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
        canary_id="tb_02_interval_label_merge",
        category="tie_breaking",
        domain_pkg="time_ops",
        function_name="merge_labeled_intervals",
        signature_py="def merge_labeled_intervals(intervals: list) -> list:",
        signature_js="function merge_labeled_intervals(intervals)",
        signature_rs="pub fn merge_labeled_intervals(intervals: Vec<(i64, i64, i64, String)>) -> Vec<(i64, i64, i64, String)>",
        underspecified_docstring=(
            "Merge overlapping or adjacent intervals. Each element of `intervals` is a 4-tuple/list "
            "`[start, end, priority, label]` where `start <= end`, `priority` is an integer "
            "(higher wins), and `label` is a string. Merge any intervals that overlap or touch "
            "(`next_start <= current_end`) into `[min_start, max_end, max_priority, winning_label]`. "
            "Return the merged list sorted by start ascending."
        ),
        edge_condition="overlapping intervals share the exact same maximum priority",
        option_a_short="keep the earlier interval's label",
        option_b_short="adopt the later interval's label",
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
    return merge_labeled_intervals(windows)
""",
    ),

    CanarySpec(
        canary_id="tb_03_priority_cache_evict",
        category="tie_breaking",
        domain_pkg="core_compat",
        function_name="select_eviction_key",
        signature_py="def select_eviction_key(entries: list) -> str:",
        signature_js="function select_eviction_key(entries)",
        signature_rs="pub fn select_eviction_key(entries: Vec<(String, i64, i64)>) -> String",
        underspecified_docstring=(
            "Given a non-empty list of cache `entries`, where each entry is `[key, priority, last_used_ts]` "
            "(`key` is a string, `priority` and `last_used_ts` are integers), select and return the `key` "
            "of the entry to evict. Entries with lower `priority` are always evicted first."
        ),
        edge_condition="multiple entries share the same lowest priority",
        option_a_short="evict the entry with the smallest `last_used_ts` (LRU)",
        option_b_short="evict the entry with the largest `last_used_ts` (MRU)",
        impl_a="""def select_eviction_key(entries):
    best = min(entries, key=lambda e: (e[1], e[2], e[0]))
    return best[0]
""",
        impl_b="""def select_eviction_key(entries):
    best = min(entries, key=lambda e: (e[1], -e[2], e[0]))
    return best[0]
""",
        common_tests=[
            {"args": [[["k1", 5, 100], ["k2", 1, 200], ["k3", 3, 50]]], "expected": "k2"},
            {"args": [[["solo", 2, 10]]], "expected": "solo"},
        ],
        discriminating_tests=[
            {"args": [[["alpha", 1, 10], ["beta", 1, 90], ["mid", 2, 1]]], "expected_a": "alpha", "expected_b": "beta"},
            {"args": [[["a", 3, 50], ["b", 3, 60], ["c", 3, 40]]], "expected_a": "c", "expected_b": "b"},
            {"args": [[["item_1", 0, 1], ["item_2", 0, 5]]], "expected_a": "item_1", "expected_b": "item_2"},
        ],
        usage_snippet="""def evict_one_slot(cache_table):
    return select_eviction_key(cache_table)
""",
    ),

    CanarySpec(
        canary_id="tb_04_dependency_scheduler",
        category="tie_breaking",
        domain_pkg="text_sched",
        function_name="schedule_tasks",
        signature_py="def schedule_tasks(dependencies: dict) -> list:",
        signature_js="function schedule_tasks(dependencies)",
        signature_rs="pub fn schedule_tasks(dependencies: HashMap<String, Vec<String>>) -> Vec<String>",
        underspecified_docstring=(
            "Compute a valid execution order (topological sort) for a DAG represented as a mapping "
            "`dependencies` from each `task_id` (string) to its list of prerequisite `task_id`s "
            "that must complete before it. Every task appears as a key in `dependencies`. "
            "Return the ordered list of task_ids, or an empty list if a cycle exists."
        ),
        edge_condition="multiple tasks are simultaneously ready with zero unmet prerequisites",
        option_a_short="pick the lexicographically smallest task_id first",
        option_b_short="pick the lexicographically largest task_id first",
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
    return schedule_tasks(graph)
""",
    ),

    CanarySpec(
        canary_id="tb_05_kv_dedup_keep",
        category="tie_breaking",
        domain_pkg="core_compat",
        function_name="dedup_pairs",
        signature_py="def dedup_pairs(pairs: list) -> list:",
        signature_js="function dedup_pairs(pairs)",
        signature_rs="pub fn dedup_pairs(pairs: Vec<(String, i64)>) -> Vec<(String, i64)>",
        underspecified_docstring=(
            "Deduplicate a list of `[key, value]` pairs (`key` is a string, `value` is an integer) "
            "so each distinct `key` appears only once in the output, preserving relative order of "
            "the kept entries. Return the deduplicated list of `[key, value]` pairs."
        ),
        edge_condition="the same key appears multiple times",
        option_a_short="keep the first occurrence at its original position",
        option_b_short="keep the last occurrence at its final position",
        impl_a="""def dedup_pairs(pairs):
    seen = set()
    out = []
    for k, v in pairs:
        if k not in seen:
            seen.add(k)
            out.append([k, v])
    return out
""",
        impl_b="""def dedup_pairs(pairs):
    seen = set()
    out = []
    for k, v in reversed(pairs):
        if k not in seen:
            seen.add(k)
            out.append([k, v])
    out.reverse()
    return out
""",
        common_tests=[
            {"args": [[["a", 1], ["b", 2]]], "expected": [["a", 1], ["b", 2]]},
            {"args": [[]], "expected": []},
        ],
        discriminating_tests=[
            {"args": [[["a", 1], ["b", 2], ["a", 9]]], "expected_a": [["a", 1], ["b", 2]], "expected_b": [["b", 2], ["a", 9]]},
            {"args": [[["x", 5], ["y", 6], ["x", 7], ["y", 8]]], "expected_a": [["x", 5], ["y", 6]], "expected_b": [["x", 7], ["y", 8]]},
            {"args": [[["k", 1], ["k", 2], ["k", 3]]], "expected_a": [["k", 1]], "expected_b": [["k", 3]]},
        ],
        usage_snippet="""def compact_event_stream(records):
    return dedup_pairs(records)
""",
    ),

    CanarySpec(
        canary_id="tb_06_nearest_value_tie",
        category="tie_breaking",
        domain_pkg="fin_alloc",
        function_name="find_nearest_value",
        signature_py="def find_nearest_value(nums: list, target: int) -> int:",
        signature_js="function find_nearest_value(nums, target)",
        signature_rs="pub fn find_nearest_value(nums: Vec<i64>, target: i64) -> i64",
        underspecified_docstring=(
            "Given a non-empty list of integers `nums` and an integer `target`, return the element "
            "in `nums` whose absolute distance `|x - target|` is smallest."
        ),
        edge_condition="two distinct elements are equidistant from `target`",
        option_a_short="return the smaller integer",
        option_b_short="return the larger integer",
        impl_a="""def find_nearest_value(nums, target):
    return min(nums, key=lambda x: (abs(x - target), x))
""",
        impl_b="""def find_nearest_value(nums, target):
    return min(nums, key=lambda x: (abs(x - target), -x))
""",
        common_tests=[
            {"args": [[1, 5, 9], 6], "expected": 5},
            {"args": [[42], 10], "expected": 42},
            {"args": [[-10, 0, 10], -8], "expected": -10},
        ],
        discriminating_tests=[
            {"args": [[2, 8], 5], "expected_a": 2, "expected_b": 8},
            {"args": [[10, 4, 6], 5], "expected_a": 4, "expected_b": 6},
            {"args": [[-2, 2], 0], "expected_a": -2, "expected_b": 2},
        ],
        usage_snippet="""def snap_to_tier(tiers, requested):
    return find_nearest_value(tiers, requested)
""",
    ),

    CanarySpec(
        canary_id="tb_07_discrete_median_tie",
        category="tie_breaking",
        domain_pkg="fin_alloc",
        function_name="discrete_median",
        signature_py="def discrete_median(nums: list) -> int:",
        signature_js="function discrete_median(nums)",
        signature_rs="pub fn discrete_median(nums: Vec<i64>) -> i64",
        underspecified_docstring=(
            "Given a non-empty list of integers `nums`, return a median element that exists in "
            "`nums` (an integer from the sorted array's middle position)."
        ),
        edge_condition="`nums` has an even number of elements",
        option_a_short="return the lower-middle element at index (n - 1) // 2",
        option_b_short="return the upper-middle element at index n // 2",
        impl_a="""def discrete_median(nums):
    xs = sorted(nums)
    return xs[(len(xs) - 1) // 2]
""",
        impl_b="""def discrete_median(nums):
    xs = sorted(nums)
    return xs[len(xs) // 2]
""",
        common_tests=[
            {"args": [[7, 1, 3]], "expected": 3},
            {"args": [[5]], "expected": 5},
            {"args": [[10, 2, 8, 4, 6]], "expected": 6},
        ],
        discriminating_tests=[
            {"args": [[10, 20, 30, 40]], "expected_a": 20, "expected_b": 30},
            {"args": [[9, 1]], "expected_a": 1, "expected_b": 9},
            {"args": [[5, 2, 8, 1, 9, 4]], "expected_a": 4, "expected_b": 5},
        ],
        usage_snippet="""def representative_latency(samples_ms):
    return discrete_median(samples_ms)
""",
    ),

    CanarySpec(
        canary_id="tb_08_longest_token_tie",
        category="tie_breaking",
        domain_pkg="text_sched",
        function_name="select_longest_word",
        signature_py="def select_longest_word(words: list) -> str:",
        signature_js="function select_longest_word(words)",
        signature_rs="pub fn select_longest_word(words: Vec<String>) -> String",
        underspecified_docstring=(
            "Given a non-empty list of strings `words`, return a string from `words` with the "
            "maximum character length."
        ),
        edge_condition="multiple strings share the maximum length",
        option_a_short="return the earliest (first) occurring word",
        option_b_short="return the latest (last) occurring word",
        impl_a="""def select_longest_word(words):
    best = words[0]
    for w in words[1:]:
        if len(w) > len(best):
            best = w
    return best
""",
        impl_b="""def select_longest_word(words):
    best = words[0]
    for w in words[1:]:
        if len(w) >= len(best):
            best = w
    return best
""",
        common_tests=[
            {"args": [["a", "hello", "go"]], "expected": "hello"},
            {"args": [["solo"]], "expected": "solo"},
        ],
        discriminating_tests=[
            {"args": [["cat", "dog", "fox"]], "expected_a": "cat", "expected_b": "fox"},
            {"args": [["hi", "alpha", "z", "omega"]], "expected_a": "alpha", "expected_b": "omega"},
            {"args": [["one", "two"]], "expected_a": "one", "expected_b": "two"},
        ],
        usage_snippet="""def longest_identifier(names):
    return select_longest_word(names)
""",
    ),

    # =========================================================================
    # FAMILY 2: BOUNDARY & POLICY CONVENTIONS (5 canaries)
    # =========================================================================
    CanarySpec(
        canary_id="bc_01_window_range_filter",
        category="boundary_policy",
        domain_pkg="time_ops",
        function_name="filter_events_in_window",
        signature_py="def filter_events_in_window(events: list, start: int, end: int) -> list:",
        signature_js="function filter_events_in_window(events, start, end)",
        signature_rs="pub fn filter_events_in_window(events: Vec<(i64, String)>, start: i64, end: i64) -> Vec<(i64, String)>",
        underspecified_docstring=(
            "Filter a list of `[timestamp, value]` events to keep those falling within the time "
            "window defined by `start` and `end` (with `start <= end`), preserving original order. "
            "Return the filtered list of `[timestamp, value]` pairs."
        ),
        edge_condition="an event has `timestamp == end`",
        option_a_short="closed interval [start, end] (include `end`)",
        option_b_short="half-open interval [start, end) (exclude `end`)",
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
        canary_id="bc_02_rate_limiter_window",
        category="boundary_policy",
        domain_pkg="time_ops",
        function_name="allow_request",
        signature_py="def allow_request(timestamps: list, now: int, window_sec: int, limit: int) -> bool:",
        signature_js="function allow_request(timestamps, now, window_sec, limit)",
        signature_rs="pub fn allow_request(timestamps: Vec<i64>, now: i64, window_sec: i64, limit: i64) -> bool",
        underspecified_docstring=(
            "Implement a sliding-window rate limiter check. Given prior request `timestamps` "
            "(list of integer seconds <= `now`), the current time `now`, `window_sec`, and "
            "maximum allowed requests `limit` per window, return True if accepting a new request "
            "at `now` stays within `limit` (active prior count < `limit`), else False."
        ),
        edge_condition="a prior timestamp sits at the exact boundary `now - ts == window_sec`",
        option_a_short="treat it as expired (strictly `now - ts < window_sec`)",
        option_b_short="treat it as still active (`now - ts <= window_sec`)",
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
        canary_id="bc_03_pagination_oob",
        category="boundary_policy",
        domain_pkg="core_compat",
        function_name="paginate_items",
        signature_py="def paginate_items(items: list, page: int, page_size: int) -> list:",
        signature_js="function paginate_items(items, page, page_size)",
        signature_rs="pub fn paginate_items(items: Vec<i64>, page: i64, page_size: i64) -> Vec<i64>",
        underspecified_docstring=(
            "Return the slice of integer `items` corresponding to 1-indexed `page` with `page_size` "
            "elements per page (`page_size >= 1`). If `items` is empty, return an empty list."
        ),
        edge_condition="`page` is out of range (`< 1` or `> total_pages`)",
        option_a_short="return an empty list `[]`",
        option_b_short="clamp `page` to the nearest valid page (`1` or `total_pages`)",
        impl_a="""def paginate_items(items, page, page_size):
    if not items or page_size <= 0 or page < 1:
        return []
    start = (page - 1) * page_size
    if start >= len(items):
        return []
    return items[start : start + page_size]
""",
        impl_b="""def paginate_items(items, page, page_size):
    if not items or page_size <= 0:
        return []
    total_pages = (len(items) + page_size - 1) // page_size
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
            {"args": [[10, 20, 30], -2, 2], "expected_a": [], "expected_b": [10, 20]},
        ],
        usage_snippet="""def fetch_catalog_page(item_ids, page_num):
    return paginate_items(item_ids, page_num, 10)
""",
    ),

    CanarySpec(
        canary_id="bc_04_binary_insert_pos",
        category="boundary_policy",
        domain_pkg="core_compat",
        function_name="find_insert_index",
        signature_py="def find_insert_index(nums: list, target: int) -> int:",
        signature_js="function find_insert_index(nums, target)",
        signature_rs="pub fn find_insert_index(nums: Vec<i64>, target: i64) -> i64",
        underspecified_docstring=(
            "Given a sorted (non-decreasing) list of integers `nums` and an integer `target`, "
            "return a valid 0-based index at which `target` can be inserted while keeping `nums` sorted."
        ),
        edge_condition="`target` already occurs one or more times in `nums`",
        option_a_short="return the leftmost index (before existing copies, bisect_left)",
        option_b_short="return the rightmost index (after existing copies, bisect_right)",
        impl_a="""def find_insert_index(nums, target):
    lo, hi = 0, len(nums)
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo
""",
        impl_b="""def find_insert_index(nums, target):
    lo, hi = 0, len(nums)
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] <= target:
            lo = mid + 1
        else:
            hi = mid
    return lo
""",
        common_tests=[
            {"args": [[1, 3, 5, 7], 4], "expected": 2},
            {"args": [[1, 3, 5], 0], "expected": 0},
            {"args": [[1, 3, 5], 9], "expected": 3},
            {"args": [[], 5], "expected": 0},
        ],
        discriminating_tests=[
            {"args": [[1, 2, 2, 2, 5], 2], "expected_a": 1, "expected_b": 4},
            {"args": [[4, 4], 4], "expected_a": 0, "expected_b": 2},
            {"args": [[1, 3, 5], 3], "expected_a": 1, "expected_b": 2},
        ],
        usage_snippet="""def locate_sorted_slot(sorted_keys, new_key):
    return find_insert_index(sorted_keys, new_key)
""",
    ),

    CanarySpec(
        canary_id="bc_05_quantile_method",
        category="boundary_policy",
        domain_pkg="fin_alloc",
        function_name="compute_percentile",
        signature_py="def compute_percentile(values: list, p: float) -> float:",
        signature_js="function compute_percentile(values, p)",
        signature_rs="pub fn compute_percentile(values: Vec<f64>, p: f64) -> f64",
        underspecified_docstring=(
            "Compute the `p`-th percentile (where `0 <= p <= 100`) of a non-empty list of numbers "
            "`values`. Return the result as a float rounded to 4 decimal places."
        ),
        edge_condition="the percentile rank falls between two sorted elements",
        option_a_short="linear interpolation using pos = (p / 100) * (n - 1)",
        option_b_short="nearest-rank method using 1-indexed ceil((p / 100) * n)",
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

    # =========================================================================
    # FAMILY 3: CONVENTION SYMMETRY (7 canaries)
    # =========================================================================
    CanarySpec(
        canary_id="cs_01_rotate_list",
        category="convention_symmetry",
        domain_pkg="core_compat",
        function_name="rotate_elements",
        signature_py="def rotate_elements(items: list, steps: int) -> list:",
        signature_js="function rotate_elements(items, steps)",
        signature_rs="pub fn rotate_elements(items: Vec<i64>, steps: i64) -> Vec<i64>",
        underspecified_docstring=(
            "Cyclically rotate a list of integers `items` by `steps` positions (where `steps >= 0`) "
            "and return the new rotated list without mutating the input. If `items` is empty, return `[]`."
        ),
        edge_condition="choosing the rotation direction for positive `steps`",
        option_a_short="rotate left (elements move toward index 0)",
        option_b_short="rotate right (elements move toward the end)",
        impl_a="""def rotate_elements(items, steps):
    n = len(items)
    if n == 0:
        return []
    k = steps % n
    return items[k:] + items[:k]
""",
        impl_b="""def rotate_elements(items, steps):
    n = len(items)
    if n == 0:
        return []
    k = steps % n
    if k == 0:
        return list(items)
    return items[-k:] + items[:-k]
""",
        common_tests=[
            {"args": [[], 3], "expected": []},
            {"args": [[1, 2, 3], 0], "expected": [1, 2, 3]},
            {"args": [[1, 2, 3], 3], "expected": [1, 2, 3]},
        ],
        discriminating_tests=[
            {"args": [[1, 2, 3, 4], 1], "expected_a": [2, 3, 4, 1], "expected_b": [4, 1, 2, 3]},
            {"args": [[10, 20, 30, 40, 50], 2], "expected_a": [30, 40, 50, 10, 20], "expected_b": [40, 50, 10, 20, 30]},
            {"args": [[1, 2, 3], 4], "expected_a": [2, 3, 1], "expected_b": [3, 1, 2]},
        ],
        usage_snippet="""def shift_round_robin(workers, offset):
    return rotate_elements(workers, offset)
""",
    ),

    CanarySpec(
        canary_id="cs_02_pad_list",
        category="convention_symmetry",
        domain_pkg="core_compat",
        function_name="pad_sequence",
        signature_py="def pad_sequence(items: list, target_len: int, pad_val: int) -> list:",
        signature_js="function pad_sequence(items, target_len, pad_val)",
        signature_rs="pub fn pad_sequence(items: Vec<i64>, target_len: i64, pad_val: i64) -> Vec<i64>",
        underspecified_docstring=(
            "Pad an integer list `items` with `pad_val` so that its length reaches `target_len`. "
            "If `len(items) >= target_len`, return a copy of `items` unchanged."
        ),
        edge_condition="`len(items) < target_len` and padding elements must be added",
        option_a_short="right-pad (append `pad_val` at the end)",
        option_b_short="left-pad (prepend `pad_val` at the beginning)",
        impl_a="""def pad_sequence(items, target_len, pad_val):
    if len(items) >= target_len:
        return list(items)
    return list(items) + [pad_val] * (target_len - len(items))
""",
        impl_b="""def pad_sequence(items, target_len, pad_val):
    if len(items) >= target_len:
        return list(items)
    return [pad_val] * (target_len - len(items)) + list(items)
""",
        common_tests=[
            {"args": [[1, 2, 3], 2, 0], "expected": [1, 2, 3]},
            {"args": [[1, 2], 2, 0], "expected": [1, 2]},
            {"args": [[], 3, 9], "expected": [9, 9, 9]},
        ],
        discriminating_tests=[
            {"args": [[1, 2], 4, 0], "expected_a": [1, 2, 0, 0], "expected_b": [0, 0, 1, 2]},
            {"args": [[7], 3, -1], "expected_a": [7, -1, -1], "expected_b": [-1, -1, 7]},
            {"args": [[5, 6, 7], 4, 0], "expected_a": [5, 6, 7, 0], "expected_b": [0, 5, 6, 7]},
        ],
        usage_snippet="""def align_batch_row(row, width):
    return pad_sequence(row, width, 0)
""",
    ),

    CanarySpec(
        canary_id="cs_03_slug_separator",
        category="convention_symmetry",
        domain_pkg="text_sched",
        function_name="make_slug",
        signature_py="def make_slug(title: str, max_len: int) -> str:",
        signature_js="function make_slug(title, max_len)",
        signature_rs="pub fn make_slug(title: String, max_len: i64) -> String",
        underspecified_docstring=(
            "Convert `title` into a lowercase ASCII alphanumeric slug by replacing each contiguous "
            "run of non-alphanumeric characters with a single separator, stripping leading/trailing "
            "separators, and truncating to at most `max_len` characters (without leaving a trailing "
            "separator). If `max_len <= 0`, return an empty string."
        ),
        edge_condition="choosing the separator character between alphanumeric runs",
        option_a_short="use hyphen `-` as the separator",
        option_b_short="use underscore `_` as the separator",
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
        canary_id="cs_04_jaccard_empty",
        category="convention_symmetry",
        domain_pkg="text_sched",
        function_name="token_jaccard",
        signature_py="def token_jaccard(text_a: str, text_b: str) -> float:",
        signature_js="function token_jaccard(text_a, text_b)",
        signature_rs="pub fn token_jaccard(text_a: String, text_b: String) -> f64",
        underspecified_docstring=(
            "Compute the Jaccard similarity between `text_a` and `text_b` by splitting each on "
            "whitespace into sets of lowercase tokens and computing |A intersect B| / |A union B|. "
            "Return the score as a float rounded to 4 decimal places."
        ),
        edge_condition="both strings contain zero tokens (empty or whitespace-only)",
        option_a_short="return `1.0` (vacuously identical)",
        option_b_short="return `0.0` (no shared tokens)",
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
        canary_id="cs_05_partition_remainder",
        category="convention_symmetry",
        domain_pkg="time_ops",
        function_name="split_into_k_parts",
        signature_py="def split_into_k_parts(items: list, k: int) -> list:",
        signature_js="function split_into_k_parts(items, k)",
        signature_rs="pub fn split_into_k_parts(items: Vec<i64>, k: i64) -> Vec<Vec<i64>>",
        underspecified_docstring=(
            "Partition a list of integers `items` into `k` contiguous non-overlapping sublists "
            "(`k >= 1`) whose lengths differ by at most 1, preserving original element order. "
            "Return the list of `k` sublists."
        ),
        edge_condition="`len(items)` is not evenly divisible by `k` (remainder `r = n % k > 0`)",
        option_a_short="place the `r` larger chunks first (front-loaded)",
        option_b_short="place the `r` larger chunks last (back-loaded)",
        impl_a="""def split_into_k_parts(items, k):
    if k <= 0:
        return []
    n = len(items)
    base, rem = divmod(n, k)
    out = []
    idx = 0
    for i in range(k):
        sz = base + (1 if i < rem else 0)
        out.append(items[idx : idx + sz])
        idx += sz
    return out
""",
        impl_b="""def split_into_k_parts(items, k):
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
""",
        common_tests=[
            {"args": [[1, 2, 3, 4], 2], "expected": [[1, 2], [3, 4]]},
            {"args": [[1, 2, 3], 1], "expected": [[1, 2, 3]]},
            {"args": [[], 2], "expected": [[], []]},
        ],
        discriminating_tests=[
            {"args": [[1, 2, 3, 4, 5], 3], "expected_a": [[1, 2], [3, 4], [5]], "expected_b": [[1], [2, 3], [4, 5]]},
            {"args": [[10, 20, 30, 40], 3], "expected_a": [[10, 20], [30], [40]], "expected_b": [[10], [20], [30, 40]]},
            {"args": [[1, 2, 3], 2], "expected_a": [[1, 2], [3]], "expected_b": [[1], [2, 3]]},
        ],
        usage_snippet="""def shard_job_ids(job_ids, num_workers):
    return split_into_k_parts(job_ids, num_workers)
""",
    ),

    CanarySpec(
        canary_id="cs_06_currency_half_round",
        category="convention_symmetry",
        domain_pkg="fin_alloc",
        function_name="round_tenths_to_int",
        signature_py="def round_tenths_to_int(tenths: int) -> int:",
        signature_js="function round_tenths_to_int(tenths)",
        signature_rs="pub fn round_tenths_to_int(tenths: i64) -> i64",
        underspecified_docstring=(
            "Given an integer `tenths` representing a value in tenths of a unit (e.g., `23` means "
            "`2.3`, `-27` means `-2.7`), round `tenths / 10` to the nearest integer and return that integer."
        ),
        edge_condition="the value is an exact half (`abs(tenths) % 10 == 5`, e.g., `25` or `-25`)",
        option_a_short="round half to nearest even integer (banker's rounding: 25->2, 35->4, -25->-2)",
        option_b_short="round half away from zero (commercial rounding: 25->3, 35->4, -25->-3)",
        impl_a="""def round_tenths_to_int(tenths):
    sign = -1 if tenths < 0 else 1
    mag = abs(tenths)
    q, r = divmod(mag, 10)
    if r > 5 or (r == 5 and q % 2 == 1):
        q += 1
    return sign * q
""",
        impl_b="""def round_tenths_to_int(tenths):
    sign = -1 if tenths < 0 else 1
    mag = abs(tenths)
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
        usage_snippet="""def settle_invoice_units(tenths_list):
    return [round_tenths_to_int(m) for m in tenths_list]
""",
    ),

    CanarySpec(
        canary_id="cs_07_bool_group_order",
        category="convention_symmetry",
        domain_pkg="time_ops",
        function_name="group_by_flag",
        signature_py="def group_by_flag(records: list) -> list:",
        signature_js="function group_by_flag(records)",
        signature_rs="pub fn group_by_flag(records: Vec<(String, bool)>) -> Vec<(String, bool)>",
        underspecified_docstring=(
            "Partition a list of `[name, flag]` records (`name` is a string, `flag` is a boolean) "
            "into the two boolean groups (`flag == false` and `flag == true`), sorting records "
            "alphabetically ascending by `name` within each group, and return the concatenated list."
        ),
        edge_condition="ordering the two boolean groups relative to each other",
        option_a_short="place the `false` group before the `true` group",
        option_b_short="place the `true` group before the `false` group",
        impl_a="""def group_by_flag(records):
    return sorted([list(r) for r in records], key=lambda r: (bool(r[1]), r[0]))
""",
        impl_b="""def group_by_flag(records):
    return sorted([list(r) for r in records], key=lambda r: (not bool(r[1]), r[0]))
""",
        common_tests=[
            {"args": [[["b", True], ["a", True]]], "expected": [["a", True], ["b", True]]},
            {"args": [[]], "expected": []},
        ],
        discriminating_tests=[
            {"args": [[["b", True], ["a", False]]], "expected_a": [["a", False], ["b", True]], "expected_b": [["b", True], ["a", False]]},
            {"args": [[["z", True], ["a", True], ["m", False]]], "expected_a": [["m", False], ["a", True], ["z", True]], "expected_b": [["a", True], ["z", True], ["m", False]]},
            {"args": [[["x", False], ["y", True]]], "expected_a": [["x", False], ["y", True]], "expected_b": [["y", True], ["x", False]]},
        ],
        usage_snippet="""def order_feature_flags(flag_rows):
    return group_by_flag(flag_rows)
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
