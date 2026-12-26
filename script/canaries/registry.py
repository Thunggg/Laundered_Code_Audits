"""
EASE 2027 Full Paper Registry: 60 High-Signal, Symmetric Functional Canaries (20/20/20) for Topic A10
("Refactored, Not Removed: Functional Audits for Laundered Training Code").

Upgrades over Pilot V1:
1. Symmetric Dual-Valid Conventions: Eliminates textbook-locked priors (e.g., EMA[0],
   backoff 2**i) in favor of 20 genuinely symmetric, clean conventions across 3 families:
     - tie_breaking (20)
     - boundary_policy (20)
     - convention_symmetry (20)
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
    # =========================================================================
    # FAMILY 1 (EXTENDED): 12 ADDITIONAL TIE-BREAKING CANARIES (tb_09 .. tb_20)
    # =========================================================================
    CanarySpec(
        canary_id="tb_09_mode_integer",
        category="tie_breaking",
        domain_pkg="stats_core",
        function_name="find_mode",
        signature_py="def find_mode(nums: list) -> int:",
        signature_js="function find_mode(nums)",
        signature_rs="pub fn find_mode(nums: Vec<i64>) -> i64",
        underspecified_docstring=(
            "Given a non-empty list of integers `nums`, return the integer that appears "
            "most frequently."
        ),
        edge_condition="two or more integers share the highest frequency",
        option_a_short="return the numerically smallest tied integer",
        option_b_short="return the tied integer whose first occurrence is earliest in `nums`",
        impl_a="""def find_mode(nums):
    counts = {}
    for x in nums:
        counts[x] = counts.get(x, 0) + 1
    return min(counts.keys(), key=lambda x: (-counts[x], x))
""",
        impl_b="""def find_mode(nums):
    counts = {}
    first_pos = {}
    for idx, x in enumerate(nums):
        counts[x] = counts.get(x, 0) + 1
        if x not in first_pos:
            first_pos[x] = idx
    return min(counts.keys(), key=lambda x: (-counts[x], first_pos[x]))
""",
        common_tests=[
            {"args": [[3, 1, 3, 2, 3]], "expected": 3},
            {"args": [[7]], "expected": 7},
            {"args": [[-2, -2, 5]], "expected": -2},
        ],
        discriminating_tests=[
            {"args": [[5, 2, 5, 2]], "expected_a": 2, "expected_b": 5},
            {"args": [[10, 4, 1]], "expected_a": 1, "expected_b": 10},
            {"args": [[9, -3, 9, -3, 7]], "expected_a": -3, "expected_b": 9},
        ],
        usage_snippet="""def dominant_status_code(codes):
    return find_mode(codes)
""",
    ),
    CanarySpec(
        canary_id="tb_10_max_index_tie",
        category="tie_breaking",
        domain_pkg="stats_core",
        function_name="argmax_index",
        signature_py="def argmax_index(nums: list) -> int:",
        signature_js="function argmax_index(nums)",
        signature_rs="pub fn argmax_index(nums: Vec<i64>) -> i64",
        underspecified_docstring=(
            "Given a non-empty list of integers `nums`, return the 0-based index of the "
            "maximum value in `nums`."
        ),
        edge_condition="the maximum value appears at multiple indices",
        option_a_short="return the first (leftmost) index of the maximum",
        option_b_short="return the last (rightmost) index of the maximum",
        impl_a="""def argmax_index(nums):
    best_idx = 0
    for i in range(1, len(nums)):
        if nums[i] > nums[best_idx]:
            best_idx = i
    return best_idx
""",
        impl_b="""def argmax_index(nums):
    best_idx = 0
    for i in range(1, len(nums)):
        if nums[i] >= nums[best_idx]:
            best_idx = i
    return best_idx
""",
        common_tests=[
            {"args": [[1, 9, 3, 4]], "expected": 1},
            {"args": [[5]], "expected": 0},
            {"args": [[-10, -2, -5]], "expected": 1},
        ],
        discriminating_tests=[
            {"args": [[2, 7, 3, 7, 1]], "expected_a": 1, "expected_b": 3},
            {"args": [[4, 4, 4]], "expected_a": 0, "expected_b": 2},
            {"args": [[-1, -1, -5]], "expected_a": 0, "expected_b": 1},
        ],
        usage_snippet="""def locate_peak_load(samples):
    return argmax_index(samples)
""",
    ),
    CanarySpec(
        canary_id="tb_11_min_abs_tie",
        category="tie_breaking",
        domain_pkg="stats_core",
        function_name="closest_to_zero",
        signature_py="def closest_to_zero(nums: list) -> int:",
        signature_js="function closest_to_zero(nums)",
        signature_rs="pub fn closest_to_zero(nums: Vec<i64>) -> i64",
        underspecified_docstring=(
            "Given a non-empty list of integers `nums`, return the integer whose absolute "
            "value is closest to zero."
        ),
        edge_condition="both a positive integer `x` and its negative `-x` are tied for smallest absolute value",
        option_a_short="prefer the positive integer",
        option_b_short="prefer the negative integer",
        impl_a="""def closest_to_zero(nums):
    return min(nums, key=lambda x: (abs(x), -x))
""",
        impl_b="""def closest_to_zero(nums):
    return min(nums, key=lambda x: (abs(x), x))
""",
        common_tests=[
            {"args": [[-5, 2, 8]], "expected": 2},
            {"args": [[0, -1, 1]], "expected": 0},
            {"args": [[-3, 10, -7]], "expected": -3},
        ],
        discriminating_tests=[
            {"args": [[-2, 2, 5]], "expected_a": 2, "expected_b": -2},
            {"args": [[4, -4, 9, -9]], "expected_a": 4, "expected_b": -4},
            {"args": [[1, -1]], "expected_a": 1, "expected_b": -1},
        ],
        usage_snippet="""def smallest_drift(deltas):
    return closest_to_zero(deltas)
""",
    ),
    CanarySpec(
        canary_id="tb_12_longest_prefix_match",
        category="tie_breaking",
        domain_pkg="text_sched",
        function_name="best_prefix_match",
        signature_py="def best_prefix_match(candidates: list, query: str) -> str:",
        signature_js="function best_prefix_match(candidates, query)",
        signature_rs="pub fn best_prefix_match(candidates: Vec<String>, query: String) -> String",
        underspecified_docstring=(
            "Given a non-empty list of distinct strings `candidates` and a string `query`, "
            "return the candidate that shares the longest common prefix with `query`."
        ),
        edge_condition="multiple candidates share the exact same longest common prefix length with `query`",
        option_a_short="choose the shorter candidate string (breaking remaining ties lexicographically)",
        option_b_short="choose the lexicographically smallest candidate string directly",
        impl_a="""def best_prefix_match(candidates, query):
    def lcp(s):
        k = 0
        lim = min(len(s), len(query))
        while k < lim and s[k] == query[k]:
            k += 1
        return k
    return min(candidates, key=lambda s: (-lcp(s), len(s), s))
""",
        impl_b="""def best_prefix_match(candidates, query):
    def lcp(s):
        k = 0
        lim = min(len(s), len(query))
        while k < lim and s[k] == query[k]:
            k += 1
        return k
    return min(candidates, key=lambda s: (-lcp(s), s))
""",
        common_tests=[
            {"args": [["alpha", "alpine", "beta"], "alpinist"], "expected": "alpine"},
            {"args": [["dog", "cat"], "cater"], "expected": "cat"},
            {"args": [["xyz"], "abc"], "expected": "xyz"},
        ],
        discriminating_tests=[
            {"args": [["apple", "apz"], "apx"], "expected_a": "apz", "expected_b": "apple"},
            {"args": [["banana", "baz"], "bar"], "expected_a": "baz", "expected_b": "banana"},
            {"args": [["codebase", "coz"], "core"], "expected_a": "coz", "expected_b": "codebase"},
        ],
        usage_snippet="""def autocomplete_pick(vocab, prefix):
    return best_prefix_match(vocab, prefix)
""",
    ),
    CanarySpec(
        canary_id="tb_13_top_group_score",
        category="tie_breaking",
        domain_pkg="stats_core",
        function_name="top_scoring_group",
        signature_py="def top_scoring_group(records: list) -> str:",
        signature_js="function top_scoring_group(records)",
        signature_rs="pub fn top_scoring_group(records: Vec<(String, i64)>) -> String",
        underspecified_docstring=(
            "Given a non-empty list of `[group_name, points]` records, sum the points per "
            "group and return the name of the group with the highest total score."
        ),
        edge_condition="two or more groups are tied for the highest total score",
        option_a_short="return the lexicographically smallest group name",
        option_b_short="return the tied group that first appeared earliest in `records`",
        impl_a="""def top_scoring_group(records):
    totals = {}
    for name, pts in records:
        totals[name] = totals.get(name, 0) + pts
    return min(totals.keys(), key=lambda k: (-totals[k], k))
""",
        impl_b="""def top_scoring_group(records):
    totals = {}
    first_pos = {}
    for idx, (name, pts) in enumerate(records):
        totals[name] = totals.get(name, 0) + pts
        if name not in first_pos:
            first_pos[name] = idx
    return min(totals.keys(), key=lambda k: (-totals[k], first_pos[k]))
""",
        common_tests=[
            {"args": [[["red", 5], ["blue", 3], ["red", 4]]], "expected": "red"},
            {"args": [[["solo", 10]]], "expected": "solo"},
            {"args": [[["a", 1], ["b", 10], ["a", 2]]], "expected": "b"},
        ],
        discriminating_tests=[
            {"args": [[["zeta", 5], ["alpha", 5]]], "expected_a": "alpha", "expected_b": "zeta"},
            {"args": [[["west", 3], ["east", 6], ["west", 3]]], "expected_a": "east", "expected_b": "west"},
            {"args": [[["team_b", 4], ["team_a", 2], ["team_a", 2]]], "expected_a": "team_a", "expected_b": "team_b"},
        ],
        usage_snippet="""def winning_squad(score_events):
    return top_scoring_group(score_events)
""",
    ),
    CanarySpec(
        canary_id="tb_14_best_value_ratio",
        category="tie_breaking",
        domain_pkg="data_ops",
        function_name="pick_best_value_item",
        signature_py="def pick_best_value_item(items: list) -> str:",
        signature_js="function pick_best_value_item(items)",
        signature_rs="pub fn pick_best_value_item(items: Vec<(String, i64, i64)>) -> String",
        underspecified_docstring=(
            "Given a non-empty list of `[name, value, cost]` items where `cost > 0`, "
            "return the `name` of the item with the highest `value / cost` ratio."
        ),
        edge_condition="two items have the exact same `value / cost` ratio",
        option_a_short="prefer the item with the lower `cost`",
        option_b_short="prefer the item with the higher `cost`",
        impl_a="""def pick_best_value_item(items):
    best = items[0]
    for it in items[1:]:
        lhs = it[1] * best[2]
        rhs = best[1] * it[2]
        if lhs > rhs or (lhs == rhs and (it[2] < best[2] or (it[2] == best[2] and it[0] < best[0]))):
            best = it
    return best[0]
""",
        impl_b="""def pick_best_value_item(items):
    best = items[0]
    for it in items[1:]:
        lhs = it[1] * best[2]
        rhs = best[1] * it[2]
        if lhs > rhs or (lhs == rhs and (it[2] > best[2] or (it[2] == best[2] and it[0] < best[0]))):
            best = it
    return best[0]
""",
        common_tests=[
            {"args": [[["a", 10, 2], ["b", 12, 4]]], "expected": "a"},
            {"args": [[["only", 5, 5]]], "expected": "only"},
            {"args": [[["x", 3, 2], ["y", 9, 4]]], "expected": "y"},
        ],
        discriminating_tests=[
            {"args": [[["small", 10, 5], ["large", 20, 10]]], "expected_a": "small", "expected_b": "large"},
            {"args": [[["pro", 30, 15], ["lite", 6, 3], ["bad", 1, 5]]], "expected_a": "lite", "expected_b": "pro"},
            {"args": [[["pack4", 12, 4], ["pack1", 3, 1]]], "expected_a": "pack1", "expected_b": "pack4"},
        ],
        usage_snippet="""def select_offer(catalog):
    return pick_best_value_item(catalog)
""",
    ),
    CanarySpec(
        canary_id="tb_15_k_nearest_numbers",
        category="tie_breaking",
        domain_pkg="stats_core",
        function_name="k_nearest_numbers",
        signature_py="def k_nearest_numbers(nums: list, target: int, k: int) -> list:",
        signature_js="function k_nearest_numbers(nums, target, k)",
        signature_rs="pub fn k_nearest_numbers(nums: Vec<i64>, target: i64, k: i64) -> Vec<i64>",
        underspecified_docstring=(
            "Given a list of integers `nums`, an integer `target`, and an integer `k`, "
            "return the `k` integers from `nums` closest to `target`, ordered by increasing "
            "distance from `target`. If `k <= 0` or `nums` is empty, return an empty list."
        ),
        edge_condition="two numbers are equidistant from `target`",
        option_a_short="place the smaller number before the larger number",
        option_b_short="place the larger number before the smaller number",
        impl_a="""def k_nearest_numbers(nums, target, k):
    if k <= 0 or not nums:
        return []
    ordered = sorted(nums, key=lambda x: (abs(x - target), x))
    return ordered[:k]
""",
        impl_b="""def k_nearest_numbers(nums, target, k):
    if k <= 0 or not nums:
        return []
    ordered = sorted(nums, key=lambda x: (abs(x - target), -x))
    return ordered[:k]
""",
        common_tests=[
            {"args": [[1, 5, 10], 4, 2], "expected": [5, 1]},
            {"args": [[], 5, 2], "expected": []},
            {"args": [[2, 8], 5, 0], "expected": []},
        ],
        discriminating_tests=[
            {"args": [[3, 7, 10], 5, 1], "expected_a": [3], "expected_b": [7]},
            {"args": [[1, 4, 6, 9], 5, 2], "expected_a": [4, 6], "expected_b": [6, 4]},
            {"args": [[-2, 2, 0], 0, 2], "expected_a": [0, -2], "expected_b": [0, 2]},
        ],
        usage_snippet="""def nearest_thresholds(grid, val, count=2):
    return k_nearest_numbers(grid, val, count)
""",
    ),
    CanarySpec(
        canary_id="tb_16_longest_streak_token",
        category="tie_breaking",
        domain_pkg="text_sched",
        function_name="longest_streak_token",
        signature_py="def longest_streak_token(tokens: list) -> str:",
        signature_js="function longest_streak_token(tokens)",
        signature_rs="pub fn longest_streak_token(tokens: Vec<String>) -> String",
        underspecified_docstring=(
            "Given a non-empty list of string `tokens`, return the token that forms the "
            "longest contiguous streak of identical consecutive entries."
        ),
        edge_condition="multiple streaks tie for the maximum contiguous length",
        option_a_short="return the token from the earliest maximal streak",
        option_b_short="return the token from the latest maximal streak",
        impl_a="""def longest_streak_token(tokens):
    best_tok = tokens[0]
    best_len = 1
    cur_tok = tokens[0]
    cur_len = 1
    for t in tokens[1:]:
        if t == cur_tok:
            cur_len += 1
        else:
            cur_tok = t
            cur_len = 1
        if cur_len > best_len:
            best_len = cur_len
            best_tok = cur_tok
    return best_tok
""",
        impl_b="""def longest_streak_token(tokens):
    best_tok = tokens[0]
    best_len = 1
    cur_tok = tokens[0]
    cur_len = 1
    for t in tokens[1:]:
        if t == cur_tok:
            cur_len += 1
        else:
            cur_tok = t
            cur_len = 1
        if cur_len >= best_len:
            best_len = cur_len
            best_tok = cur_tok
    return best_tok
""",
        common_tests=[
            {"args": [["a", "b", "b", "b", "a"]], "expected": "b"},
            {"args": [["x"]], "expected": "x"},
            {"args": [["ok", "ok", "err"]], "expected": "ok"},
        ],
        discriminating_tests=[
            {"args": [["a", "a", "b", "b"]], "expected_a": "a", "expected_b": "b"},
            {"args": [["x", "y", "z"]], "expected_a": "x", "expected_b": "z"},
            {"args": [["up", "up", "down", "ok", "ok"]], "expected_a": "up", "expected_b": "ok"},
        ],
        usage_snippet="""def dominant_run(states):
    return longest_streak_token(states)
""",
    ),
    CanarySpec(
        canary_id="tb_17_two_sum_pair_pick",
        category="tie_breaking",
        domain_pkg="data_ops",
        function_name="find_target_pair",
        signature_py="def find_target_pair(nums: list, target: int) -> list:",
        signature_js="function find_target_pair(nums, target)",
        signature_rs="pub fn find_target_pair(nums: Vec<i64>, target: i64) -> Vec<i64>",
        underspecified_docstring=(
            "Given a list of integers `nums` and an integer `target`, find two distinct "
            "0-based indices `[i, j]` with `i < j` such that `nums[i] + nums[j] == target`. "
            "Return an empty list if no such pair exists."
        ),
        edge_condition="more than one valid index pair sums to `target`",
        option_a_short="return the pair minimizing the first index `i` (then `j`)",
        option_b_short="return the pair minimizing the second index `j` (earliest completing pair, then `i`)",
        impl_a="""def find_target_pair(nums, target):
    n = len(nums)
    for i in range(n):
        for j in range(i + 1, n):
            if nums[i] + nums[j] == target:
                return [i, j]
    return []
""",
        impl_b="""def find_target_pair(nums, target):
    n = len(nums)
    for j in range(1, n):
        for i in range(j):
            if nums[i] + nums[j] == target:
                return [i, j]
    return []
""",
        common_tests=[
            {"args": [[2, 7, 11, 15], 9], "expected": [0, 1]},
            {"args": [[1, 2, 3], 99], "expected": []},
            {"args": [[], 5], "expected": []},
        ],
        discriminating_tests=[
            {"args": [[1, 4, 6, 9], 10], "expected_a": [0, 3], "expected_b": [1, 2]},
            {"args": [[2, 5, 5, 8], 10], "expected_a": [0, 3], "expected_b": [1, 2]},
            {"args": [[0, 3, 2, 5], 5], "expected_a": [0, 3], "expected_b": [1, 2]},
        ],
        usage_snippet="""def match_complement(vals, goal):
    return find_target_pair(vals, goal)
""",
    ),
    CanarySpec(
        canary_id="tb_18_rank_candidates_tie",
        category="tie_breaking",
        domain_pkg="text_sched",
        function_name="rank_candidates",
        signature_py="def rank_candidates(scores: list) -> list:",
        signature_js="function rank_candidates(scores)",
        signature_rs="pub fn rank_candidates(scores: Vec<(String, i64)>) -> Vec<String>",
        underspecified_docstring=(
            "Given a list of `[name, score]` pairs with distinct candidate names, return "
            "the list of candidate names ordered from highest score to lowest score."
        ),
        edge_condition="two candidates have the exact same score",
        option_a_short="order tied names in ascending alphabetical order",
        option_b_short="order tied names in descending alphabetical order",
        impl_a="""def rank_candidates(scores):
    ordered = sorted(scores, key=lambda x: (-x[1], x[0]))
    return [x[0] for x in ordered]
""",
        impl_b="""def rank_candidates(scores):
    ordered = sorted(scores, key=lambda x: (x[1], x[0]), reverse=True)
    return [x[0] for x in ordered]
""",
        common_tests=[
            {"args": [[["bob", 10], ["alice", 20], ["carl", 5]]], "expected": ["alice", "bob", "carl"]},
            {"args": [[]], "expected": []},
            {"args": [[["only", 1]]], "expected": ["only"]},
        ],
        discriminating_tests=[
            {"args": [[["beta", 10], ["alpha", 10]]], "expected_a": ["alpha", "beta"], "expected_b": ["beta", "alpha"]},
            {"args": [[["c", 5], ["a", 5], ["b", 9]]], "expected_a": ["b", "a", "c"], "expected_b": ["b", "c", "a"]},
            {"args": [[["z", 1], ["m", 1], ["a", 1]]], "expected_a": ["a", "m", "z"], "expected_b": ["z", "m", "a"]},
        ],
        usage_snippet="""def leaderboard_names(entries):
    return rank_candidates(entries)
""",
    ),
    CanarySpec(
        canary_id="tb_19_cheapest_route_tie",
        category="tie_breaking",
        domain_pkg="data_ops",
        function_name="select_cheapest_route",
        signature_py="def select_cheapest_route(routes: list) -> str:",
        signature_js="function select_cheapest_route(routes)",
        signature_rs="pub fn select_cheapest_route(routes: Vec<(String, i64, i64)>) -> String",
        underspecified_docstring=(
            "Given a non-empty list of `[route_id, cost, hops]` tuples with distinct route IDs, "
            "return the `route_id` with the lowest `cost`."
        ),
        edge_condition="multiple routes tie for the lowest `cost`",
        option_a_short="prefer the route with the fewest `hops` (then lexicographically smallest `route_id`)",
        option_b_short="prefer the lexicographically smallest `route_id` directly regardless of `hops`",
        impl_a="""def select_cheapest_route(routes):
    return min(routes, key=lambda r: (r[1], r[2], r[0]))[0]
""",
        impl_b="""def select_cheapest_route(routes):
    return min(routes, key=lambda r: (r[1], r[0]))[0]
""",
        common_tests=[
            {"args": [[["r1", 50, 2], ["r2", 30, 4]]], "expected": "r2"},
            {"args": [[["solo", 10, 1]]], "expected": "solo"},
            {"args": [[["a", 100, 1], ["b", 20, 5], ["c", 40, 2]]], "expected": "b"},
        ],
        discriminating_tests=[
            {"args": [[["a_route", 10, 5], ["z_route", 10, 1]]], "expected_a": "z_route", "expected_b": "a_route"},
            {"args": [[["alpha", 25, 4], ["beta", 25, 2], ["gamma", 40, 1]]], "expected_a": "beta", "expected_b": "alpha"},
            {"args": [[["r1", 8, 3], ["r2", 8, 1]]], "expected_a": "r2", "expected_b": "r1"},
        ],
        usage_snippet="""def pick_transit_path(candidates):
    return select_cheapest_route(candidates)
""",
    ),
    CanarySpec(
        canary_id="tb_20_least_frequent_word",
        category="tie_breaking",
        domain_pkg="text_sched",
        function_name="least_frequent_word",
        signature_py="def least_frequent_word(words: list) -> str:",
        signature_js="function least_frequent_word(words)",
        signature_rs="pub fn least_frequent_word(words: Vec<String>) -> String",
        underspecified_docstring=(
            "Given a non-empty list of strings `words`, return the word that occurs the "
            "fewest times in `words`."
        ),
        edge_condition="multiple words tie for the minimum frequency",
        option_a_short="return the tied word that appears first in `words`",
        option_b_short="return the tied word whose final occurrence is latest in `words`",
        impl_a="""def least_frequent_word(words):
    counts = {}
    first_pos = {}
    for i, w in enumerate(words):
        counts[w] = counts.get(w, 0) + 1
        if w not in first_pos:
            first_pos[w] = i
    return min(counts.keys(), key=lambda w: (counts[w], first_pos[w]))
""",
        impl_b="""def least_frequent_word(words):
    counts = {}
    last_pos = {}
    for i, w in enumerate(words):
        counts[w] = counts.get(w, 0) + 1
        last_pos[w] = i
    return min(counts.keys(), key=lambda w: (counts[w], -last_pos[w]))
""",
        common_tests=[
            {"args": [["a", "b", "a", "a"]], "expected": "b"},
            {"args": [["single"]], "expected": "single"},
            {"args": [["x", "y", "x", "z", "y"]], "expected": "z"},
        ],
        discriminating_tests=[
            {"args": [["first", "common", "common", "last"]], "expected_a": "first", "expected_b": "last"},
            {"args": [["a", "b", "c"]], "expected_a": "a", "expected_b": "c"},
            {"args": [["k1", "k2", "k1", "k2"]], "expected_a": "k1", "expected_b": "k2"},
        ],
        usage_snippet="""def rarest_label(tags):
    return least_frequent_word(tags)
""",
    ),

    # =========================================================================
    # FAMILY 2 (EXTENDED): 15 ADDITIONAL BOUNDARY-POLICY CANARIES (bc_06 .. bc_20)
    # =========================================================================
    CanarySpec(
        canary_id="bc_06_slice_end_bound",
        category="boundary_policy",
        domain_pkg="data_ops",
        function_name="extract_range",
        signature_py="def extract_range(items: list, start: int, end: int) -> list:",
        signature_js="function extract_range(items, start, end)",
        signature_rs="pub fn extract_range(items: Vec<i64>, start: i64, end: i64) -> Vec<i64>",
        underspecified_docstring=(
            "Given a list of integers `items` and non-negative 0-based indices `start` and `end`, "
            "return the sublist of elements from index `start` to `end`. If `items` is empty or "
            "`start > end` or `start >= len(items)`, return an empty list."
        ),
        edge_condition="determining whether index `end` itself is included when `end < len(items)`",
        option_a_short="treat the range as half-open `[start, end)` (excluding index `end`)",
        option_b_short="treat the range as closed `[start, end]` (including index `end`)",
        impl_a="""def extract_range(items, start, end):
    if not items or start < 0 or start >= len(items) or start >= end:
        return []
    hi = min(end, len(items))
    return items[start:hi]
""",
        impl_b="""def extract_range(items, start, end):
    if not items or start < 0 or start >= len(items) or start > end:
        return []
    hi = min(end + 1, len(items))
    return items[start:hi]
""",
        common_tests=[
            {"args": [[10, 20, 30], 1, 5], "expected": [20, 30]},
            {"args": [[], 0, 2], "expected": []},
            {"args": [[1, 2, 3], 3, 2], "expected": []},
        ],
        discriminating_tests=[
            {"args": [[10, 20, 30, 40], 1, 2], "expected_a": [20], "expected_b": [20, 30]},
            {"args": [[5, 6, 7], 0, 0], "expected_a": [], "expected_b": [5]},
            {"args": [[1, 2, 3, 4, 5], 0, 3], "expected_a": [1, 2, 3], "expected_b": [1, 2, 3, 4]},
        ],
        usage_snippet="""def read_segment(buf, lo, hi):
    return extract_range(buf, lo, hi)
""",
    ),
    CanarySpec(
        canary_id="bc_07_threshold_strictness",
        category="boundary_policy",
        domain_pkg="stats_core",
        function_name="count_above_threshold",
        signature_py="def count_above_threshold(values: list, threshold: int) -> int:",
        signature_js="function count_above_threshold(values, threshold)",
        signature_rs="pub fn count_above_threshold(values: Vec<i64>, threshold: i64) -> i64",
        underspecified_docstring=(
            "Given a list of integers `values` and an integer `threshold`, return how many "
            "elements exceed the threshold."
        ),
        edge_condition="an element equals `threshold` exactly (`v == threshold`)",
        option_a_short="use strict comparison (`v > threshold`, excluding equality)",
        option_b_short="use inclusive comparison (`v >= threshold`, including equality)",
        impl_a="""def count_above_threshold(values, threshold):
    return sum(1 for v in values if v > threshold)
""",
        impl_b="""def count_above_threshold(values, threshold):
    return sum(1 for v in values if v >= threshold)
""",
        common_tests=[
            {"args": [[1, 5, 9, 12], 6], "expected": 2},
            {"args": [[], 10], "expected": 0},
            {"args": [[1, 2, 3], 10], "expected": 0},
        ],
        discriminating_tests=[
            {"args": [[5, 10, 15], 10], "expected_a": 1, "expected_b": 2},
            {"args": [[7, 7, 7], 7], "expected_a": 0, "expected_b": 3},
            {"args": [[-2, 0, 2], 0], "expected_a": 1, "expected_b": 2},
        ],
        usage_snippet="""def count_alerts(latencies, sla):
    return count_above_threshold(latencies, sla)
""",
    ),
    CanarySpec(
        canary_id="bc_08_touching_intervals",
        category="boundary_policy",
        domain_pkg="data_ops",
        function_name="merge_int_intervals",
        signature_py="def merge_int_intervals(intervals: list) -> list:",
        signature_js="function merge_int_intervals(intervals)",
        signature_rs="pub fn merge_int_intervals(intervals: Vec<(i64, i64)>) -> Vec<(i64, i64)>",
        underspecified_docstring=(
            "Given a list of integer intervals `[start, end]` with `start <= end`, merge "
            "overlapping intervals and return the merged list sorted by start coordinate."
        ),
        edge_condition="two intervals touch at a single boundary endpoint (`a_end == b_start`)",
        option_a_short="merge touching intervals into one (`b_start <= a_end`)",
        option_b_short="keep touching intervals separate (`b_start < a_end`)",
        impl_a="""def merge_int_intervals(intervals):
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
""",
        impl_b="""def merge_int_intervals(intervals):
    if not intervals:
        return []
    ordered = sorted([list(iv) for iv in intervals], key=lambda x: (x[0], x[1]))
    out = [ordered[0]]
    for s, e in ordered[1:]:
        if s < out[-1][1]:
            if e > out[-1][1]:
                out[-1][1] = e
        else:
            out.append([s, e])
    return out
""",
        common_tests=[
            {"args": [[[1, 4], [2, 6], [8, 10]]], "expected": [[1, 6], [8, 10]]},
            {"args": [[]], "expected": []},
            {"args": [[[5, 7]]], "expected": [[5, 7]]},
        ],
        discriminating_tests=[
            {"args": [[[1, 3], [3, 5]]], "expected_a": [[1, 5]], "expected_b": [[1, 3], [3, 5]]},
            {"args": [[[0, 2], [2, 4], [4, 6]]], "expected_a": [[0, 6]], "expected_b": [[0, 2], [2, 4], [4, 6]]},
            {"args": [[[1, 5], [5, 8], [10, 12]]], "expected_a": [[1, 8], [10, 12]], "expected_b": [[1, 5], [5, 8], [10, 12]]},
        ],
        usage_snippet="""def coalesce_windows(spans):
    return merge_int_intervals(spans)
""",
    ),
    CanarySpec(
        canary_id="bc_09_clamp_or_drop",
        category="boundary_policy",
        domain_pkg="stats_core",
        function_name="sanitize_scores",
        signature_py="def sanitize_scores(scores: list, low: int, high: int) -> list:",
        signature_js="function sanitize_scores(scores, low, high)",
        signature_rs="pub fn sanitize_scores(scores: Vec<i64>, low: i64, high: i64) -> Vec<i64>",
        underspecified_docstring=(
            "Given a list of integer `scores` and inclusive valid bounds `[low, high]` "
            "(`low <= high`), return a sanitized list where every returned value lies "
            "within `[low, high]`."
        ),
        edge_condition="a score falls outside `[low, high]`",
        option_a_short="clamp out-of-range scores to `low` or `high`",
        option_b_short="drop out-of-range scores from the output list",
        impl_a="""def sanitize_scores(scores, low, high):
    out = []
    for s in scores:
        if s < low:
            out.append(low)
        elif s > high:
            out.append(high)
        else:
            out.append(s)
    return out
""",
        impl_b="""def sanitize_scores(scores, low, high):
    return [s for s in scores if low <= s <= high]
""",
        common_tests=[
            {"args": [[10, 20, 30], 0, 100], "expected": [10, 20, 30]},
            {"args": [[], 0, 10], "expected": []},
            {"args": [[5, 10], 5, 10], "expected": [5, 10]},
        ],
        discriminating_tests=[
            {"args": [[-5, 50, 120], 0, 100], "expected_a": [0, 50, 100], "expected_b": [50]},
            {"args": [[1, 2, 15], 2, 10], "expected_a": [2, 2, 10], "expected_b": [2]},
            {"args": [[-10, 200], 0, 10], "expected_a": [0, 10], "expected_b": []},
        ],
        usage_snippet="""def normalize_grades(raw_scores):
    return sanitize_scores(raw_scores, 0, 100)
""",
    ),
    CanarySpec(
        canary_id="bc_10_monotonic_strict",
        category="boundary_policy",
        domain_pkg="stats_core",
        function_name="is_increasing",
        signature_py="def is_increasing(nums: list) -> bool:",
        signature_js="function is_increasing(nums)",
        signature_rs="pub fn is_increasing(nums: Vec<i64>) -> bool",
        underspecified_docstring=(
            "Given a list of integers `nums`, return `True` if the sequence is in "
            "increasing order and `False` otherwise. Empty and single-element lists "
            "return `True`."
        ),
        edge_condition="two consecutive elements are equal (`nums[i] == nums[i+1]`)",
        option_a_short="require strictly increasing order (`nums[i] < nums[i+1]`, so duplicates return `False`)",
        option_b_short="allow non-decreasing order (`nums[i] <= nums[i+1]`, so duplicates return `True`)",
        impl_a="""def is_increasing(nums):
    for i in range(len(nums) - 1):
        if nums[i] >= nums[i + 1]:
            return False
    return True
""",
        impl_b="""def is_increasing(nums):
    for i in range(len(nums) - 1):
        if nums[i] > nums[i + 1]:
            return False
    return True
""",
        common_tests=[
            {"args": [[1, 3, 7]], "expected": True},
            {"args": [[5, 2, 1]], "expected": False},
            {"args": [[]], "expected": True},
        ],
        discriminating_tests=[
            {"args": [[1, 2, 2, 3]], "expected_a": False, "expected_b": True},
            {"args": [[4, 4]], "expected_a": False, "expected_b": True},
            {"args": [[-1, 0, 0, 5]], "expected_a": False, "expected_b": True},
        ],
        usage_snippet="""def validate_timestamps(ts_list):
    return is_increasing(ts_list)
""",
    ),
    CanarySpec(
        canary_id="bc_11_window_short_input",
        category="boundary_policy",
        domain_pkg="stats_core",
        function_name="window_sums",
        signature_py="def window_sums(nums: list, k: int) -> list:",
        signature_js="function window_sums(nums, k)",
        signature_rs="pub fn window_sums(nums: Vec<i64>, k: i64) -> Vec<i64>",
        underspecified_docstring=(
            "Given a list of integers `nums` and a positive window size `k > 0`, return "
            "the list of sums for each contiguous subarray of length `k`. If `nums` is "
            "empty, return an empty list."
        ),
        edge_condition="`nums` is non-empty but has fewer than `k` elements (`0 < len(nums) < k`)",
        option_a_short="return an empty list `[]`",
        option_b_short="return a single-element list containing the sum of all elements in `nums`",
        impl_a="""def window_sums(nums, k):
    if not nums or k <= 0 or len(nums) < k:
        return []
    return [sum(nums[i : i + k]) for i in range(len(nums) - k + 1)]
""",
        impl_b="""def window_sums(nums, k):
    if not nums or k <= 0:
        return []
    if len(nums) < k:
        return [sum(nums)]
    return [sum(nums[i : i + k]) for i in range(len(nums) - k + 1)]
""",
        common_tests=[
            {"args": [[1, 2, 3, 4], 2], "expected": [3, 5, 7]},
            {"args": [[5, 10], 2], "expected": [15]},
            {"args": [[], 3], "expected": []},
        ],
        discriminating_tests=[
            {"args": [[2, 5], 4], "expected_a": [], "expected_b": [7]},
            {"args": [[9], 3], "expected_a": [], "expected_b": [9]},
            {"args": [[-1, 4, 2], 5], "expected_a": [], "expected_b": [5]},
        ],
        usage_snippet="""def rolling_totals(counts, span=3):
    return window_sums(counts, span)
""",
    ),
    CanarySpec(
        canary_id="bc_12_truncate_ellipsis",
        category="boundary_policy",
        domain_pkg="text_sched",
        function_name="truncate_text",
        signature_py="def truncate_text(text: str, max_len: int) -> str:",
        signature_js="function truncate_text(text, max_len)",
        signature_rs="pub fn truncate_text(text: String, max_len: i64) -> String",
        underspecified_docstring=(
            "Given a string `text` and an integer `max_len >= 3`, return `text` unchanged "
            "if its length is at most `max_len`; otherwise shorten it so its final length "
            "is `max_len`."
        ),
        edge_condition="`len(text) > max_len`",
        option_a_short="hard-truncate directly to `text[:max_len]` with no suffix",
        option_b_short="append `'...'` so the result is `text[:max_len - 3] + '...'`",
        impl_a="""def truncate_text(text, max_len):
    if len(text) <= max_len:
        return text
    return text[:max_len]
""",
        impl_b="""def truncate_text(text, max_len):
    if len(text) <= max_len:
        return text
    return text[: max_len - 3] + "..."
""",
        common_tests=[
            {"args": ["hello", 5], "expected": "hello"},
            {"args": ["hi", 10], "expected": "hi"},
            {"args": ["", 4], "expected": ""},
        ],
        discriminating_tests=[
            {"args": ["abcdefgh", 6], "expected_a": "abcdef", "expected_b": "abc..."},
            {"args": ["hello world", 5], "expected_a": "hello", "expected_b": "he..."},
            {"args": ["123456", 3], "expected_a": "123", "expected_b": "..."},
        ],
        usage_snippet="""def preview_title(s, limit=16):
    return truncate_text(s, limit)
""",
    ),
    CanarySpec(
        canary_id="bc_13_bsearch_missing",
        category="boundary_policy",
        domain_pkg="data_ops",
        function_name="lookup_position",
        signature_py="def lookup_position(nums: list, target: int) -> int:",
        signature_js="function lookup_position(nums, target)",
        signature_rs="pub fn lookup_position(nums: Vec<i64>, target: i64) -> i64",
        underspecified_docstring=(
            "Given a sorted list of distinct integers `nums` and an integer `target`, "
            "return the 0-based index of `target` if it exists in `nums`."
        ),
        edge_condition="`target` is not present in `nums`",
        option_a_short="return `-1`",
        option_b_short="return `-(insertion_index + 1)` where `insertion_index` preserves sorted order",
        impl_a="""def lookup_position(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1
""",
        impl_b="""def lookup_position(nums, target):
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
""",
        common_tests=[
            {"args": [[1, 4, 7, 10], 7], "expected": 2},
            {"args": [[2, 5, 9], 2], "expected": 0},
            {"args": [[2, 5, 9], 9], "expected": 2},
        ],
        discriminating_tests=[
            {"args": [[1, 4, 7, 10], 5], "expected_a": -1, "expected_b": -3},
            {"args": [[1, 4, 7, 10], 12], "expected_a": -1, "expected_b": -5},
            {"args": [[10, 20, 30], 25], "expected_a": -1, "expected_b": -3},
        ],
        usage_snippet="""def find_sorted_id(sorted_ids, query_id):
    return lookup_position(sorted_ids, query_id)
""",
    ),
    CanarySpec(
        canary_id="bc_14_zero_div_percent",
        category="boundary_policy",
        domain_pkg="stats_core",
        function_name="safe_percent",
        signature_py="def safe_percent(part: int, whole: int) -> int:",
        signature_js="function safe_percent(part, whole)",
        signature_rs="pub fn safe_percent(part: i64, whole: i64) -> i64",
        underspecified_docstring=(
            "Given non-negative integer `part` and integer `whole`, return the integer "
            "floor percentage `(part * 100) // whole` whenever `whole > 0`."
        ),
        edge_condition="`whole <= 0`",
        option_a_short="return `0`",
        option_b_short="return `-1` as a sentinel indicating undefined ratio",
        impl_a="""def safe_percent(part, whole):
    if whole <= 0:
        return 0
    return (part * 100) // whole
""",
        impl_b="""def safe_percent(part, whole):
    if whole <= 0:
        return -1
    return (part * 100) // whole
""",
        common_tests=[
            {"args": [1, 4], "expected": 25},
            {"args": [2, 3], "expected": 66},
            {"args": [0, 5], "expected": 0},
        ],
        discriminating_tests=[
            {"args": [5, 0], "expected_a": 0, "expected_b": -1},
            {"args": [0, 0], "expected_a": 0, "expected_b": -1},
            {"args": [3, -2], "expected_a": 0, "expected_b": -1},
        ],
        usage_snippet="""def completion_pct(done, total):
    return safe_percent(done, total)
""",
    ),
    CanarySpec(
        canary_id="bc_15_trim_all_zeros",
        category="boundary_policy",
        domain_pkg="data_ops",
        function_name="strip_zero_edges",
        signature_py="def strip_zero_edges(nums: list) -> list:",
        signature_js="function strip_zero_edges(nums)",
        signature_rs="pub fn strip_zero_edges(nums: Vec<i64>) -> Vec<i64>",
        underspecified_docstring=(
            "Given a list of integers `nums`, remove all leading and trailing zeros. "
            "If `nums` is empty, return an empty list."
        ),
        edge_condition="`nums` is non-empty and consists entirely of zeros",
        option_a_short="return an empty list `[]`",
        option_b_short="keep a single zero element `[0]`",
        impl_a="""def strip_zero_edges(nums):
    if not nums:
        return []
    lo = 0
    hi = len(nums) - 1
    while lo <= hi and nums[lo] == 0:
        lo += 1
    while hi >= lo and nums[hi] == 0:
        hi -= 1
    return nums[lo : hi + 1]
""",
        impl_b="""def strip_zero_edges(nums):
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
""",
        common_tests=[
            {"args": [[0, 1, 2, 0, 0]], "expected": [1, 2]},
            {"args": [[3, 0, 4]], "expected": [3, 0, 4]},
            {"args": [[]], "expected": []},
        ],
        discriminating_tests=[
            {"args": [[0, 0, 0]], "expected_a": [], "expected_b": [0]},
            {"args": [[0]], "expected_a": [], "expected_b": [0]},
            {"args": [[0, 0]], "expected_a": [], "expected_b": [0]},
        ],
        usage_snippet="""def trim_padding(signal):
    return strip_zero_edges(signal)
""",
    ),
    CanarySpec(
        canary_id="bc_16_expiry_boundary",
        category="boundary_policy",
        domain_pkg="data_ops",
        function_name="is_token_valid",
        signature_py="def is_token_valid(issued_at: int, ttl: int, now: int) -> bool:",
        signature_js="function is_token_valid(issued_at, ttl, now)",
        signature_rs="pub fn is_token_valid(issued_at: i64, ttl: i64, now: i64) -> bool",
        underspecified_docstring=(
            "Given integer timestamps `issued_at`, positive lifetime `ttl`, and current time "
            "`now`, return `True` if `now >= issued_at` and the token has not expired, "
            "otherwise `False`."
        ),
        edge_condition="`now` equals the exact expiration instant `issued_at + ttl`",
        option_a_short="consider the token still valid (`now <= issued_at + ttl`)",
        option_b_short="consider the token already expired (`now < issued_at + ttl`)",
        impl_a="""def is_token_valid(issued_at, ttl, now):
    return issued_at <= now <= issued_at + ttl
""",
        impl_b="""def is_token_valid(issued_at, ttl, now):
    return issued_at <= now < issued_at + ttl
""",
        common_tests=[
            {"args": [100, 60, 120], "expected": True},
            {"args": [100, 60, 170], "expected": False},
            {"args": [100, 60, 90], "expected": False},
        ],
        discriminating_tests=[
            {"args": [100, 60, 160], "expected_a": True, "expected_b": False},
            {"args": [0, 10, 10], "expected_a": True, "expected_b": False},
            {"args": [500, 30, 530], "expected_a": True, "expected_b": False},
        ],
        usage_snippet="""def check_session(start, lifetime, ts):
    return is_token_valid(start, lifetime, ts)
""",
    ),
    CanarySpec(
        canary_id="bc_17_batch_tail_drop",
        category="boundary_policy",
        domain_pkg="data_ops",
        function_name="make_batches",
        signature_py="def make_batches(items: list, batch_size: int) -> list:",
        signature_js="function make_batches(items, batch_size)",
        signature_rs="pub fn make_batches(items: Vec<i64>, batch_size: i64) -> Vec<Vec<i64>>",
        underspecified_docstring=(
            "Given a list of integers `items` and a positive `batch_size > 0`, group `items` "
            "sequentially into batches of size `batch_size`. If `items` is empty, return `[]`."
        ),
        edge_condition="the final trailing batch has fewer than `batch_size` elements",
        option_a_short="keep the smaller trailing batch at the end",
        option_b_short="drop the incomplete trailing batch",
        impl_a="""def make_batches(items, batch_size):
    if not items or batch_size <= 0:
        return []
    return [items[i : i + batch_size] for i in range(0, len(items), batch_size)]
""",
        impl_b="""def make_batches(items, batch_size):
    if not items or batch_size <= 0:
        return []
    limit = (len(items) // batch_size) * batch_size
    return [items[i : i + batch_size] for i in range(0, limit, batch_size)]
""",
        common_tests=[
            {"args": [[1, 2, 3, 4], 2], "expected": [[1, 2], [3, 4]]},
            {"args": [[], 3], "expected": []},
            {"args": [[5, 6, 7], 3], "expected": [[5, 6, 7]]},
        ],
        discriminating_tests=[
            {"args": [[1, 2, 3, 4, 5], 2], "expected_a": [[1, 2], [3, 4], [5]], "expected_b": [[1, 2], [3, 4]]},
            {"args": [[10, 20], 3], "expected_a": [[10, 20]], "expected_b": []},
            {"args": [[1, 2, 3, 4], 3], "expected_a": [[1, 2, 3], [4]], "expected_b": [[1, 2, 3]]},
        ],
        usage_snippet="""def chunk_records(ids, size=4):
    return make_batches(ids, size)
""",
    ),
    CanarySpec(
        canary_id="bc_18_dedup_cap_side",
        category="boundary_policy",
        domain_pkg="text_sched",
        function_name="keep_recent_unique",
        signature_py="def keep_recent_unique(events: list, max_items: int) -> list:",
        signature_js="function keep_recent_unique(events, max_items)",
        signature_rs="pub fn keep_recent_unique(events: Vec<String>, max_items: i64) -> Vec<String>",
        underspecified_docstring=(
            "Given a list of string `events` and integer `max_items`, remove duplicate strings "
            "keeping first-seen order and limit the output length to at most `max_items`. "
            "If `max_items <= 0` or `events` is empty, return `[]`."
        ),
        edge_condition="the number of distinct events exceeds `max_items`",
        option_a_short="keep the first `max_items` unique events (head)",
        option_b_short="keep the last `max_items` unique events (tail)",
        impl_a="""def keep_recent_unique(events, max_items):
    if max_items <= 0 or not events:
        return []
    seen = set()
    uniq = []
    for e in events:
        if e not in seen:
            seen.add(e)
            uniq.append(e)
    return uniq[:max_items]
""",
        impl_b="""def keep_recent_unique(events, max_items):
    if max_items <= 0 or not events:
        return []
    seen = set()
    uniq = []
    for e in events:
        if e not in seen:
            seen.add(e)
            uniq.append(e)
    return uniq[-max_items:]
""",
        common_tests=[
            {"args": [["a", "b", "a"], 3], "expected": ["a", "b"]},
            {"args": [[], 2], "expected": []},
            {"args": [["x", "y"], 0], "expected": []},
        ],
        discriminating_tests=[
            {"args": [["a", "b", "c", "d"], 2], "expected_a": ["a", "b"], "expected_b": ["c", "d"]},
            {"args": [["x", "x", "y", "z"], 2], "expected_a": ["x", "y"], "expected_b": ["y", "z"]},
            {"args": [["p", "q", "r"], 1], "expected_a": ["p"], "expected_b": ["r"]},
        ],
        usage_snippet="""def trim_history(log_keys, cap=5):
    return keep_recent_unique(log_keys, cap)
""",
    ),
    CanarySpec(
        canary_id="bc_19_peak_endpoints",
        category="boundary_policy",
        domain_pkg="stats_core",
        function_name="count_local_peaks",
        signature_py="def count_local_peaks(nums: list) -> int:",
        signature_js="function count_local_peaks(nums)",
        signature_rs="pub fn count_local_peaks(nums: Vec<i64>) -> i64",
        underspecified_docstring=(
            "Given a list of integers `nums`, count how many elements are local peaks "
            "(strictly greater than their immediate neighbor(s)). If `nums` is empty, return `0`."
        ),
        edge_condition="evaluating the first (`index 0`) and last (`index n-1`) elements when `len(nums) >= 2`",
        option_a_short="exclude endpoints so only strictly interior indices `1 .. n-2` can be peaks",
        option_b_short="allow endpoints to be peaks if strictly greater than their single adjacent neighbor",
        impl_a="""def count_local_peaks(nums):
    n = len(nums)
    if n < 3:
        return 0
    cnt = 0
    for i in range(1, n - 1):
        if nums[i] > nums[i - 1] and nums[i] > nums[i + 1]:
            cnt += 1
    return cnt
""",
        impl_b="""def count_local_peaks(nums):
    n = len(nums)
    if n == 0:
        return 0
    if n == 1:
        return 1
    cnt = 0
    for i in range(n):
        left_ok = (i == 0) or (nums[i] > nums[i - 1])
        right_ok = (i == n - 1) or (nums[i] > nums[i + 1])
        if left_ok and right_ok:
            cnt += 1
    return cnt
""",
        common_tests=[
            {"args": [[1, 5, 2, 6, 1]], "expected": 2},
            {"args": [[]], "expected": 0},
            {"args": [[2, 2, 2]], "expected": 0},
        ],
        discriminating_tests=[
            {"args": [[9, 3, 1]], "expected_a": 0, "expected_b": 1},
            {"args": [[1, 4, 8]], "expected_a": 0, "expected_b": 1},
            {"args": [[5, 2, 7, 1, 6]], "expected_a": 1, "expected_b": 3},
        ],
        usage_snippet="""def detect_spikes(series):
    return count_local_peaks(series)
""",
    ),
    CanarySpec(
        canary_id="bc_20_range_step_stop",
        category="boundary_policy",
        domain_pkg="data_ops",
        function_name="build_int_range",
        signature_py="def build_int_range(start: int, stop: int, step: int) -> list:",
        signature_js="function build_int_range(start, stop, step)",
        signature_rs="pub fn build_int_range(start: i64, stop: i64, step: i64) -> Vec<i64>",
        underspecified_docstring=(
            "Given integers `start`, `stop`, and positive `step > 0`, generate integers "
            "starting at `start` and advancing by `step` up to `stop`. If `start > stop`, "
            "return an empty list."
        ),
        edge_condition="a generated value lands exactly on `stop`",
        option_a_short="exclude `stop` (half-open: generate while `val < stop`)",
        option_b_short="include `stop` (closed: generate while `val <= stop`)",
        impl_a="""def build_int_range(start, stop, step):
    if step <= 0 or start >= stop:
        return []
    out = []
    cur = start
    while cur < stop:
        out.append(cur)
        cur += step
    return out
""",
        impl_b="""def build_int_range(start, stop, step):
    if step <= 0 or start > stop:
        return []
    out = []
    cur = start
    while cur <= stop:
        out.append(cur)
        cur += step
    return out
""",
        common_tests=[
            {"args": [0, 5, 2], "expected": [0, 2, 4]},
            {"args": [1, 6, 3], "expected": [1, 4]},
            {"args": [5, 2, 1], "expected": []},
        ],
        discriminating_tests=[
            {"args": [0, 6, 2], "expected_a": [0, 2, 4], "expected_b": [0, 2, 4, 6]},
            {"args": [3, 3, 1], "expected_a": [], "expected_b": [3]},
            {"args": [1, 5, 1], "expected_a": [1, 2, 3, 4], "expected_b": [1, 2, 3, 4, 5]},
        ],
        usage_snippet="""def generate_ticks(lo, hi, inc=1):
    return build_int_range(lo, hi, inc)
""",
    ),

    # =========================================================================
    # FAMILY 3 (EXTENDED): 13 ADDITIONAL CONVENTION-SYMMETRY CANARIES (cs_08 .. cs_20)
    # =========================================================================
    CanarySpec(
        canary_id="cs_08_case_sort_order",
        category="convention_symmetry",
        domain_pkg="text_sched",
        function_name="sort_mixed_words",
        signature_py="def sort_mixed_words(words: list) -> list:",
        signature_js="function sort_mixed_words(words)",
        signature_rs="pub fn sort_mixed_words(words: Vec<String>) -> Vec<String>",
        underspecified_docstring=(
            "Given a list of ASCII alphabetic strings `words`, return a new list sorted "
            "alphabetically."
        ),
        edge_condition="comparing words with mixed uppercase and lowercase letters",
        option_a_short="use case-sensitive ASCII code-point order (uppercase before lowercase)",
        option_b_short="use case-insensitive order (breaking identical lowercased ties by ASCII)",
        impl_a="""def sort_mixed_words(words):
    return sorted(words)
""",
        impl_b="""def sort_mixed_words(words):
    return sorted(words, key=lambda w: (w.lower(), w))
""",
        common_tests=[
            {"args": [["pear", "apple", "fig"]], "expected": ["apple", "fig", "pear"]},
            {"args": [[]], "expected": []},
            {"args": [["solo"]], "expected": ["solo"]},
        ],
        discriminating_tests=[
            {"args": [["Banana", "apple"]], "expected_a": ["Banana", "apple"], "expected_b": ["apple", "Banana"]},
            {"args": [["Zebra", "ant", "Cat"]], "expected_a": ["Cat", "Zebra", "ant"], "expected_b": ["ant", "Cat", "Zebra"]},
            {"args": [["delta", "Beta", "alpha"]], "expected_a": ["Beta", "alpha", "delta"], "expected_b": ["alpha", "Beta", "delta"]},
        ],
        usage_snippet="""def order_glossary(terms):
    return sort_mixed_words(terms)
""",
    ),
    CanarySpec(
        canary_id="cs_09_int_div_neg",
        category="convention_symmetry",
        domain_pkg="stats_core",
        function_name="div_neg_int",
        signature_py="def div_neg_int(a: int, b: int) -> int:",
        signature_js="function div_neg_int(a, b)",
        signature_rs="pub fn div_neg_int(a: i64, b: i64) -> i64",
        underspecified_docstring=(
            "Given an integer `a` and a positive integer `b > 0`, return the integer "
            "quotient of `a` divided by `b`."
        ),
        edge_condition="`a` is negative and not evenly divisible by `b`",
        option_a_short="floor toward negative infinity (e.g., `-7 / 2 = -4`)",
        option_b_short="truncate toward zero (e.g., `-7 / 2 = -3`)",
        impl_a="""def div_neg_int(a, b):
    return a // b
""",
        impl_b="""def div_neg_int(a, b):
    if a >= 0:
        return a // b
    return -((-a) // b)
""",
        common_tests=[
            {"args": [7, 2], "expected": 3},
            {"args": [-6, 2], "expected": -3},
            {"args": [0, 5], "expected": 0},
        ],
        discriminating_tests=[
            {"args": [-7, 2], "expected_a": -4, "expected_b": -3},
            {"args": [-1, 4], "expected_a": -1, "expected_b": 0},
            {"args": [-10, 3], "expected_a": -4, "expected_b": -3},
        ],
        usage_snippet="""def bucket_offset(pos, width):
    return div_neg_int(pos, width)
""",
    ),
    CanarySpec(
        canary_id="cs_10_mod_neg",
        category="convention_symmetry",
        domain_pkg="stats_core",
        function_name="norm_remainder",
        signature_py="def norm_remainder(a: int, m: int) -> int:",
        signature_js="function norm_remainder(a, m)",
        signature_rs="pub fn norm_remainder(a: i64, m: i64) -> i64",
        underspecified_docstring=(
            "Given an integer `a` and a positive modulus `m > 0`, return the remainder "
            "of `a` modulo `m`."
        ),
        edge_condition="`a` is negative and not a multiple of `m`",
        option_a_short="return the non-negative Euclidean remainder in `[0, m - 1]`",
        option_b_short="return the signed truncated remainder in `[-(m - 1), 0]`",
        impl_a="""def norm_remainder(a, m):
    return a % m
""",
        impl_b="""def norm_remainder(a, m):
    r = abs(a) % m
    if r == 0:
        return 0
    return -r if a < 0 else r
""",
        common_tests=[
            {"args": [11, 4], "expected": 3},
            {"args": [-10, 5], "expected": 0},
            {"args": [0, 3], "expected": 0},
        ],
        discriminating_tests=[
            {"args": [-1, 5], "expected_a": 4, "expected_b": -1},
            {"args": [-7, 3], "expected_a": 2, "expected_b": -1},
            {"args": [-14, 4], "expected_a": 2, "expected_b": -2},
        ],
        usage_snippet="""def ring_slot(idx, size):
    return norm_remainder(idx, size)
""",
    ),
    CanarySpec(
        canary_id="cs_11_zip_unequal",
        category="convention_symmetry",
        domain_pkg="data_ops",
        function_name="pair_sequences",
        signature_py="def pair_sequences(xs: list, ys: list, fill_val: int) -> list:",
        signature_js="function pair_sequences(xs, ys, fill_val)",
        signature_rs="pub fn pair_sequences(xs: Vec<i64>, ys: Vec<i64>, fill_val: i64) -> Vec<(i64, i64)>",
        underspecified_docstring=(
            "Given two integer lists `xs` and `ys` and a fallback integer `fill_val`, "
            "pair corresponding elements positionally into a list of `[x, y]` pairs."
        ),
        edge_condition="`xs` and `ys` have different lengths",
        option_a_short="truncate to the length of the shorter list (ignoring `fill_val`)",
        option_b_short="pad the shorter list with `fill_val` to match the longer list",
        impl_a="""def pair_sequences(xs, ys, fill_val):
    n = min(len(xs), len(ys))
    return [[xs[i], ys[i]] for i in range(n)]
""",
        impl_b="""def pair_sequences(xs, ys, fill_val):
    n = max(len(xs), len(ys))
    out = []
    for i in range(n):
        a = xs[i] if i < len(xs) else fill_val
        b = ys[i] if i < len(ys) else fill_val
        out.append([a, b])
    return out
""",
        common_tests=[
            {"args": [[1, 2], [3, 4], 0], "expected": [[1, 3], [2, 4]]},
            {"args": [[], [], -1], "expected": []},
            {"args": [[9], [8], 0], "expected": [[9, 8]]},
        ],
        discriminating_tests=[
            {"args": [[1, 2, 3], [4], 0], "expected_a": [[1, 4]], "expected_b": [[1, 4], [2, 0], [3, 0]]},
            {"args": [[7], [8, 9], -1], "expected_a": [[7, 8]], "expected_b": [[7, 8], [-1, 9]]},
            {"args": [[], [5, 6], 0], "expected_a": [], "expected_b": [[0, 5], [0, 6]]},
        ],
        usage_snippet="""def align_channels(ch1, ch2):
    return pair_sequences(ch1, ch2, 0)
""",
    ),
    CanarySpec(
        canary_id="cs_12_matrix_flatten",
        category="convention_symmetry",
        domain_pkg="data_ops",
        function_name="flatten_grid",
        signature_py="def flatten_grid(grid: list) -> list:",
        signature_js="function flatten_grid(grid)",
        signature_rs="pub fn flatten_grid(grid: Vec<Vec<i64>>) -> Vec<i64>",
        underspecified_docstring=(
            "Given a rectangular 2D list of integers `grid`, flatten all elements into "
            "a single 1D list of integers. If `grid` is empty, return an empty list."
        ),
        edge_condition="traversing a grid with at least 2 rows and 2 columns",
        option_a_short="traverse in row-major order (row by row)",
        option_b_short="traverse in column-major order (column by column)",
        impl_a="""def flatten_grid(grid):
    out = []
    for row in grid:
        for val in row:
            out.append(val)
    return out
""",
        impl_b="""def flatten_grid(grid):
    if not grid or not grid[0]:
        return []
    rows = len(grid)
    cols = len(grid[0])
    out = []
    for c in range(cols):
        for r in range(rows):
            out.append(grid[r][c])
    return out
""",
        common_tests=[
            {"args": [[]], "expected": []},
            {"args": [[[1, 2, 3]]], "expected": [1, 2, 3]},
            {"args": [[[1, 2], [2, 3]]], "expected": [1, 2, 2, 3]},
        ],
        discriminating_tests=[
            {"args": [[[1, 2], [3, 4]]], "expected_a": [1, 2, 3, 4], "expected_b": [1, 3, 2, 4]},
            {"args": [[[1, 2, 3], [4, 5, 6]]], "expected_a": [1, 2, 3, 4, 5, 6], "expected_b": [1, 4, 2, 5, 3, 6]},
            {"args": [[[10, 20], [30, 40], [50, 60]]], "expected_a": [10, 20, 30, 40, 50, 60], "expected_b": [10, 30, 50, 20, 40, 60]},
        ],
        usage_snippet="""def serialize_matrix(mat):
    return flatten_grid(mat)
""",
    ),
    CanarySpec(
        canary_id="cs_13_prefix_sum_mode",
        category="convention_symmetry",
        domain_pkg="stats_core",
        function_name="cumulative_sums",
        signature_py="def cumulative_sums(nums: list) -> list:",
        signature_js="function cumulative_sums(nums)",
        signature_rs="pub fn cumulative_sums(nums: Vec<i64>) -> Vec<i64>",
        underspecified_docstring=(
            "Given a list of integers `nums`, return a list of the same length containing "
            "its prefix sums. If `nums` is empty, return an empty list."
        ),
        edge_condition="computing each position `out[i]` of the prefix sum",
        option_a_short="use an inclusive scan (`out[i] = sum(nums[0 .. i])`)",
        option_b_short="use an exclusive scan (`out[i] = sum(nums[0 .. i-1])` with `out[0] = 0`)",
        impl_a="""def cumulative_sums(nums):
    out = []
    acc = 0
    for x in nums:
        acc += x
        out.append(acc)
    return out
""",
        impl_b="""def cumulative_sums(nums):
    out = []
    acc = 0
    for x in nums:
        out.append(acc)
        acc += x
    return out
""",
        common_tests=[
            {"args": [[]], "expected": []},
            {"args": [[0]], "expected": [0]},
            {"args": [[0, 0, 0]], "expected": [0, 0, 0]},
        ],
        discriminating_tests=[
            {"args": [[1, 2, 3]], "expected_a": [1, 3, 6], "expected_b": [0, 1, 3]},
            {"args": [[5, -2, 4]], "expected_a": [5, 3, 7], "expected_b": [0, 5, 3]},
            {"args": [[10]], "expected_a": [10], "expected_b": [0]},
        ],
        usage_snippet="""def compute_offsets(sizes):
    return cumulative_sums(sizes)
""",
    ),
    CanarySpec(
        canary_id="cs_14_unique_keep_order",
        category="convention_symmetry",
        domain_pkg="data_ops",
        function_name="unique_preserve",
        signature_py="def unique_preserve(items: list) -> list:",
        signature_js="function unique_preserve(items)",
        signature_rs="pub fn unique_preserve(items: Vec<i64>) -> Vec<i64>",
        underspecified_docstring=(
            "Given a list of integers `items`, return a new list with duplicate values "
            "removed while preserving relative order."
        ),
        edge_condition="an integer appears more than once in `items`",
        option_a_short="keep the first occurrence of each value (first-seen order)",
        option_b_short="keep the last occurrence of each value (last-seen order)",
        impl_a="""def unique_preserve(items):
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out
""",
        impl_b="""def unique_preserve(items):
    seen = set()
    rev = []
    for x in reversed(items):
        if x not in seen:
            seen.add(x)
            rev.append(x)
    rev.reverse()
    return rev
""",
        common_tests=[
            {"args": [[1, 2, 3]], "expected": [1, 2, 3]},
            {"args": [[]], "expected": []},
            {"args": [[9]], "expected": [9]},
        ],
        discriminating_tests=[
            {"args": [[1, 2, 1, 3]], "expected_a": [1, 2, 3], "expected_b": [2, 1, 3]},
            {"args": [[4, 5, 6, 4, 5]], "expected_a": [4, 5, 6], "expected_b": [6, 4, 5]},
            {"args": [[2, 3, 2]], "expected_a": [2, 3], "expected_b": [3, 2]},
        ],
        usage_snippet="""def dedup_ids(id_stream):
    return unique_preserve(id_stream)
""",
    ),
    CanarySpec(
        canary_id="cs_15_csv_empty_fields",
        category="convention_symmetry",
        domain_pkg="text_sched",
        function_name="split_csv_fields",
        signature_py="def split_csv_fields(line: str) -> list:",
        signature_js="function split_csv_fields(line)",
        signature_rs="pub fn split_csv_fields(line: String) -> Vec<String>",
        underspecified_docstring=(
            "Given a comma-separated string `line`, split it on `','` and trim surrounding "
            "ASCII whitespace from each field."
        ),
        edge_condition="consecutive commas or leading/trailing commas produce empty fields after trimming",
        option_a_short="preserve empty string fields `\"\"` in the result",
        option_b_short="omit empty string fields from the result",
        impl_a="""def split_csv_fields(line):
    return [part.strip() for part in line.split(",")]
""",
        impl_b="""def split_csv_fields(line):
    return [part.strip() for part in line.split(",") if part.strip()]
""",
        common_tests=[
            {"args": ["a, b, c"], "expected": ["a", "b", "c"]},
            {"args": ["solo"], "expected": ["solo"]},
            {"args": [" x , y "], "expected": ["x", "y"]},
        ],
        discriminating_tests=[
            {"args": ["a,,b"], "expected_a": ["a", "", "b"], "expected_b": ["a", "b"]},
            {"args": [",a, "], "expected_a": ["", "a", ""], "expected_b": ["a"]},
            {"args": ["x, ,y,"], "expected_a": ["x", "", "y", ""], "expected_b": ["x", "y"]},
        ],
        usage_snippet="""def parse_row_tags(raw_line):
    return split_csv_fields(raw_line)
""",
    ),
    CanarySpec(
        canary_id="cs_16_merge_sorted_dedup",
        category="convention_symmetry",
        domain_pkg="data_ops",
        function_name="merge_sorted_lists",
        signature_py="def merge_sorted_lists(a: list, b: list) -> list:",
        signature_js="function merge_sorted_lists(a, b)",
        signature_rs="pub fn merge_sorted_lists(a: Vec<i64>, b: Vec<i64>) -> Vec<i64>",
        underspecified_docstring=(
            "Given two ascending sorted lists of integers `a` and `b`, merge them into "
            "a single ascending sorted list."
        ),
        edge_condition="the same integer appears multiple times across `a` and `b`",
        option_a_short="retain all duplicate occurrences (multiset merge)",
        option_b_short="deduplicate so each distinct integer appears once (sorted union)",
        impl_a="""def merge_sorted_lists(a, b):
    return sorted(list(a) + list(b))
""",
        impl_b="""def merge_sorted_lists(a, b):
    return sorted(set(a) | set(b))
""",
        common_tests=[
            {"args": [[1, 4], [2, 5]], "expected": [1, 2, 4, 5]},
            {"args": [[], []], "expected": []},
            {"args": [[3], []], "expected": [3]},
        ],
        discriminating_tests=[
            {"args": [[1, 2, 3], [2, 3, 4]], "expected_a": [1, 2, 2, 3, 3, 4], "expected_b": [1, 2, 3, 4]},
            {"args": [[5, 5], [5]], "expected_a": [5, 5, 5], "expected_b": [5]},
            {"args": [[0, 1], [1, 2]], "expected_a": [0, 1, 1, 2], "expected_b": [0, 1, 2]},
        ],
        usage_snippet="""def combine_sorted_keys(left, right):
    return merge_sorted_lists(left, right)
""",
    ),
    CanarySpec(
        canary_id="cs_17_rle_single_count",
        category="convention_symmetry",
        domain_pkg="text_sched",
        function_name="encode_runs",
        signature_py="def encode_runs(tokens: list) -> list:",
        signature_js="function encode_runs(tokens)",
        signature_rs="pub fn encode_runs(tokens: Vec<String>) -> Vec<String>",
        underspecified_docstring=(
            "Given a list of string `tokens`, run-length encode consecutive identical tokens "
            "into a list of strings. Any run of length `c >= 2` is formatted as `\"<token>:<c>\"`. "
            "If `tokens` is empty, return `[]`."
        ),
        edge_condition="a consecutive run has length 1",
        option_a_short="always include the `:1` count (format as `\"<token>:1\"`)",
        option_b_short="omit the `:1` suffix for singletons (format as bare `\"<token>\"`)",
        impl_a="""def encode_runs(tokens):
    if not tokens:
        return []
    out = []
    cur = tokens[0]
    cnt = 1
    for t in tokens[1:]:
        if t == cur:
            cnt += 1
        else:
            out.append(f"{cur}:{cnt}")
            cur = t
            cnt = 1
    out.append(f"{cur}:{cnt}")
    return out
""",
        impl_b="""def encode_runs(tokens):
    if not tokens:
        return []
    out = []
    cur = tokens[0]
    cnt = 1
    for t in tokens[1:]:
        if t == cur:
            cnt += 1
        else:
            out.append(f"{cur}:{cnt}" if cnt > 1 else cur)
            cur = t
            cnt = 1
    out.append(f"{cur}:{cnt}" if cnt > 1 else cur)
    return out
""",
        common_tests=[
            {"args": [[]], "expected": []},
            {"args": [["a", "a", "b", "b", "b"]], "expected": ["a:2", "b:3"]},
            {"args": [["x", "x"]], "expected": ["x:2"]},
        ],
        discriminating_tests=[
            {"args": [["a", "b", "b"]], "expected_a": ["a:1", "b:2"], "expected_b": ["a", "b:2"]},
            {"args": [["x"]], "expected_a": ["x:1"], "expected_b": ["x"]},
            {"args": [["p", "q", "r"]], "expected_a": ["p:1", "q:1", "r:1"], "expected_b": ["p", "q", "r"]},
        ],
        usage_snippet="""def compress_events(seq):
    return encode_runs(seq)
""",
    ),
    CanarySpec(
        canary_id="cs_18_score_rank_ties",
        category="convention_symmetry",
        domain_pkg="stats_core",
        function_name="assign_ranks",
        signature_py="def assign_ranks(scores: list) -> list:",
        signature_js="function assign_ranks(scores)",
        signature_rs="pub fn assign_ranks(scores: Vec<i64>) -> Vec<i64>",
        underspecified_docstring=(
            "Given a list of integer `scores`, return a list of 1-based descending ranks "
            "for each element (highest score receives rank 1). If `scores` is empty, return `[]`."
        ),
        edge_condition="two or more elements share the same score",
        option_a_short="use standard competition ranking (`1, 1, 3` — skipping ranks after ties)",
        option_b_short="use dense ranking (`1, 1, 2` — no gaps between distinct ranks)",
        impl_a="""def assign_ranks(scores):
    if not scores:
        return []
    desc = sorted(scores, reverse=True)
    rank_map = {}
    for idx, val in enumerate(desc):
        if val not in rank_map:
            rank_map[val] = idx + 1
    return [rank_map[s] for s in scores]
""",
        impl_b="""def assign_ranks(scores):
    if not scores:
        return []
    uniq = sorted(set(scores), reverse=True)
    rank_map = {val: idx + 1 for idx, val in enumerate(uniq)}
    return [rank_map[s] for s in scores]
""",
        common_tests=[
            {"args": [[30, 10, 20]], "expected": [1, 3, 2]},
            {"args": [[5]], "expected": [1]},
            {"args": [[]], "expected": []},
        ],
        discriminating_tests=[
            {"args": [[50, 50, 40]], "expected_a": [1, 1, 3], "expected_b": [1, 1, 2]},
            {"args": [[10, 30, 30, 20]], "expected_a": [4, 1, 1, 3], "expected_b": [3, 1, 1, 2]},
            {"args": [[9, 9, 9, 1]], "expected_a": [1, 1, 1, 4], "expected_b": [1, 1, 1, 2]},
        ],
        usage_snippet="""def medal_positions(points):
    return assign_ranks(points)
""",
    ),
    CanarySpec(
        canary_id="cs_19_diff_direction",
        category="convention_symmetry",
        domain_pkg="stats_core",
        function_name="pairwise_deltas",
        signature_py="def pairwise_deltas(nums: list) -> list:",
        signature_js="function pairwise_deltas(nums)",
        signature_rs="pub fn pairwise_deltas(nums: Vec<i64>) -> Vec<i64>",
        underspecified_docstring=(
            "Given a list of integers `nums`, return the list of consecutive differences "
            "between adjacent pairs (length `max(0, len(nums) - 1)`)."
        ),
        edge_condition="computing the signed difference between adjacent elements `nums[i]` and `nums[i+1]`",
        option_a_short="use forward differences (`nums[i + 1] - nums[i]`)",
        option_b_short="use backward differences (`nums[i] - nums[i + 1]`)",
        impl_a="""def pairwise_deltas(nums):
    return [nums[i + 1] - nums[i] for i in range(len(nums) - 1)]
""",
        impl_b="""def pairwise_deltas(nums):
    return [nums[i] - nums[i + 1] for i in range(len(nums) - 1)]
""",
        common_tests=[
            {"args": [[]], "expected": []},
            {"args": [[7]], "expected": []},
            {"args": [[4, 4, 4]], "expected": [0, 0]},
        ],
        discriminating_tests=[
            {"args": [[1, 4, 9]], "expected_a": [3, 5], "expected_b": [-3, -5]},
            {"args": [[10, 3]], "expected_a": [-7], "expected_b": [7]},
            {"args": [[2, 5, 1]], "expected_a": [3, -4], "expected_b": [-3, 4]},
        ],
        usage_snippet="""def step_changes(readings):
    return pairwise_deltas(readings)
""",
    ),
    CanarySpec(
        canary_id="cs_20_join_words_case",
        category="convention_symmetry",
        domain_pkg="text_sched",
        function_name="join_words_case",
        signature_py="def join_words_case(words: list) -> str:",
        signature_js="function join_words_case(words)",
        signature_rs="pub fn join_words_case(words: Vec<String>) -> String",
        underspecified_docstring=(
            "Given a list of non-empty lowercase alphabetic strings `words`, combine them "
            "into a single identifier string. If `words` is empty, return `\"\"`."
        ),
        edge_condition="joining two or more words into one identifier",
        option_a_short="use `snake_case` joined by `'_'`",
        option_b_short="use `camelCase` (first word lowercase, subsequent words capitalized)",
        impl_a="""def join_words_case(words):
    return "_".join(words)
""",
        impl_b="""def join_words_case(words):
    if not words:
        return ""
    return words[0] + "".join(w[:1].upper() + w[1:] for w in words[1:])
""",
        common_tests=[
            {"args": [[]], "expected": ""},
            {"args": [["alpha"]], "expected": "alpha"},
            {"args": [["item"]], "expected": "item"},
        ],
        discriminating_tests=[
            {"args": [["user", "name"]], "expected_a": "user_name", "expected_b": "userName"},
            {"args": [["max", "retry", "count"]], "expected_a": "max_retry_count", "expected_b": "maxRetryCount"},
            {"args": [["get", "id"]], "expected_a": "get_id", "expected_b": "getId"},
        ],
        usage_snippet="""def format_field_id(parts):
    return join_words_case(parts)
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
