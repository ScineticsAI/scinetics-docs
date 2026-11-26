#!/usr/bin/env python3
"""T9-10: token statistics of the sampled items of the v3 segment (n_tokens_text = v3 body, n_tokens_base = base body; tokenizer of T9-04: Qwen3.5, not the L4-bound one). usage: tokstats.py SUB OUT_JSON"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duckdb
import common as C
con = duckdb.connect(); con.execute("PRAGMA threads=8; PRAGMA memory_limit='64GB'")
q = con.execute("""SELECT l1_dataset, count(*) n, avg(n_tokens_text) v3, avg(n_tokens_base) base, avg(n_tokens_text - n_tokens_base) diff, stddev_samp(n_tokens_text - n_tokens_base) sd_diff,
                   avg(n_bytes) b3, avg(base_n_bytes) bb, avg(n_tokens_text::DOUBLE / n_bytes) tpb
                   FROM read_parquet('%s/%s/items/b*.parquet') WHERE n_tokens_text IS NOT NULL GROUP BY 1 ORDER BY 1""" % (C.OUT, sys.argv[1])).fetchall()
cols = ["dataset", "n", "v3_mean", "base_mean", "diff_mean", "diff_sd", "v3_bytes_mean", "base_bytes_mean", "tokens_per_byte_mean"]
res = [dict(zip(cols, r)) for r in q]
json.dump(res, open(sys.argv[2], "w"), indent=1); print(json.dumps(res, indent=1))
