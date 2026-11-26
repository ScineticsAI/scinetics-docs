#!/usr/bin/env python3
"""Additive licence patch for the A build (nothing in items/ or coverage/ is modified).
usage: license_patch.py OUT_DIR run|aggregate
run: per unit -> OUT/patch/license_hold/<ds>/<unit16>.parquet (items of held records) and OUT/coverage-final/<ds>/<unit16>.parquet
     (coverage with held, item-referenced rows re-labelled excluded/license_hold; unchanged units copied), OUT/patch/stats/<ds>/<unit16>.json.
     finefineweb / moltextnet: full substring scan of extra_fields_json for 'licen' / 'copyright' (no hold rule: unknown).
Hold rule (desk, from recorded strings): pes2o oa_license in CC BY-NC / NC-ND / NC-SA / SA / ND; biorxiv-api license cc_by_nc_nd, cc_by_nc, cc_by_nd, CC-BY-NC-ND;
pmc-common-pile license url contains /by-sa/. cc_no is listed as unknown, not held."""
import collections, glob, json, multiprocessing as mp, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_a as B
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
pa.set_cpu_count(1)
OUT = sys.argv[1]; MODE = sys.argv[2]

def norm(s): return (s or "").upper().replace("-", "").replace("_", "").replace(" ", "")
def held_pes2o(x):
    if not x or '"oa_license"' not in x: return None, None
    try: v = json.loads(x).get("metadata", {}).get("oa_license")
    except Exception: return None, None
    return v, (norm(v) in ("CCBYNC", "CCBYNCND", "CCBYNCSA", "CCBYSA", "CCBYND"))
def held_pmc(x):
    if not x: return None, None
    try: v = json.loads(x).get("metadata", {}).get("license")
    except Exception: return None, None
    return v, bool(v and "/by-sa/" in v)
def held_bio(v): return v, (norm(v) in ("CCBYNCND", "CCBYNC", "CCBYND"))

def unit_job(u):
    ds, key = u["ds"], u["key"][:16]
    sp = f"{OUT}/patch/stats/{ds}/{key}.json"
    if os.path.exists(sp): return json.load(open(sp))
    for d in ("patch/license_hold", "patch/stats", "coverage-final"): os.makedirs(f"{OUT}/{d}/{ds}", exist_ok=True)
    cov_src = f"{OUT}/coverage/{ds}/{key}.parquet"; cov_dst = f"{OUT}/coverage-final/{ds}/{key}.parquet"
    st = dict(dataset=ds, unit_short=key, rows=0, held_records_in_licence_set=0, licence_key_hits=0, unknown_cc_no=0, extra_licence_substring_hits=0)
    heldkeys, lic = [], {}
    if u["skip"] or ds not in ("pes2o-v3", "pmc-common-pile", "biorxiv-abstracts-api-partial", "finefineweb", "moltextnet"):
        shutil.copyfile(cov_src, cov_dst + ".t"); os.replace(cov_dst + ".t", cov_dst)
        json.dump(st, open(sp + ".t", "w")); os.replace(sp + ".t", sp); return st
    for part, f in enumerate(sorted(glob.glob(u["output"] + "/records/*.parquet"))):
        pf = pq.ParquetFile(f); pay = "payload" in pf.schema_arrow.names
        col = {"biorxiv-abstracts-api-partial": "license"}.get(ds, "extra_fields_json")
        row0 = 0
        for g in range(pf.metadata.num_row_groups):
            t = pf.read_row_group(g, columns=[("payload." if pay else "") + col], use_threads=False)
            vals = (t.column("payload").combine_chunks().field(col) if pay else t.column(col)).to_pylist()
            for i, x in enumerate(vals):
                st["rows"] += 1
                if ds in ("finefineweb", "moltextnet"):
                    if x and ("licen" in x.lower() or "copyright" in x.lower()): st["extra_licence_substring_hits"] += 1
                    continue
                if ds == "pes2o-v3": v, h = held_pes2o(x)
                elif ds == "pmc-common-pile": v, h = held_pmc(x)
                else:
                    v, h = held_bio(x)
                    if norm(x) == "CCNO": st["unknown_cc_no"] += 1
                if v is not None: st["licence_key_hits"] += 1
                if h:
                    k = (part << 32) | (row0 + i); heldkeys.append(k); lic[k] = v
            row0 += t.num_rows
    st["held_records_in_licence_set"] = len(heldkeys)
    if heldkeys:
        hk = np.array(sorted(heldkeys), dtype=np.int64)
        it = pq.read_table(f"{OUT}/items/{ds}/{key}.parquet", columns=["item_id", "l1_record_id", "l1_part", "l1_row", "split"])
        ik = (it["l1_part"].to_numpy().astype(np.int64) << 32) | it["l1_row"].to_numpy().astype(np.int64)
        m = np.isin(ik, hk)
        sel = it.filter(pa.array(m))
        selk = ik[m]
        recl = [lic[int(k)] for k in selk]
        pt = sel.append_column("hold_reason", pa.array(["license_hold"] * sel.num_rows)).append_column("recorded_license", pa.array(recl, pa.string()))
        B.atomic_write(f"{OUT}/patch/license_hold/{ds}/{key}.parquet", pt)
        st["items_held"] = sel.num_rows; st["chunks_held"] = sel.num_rows
        st["item_records_held"] = int(len(set(selk.tolist())))
        st["items_held_by_split"] = dict(collections.Counter(sel["split"].to_pylist()))
        # coverage-final: split item runs by held rows
        cov = pq.read_table(cov_src).to_pylist(); heldset = set(selk.tolist()); new = []
        for r in cov:
            if r["disposition"] != "item":
                new.append(r); continue
            lo, hi, part = r["row_lo"], r["row_hi"], r["l1_part"]
            hr = sorted(k & 0xffffffff for k in heldset if (k >> 32) == part and lo <= (k & 0xffffffff) < hi)
            cur = lo
            for h in hr + [None]:
                end = h if h is not None else hi
                if end > cur: new.append(dict(r, row_lo=cur, row_hi=end, item_count=end - cur))
                if h is not None:
                    new.append(dict(r, row_lo=h, row_hi=h + 1, disposition="excluded", item_count=0, reason="license_hold")); cur = h + 1
        # merge adjacent held runs
        mg = []
        for r in new:
            if mg and r["reason"] == "license_hold" and mg[-1]["reason"] == "license_hold" and mg[-1]["l1_part"] == r["l1_part"] and mg[-1]["row_hi"] == r["row_lo"]:
                mg[-1]["row_hi"] = r["row_hi"]
            else: mg.append(r)
        B.atomic_write(cov_dst, pa.Table.from_pylist(mg, B.COV_SCHEMA))
    else:
        shutil.copyfile(cov_src, cov_dst + ".t"); os.replace(cov_dst + ".t", cov_dst)
        st["items_held"] = st["chunks_held"] = st["item_records_held"] = 0
    json.dump(st, open(sp + ".t", "w")); os.replace(sp + ".t", sp); return st

if MODE == "run":
    units = B.list_units(list(B.CFG) + list(B.WHOLE_SKIP))
    n = 0
    with mp.Pool(int(float(os.environ.get("RESOURCE_CPU_CORES", 16)))) as p:
        for st in p.imap_unordered(unit_job, units, chunksize=4):
            n += 1
            if n % 500 == 0: print(n, len(units), flush=True)
    print("DONE", n, flush=True)
else:
    import glob as g
    per = collections.defaultdict(collections.Counter); inv = {}
    for f in g.glob(OUT + "/patch/stats/*/*.json"):
        s = json.load(open(f)); c = per[s["dataset"]]
        for k, v in s.items():
            if isinstance(v, int): c[k] += v
    units = B.list_units(list(B.CFG) + list(B.WHOLE_SKIP)); cat = sum(u["records"] for u in units)
    led = collections.Counter(); exc = collections.Counter(); itemrec = 0
    for f in g.glob(OUT + "/coverage-final/*/*.parquet"):
        t = pq.read_table(f); n = pc.subtract(t["row_hi"].cast(pa.int64()), t["row_lo"].cast(pa.int64()))
        isit = pc.equal(t["disposition"], "item")
        itemrec += pc.sum(pc.filter(n, isit)).as_py() or 0
        for r in set(pc.filter(t["reason"], pc.invert(isit)).to_pylist()):
            exc[r] += pc.sum(pc.filter(n, pc.equal(t["reason"], r))).as_py() or 0
    res = dict(catalog_records=cat, ledger_item_records=itemrec, ledger_excluded=dict(exc), ledger_total=itemrec + sum(exc.values()),
               difference=cat - itemrec - sum(exc.values()), referenced_share=itemrec / cat, per_dataset={k: dict(v) for k, v in per.items()})
    json.dump(res, open(OUT + "/checks/license-patch.json", "w"), indent=1); print(json.dumps(res, indent=1))
