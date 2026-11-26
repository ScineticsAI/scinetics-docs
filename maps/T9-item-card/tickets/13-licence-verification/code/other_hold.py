#!/usr/bin/env python3
"""T9-13 additive licence holds for the non-A packs. Only new files under <pack>/patch/license_hold_t913/. Nothing is deleted or modified.
usage: other_hold.py PART   (PART in cpd, small, pmcoa, t910, t912)
Each hold file: item_id, split (when present), n_bytes (when present), hold_reason, recorded_terms, hold_source."""
import glob, json, os, sys, collections, multiprocessing as mp
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
B = "/nas/nas6/users/wzc/datasets/training-items-v1"; B3 = "/nas/nas3/users/wzc/datasets/training-items-v1"
PART = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
def w(path, t):
    os.makedirs(os.path.dirname(path), exist_ok=True); pq.write_table(t, path + ".t", compression="zstd"); os.replace(path + ".t", path)
TERMS_CPD = ("bindingdb: Data imported from ChEMBL are provided under their Creative Commons Attribution-Share Alike 3.0 Unported License. "
             "All data curated by BindingDB staff are provided under the Creative Commons Attribution 3.0 License. (SA) | "
             "stitch: commercial entities require a license (STITCH download page); no longer available for licensing (NC-type)")
def cpd_unit(f):
    u = os.path.basename(f); out = f"{B3}/t9-05-cpd-20261111/patch/license_hold_t913/{u}"
    if os.path.exists(out + ".json"): return json.load(open(out + ".json"))
    t = pq.read_table(f, columns=["item_id", "l1_dataset"])
    src = collections.defaultdict(set)
    for d, x in zip(t["l1_dataset"].to_pylist(), t["item_id"].to_pylist()):
        if d in ("bindingdb", "stitch"): src[x].add(d)
    items = pq.read_table(f"{B3}/t9-05-cpd-20261111/items/build3/{u}", columns=["item_id", "n_bytes", "split"])
    sel = items.filter(pc.is_in(items["item_id"], value_set=pa.array(list(src), pa.string())))
    ids = sel["item_id"].to_pylist(); srcs = ["+".join(sorted(src[i])) for i in ids]; n = len(ids)
    w(out, pa.table({"item_id": ids, "split": sel["split"], "n_bytes": sel["n_bytes"], "hold_reason": ["license_hold_t913"] * n,
                     "recorded_terms": [TERMS_CPD] * n, "hold_source": srcs}))
    st = dict(items=n, bytes=int(pc.sum(sel["n_bytes"]).as_py() or 0), bd=sum(1 for s in srcs if "bindingdb" in s), st=sum(1 for s in srcs if "stitch" in s), both=sum(1 for s in srcs if "+" in s))
    json.dump(st, open(out + ".json", "w")); return st
def small():
    R = f"{B}/t9-11-small-20261111"; tot = collections.Counter()
    T = {"lbdd": "no licence text found; origin unconfirmed (file names moses_*)",
         "source-42887feb0c12": "no licence text found for MoleculeNet data (DeepChem code is MIT; data are third-party collections)"}
    for seg, pat in (("main", "items/B/small-mol-v1/*.parquet"), ("qm9", "patch/small-mol-qm9/items/*.parquet")):
        ids, sp, nb, rt = [], [], [], []
        for f in sorted(glob.glob(f"{R}/{pat}")):
            t = pq.read_table(f, columns=["item_id", "split", "n_bytes", "l1_dataset"])
            t = t.filter(pc.is_in(t["l1_dataset"], value_set=pa.array(list(T))))
            ids += t["item_id"].to_pylist(); sp += t["split"].to_pylist(); nb += t["n_bytes"].to_pylist()
            ds = t["l1_dataset"].to_pylist(); rt += [T[x] for x in ds]
            for d in ds: tot[seg + "|" + d] += 1
        n = len(ids)
        w(f"{R}/patch/license_hold_t913/{seg}.parquet", pa.table({"item_id": ids, "split": sp, "n_bytes": nb, "hold_reason": ["license_hold_t913"] * n, "recorded_terms": rt, "hold_source": ["unclear"] * n}))
        tot[seg + "|bytes"] = sum(x or 0 for x in nb)
    return dict(tot)
def pmcoa():
    R = f"{B}/t9-09-pmc-oa-20261111"; lab = pq.read_table(f"{R}/patch/license_label/license_label.parquet")
    m = pc.and_(pc.starts_with(lab["license_id"], "PERMITTED"), pc.or_(pc.ends_with(lab["license_id"], ":TDM"), pc.ends_with(lab["license_id"], ":null")))
    sel = lab.filter(m); n = sel.num_rows
    w(f"{R}/patch/license_hold_t913/license_hold_t913.parquet", pa.table({"item_id": sel["item_id"], "split": [None] * n, "n_bytes": [None] * n, "hold_reason": ["license_hold_t913"] * n,
        "recorded_terms": ["license_code " + (x or "null") + ": not a CC licence or no licence recorded (PMC: License terms vary)" for x in sel["license_code"].to_pylist()], "hold_source": sel["license_id"]}))
    return dict(items=n, by=dict(collections.Counter(sel["license_id"].to_pylist())))
def t910_file(f):
    b = os.path.basename(f); R = f"{B}/t9-10-prot-facets-20261111"; out = f"{R}/patch/license_hold_t913/{b}"
    if os.path.exists(out + ".json"): return json.load(open(out + ".json"))
    t = pq.read_table(f, columns=["item_id", "license_ids", "split", "n_bytes", "base_n_bytes"])
    la = t["license_ids"].combine_chunks(); flat = la.flatten(); par = pc.list_parent_indices(la)
    res = {}
    for name in ("intact", "biolip3"):
        hit = pc.equal(flat, f"PERMITTED_INTERNAL_NONCOMMERCIAL:{name}")
        res[name] = np.zeros(len(t), bool); res[name][np.unique(pc.filter(par, hit).to_numpy())] = True
    mask = res["intact"] | res["biolip3"]
    sel = t.filter(pa.array(mask)); n = sel.num_rows
    srcs = ["+".join(k for k in ("intact", "biolip3") if res[k][i]) for i in np.nonzero(mask)[0]]
    w(out, pa.table({"item_id": sel["item_id"], "split": sel["split"], "n_bytes": sel["n_bytes"], "base_n_bytes": sel["base_n_bytes"], "hold_reason": ["license_hold_t913"] * n,
                     "recorded_terms": ["IntAct: no licence text found | BioLiP3: freely valable for non-comimnercial resaarch use (NC)"] * n, "hold_source": srcs}))
    st = dict(items=n, bytes=int(pc.sum(sel["n_bytes"]).as_py() or 0), intact=int(res["intact"].sum()), biolip3=int(res["biolip3"].sum()),
              total_items=len(t), total_bytes=int(pc.sum(t["n_bytes"]).as_py() or 0), fallback_base_bytes=int(pc.sum(sel["base_n_bytes"]).as_py() or 0))
    json.dump(st, open(out + ".json", "w")); return st
def t912():
    R = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-12-cell-agg-20261112"; ids, nb = [], []
    for f in glob.glob(f"{R}/items/*/items.parquet"):
        t = pq.read_table(f, columns=["item_id", "license_id", "n_bytes"]); t = t.filter(pc.equal(t["license_id"], "PERMITTED_INTERNAL_NONCOMMERCIAL:ena-change-seq"))
        ids += t["item_id"].to_pylist(); nb += t["n_bytes"].to_pylist()
    n = len(ids)
    w(f"{R}/patch/license_hold_t913/items_present_at_run.parquet", pa.table({"item_id": ids, "split": [None] * n, "n_bytes": nb, "hold_reason": ["license_hold_t913"] * n,
        "recorded_terms": ["no study-level licence found (EBI terms: no additional restriction beyond the data owner)"] * n, "hold_source": ["ena-change-seq"] * n}))
    return dict(items=n, bytes=sum(x or 0 for x in nb), note="items present when run; later items follow the source rule in licence-holds.json")
if __name__ == "__main__":
    if PART in ("cpd", "t910"):
        if PART == "cpd": fs = sorted(glob.glob(f"{B3}/t9-05-cpd-20261111/facets/build3/*.parquet")); fn = cpd_unit
        else: fs = sorted(glob.glob(f"{B}/t9-10-prot-facets-20261111/build/items/b*.parquet")); fn = t910_file
        with mp.Pool(int(float(os.environ.get("RESOURCE_CPU_CORES", 8)))) as p: rs = p.map(fn, fs, chunksize=2)
        out = {k: sum(x[k] for x in rs) for k in rs[0]}; out["units"] = len(rs)
    else: out = {"small": small, "pmcoa": pmcoa, "t912": t912}[PART]()
    os.makedirs(HERE + "/../results", exist_ok=True)
    json.dump(out, open(HERE + f"/../results/hold_{PART}.json", "w"), indent=1); print(json.dumps(out))
