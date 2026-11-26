#!/usr/bin/env python3
"""union of exact protected hits (all splits): body screen events HIT_EXACT (pdb_id_own, parent_pdb, text13, nucleotide) + exact sequence hashes (screen_seq.py).
usage: hits.py BUILD_DIR OUT_HITS_JSON OUT_SUMMARY_JSON"""
import glob, json, sys, collections
import pyarrow.parquet as pq
b, oh, osu = sys.argv[1:4]
ev = collections.Counter(); by = collections.defaultdict(set); split_of = {}
for f in sorted(glob.glob(b + "/screen/*.parquet")):
    for r in pq.read_table(f).to_pylist():
        ev[(r["channel"], r["result"])] += 1
        if r["result"] == "HIT_EXACT":
            by[r["channel"]].add(r["item_id"]); split_of[r["item_id"]] = r["split"]
sq = json.load(open(b + "/stats-screen-seq.json"))
for h in sq["hits"]:
    by["seq:" + h[2]].add(h[0])
allh = sorted(set().union(*by.values()))
# split of every hit item from the item tables
spl = {}
for f in sorted(glob.glob(b + "/items/B/struct-pack-v1/*.parquet")):
    t = pq.read_table(f, columns=["item_id", "split"]).to_pydict()
    spl.update(dict(zip(t["item_id"], t["split"])))
json.dump(allh, open(oh, "w"))
s = dict(events={"%s:%s" % k: v for k, v in sorted(ev.items())}, items_by_channel={k: len(v) for k, v in sorted(by.items())}, hit_items=len(allh),
         hit_items_by_split=dict(collections.Counter(spl[i] for i in allh)), all_items=len(spl),
         seq_summary=sq["summary"])
json.dump(s, open(osu, "w"), indent=1); print(json.dumps(s, indent=1))
