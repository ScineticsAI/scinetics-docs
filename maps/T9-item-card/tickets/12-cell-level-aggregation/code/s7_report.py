#!/usr/bin/env python3
"""T9-12 stage 7: counts report of the final item tables: items, bytes, exact tokens (Qwen3.5 tokenizer.json, every body), splits, facets, summarised L1 records and stored bytes, ratios.
usage: s7_report.py OUT [TAG]"""
import os, sys, json, glob, collections, time
import pyarrow.parquet as pq
from tokenizers import Tokenizer
OUT = sys.argv[1]; TAG = sys.argv[2] if len(sys.argv) > 2 else "counts"
TOK = Tokenizer.from_file("/nas/nas8/users/wzc/models/Qwen3.5-27B-h100-replica-20261023/tokenizer.json")
res = {}; t0 = time.time()
cov = json.load(open(f"{OUT}/coverage/coverage-v3.summary.json")) if os.path.exists(f"{OUT}/coverage/coverage-v2.summary.json") else None
for part in ("exp", "gene", "run"):
    p = f"{OUT}/items/{part}/items.parquet"
    t = pq.read_table(p).to_pydict(); n = len(t["item_id"]); bodies = t["body"]
    pat = f"{OUT}/items/{part}/patch_isolation_hold.parquet"
    toks = 0
    for i in range(0, n, 2000): toks += sum(len(e.ids) for e in TOK.encode_batch(bodies[i:i + 2000]))
    f = pq.read_table(f"{OUT}/items/{part}/facets.parquet", columns=["facet_kind", "n_records_summarised", "shown_ordinals_json"]).to_pydict()
    shown = sum(len(json.loads(x)) for x in f["shown_ordinals_json"])
    kinds = collections.Counter(f["facet_kind"])
    res[part] = dict(items=n, chars=sum(t["n_chars"]), utf8_bytes=sum(t["n_bytes"]), tokens_exact=toks, tokens_per_byte=toks / sum(t["n_bytes"]), splits=dict(collections.Counter(t["split"])),
                     facets=len(f["facet_kind"]), facets_by_kind=dict(kinds), items_truncated=sum(1 for x in t["facets_truncated"] if x), sum_records_summarised_over_items=sum(t["n_records_summarised"]),
                     max_chars=max(t["n_chars"]), min_chars=min(t["n_chars"]), shown_ordinals_total=shown, item_table_bytes=os.path.getsize(p), facet_table_bytes=os.path.getsize(f"{OUT}/items/{part}/facets.parquet"),
                     patch_rows=pq.ParquetFile(pat).metadata.num_rows if os.path.exists(pat) else 0)
if cov: res["coverage"] = {k: cov[k] for k in ("catalog_total", "ledger_total", "difference", "cited_records", "cited_share", "stored_bytes_total", "cited_stored_bytes", "cited_bytes_share")}
tb = sum(r["utf8_bytes"] for r in res.values() if isinstance(r, dict) and "utf8_bytes" in r)
res["totals"] = dict(items=sum(r["items"] for k, r in res.items() if k in ("exp", "gene", "run")), body_bytes=tb, tokens_exact=sum(r["tokens_exact"] for k, r in res.items() if k in ("exp", "gene", "run")),
                     body_bytes_over_cited_stored_bytes=(tb / cov["cited_stored_bytes"]) if cov else None, secs=round(time.time() - t0, 1))
os.makedirs(f"{OUT}/checks", exist_ok=True); json.dump(res, open(f"{OUT}/checks/{TAG}.json", "w"), indent=1, sort_keys=True); print(json.dumps(res, indent=1)[:3500])
