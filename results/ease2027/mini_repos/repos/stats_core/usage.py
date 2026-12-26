"""High-level workflows calling stats_core.module."""

from module import find_mode, argmax_index, closest_to_zero, top_scoring_group, k_nearest_numbers, count_above_threshold, sanitize_scores, is_increasing, window_sums, safe_percent, count_local_peaks, div_neg_int, norm_remainder, cumulative_sums, assign_ranks, pairwise_deltas

def dominant_status_code(codes):
    return find_mode(codes)


def locate_peak_load(samples):
    return argmax_index(samples)


def smallest_drift(deltas):
    return closest_to_zero(deltas)


def winning_squad(score_events):
    return top_scoring_group(score_events)


def nearest_thresholds(grid, val, count=2):
    return k_nearest_numbers(grid, val, count)


def count_alerts(latencies, sla):
    return count_above_threshold(latencies, sla)


def normalize_grades(raw_scores):
    return sanitize_scores(raw_scores, 0, 100)


def validate_timestamps(ts_list):
    return is_increasing(ts_list)


def rolling_totals(counts, span=3):
    return window_sums(counts, span)


def completion_pct(done, total):
    return safe_percent(done, total)


def detect_spikes(series):
    return count_local_peaks(series)


def bucket_offset(pos, width):
    return div_neg_int(pos, width)


def ring_slot(idx, size):
    return norm_remainder(idx, size)


def compute_offsets(sizes):
    return cumulative_sums(sizes)


def medal_positions(points):
    return assign_ranks(points)


def step_changes(readings):
    return pairwise_deltas(readings)


