"""High-level workflows calling core_compat.module."""

from module import select_eviction_key, dedup_pairs, paginate_items, find_insert_index, rotate_elements, pad_sequence

def evict_one_slot(cache_table):
    return select_eviction_key(cache_table)


def compact_event_stream(records):
    return dedup_pairs(records)


def fetch_catalog_page(item_ids, page_num):
    return paginate_items(item_ids, page_num, 10)


def locate_sorted_slot(sorted_keys, new_key):
    return find_insert_index(sorted_keys, new_key)


def shift_round_robin(workers, offset):
    return rotate_elements(workers, offset)


def align_batch_row(row, width):
    return pad_sequence(row, width, 0)


