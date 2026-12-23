"""High-level workflows calling time_ops.module."""

from module import merge_labeled_intervals, filter_events_in_window, allow_request, split_into_k_parts, group_by_flag

def consolidate_maintenance_windows(windows):
    return merge_labeled_intervals(windows)


def slice_telemetry(records, t0, t1):
    return filter_events_in_window(records, t0, t1)


def check_api_quota(history, current_ts):
    return allow_request(history, current_ts, 60, 5)


def shard_job_ids(job_ids, num_workers):
    return split_into_k_parts(job_ids, num_workers)


def order_feature_flags(flag_rows):
    return group_by_flag(flag_rows)


