"""High-level workflows calling fin_alloc.module."""

from module import allocate_budget, compute_percentile, exponential_moving_average, round_currency_cents, integer_midpoint, merge_configs

def plan_department_grants(requests, pool_size):
    plan = allocate_budget(requests, pool_size)
    return sum(plan.values()), plan


def latency_summary(samples):
    return compute_percentile(samples, 95)


def smooth_price_feed(prices):
    return exponential_moving_average(prices, 0.25)


def settle_invoice_lines(millicents_list):
    return [round_currency_cents(m) for m in millicents_list]


def bisect_index(lo, hi):
    return integer_midpoint(lo, hi)


def resolve_env_settings(base_cfg, extra_cfg):
    return merge_configs(base_cfg, extra_cfg)


