#!/usr/bin/env python3
"""Additive hold for datasets whose dataset-card licence is NC/SA/ND (recorded term outside the L1 records).
usage: license_label_hold.py OUT  -> patch/license_hold/<ds>/<unit16>.parquet (all items of the dataset, reason license_hold, recorded_license = label + source),
coverage-final-r4/ (= coverage-final-r3, item runs of the dataset re-labelled excluded/license_hold; isolation_hold runs keep their reason), checks/license-label-hold.json, then manifest/checks are rebuilt by make_manifest.py."""
import collections, glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_a as B, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq, shutil
OUT = sys.argv[1]
LABELS = {"source-ccf889fe6089": "cc-by-nc-sa-4.0 (dataset card, YAML front matter `license:` in /nas/nas8/users/yjx/code/RSI-BioMatrix-CPT/data/megascience-public-v1/README.md; same 1,253,230 rows and 5 columns as the L1 source parquet, not byte-compared)"}
units = B.list_units(list(B.CFG) + list(B.WHOLE_SKIP))
cnt = collections.defaultdict(collections.Counter); recs = collections.Counter(); newexc = collections.Counter()
for u in units:
    ds, key = u["ds"], u["key"][:16]; src = f"{OUT}/coverage-final-r3/{ds}/{key}.parquet"; dst = f"{OUT}/coverage-final-r4/{ds}/{key}.parquet"
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if ds not in LABELS or u["skip"]:
        shutil.copyfile(src, dst + ".t"); os.replace(dst + ".t", dst); continue
    it = pq.read_table(f"{OUT}/items/{ds}/{key}.parquet", columns=["item_id", "l1_record_id", "l1_part", "l1_row", "split"])
    old = f"{OUT}/patch/license_hold/{ds}/{key}.parquet"
    if os.path.exists(old): raise SystemExit("license_hold file already exists for " + ds)
    pt = it.append_column("hold_reason", pa.array(["license_hold"] * it.num_rows)).append_column("recorded_license", pa.array([LABELS[ds]] * it.num_rows))
    os.makedirs(os.path.dirname(old), exist_ok=True); B.atomic_write(old, pt)
    for s in it["split"].to_pylist(): cnt[ds][s] += 1
    new = []
    for r in pq.read_table(src).to_pylist():
        if r["disposition"] == "item":
            recs[ds] += r["row_hi"] - r["row_lo"]; newexc[ds] += r["row_hi"] - r["row_lo"]
            r = dict(r, disposition="excluded", item_count=0, reason="license_hold")
        new.append(r)
    mg = []
    for r in new:
        if mg and r["reason"] == "license_hold" and mg[-1]["reason"] == "license_hold" and mg[-1]["l1_part"] == r["l1_part"] and mg[-1]["row_hi"] == r["row_lo"]: mg[-1]["row_hi"] = r["row_hi"]
        else: mg.append(r)
    B.atomic_write(dst, pa.Table.from_pylist(mg, B.COV_SCHEMA))
cov = collections.Counter(); itemrec = 0
for f in glob.glob(f"{OUT}/coverage-final-r4/*/*.parquet"):
    t = pq.read_table(f); n = pc.subtract(t["row_hi"].cast(pa.int64()), t["row_lo"].cast(pa.int64())); isit = pc.equal(t["disposition"], "item")
    itemrec += pc.sum(pc.filter(n, isit)).as_py() or 0
    for r in set(pc.filter(t["reason"], pc.invert(isit)).to_pylist()): cov[r] += pc.sum(pc.filter(n, pc.equal(t["reason"], r))).as_py() or 0
catn = sum(u["records"] for u in units)
res = dict(held_items_by_dataset_split={k: dict(v) for k, v in cnt.items()}, newly_license_held_records=dict(newexc), labels=LABELS,
           ledger_r4=dict(catalog=catn, item_records=itemrec, excluded=dict(cov), difference=catn - itemrec - sum(cov.values()), referenced_share=itemrec / catn))
json.dump(res, open(OUT + "/checks/license-label-hold.json", "w"), indent=1); print(json.dumps(res, indent=1))
