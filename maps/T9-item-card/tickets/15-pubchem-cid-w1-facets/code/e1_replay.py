#!/usr/bin/env python3
"""E1: replay of sampled items from the L1 records named in the facet rows (a second read path: record_id lookup in the L1 parts, not the side tables).
Sample: items of the dumped bodies (hash 1/20000), seed 20261113, N. Checks per item: for every rendered facet of kind pc_title / pc_date / pc_synonym / np the fragment rebuilt from the L1 record equals fragment_sha256;
for items whose rendered kinds are only pc_* the whole appended text equals the body tail byte for byte. Writes results/e1_replay.json"""
import os, sys, json, glob, random, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import *
import cpdlib_v4 as V, duckdb, pyarrow.parquet as pq
N = int(os.environ.get("N", 400)); random.seed(20261113)
bod = {}
for f in glob.glob(f"{OUT}/bodies/final/*.parquet"):
    t = pq.read_table(f)
    for i, b in zip(t["item_id"].to_pylist(), t["body"].to_pylist()): bod[i] = b
ids = sorted(bod); random.shuffle(ids); ids = sorted(ids[:N])
con = duckdb.connect(); con.execute("set threads=16")
con.execute("create table s as select * from (select unnest(?) item_id)", [ids])
fa = con.execute(f"select f.* from read_parquet('{OUT}/facets/final/u*.parquet') f join s using (item_id) where f.state='rendered' order by f.item_id, f.facet_idx").fetchall()
cols = [d[0] for d in con.description]; fa = [dict(zip(cols, r)) for r in fa]
rid = {r["l1_record_id"] for r in fa if r["facet_kind"] in ("pc_title", "pc_date", "pc_synonym", "np")}
recs = {}
for kind, globs in (("pc", [pc_glob("title"), pc_glob("date"), pc_glob("synonym")]), ("np", [W1L1 + "/20261103-night/input-061c6211c4f907af0463/records/part-*.parquet"])):
    for g in globs:
        for r in con.execute(f"select record_id, payload from read_parquet('{g}') where record_id in (select unnest(?))", [sorted(rid)]).fetchall(): recs[r[0]] = r[1]
ok = bad = skipped = 0; bad_list = []; per = {}
def sha(s): return hashlib.sha256(s.encode()).hexdigest()
byitem = {}
for r in fa: byitem.setdefault(r["item_id"], []).append(r)
whole_ok = whole_bad = whole_n = 0
for item, rows in byitem.items():
    rebuilt = []; allpc = True
    for r in rows:
        k = r["facet_kind"]
        if k in ("pc_title", "pc_date", "pc_synonym"):
            p = recs.get(r["l1_record_id"])
            if p is None: skipped += 1; allpc = False; continue
            v = p["fields"]["value"]
            payload = {V.ORDER[0] if False else {"pc_title": "title", "pc_date": "date", "pc_synonym": "synonym"}[k]: v}
        elif k == "np":
            p = recs.get(r["l1_record_id"])
            if p is None: skipped += 1; allpc = False; continue
            f = p["fields"]
            payload = dict(identifier=f["identifier"], name=f["name"], annotation_level=f["annotation_level"], organisms=f["organisms"], collections=f["collections"], dois=f["dois"], cas=f["cas"],
                           chemical_super_class=f["chemical_super_class"], chemical_class=f["chemical_class"], chemical_sub_class=f["chemical_sub_class"], direct_parent=f["direct_parent_classification"],
                           np_pathway=f["np_classifier_pathway"], np_superclass=f["np_classifier_superclass"], np_class=f["np_classifier_class"], np_likeness=f["np_likeness"], contains_sugar=f["contains_sugar"])
            allpc = False
        else:
            allpc = False; continue
        fr = V.frag(k, payload); good = sha(fr) == r["fragment_sha256"]
        per.setdefault(k, [0, 0]); per[k][0 if good else 1] += 1
        ok += good; bad += (not good)
        if not good: bad_list.append((item, k, r["facet_key"]))
        rebuilt.append(dict(facet_kind=k, render_key=r["render_key"], facet_idx=r["facet_idx"], payload=payload))
    kinds = {r["facet_kind"] for r in rows}
    if kinds <= {"pc_title", "pc_date", "pc_synonym"} and len(rebuilt) == len(rows):
        whole_n += 1; tail = V.render_ext(rebuilt); b = bod[item]
        if b.endswith(tail): whole_ok += 1
        else: whole_bad += 1; bad_list.append((item, "whole_text", ""))
R = dict(sample_items=len(ids), seed=20261113, items_with_rendered_facets=len(byitem), fragments_checked_equal=ok, fragments_checked_different=bad, fragments_skipped_record_not_found=skipped,
         per_kind=per, whole_text_items=whole_n, whole_text_equal=whole_ok, whole_text_different=whole_bad, different_examples=bad_list[:10])
json.dump(R, open(HERE + "/../results/e1_replay.json", "w"), indent=1); print(json.dumps(R, indent=1))
