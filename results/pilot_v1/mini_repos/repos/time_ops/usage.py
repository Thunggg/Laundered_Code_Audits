"""High-level workflows calling time_ops.module."""

from module import merge_labeled_intervals, filter_events_in_window, allow_request, compute_backoff_schedule

def consolidate_maintenance_windows(windows):
    merged = merge_labeled_intervals(windows)
    return len(merged), merged


def slice_telemetry(records, t0, t1):
    return filter_events_in_window(records, t0, t1)


def check_api_quota(history, current_ts):
    return allow_request(history, current_ts, 60, 5)


def rpc_retry_delays(num_retries):
    return compute_backoff_schedule(100, 5000, num_retries)


