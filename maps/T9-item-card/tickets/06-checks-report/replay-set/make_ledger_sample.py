#!/usr/bin/env python3
"""ledger-sample.jsonl for T2's post-check: ~15-20 items per group, expected sha256 = the item table's content_sha256 (built from the draft/v2-era reads, NOT recomputed on the candidate). seed 910100."""
import glob, json, os, random, sys
import pyarrow.parquet as pq
R = "/nas/nas6/users/wzc/datasets/training-items-v1/"; N3 = "/nas/nas3/users/wzc/datasets/training-items-v1/"
sys.path.insert(0, "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/03-build-a-text"); import build_a as B
rng = random.Random(910100); out = []
def rows_from(files, cols, n, pred=None):
    got = []; files = list(files); rng.shuffle(files); tabs = {}
    for _ in range(4000):
        f = rng.choice(files)
        if f not in tabs: tabs[f] = pq.read_table(f, columns=cols)
        t = tabs[f]
        if t.num_rows == 0: continue
        i = rng.randrange(t.num_rows); r = {c: t[c][i].as_py() for c in cols}
        if (pred is None or pred(r)) and all(r2[1].get(cols[0]) != r.get(cols[0]) or r2[1] != r for _, r2 in [(f, (f, g)) for f, g in got]) and (f, r) not in got:
            got.append((f, r))
        if len(got) >= n: break
    return got
for ds in ["pubmed", "biorxiv-abstracts-api-partial", "biorxiv-europe-pmc", "pes2o-v3", "pmc-common-pile", "finefineweb", "fineweb-edu-sample-10bt", "moltextnet", "source-ccf889fe6089", "uspto-rxn-interleaved"]:
    cols = ["l1_record_id", "content_sha256", "n_chunks", "chunk_idx", "span_start", "span_end", "item_id"]
    for f, r in rows_from(glob.glob("%sa-20261111-r1/items/%s/*.parquet" % (R, ds)), cols, 15, lambda r: r["n_chunks"] == 1):
        out.append(dict(dataset=ds, record_id=r["l1_record_id"], sha256=r["content_sha256"], columns=B.CFG[ds][0], field="composed_text", span=[r["span_start"], r["span_end"]], item_id=r["item_id"], hash_of="A_text_item"))
for f, r in rows_from(glob.glob(R + "t9-09-pmc-oa-20261111/items/*.parquet"), ["l1_record_id", "content_sha256", "n_chunks", "span_start", "span_end", "item_id"], 20, lambda r: r["n_chunks"] == 1):
    out.append(dict(dataset="pmc-oa-xml-txt-partial", record_id=r["l1_record_id"], sha256=r["content_sha256"], columns=["text"], field="composed_text", span=[r["span_start"], r["span_end"]], item_id=r["item_id"], hash_of="A_text_item"))
for f, r in rows_from(glob.glob(N3 + "prot-pack-s20261111/items/B/prot-pack-v1/*.parquet"), ["l1_dataset", "l1_key", "l1_ordinal", "content_sha256", "item_id"], 20):
    out.append(dict(dataset=r["l1_dataset"], record_id="%s:%012d" % (r["l1_key"], r["l1_ordinal"]), sha256=r["content_sha256"], item_id=r["item_id"], hash_of="rendered_item_body"))
import sys as _s
for f, r in rows_from(glob.glob(N3 + "t9-05-cpd-20261111/items/build3/u*.parquet"), ["l1_unit_id", "l1_unit_row", "content_sha256", "item_id"], 20):
    out.append(dict(dataset="pubchem-2d-sdf", record_id=None, unit_id=r["l1_unit_id"], unit_row=r["l1_unit_row"], sha256=r["content_sha256"], item_id=r["item_id"], hash_of="rendered_item_body", note="record_id = the record at unit_row of the unit's index.parquet"))
for f, r in rows_from(glob.glob(R + "struct-pack-s20261111/items/B/struct-pack-v1/*.parquet"), ["l1_record_id", "content_sha256", "item_id"], 20):
    out.append(dict(dataset="wwpdb-mmcif", record_id=r["l1_record_id"], sha256=r["content_sha256"], item_id=r["item_id"], hash_of="rendered_item_body"))
for f, r in rows_from(glob.glob(R + "t9-09-zinc20-20261111/items/t*/p*.parquet"), ["l1_unit_row", "content_sha256", "zinc_id"], 20):
    out.append(dict(dataset="zinc20-2d", record_id=None, tranche=f.split("/")[-2], unit_row=r["l1_unit_row"], sha256=r["content_sha256"].hex() if isinstance(r["content_sha256"], (bytes, bytearray)) else r["content_sha256"], item_id="zinc:%s" % r["zinc_id"], hash_of="rendered_item_body", note="record_id = '<txt_key of the tranche>:v2:<unit_row:012d>' (tranche table in 09-build-long-tail/code/zinclib.py)"))
for f, r in rows_from(glob.glob(R + "t9-07-gene-rna-20261111/items-main/B/rna-pack-v1/*.parquet"), ["l1_key", "l1_ordinal", "content_sha256", "item_id"], 20):
    out.append(dict(dataset="nas4-supplemental", record_id="%s:%012d" % (r["l1_key"], r["l1_ordinal"]), sha256=r["content_sha256"], item_id=r["item_id"], hash_of="rendered_item_body"))
with open("ledger-sample.jsonl", "w") as fh:
    for o in out: fh.write(json.dumps(o) + "\n")
print(len(out))
