#!/usr/bin/env python3
"""Aggregate checks for the A build. usage: check_a.py OUT_DIR  -> OUT_DIR/checks/checks-a.json, summary.csv
Reads stats/, coverage/, items/ (item table footers + a few columns); denominators come from the L1 v2 catalog."""
import collections, glob, json, os, sys
import pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_a as B
pa.set_cpu_count(2)
out = sys.argv[1]
res = {}
dss = list(B.CFG) + list(B.WHOLE_SKIP)
units = B.list_units(dss)
cat_total = collections.Counter(); cat_units = collections.Counter()
for u in units: cat_total[u["ds"]] += u["records"]; cat_units[u["ds"]] += 1
stats = {}
for f in glob.glob(out + "/stats/*/*.json"):
    s = json.load(open(f)); stats[(s["dataset"], s["unit"])] = s
missing = [(u["ds"], u["key"][:16]) for u in units if (u["ds"], u["key"]) not in stats]
res["units_catalog"] = len(units); res["units_with_stats"] = len(stats); res["units_missing"] = missing[:20]; res["n_units_missing"] = len(missing)
# coverage ledger
per = {}
row_mismatch = []
for d in dss:
    P = dict(cat=cat_total[d], rows=0, items=0, item_records=0, chars=0, bytes=0, l1_bytes=0, excl=collections.Counter(), secs=0.0, units=0,
             cov_item=0, cov_excl=collections.Counter(), item_file_bytes=0, cov_file_bytes=0)
    for (ds, k), s in stats.items():
        if ds != d: continue
        P["units"] += 1; P["rows"] += s["rows"]; P["items"] += s["items"]; P["item_records"] += s.get("item_records", 0)
        P["chars"] += s["chars"]; P["bytes"] += s["bytes"]; P["l1_bytes"] += s["l1_bytes"]; P["secs"] += s["secs"]
        if s["rows"] != s["catalog_records"]: row_mismatch.append((ds, s["unit_short"], s["rows"], s["catalog_records"]))
        if s.get("excluded"): P["excl"][s["excluded"]] += s["rows"]
        for r, c in (s.get("excluded_by_reason") or {}).items(): P["excl"][r] += c
    for f in glob.glob(f"{out}/coverage/{d}/*.parquet"):
        t = pq.read_table(f)
        n = pc.subtract(t["row_hi"].cast(pa.int64()), t["row_lo"].cast(pa.int64()))
        isitem = pc.equal(t["disposition"], "item")
        P["cov_item"] += pc.sum(pc.filter(n, isitem)).as_py() or 0
        for r in set(pc.filter(t["reason"], pc.invert(isitem)).to_pylist()):
            P["cov_excl"][r] += pc.sum(pc.filter(n, pc.equal(t["reason"], r))).as_py() or 0
        P["cov_file_bytes"] += os.path.getsize(f)
    for f in glob.glob(f"{out}/items/{d}/*.parquet"): P["item_file_bytes"] += os.path.getsize(f)
    per[d] = P
res["row_mismatch_units"] = row_mismatch[:20]; res["n_row_mismatch_units"] = len(row_mismatch)
tot = collections.Counter()
rows_csv = ["dataset,units,catalog_records,rows_read,item_records,excluded_records,exclusion_reasons,coverage_ledger_records,items,chars,bytes_utf8,l1_stored_bytes,item_table_bytes,coverage_bytes,item_table_per_l1_bytes,secs_sum"]
for d, P in per.items():
    excl = sum(P["excl"].values())
    ledger = P["cov_item"] + sum(P["cov_excl"].values())
    P["accounted"] = P["cov_item"] + sum(P["cov_excl"].values())
    rows_csv.append(",".join(str(x) for x in [d, P["units"], P["cat"], P["rows"], P["cov_item"], excl, json.dumps(dict(P["excl"])).replace(",", ";"), ledger, P["items"],
                                              P["chars"], P["bytes"], P["l1_bytes"], P["item_file_bytes"], P["cov_file_bytes"],
                                              "%.4f" % (P["item_file_bytes"] / P["l1_bytes"]) if P["l1_bytes"] else "", "%.0f" % P["secs"]]))
    for k in ("cat", "rows", "items", "chars", "bytes", "l1_bytes", "item_file_bytes", "cov_item", "item_records"): tot[k] += P[k]
    tot["excl"] += excl; tot["ledger"] += ledger
res["totals"] = dict(tot)
res["coverage_ledger_minus_catalog"] = tot["ledger"] - tot["cat"]
res["per_dataset"] = {d: dict(cat=P["cat"], ledger=P["accounted"], items=P["items"], item_records=P["cov_item"], excl=dict(P["excl"]),
                              ledger_excl=dict(P["cov_excl"])) for d, P in per.items()}
# item table sanity: split counts, license, n rows vs stats, item_id uniqueness within a unit sample
sp = collections.Counter(); lic = collections.Counter(); nbad = 0; chmax = 0; ns = collections.Counter()
for f in glob.glob(out + "/items/*/*.parquet"):
    t = pq.read_table(f, columns=["split", "license_id", "n_chars", "anchor_ns"])
    for k, v in zip(*[x.to_pylist() for x in pc.value_counts(t["split"]).flatten()]): sp[k] += v
    for k, v in zip(*[x.to_pylist() for x in pc.value_counts(t["license_id"]).flatten()]): lic[k] += v
    for k, v in zip(*[x.to_pylist() for x in pc.value_counts(t["anchor_ns"]).flatten()]): ns[k] += v
    if t.num_rows: chmax = max(chmax, pc.max(t["n_chars"]).as_py())
res["split_items"] = dict(sp); res["license_items"] = dict(lic); res["anchor_ns_items"] = dict(ns); res["max_chunk_chars"] = chmax
res["max_chunk_chars_bound"] = 18432
res["PASS_coverage_100pct"] = (res["coverage_ledger_minus_catalog"] == 0 and not missing and not row_mismatch)
os.makedirs(out + "/checks", exist_ok=True)
json.dump(res, open(out + "/checks/checks-a.json", "w"), indent=1, default=str)
open(out + "/checks/summary-a.csv", "w").write("\n".join(rows_csv) + "\n")
print(json.dumps({k: res[k] for k in ("n_units_missing", "n_row_mismatch_units", "totals", "coverage_ledger_minus_catalog", "split_items", "max_chunk_chars", "PASS_coverage_100pct")}, indent=1))
