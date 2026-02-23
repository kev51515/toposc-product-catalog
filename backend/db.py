"""
Database utilities for the TopoSC product catalog.
Pure functions that take a `conn` argument – no Flask dependency.
"""
import sqlite3
import json
from collections import defaultdict


def row_to_product(row) -> dict:
    """Convert a sqlite3.Row to a plain dict, parsing JSON fields."""
    d = dict(row)
    d['specs']         = json.loads(d.pop('specs_json', '{}') or '{}')
    d['specs_zh']      = json.loads(d.pop('specs_zh_json', '{}') or '{}')
    d['features_zh']   = json.loads(d.get('features_zh') or '[]')
    d['specs_table_zh']= json.loads(d.get('specs_table_zh') or '{}')
    return d


def enrich_products(conn, products: list) -> list:
    """Attach tags and industry_tags to a list of product dicts (batch query)."""
    if not products:
        return products

    ids           = [p['id'] for p in products]
    placeholders  = ','.join('?' * len(ids))

    tags_map, tags_zh_map = defaultdict(list), defaultdict(list)
    for r in conn.execute(
        f'SELECT product_id, tag, tag_zh FROM product_tags WHERE product_id IN ({placeholders})',
        ids
    ).fetchall():
        tags_map[r['product_id']].append(r['tag'])
        tags_zh_map[r['product_id']].append(r['tag_zh'] or r['tag'])

    ind_map, ind_zh_map = defaultdict(list), defaultdict(list)
    for r in conn.execute(
        f'SELECT product_id, industry, industry_zh FROM product_industries WHERE product_id IN ({placeholders})',
        ids
    ).fetchall():
        ind_map[r['product_id']].append(r['industry'])
        ind_zh_map[r['product_id']].append(r['industry_zh'] or r['industry'])

    for p in products:
        p['tags']            = tags_map.get(p['id'], [])
        p['tags_zh']         = tags_zh_map.get(p['id'], [])
        p['industry_tags']   = ind_map.get(p['id'], [])
        p['industry_tags_zh']= ind_zh_map.get(p['id'], [])
    return products


def enrich_product(conn, product: dict) -> dict:
    return enrich_products(conn, [product])[0]
