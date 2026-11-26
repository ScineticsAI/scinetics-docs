#!/usr/bin/env python3
"""T9-10: reconcile the ledger: per source group and rule, sum of record states against the catalog record count (difference must be 0). usage: ledger_summary.py OUT_JSON"""
import collections, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyarrow.parquet as pq
import common as C, extlib as X
su = pq.read_table(C.OUT + "/src_units.parquet").to_pylist()
STN = dict(X.STATE_NAME); STN[99] = "MISSING_OUTCOME"
grp = collections.defaultdict(lambda: dict(records=0, states=collections.Counter(), units=0, runs=0)); rule = collections.defaultdict(lambda: dict(records=0, states=collections.Counter(), units=0))
seen = set(); bad = []
for f in sorted(glob.glob(C.OUT + "/ledger-stats/*.json")):
    d = json.load(open(f)); u = su[d["src_id"]]; seen.add(d["src_id"])
    n = sum(d["counts"].values())
    if n != u["records"]: bad.append((d["src_id"], n, u["records"]))
    for key, tgt in (((u["group"],), grp), ((u["group"], u["rule"]), rule)):
        t = tgt[key if len(key) > 1 else key[0]]
        t["records"] += u["records"]; t["units"] += 1
        for k, v in d["counts"].items(): t["states"][STN[int(k)]] += v
        if len(key) == 1: t["runs"] += d["runs"]
res = dict(units_total=len(su), units_with_ledger=len(seen), units_with_count_mismatch=bad[:10], groups={}, rules={})
tot = 0; totsum = 0
for g, t in grp.items():
    s = sum(t["states"].values()); tot += t["records"]; totsum += s
    ref = t["states"].get("referenced", 0) + t["states"].get("lookup_referenced", 0)
    res["groups"][g] = dict(records=t["records"], sum_of_states=s, difference=t["records"] - s, referenced=ref, referenced_share=round(ref / t["records"], 6), units=t["units"], runs_total=t["runs"], states=dict(t["states"]))
for (g, r), t in rule.items():
    res["rules"]["%s/%s" % (g, r)] = dict(records=t["records"], sum_of_states=sum(t["states"].values()), states=dict(t["states"]))
res["total_records"] = tot; res["total_sum_of_states"] = totsum; res["difference"] = tot - totsum
json.dump(res, open(sys.argv[1], "w"), indent=1); print(json.dumps({k: v for k, v in res.items() if k not in ("rules",)}, indent=1)[:3500])
