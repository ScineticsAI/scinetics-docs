#!/usr/bin/env python3
"""additive body-less isolation hold: items whose patched body still names a protected PDB id (screen-v1 parent_pdb / own id exact), all splits.
writes BUILD/patch/hold/{isolation_hold.parquet,isolation_hold_ids.json,summary.json}; then re-derives exact hits over the FINAL bodies (v1 non-patch + patch non-held) from the stored screen events.
usage: make_hold.py BUILD"""
import glob, json, sys, collections, os
import pyarrow as pa, pyarrow.parquet as pq
b = sys.argv[1]
ev_p = [r for f in glob.glob(b + "/patch/screen/*.parquet") for r in pq.read_table(f).to_pylist()]
hold = sorted({r["item_id"] for r in ev_p if r["result"] == "HIT_EXACT"})
chan = collections.defaultdict(set)
for r in ev_p:
    if r["result"] == "HIT_EXACT": chan[r["channel"]].add(r["item_id"])
splits = {r["item_id"]: r["split"] for r in ev_p if r["result"] == "HIT_EXACT"}
os.makedirs(b + "/patch/hold", exist_ok=True)
pq.write_table(pa.Table.from_pylist([dict(item_id=i, split=splits[i], reason="isolation_hold", channels="parent_pdb,pdb_id_own") for i in hold]), b + "/patch/hold/isolation_hold.parquet", compression="zstd")
json.dump(hold, open(b + "/patch/hold/isolation_hold_ids.json", "w"))
H = set(hold)
patch_ids = set(json.load(open(b + "/hits.json")))
fin = collections.Counter(); fin_items = collections.defaultdict(set)
for r in ev_p:      # patch bodies of non-held items
    if r["item_id"] not in H and r["result"] == "HIT_EXACT": fin[("patch", r["channel"])] += 1
for f in glob.glob(b + "/screen/*.parquet"):   # v1 bodies of items that stay v1
    for r in pq.read_table(f).to_pylist():
        if r["result"] == "HIT_EXACT" and r["item_id"] not in patch_ids: fin[("v1_nonpatch", r["channel"])] += 1
s = dict(hold_items=len(hold), by_split=dict(collections.Counter(splits.values())), channels={k: len(v) for k, v in chan.items()},
         final_exact_hits_all_channels_text_and_pdb=dict((("%s:%s" % k), v) for k, v in fin.items()), final_exact_hit_total=sum(fin.values()),
         note="sequence-hash exact hits: final bodies have no seq lines in the patch (v2) and v1 non-patch items have 0 sequence hits by construction of hits.json (union)")
json.dump(s, open(b + "/patch/hold/summary.json", "w"), indent=1); print(json.dumps(s, indent=1))
