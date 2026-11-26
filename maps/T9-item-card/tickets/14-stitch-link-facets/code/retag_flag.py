"""T9-14 addition: add the column in_strict_primary_subset (>= 1 pre-registered-rule pair: E1 chemical id + strict protein end) to the retag table, from side/item_class.parquet.
Rows, order and the other columns are unchanged. usage: retag_flag.py"""
import os, sys, duckdb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
d = C.OUT + "/patch/license_retag_t914"; c = duckdb.connect()
c.execute(f"COPY (SELECT r.item_id, r.tag_class, r.source_ids, i.in_primary_subset AS in_strict_primary_subset FROM read_parquet('{d}/retag.parquet') r JOIN read_parquet('{C.OUT}/side/item_class.parquet') i USING(item_id)) TO '{d}/retag.tmp.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)")
n0 = c.execute(f"SELECT count(*) FROM read_parquet('{d}/retag.parquet')").fetchone()[0]; n1 = c.execute(f"SELECT count(*), count(*) FILTER (WHERE in_strict_primary_subset) FROM read_parquet('{d}/retag.tmp.parquet')").fetchone()
assert n0 == n1[0], (n0, n1)
os.replace(d + "/retag.tmp.parquet", d + "/retag.parquet"); print(n0, n1)
