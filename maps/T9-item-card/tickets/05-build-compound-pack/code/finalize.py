"""J10: coverage ledgers (run-length per unit; revision v1 = build3, final = build3 + isolation_hold patch), manifest.json,
protected-floor recheck by full InChIKey on the final train items, token totals. Writes OUT/coverage/*.parquet, OUT/manifest.json, OUT/final_checks.json."""
import glob, hashlib, json, os, sys, time
from multiprocessing import Pool
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cpdlib as L, units
OUT = os.environ.get("T905_OUT", "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111"); TAG = "build3"; P = OUT + "/patch/isolation_hold"
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T0 = time.time(); R = {}
def log(*a): print("[%7.1fs]" % (time.time() - T0), *a, flush=True)
us = units.list_units(); recs = {u[0]: u[2] for u in us}
dup = pq.read_table(OUT + "/side/dup_rows.parquet", columns=["unit_id", "unit_row"])
dupm = {}
for u, r in zip(dup["unit_id"].to_pylist(), dup["unit_row"].to_pylist()): dupm.setdefault(u, []).append(r)
held_out = {}
for f in glob.glob(P + "/held_outcome/u*.parquet") + glob.glob(P + "/held_outcome/holddt/u*.parquet"):
    t = pq.read_table(f)
    for i, o, u, r in zip(t["item_id"].to_pylist(), t["outcome"].to_pylist(), t["l1_unit_id"].to_pylist(), t["l1_unit_row"].to_pylist()): held_out[i] = (o, u, r)
no_body = {i for i, v in held_out.items() if v[0] == "no_body"}; rebuilt = {i for i, v in held_out.items() if v[0] == "rebuilt_v3"}
R["patch"] = dict(held_items_all_splits=len(held_out), no_body_isolation_hold=len(no_body), rebuilt_v3=len(rebuilt))
codes = {0: ("item", None, None), 1: ("excluded", "dup_cid", "alias_of_canonical"), 2: ("excluded", "missing_core", "null_inchikey"), 3: ("excluded", "core_withheld", "isolation_hold")}
def runs(arr):
    ch = np.nonzero(np.diff(arr))[0] + 1; lo = np.concatenate([[0], ch]); hi = np.concatenate([ch, [len(arr)]]); return [(int(a), int(b), int(arr[a])) for a, b in zip(lo, hi)]
rows_v1, rows_fin = [], []
for uid, path, n, b in us:
    f = f"{OUT}/items/{TAG}/u{uid}.parquet"; arr = np.full(recs[uid], 2, dtype=np.int8)
    t = pq.read_table(f, columns=["item_id", "l1_unit_row"]) if os.path.exists(f) else None
    if t is not None and t.num_rows:
        ur = np.asarray(t["l1_unit_row"]); arr[ur] = 0
    if uid in dupm: arr[np.array(dupm[uid])] = 1
    v1 = arr.copy()
    if t is not None and t.num_rows:
        for i, r in zip(t["item_id"].to_pylist(), np.asarray(t["l1_unit_row"]).tolist()):
            if i in no_body: arr[r] = 3
    for rev, a, rows in (("coverage-v1", v1, rows_v1), ("coverage-final", arr, rows_fin)):
        for lo, hi, c in runs(a):
            d, reason, detail = codes[c]
            rows.append(("pubchem-2d-sdf", uid, lo, hi, d, (hi - lo) if d == "item" else 0, reason, detail))
os.makedirs(OUT + "/coverage", exist_ok=True)
cols = ["l1_dataset", "unit_id", "row_lo", "row_hi", "disposition", "item_count", "reason", "detail"]
led = {}
for name, rows in (("coverage-v1", rows_v1), ("coverage-final", rows_fin)):
    t = pa.table({c: [r[i] for r in rows] for i, c in enumerate(cols)}); pq.write_table(t, f"{OUT}/coverage/{name}.parquet", compression="zstd")
    tot = sum(r[3] - r[2] for r in rows); by = {}
    for r in rows: by[(r[4], r[6])] = by.get((r[4], r[6]), 0) + r[3] - r[2]
    led[name] = dict(run_rows=len(rows), records=tot, denominator=sum(recs.values()), difference=sum(recs.values()) - tot, by_disposition={"%s/%s" % k: v for k, v in sorted(by.items(), key=str)})
R["ledger"] = led; log("ledger", led)
# protected floor recheck by full InChIKey on the final train items
pk = set(pq.read_table(P + "/protected_keys.parquet")["inchikey"].to_pylist())
n_tr = hit_rebuilt = hit_other = 0; split_cnt = {}
ai_keys = {}
for f in sorted(glob.glob(OUT + "/anchor_index/u*.parquet")):
    t = pq.read_table(f, columns=["cid", "inchikey", "unit_row"]); uid = os.path.basename(f)[1:-8]
    for c, k, r in zip(t["cid"].to_pylist(), t["inchikey"].to_pylist(), t["unit_row"].to_pylist()):
        if k in pk: ai_keys.setdefault(c, []).append((uid, r, k))
cid_final_hit = {}
for c, lst in ai_keys.items():
    sp = L.split_of("pubchem_cid", c)
    split_cnt[sp] = split_cnt.get(sp, 0) + 1
    item_id = "B:pubchem_cid:" + c
    if item_id in no_body: continue
    cid_final_hit[item_id] = "rebuilt_v3_base_withheld" if item_id in rebuilt else "UNHELD_ITEM"
R["protected_recheck"] = dict(full_key_cids_by_split=split_cnt, matches_with_a_final_item_all_splits=len(cid_final_hit),
                              of_which_rebuilt_v3_with_base_facets_withheld=sum(1 for v in cid_final_hit.values() if v.startswith("rebuilt")),
                              unheld_items_with_full_key_match_all_splits=sum(1 for v in cid_final_hit.values() if v == "UNHELD_ITEM"))
# patched items: facet kinds kept must exclude the base kinds
pi = [pq.read_table(f, columns=["facets_kept_by_kind", "recipe_version", "withheld_protected"]) for f in glob.glob(P + "/items/hold/u*.parquet") + glob.glob(P + "/items/holddt/u*.parquet")]
pi = [t for t in pi if t.num_rows]
base = 0; nrow = 0
for t in pi:
    for k in t["facets_kept_by_kind"].to_pylist():
        nrow += 1
        if any(x in json.loads(k) for x in ("structure", "names", "identifiers", "properties")): base += 1
R["patched_items"] = dict(rows=nrow, with_any_base_kind_kept=base)
# tokens
st = [json.load(open(f)) for f in glob.glob(OUT + "/stats/tokens/u*.json")]
if st:
    R["tokens_full_count"] = dict(units=len(st), items=sum(s["token_bodies"] for s in st), tokens=sum(s["tokens"] for s in st), bytes=sum(s["token_bytes"] for s in st),
                                  tokens_per_byte=sum(s["tokens"] for s in st) / sum(s["token_bytes"] for s in st), unit_seconds=sum(s["seconds"] for s in st),
                                  tokenizer="Qwen3.5-27B-h100-replica tokenizer.json, add_special_tokens=False; build3 bodies (before the isolation patch)")
# manifest
def fh(f):
    h = hashlib.sha256()
    with open(f, "rb") as fp:
        for b in iter(lambda: fp.read(1 << 24), b""): h.update(b)
    return f[len(OUT) + 1:], os.path.getsize(f), h.hexdigest()
files = [f for d in ("side", "cand", "relabel/build3", "coverage") for f in sorted(glob.glob(f"{OUT}/{d}/*.parquet"))] + sorted(glob.glob(f"{OUT}/items/{TAG}/*.parquet")) + sorted(glob.glob(f"{OUT}/facets/{TAG}/*.parquet")) \
        + sorted(glob.glob(P + "/*.parquet")) + sorted(glob.glob(P + "/items/hold*/*.parquet")) + sorted(glob.glob(P + "/facets/hold*/*.parquet")) + sorted(glob.glob(P + "/held_outcome/*.parquet")) + sorted(glob.glob(P + "/held_outcome/holddt/*.parquet"))
with Pool(int(float(os.environ.get("RESOURCE_CPU_CORES", 8)))) as p: fl = p.map(fh, files, chunksize=4)
def rows_of(f): return pq.ParquetFile(f).metadata.num_rows
man = dict(build_id="t9-05-cpd-20261111", seed=L.SEED, recipe=dict(id="cpd-pack", versions=[2, 3]),
           recipe_code_sha256={n: hashlib.sha256(open(f"{D}/code/{n}", "rb").read()).hexdigest() for n in ("cpdlib.py", "cpdlib_v3.py", "build_items.py", "prep_side.py", "relabel.py", "licreg.py")},
           inputs=dict(l1_catalog=units.CATALOG, l1_catalog_sha256=hashlib.sha256(open(units.CATALOG, "rb").read()).hexdigest(), l1_dataset="pubchem-2d-sdf", l1_units=len(us), l1_records=sum(recs.values()),
                       bridges="/nas/nas6/users/wzc/datasets/_l2_bridges/20261108-expansion (read) + 20261111-t905-chebi-pubchem (new)", protected_register="/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1/protected/molecules.json",
                       license_registry=hashlib.sha256(open(f"{D}/item-license-registry.json", "rb").read()).hexdigest()),
           files=[dict(path=a, bytes=b, sha256=c) for a, b, c in fl], row_counts={a: rows_of(f"{OUT}/{a}") for a, _, _ in fl},
           note="item rows: items/build3 minus patch/isolation_hold held_outcome(no_body) with held_outcome(rebuilt_v3) replaced by patch/isolation_hold/items/hold; checks.json, relabel_checks.json, final_checks.json written after this manifest are not listed")
tmp = OUT + "/manifest.json.tmp"; json.dump(man, open(tmp, "w"), indent=1); os.replace(tmp, OUT + "/manifest.json")
R["manifest_files"] = len(fl)
json.dump(R, open(OUT + "/final_checks.json", "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str)); log("done")
