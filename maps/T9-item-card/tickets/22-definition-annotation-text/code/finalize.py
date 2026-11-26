#!/usr/bin/env python3
"""T9-22 finalize: run-length coverage tables, licence retag table and registry, hold table for the compound lines, manifests with file hashes. usage: finalize.py MAIN PC TICKETDIR"""
import csv, glob, hashlib, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pyarrow as pa, pyarrow.parquet as pq
import lib22 as L
MAIN, PC, TD = sys.argv[1:4]


def rle(ledger_path, out_path, dataset):
    t = pq.read_table(ledger_path).to_pylist()
    t.sort(key=lambda r: (r["unit"], r["ordinal"]))
    runs = []
    for r in t:
        k = (r["unit"], r["state"], r["detail"])
        if runs and runs[-1][0] == k and runs[-1][2] + 1 == r["ordinal"]:
            runs[-1][2] = r["ordinal"]; runs[-1][3] += int(bool(r["item_id"]))
        else: runs.append([k, r["ordinal"], r["ordinal"], int(bool(r["item_id"]))])
    tb = pa.table({"l1_dataset": [dataset] * len(runs), "unit_key": [r[0][0] for r in runs], "row_lo": [r[1] for r in runs], "row_hi": [r[2] for r in runs], "disposition": [r[0][1] for r in runs],
                   "reason": [r[0][2] for r in runs], "item_count": [r[3] for r in runs]})
    os.makedirs(os.path.dirname(out_path), exist_ok=True); pq.write_table(tb, out_path, compression="zstd"); return len(runs), len(t)


def fsha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 24), b""): h.update(c)
    return h.hexdigest()


res = {}
for led, name, ds in ((MAIN + "/ledger", "defn", None),):
    for f in sorted(glob.glob(led + "/*.parquet")):
        ds_ = {"interpro": "source-1b5a15586ce7", "pfam": "source-0975d15c28a0", "go": "source-545bc49813eb", "pcsrc": "pubchem-description-text"}[os.path.basename(f)[:-8]]
        res["coverage_" + os.path.basename(f)] = rle(f, MAIN + "/coverage/defn-r1/" + os.path.basename(f), ds_)
res["coverage_pcdesc"] = rle(PC + "/ledger/pcdesc.parquet", PC + "/coverage/pcdesc-r1.parquet", "pubchem-description-text")
# hold table for compound lines
led = pq.read_table(PC + "/ledger/pcdesc.parquet").to_pylist()
held = [r for r in led if r["state"] == "isolation_hold"]
os.makedirs(PC + "/patch/isolation_hold", exist_ok=True)
pq.write_table(pa.Table.from_pylist(held, schema=pq.read_table(PC + "/ledger/pcdesc.parquet").schema), PC + "/patch/isolation_hold/held_records.parquet", compression="zstd")
res["held_pc_records"] = len(held)
# licence retag table
src = json.load(open(MAIN + "/licence-sources.json")) if os.path.exists(MAIN + "/licence-sources.json") else json.load(open(glob.glob(MAIN + "/*/licence-sources.json")[0]))
rows = []
for ns in ("interpro", "pfam", "go", "pcsrc"):
    t = pq.read_table("%s/items/B/defn-pack-v1/%s.parquet" % (MAIN, ns), columns=["license_id", "license_ids", "license_mode"]).to_pylist()
    c = {}
    for r in t: c[(r["license_id"], tuple(r["license_ids"]), r["license_mode"])] = c.get((r["license_id"], tuple(r["license_ids"]), r["license_mode"]), 0) + 1
    for (tag, ids, mode), n in sorted(c.items()):
        k = {"interpro": "interpro", "pfam": "pfam", "go": "go", "pcsrc": "pubchem"}[ns]
        rows.append(dict(part="items/B/defn-pack-v1/" + ns, rows=n, tag=tag, license_ids=";".join(ids), source_row=mode.split(":")[-1], licence_string=src[k]["string"], evidence=src[k]["evidence"]))
seg = pq.read_table(PC + "/seg/pc_annotation/part-0.parquet", columns=["license_id", "base_license_id"]).to_pylist()
cc = {}
for r in seg: cc[r["license_id"]] = cc.get(r["license_id"], 0) + 1
for tag, n in sorted(cc.items()):
    rows.append(dict(part="seg/pc_annotation", rows=n, tag=tag, license_ids="by record (see pc_sources)", source_row="pc_sources", licence_string="per record licence note; strictest of the lines", evidence="license_retag/pc_sources.json"))
ps = json.load(open(PC + "/license_retag/pc_sources.json"))
for r in ps:
    rows.append(dict(part="pc_source/" + r["source_name"], rows=r["records"], tag=r["licence_class"], license_ids=r["licence_class"] + ":" + r["source_name"], source_row=r["rule"], licence_string=r["licence_string"], evidence="record field license_note/license_url" if r["rule"] != "T9-13 row C07 (record has no licence note)" else "T9-13 licence-table row C07"))
os.makedirs(MAIN + "/license_retag", exist_ok=True)
with open(MAIN + "/license_retag/retag_table.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
reg = dict(note="item-layer registry of T9-22; T1-19, R6 and the T9-13 registry are untouched", licence_use="internal non-commercial research only",
           sources={k: dict(tag=v["tag_class"], string=v["string"], evidence=v["evidence"], row=v["row"]) for k, v in src.items()}, pc_sources=ps, counts=rows)
json.dump(reg, open(TD + "/licence-registry.t922.json", "w"), indent=1, ensure_ascii=False)
json.dump(reg, open(MAIN + "/license_retag/registry.json", "w"), indent=1, ensure_ascii=False)
# manifests
codes = {n: hashlib.sha256(open(HERE + "/" + n, "rb").read()).hexdigest() for n in ("render22.py", "lib22.py", "build22.py", "build_pcseg.py")}
for root, label in ((MAIN, "main"), (PC, "pc")):
    files = {}
    for p in sorted(glob.glob(root + "/**/*.parquet", recursive=True) + glob.glob(root + "/**/*.json", recursive=True)):
        if "/superseded" in p or p.endswith("manifest.json"): continue
        files[os.path.relpath(p, root)] = dict(bytes=os.path.getsize(p), sha256=fsha(p), rows=pq.ParquetFile(p).metadata.num_rows if p.endswith(".parquet") else None)
    man = dict(build_id="t9-22-defn-text-20261112", part=label, recipe="defn-pack v1" + ("" if label == "main" else " (pc_annotation append segment on cpd-pack)"), build_seed=L.SEED, code_sha256=codes,
               l1_inputs={k: v for k, v in L.UNIT.items()}, l1_catalog="v2 catalog /nas/nas8/users/wzc/datasets/_catalog/l1-20261101 (units of the four source groups); the L1 v3 catalog is not read",
               compound_base="T9-05 items/build3 (content_sha256 as base_sha256) and T9-15 items/final (base_v5_sha256 where present)", licence_use="internal non-commercial research only", written_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), files=files)
    json.dump(man, open(root + "/manifest.json.tmp", "w"), indent=1); os.replace(root + "/manifest.json.tmp", root + "/manifest.json")
    res["manifest_" + label] = len(files)
json.dump(res, open(TD + "/results/finalize.json", "w"), indent=1); print(json.dumps(res, indent=1))
