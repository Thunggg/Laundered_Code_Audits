"""High-level workflows calling fin_alloc.module."""

from module import find_nearest_value, discrete_median, compute_percentile, round_tenths_to_int

def snap_to_tier(tiers, requested):
    return find_nearest_value(tiers, requested)


def representative_latency(samples_ms):
    return discrete_median(samples_ms)


def latency_summary(samples):
    return compute_percentile(samples, 95)


def settle_invoice_units(tenths_list):
    return [round_tenths_to_int(m) for m in tenths_list]


