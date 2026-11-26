#!/usr/bin/env python3
"""T9-13 additive licence hold for the A pack. Writes only new dirs under OUT:
 patch/license_hold_t913/<ds>/<unit16>.parquet  (items newly held; same columns as patch/license_hold)
 coverage-final-r5/<ds>/<unit16>.parquet        (= coverage-final-r4 with the newly held item runs excluded/license_hold_t913)
 patch/stats_t913/<ds>/<unit16>.json
usage: a_hold.py OUT run|aggregate
Rules: biorxiv-europe-pmc: all (no licence field). biorxiv-abstracts-api-partial: license value not in {cc_by, cc0} (cc_no, cc0_ng, empty).
 pes2o-v3: non-null oa_license whose normalised value is not in {CCBY, CC0, PD, PUBLICDOMAIN, MIT}. (NC/SA/ND values are already held in r4.)"""
import collections, glob, json, multiprocessing as mp, os, shutil, sys
sys.path.insert(0, "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/03-build-a-text")
import build_a as B
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
pa.set_cpu_count(1)
OUT = sys.argv[1]; MODE = sys.argv[2]
DS = ("biorxiv-europe-pmc", "biorxiv-abstracts-api-partial", "pes2o-v3")
def norm(s): return (s or "").upper().replace("-", "").replace("_", "").replace(" ", "")
OKP = {"CCBY", "CC0", "PD", "PUBLICDOMAIN", "MIT"}
def job(u):
    ds, key = u["ds"], u["key"][:16]
    sp = f"{OUT}/patch/stats_t913/{ds}/{key}.json"
    if os.path.exists(sp): return
    for d in ("patch/license_hold_t913", "patch/stats_t913", "coverage-final-r5"): os.makedirs(f"{OUT}/{d}/{ds}", exist_ok=True)
    src = f"{OUT}/coverage-final-r4/{ds}/{key}.parquet"; dst = f"{OUT}/coverage-final-r5/{ds}/{key}.parquet"
    st = dict(dataset=ds, unit=key, items_held=0, chars_held=0, records_held=0)
    if ds not in DS or u["skip"]:
        shutil.copyfile(src, dst + ".t"); os.replace(dst + ".t", dst); json.dump(st, open(sp + ".t", "w")); os.replace(sp + ".t", sp); return
    held, val = [], {}
    it = pq.read_table(f"{OUT}/items/{ds}/{key}.parquet", columns=["item_id", "l1_record_id", "l1_part", "l1_row", "split", "n_chars"])
    if ds == "biorxiv-europe-pmc":
        ik = (it["l1_part"].to_numpy().astype(np.int64) << 32) | it["l1_row"].to_numpy().astype(np.int64)
        for k in np.unique(ik).tolist(): val[k] = "no licence field in L1 records"
        held = list(val)
    else:
        for part, f in enumerate(sorted(glob.glob(u["output"] + "/records/*.parquet"))):
            pf = pq.ParquetFile(f); pay = "payload" in pf.schema_arrow.names
            col = "license" if ds == "biorxiv-abstracts-api-partial" else "extra_fields_json"
            row0 = 0
            for g in range(pf.metadata.num_row_groups):
                t = pf.read_row_group(g, columns=[("payload." if pay else "") + col], use_threads=False)
                vals = (t.column("payload").combine_chunks().field(col) if pay else t.column(col)).to_pylist()
                for i, x in enumerate(vals):
                    if ds == "pes2o-v3":
                        if not x or '"oa_license"' not in x: continue
                        try: v = json.loads(x).get("metadata", {}).get("oa_license")
                        except Exception: continue
                        h = v is not None and norm(v) not in OKP
                    else:
                        v = x; h = norm(x) not in ("CCBY", "CC0") if x is not None else False
                        if x is None: continue
                    if h:
                        k = (part << 32) | (row0 + i); held.append(k); val[k] = "" if v is None else str(v)
                row0 += t.num_rows
    cov = pq.read_table(src).to_pylist()
    # only item runs that are still ALLOW in r4
    itemruns = collections.defaultdict(list)
    for r in cov:
        if r["disposition"] == "item": itemruns[r["l1_part"]].append((r["row_lo"], r["row_hi"]))
    hk = np.array(sorted(held), dtype=np.int64) if held else np.zeros(0, np.int64)
    ik = (it["l1_part"].to_numpy().astype(np.int64) << 32) | it["l1_row"].to_numpy().astype(np.int64)
    m = np.isin(ik, hk)
    ok = np.zeros(len(ik), bool)
    parts = it["l1_part"].to_numpy(); rows = it["l1_row"].to_numpy()
    for p, runs in itemruns.items():
        sel = (parts == p)
        for lo, hi in runs: ok |= sel & (rows >= lo) & (rows < hi)
    m &= ok
    if m.any():
        sel = it.filter(pa.array(m)); selk = ik[m]
        pt = sel.append_column("hold_reason", pa.array(["license_hold_t913"] * sel.num_rows)).append_column("recorded_license", pa.array([val[int(k)] for k in selk], pa.string()))
        B.atomic_write(f"{OUT}/patch/license_hold_t913/{ds}/{key}.parquet", pt)
        st["items_held"] = sel.num_rows; st["chars_held"] = int(sum(sel["n_chars"].to_pylist())); st["records_held"] = len(set(selk.tolist()))
        st["by_split"] = dict(collections.Counter(sel["split"].to_pylist())); st["by_value"] = dict(collections.Counter(val[int(k)] for k in set(selk.tolist())))
        heldset = set(selk.tolist()); new = []
        for r in cov:
            if r["disposition"] != "item": new.append(r); continue
            lo, hi, part = r["row_lo"], r["row_hi"], r["l1_part"]
            hr = sorted(k & 0xffffffff for k in heldset if (k >> 32) == part and lo <= (k & 0xffffffff) < hi)
            cur = lo
            for h in hr + [None]:
                end = h if h is not None else hi
                if end > cur: new.append(dict(r, row_lo=cur, row_hi=end, item_count=end - cur))
                if h is not None: new.append(dict(r, row_lo=h, row_hi=h + 1, disposition="excluded", item_count=0, reason="license_hold_t913")); cur = h + 1
        mg = []
        for r in new:
            if mg and r["reason"] == "license_hold_t913" and mg[-1]["reason"] == "license_hold_t913" and mg[-1]["l1_part"] == r["l1_part"] and mg[-1]["row_hi"] == r["row_lo"]: mg[-1]["row_hi"] = r["row_hi"]
            else: mg.append(r)
        B.atomic_write(dst, pa.Table.from_pylist(mg, B.COV_SCHEMA))
    else:
        shutil.copyfile(src, dst + ".t"); os.replace(dst + ".t", dst)
    json.dump(st, open(sp + ".t", "w")); os.replace(sp + ".t", sp)
if MODE == "run":
    units = B.list_units(list(B.CFG) + list(B.WHOLE_SKIP))
    with mp.Pool(int(float(os.environ.get("RESOURCE_CPU_CORES", 16)))) as p:
        for i, _ in enumerate(p.imap_unordered(job, units, chunksize=4)):
            if i % 500 == 0: print(i, len(units), flush=True)
    print("DONE", flush=True)
else:
    units = B.list_units(list(B.CFG) + list(B.WHOLE_SKIP)); cat = sum(u["records"] for u in units)
    tot = collections.defaultdict(collections.Counter); vals = collections.defaultdict(collections.Counter)
    for f in glob.glob(OUT + "/patch/stats_t913/*/*.json"):
        s = json.load(open(f)); t = tot[s["dataset"]]
        for k in ("items_held", "chars_held", "records_held"): t[k] += s[k]
        for k, v in s.get("by_split", {}).items(): t["split_" + k] += v
        for k, v in s.get("by_value", {}).items(): vals[s["dataset"]][k] += v
    led = collections.Counter(); itemrec = 0
    for f in glob.glob(OUT + "/coverage-final-r5/*/*.parquet"):
        t = pq.read_table(f); n = pc.subtract(t["row_hi"].cast(pa.int64()), t["row_lo"].cast(pa.int64())); isit = pc.equal(t["disposition"], "item")
        itemrec += pc.sum(pc.filter(n, isit)).as_py() or 0
        for r in set(pc.filter(t["reason"], pc.invert(isit)).to_pylist()): led[r] += pc.sum(pc.filter(n, pc.equal(t["reason"], r))).as_py() or 0
    res = dict(catalog=cat, item_records=itemrec, excluded=dict(led), difference=cat - itemrec - sum(led.values()),
               held_by_dataset={k: dict(v) for k, v in tot.items()}, held_values={k: dict(v) for k, v in vals.items()})
    os.makedirs(OUT + "/checks", exist_ok=True)
    json.dump(res, open(OUT + "/checks/license-hold-t913.json", "w"), indent=1); print(json.dumps(res, indent=1))
