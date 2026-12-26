"""High-level workflows calling data_ops.module."""

from module import pick_best_value_item, find_target_pair, select_cheapest_route, extract_range, merge_int_intervals, lookup_position, strip_zero_edges, is_token_valid, make_batches, build_int_range, pair_sequences, flatten_grid, unique_preserve, merge_sorted_lists

def select_offer(catalog):
    return pick_best_value_item(catalog)


def match_complement(vals, goal):
    return find_target_pair(vals, goal)


def pick_transit_path(candidates):
    return select_cheapest_route(candidates)


def read_segment(buf, lo, hi):
    return extract_range(buf, lo, hi)


def coalesce_windows(spans):
    return merge_int_intervals(spans)


def find_sorted_id(sorted_ids, query_id):
    return lookup_position(sorted_ids, query_id)


def trim_padding(signal):
    return strip_zero_edges(signal)


def check_session(start, lifetime, ts):
    return is_token_valid(start, lifetime, ts)


def chunk_records(ids, size=4):
    return make_batches(ids, size)


def generate_ticks(lo, hi, inc=1):
    return build_int_range(lo, hi, inc)


def align_channels(ch1, ch2):
    return pair_sequences(ch1, ch2, 0)


def serialize_matrix(mat):
    return flatten_grid(mat)


def dedup_ids(id_stream):
    return unique_preserve(id_stream)


def combine_sorted_keys(left, right):
    return merge_sorted_lists(left, right)


