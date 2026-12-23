"""High-level workflows calling core_compat.module."""

from module import select_eviction_key, paginate_items, hash_bucket, sort_by_flag, split_csv_fields

def evict_one_slot(cache_table):
    victim = select_eviction_key(cache_table)
    return victim


def fetch_catalog_page(products, page_num):
    return paginate_items(products, page_num, 10)


def route_shard(user_hash, shard_count):
    return hash_bucket(user_hash, shard_count)


def order_feature_flags(flag_rows):
    return sort_by_flag(flag_rows)


def parse_header_row(raw_line):
    return split_csv_fields(raw_line, ",")


