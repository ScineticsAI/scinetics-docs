#!/usr/bin/env python3
"""Reviewer reclassification (2026-11-12): pubmed -> INTERNAL_RESEARCH_USER_APPROVED; pes2o records without oa_license -> INTERNAL_RESEARCH_USER_APPROVED.
Rewrites only files created by a_retag.py run 1 (license_retag/by_item/pes2o-v3, license_retag/stats/{pubmed,pes2o-v3})."""
import glob, json, os, sys, multiprocessing as mp
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
OUT = sys.argv[1]; CLEAN, RES = "CLEAN_ALLOW", "INTERNAL_RESEARCH_USER_APPROVED"
def at(p, t):
    pq.write_table(t, p + ".t", compression="zstd"); os.replace(p + ".t", p)
def fix_pes(f):
    key = os.path.basename(f)[:-8]
    t = pq.read_table(f); b = t["license_basis"].to_numpy(zero_copy_only=False)
    m = np.array([x.startswith("dataset card (odc-by)") for x in b])
    if m.any():
        tag = np.array(t["tag_class"].to_pylist(), dtype=object); tag[m] = RES
        st = np.array(t["license_string"].to_pylist(), dtype=object); st[m] = "unverified"
        bs = np.array(b, dtype=object); bs[m] = "no oa_license in record (dataset card says odc-by)"
        t = pa.table({"item_id": t["item_id"], "tag_class": pa.array(tag.tolist()), "license_string": pa.array(st.tolist()), "license_basis": pa.array(bs.tolist())})
        at(f, t)
    sp = f"{OUT}/license_retag/stats/pes2o-v3/{key}.json"; s = json.load(open(sp))
    it = pq.read_table(f"{OUT}/items/pes2o-v3/{key}.parquet", columns=["n_chars"]); n = it["n_chars"].to_numpy().astype(np.int64)
    tg = np.array(t["tag_class"].to_pylist())
    for k in (CLEAN, RES): s["tag_items"][k] = int((tg == k).sum()); s["tag_chars"][k] = int(n[tg == k].sum())
    json.dump(s, open(sp + ".t", "w")); os.replace(sp + ".t", sp)
def fix_pub(sp):
    s = json.load(open(sp)); s["tag_items"] = {CLEAN: 0, RES: s["items"]}; s["tag_chars"] = {CLEAN: 0, RES: s["chars"]}
    json.dump(s, open(sp + ".t", "w")); os.replace(sp + ".t", sp)
if __name__ == "__main__":
    with mp.Pool(int(float(os.environ.get("RESOURCE_CPU_CORES", 8)))) as p:
        p.map(fix_pes, sorted(glob.glob(f"{OUT}/license_retag/by_item/pes2o-v3/*.parquet")), chunksize=2)
        p.map(fix_pub, sorted(glob.glob(f"{OUT}/license_retag/stats/pubmed/*.json")), chunksize=8)
    print("fixed")
