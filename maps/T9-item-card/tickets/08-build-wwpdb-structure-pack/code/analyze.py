#!/usr/bin/env python3
"""T9-08 counts from the tables (final item set = v1 items with the v2 patch replacing same item_id). usage: analyze.py BUILD_DIR OUT_JSON"""
import glob, json, os, sys, collections
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
b, outp = sys.argv[1:3]
HOLD = set(json.load(open(b + "/patch/hold/isolation_hold_ids.json"))) if os.path.exists(b + "/patch/hold/isolation_hold_ids.json") else set()
def rd(pat, cols=None):
    fs = sorted(glob.glob(pat))
    return pa.concat_tables([pq.read_table(f, columns=cols) for f in fs]) if fs else None
cols = ["item_id", "n_bytes", "n_chars", "split", "facets_truncated", "facets_total_by_kind", "facets_kept_by_kind", "recipe_version", "withheld_protected", "n_atoms",
        "coord_lines_total", "coord_lines_kept", "n_fragments", "method", "license_id", "evidence_best", "evidence_worst", "n_facets", "content_sha256"]
v1 = rd(b + "/items/B/struct-pack-v1/*.parquet", cols).to_pydict()
p = rd(b + "/patch/items/B/struct-pack-v2-protected/*.parquet", cols)
p = p.to_pydict() if p is not None else {c: [] for c in cols}
pids = set(p["item_id"])
keep = [i for i, x in enumerate(v1["item_id"]) if x not in pids]
F = {c: [v1[c][i] for i in keep] + p[c] for c in cols}
R0 = {"v1_all_coord_lines_total": int(sum(v1["coord_lines_total"])), "v1_all_coord_lines_kept": int(sum(v1["coord_lines_kept"]))}
if HOLD:
    k2 = [i for i, x in enumerate(F["item_id"]) if x not in HOLD]
    F = {c: [F[c][i] for i in k2] for c in cols}
n = len(F["item_id"]); R = dict(R0, isolation_hold_items=len(HOLD))
R.update({"items_final": n, "items_v1_segment": len(v1["item_id"]), "items_patch_v2": len(p["item_id"]), "distinct_item_ids": len(set(F["item_id"]))})
nb = np.array(F["n_bytes"], dtype=np.int64); nc = np.array(F["n_chars"], dtype=np.int64)
R["body_bytes"] = int(nb.sum()); R["body_chars"] = int(nc.sum()); R["body_bytes_pct"] = {str(q): float(np.percentile(nb, q)) for q in (10, 50, 90, 99, 100)}
R["mean_bytes"] = float(nb.mean())
R["splits"] = dict(collections.Counter(F["split"])); R["license_ids"] = dict(collections.Counter(F["license_id"]))
R["truncated_items"] = int(sum(F["facets_truncated"]))
R["methods"] = dict(collections.Counter(F["method"]).most_common(8))
kt, kk, over = collections.Counter(), collections.Counter(), collections.Counter()
ctr_tr = collections.Counter()
for t, k, v, w, ctot, ckept in zip(F["facets_total_by_kind"], F["facets_kept_by_kind"], F["recipe_version"], F["withheld_protected"], F["coord_lines_total"], F["coord_lines_kept"]):
    t, k = json.loads(t), json.loads(k)
    for a, x in t.items(): kt[a] += x
    for a, x in k.items(): kk[a] += x
    for a in ("entity", "ligand", "uniprot", "literature"):
        if t.get(a, 0) > k.get(a, 0): over[a] += 1
    if v == 1 and ctot > ckept: ctr_tr["coord_lines_cut"] += 1
R["facets_total_by_kind"] = dict(kt); R["facets_kept_by_kind"] = dict(kk); R["items_with_kind_truncated"] = dict(over); R["coord_cut_items_v1"] = ctr_tr["coord_lines_cut"]
cl = np.array([x for x, v in zip(F["coord_lines_total"], F["recipe_version"]) if v == 1], dtype=np.int64); ck = np.array([x for x, v in zip(F["coord_lines_kept"], F["recipe_version"]) if v == 1], dtype=np.int64)
R["coord_lines_total_sum_v1"] = int(cl.sum()); R["coord_lines_kept_sum_v1"] = int(ck.sum())
R["n_atoms_sum"] = int(sum(x or 0 for x in F["n_atoms"]))
R["entries_with_fragments"] = int(sum(1 for x in F["n_fragments"] if x)); R["fragments_sum"] = int(sum(F["n_fragments"]))
# tokens (exact, from the tokens/ side tables of this build; patch tokens replace)
tk = rd(b + "/tokens/struct-pack-v1/*.parquet")
if tk is not None:
    d = dict(zip(tk["item_id"].to_pylist(), tk["n_tokens"].to_pylist()))
    pt = rd(b + "/patch/tokens/struct-pack-v2-protected/*.parquet")
    if pt is not None: d.update(dict(zip(pt["item_id"].to_pylist(), pt["n_tokens"].to_pylist())))
    tot = sum(d[i] for i in F["item_id"]); R["tokens_exact"] = int(tot); R["tokens_items_counted"] = len(d); R["tokens_per_byte"] = tot / R["body_bytes"]
# disk
def du(pat): return sum(os.path.getsize(f) for f in glob.glob(pat))
R["disk_bytes"] = dict(items_v1=du(b + "/items/B/struct-pack-v1/*.parquet"), facets_v1=du(b + "/facets/B/struct-pack-v1/*.parquet"),
                       items_patch=du(b + "/patch/items/B/struct-pack-v2-protected/*.parquet"), facets_patch=du(b + "/patch/facets/B/struct-pack-v2-protected/*.parquet"),
                       coverage=du(b + "/coverage/*.parquet"))
st = [json.load(open(f)) for f in glob.glob(b + "/stats/*.json")]
R["l1"] = dict(records=sum(s["records"] for s in st), v3_bytes=sum(s["l1_bytes"] for s in st), units=len(st))
R["ratios"] = dict(body_bytes_over_l1_v3_bytes=R["body_bytes"] / R["l1"]["v3_bytes"], item_table_plus_facets_over_l1_v3_bytes=(R["disk_bytes"]["items_v1"] + R["disk_bytes"]["facets_v1"] + R["disk_bytes"]["items_patch"] + R["disk_bytes"]["facets_patch"]) / R["l1"]["v3_bytes"],
                   items_over_l1_records=n / R["l1"]["records"])
fv = rd(b + "/facets/B/struct-pack-v1/*.parquet", ["facet_kind", "state", "uniprot_acc", "pmid", "comp_id", "item_id"])
R["facet_rows_v1"] = dict(collections.Counter(fv["facet_kind"].to_pylist()))
R["distinct_uniprot_acc"] = len(set(x for x in fv["uniprot_acc"].to_pylist() if x)); R["distinct_pmid"] = len(set(x for x in fv["pmid"].to_pylist() if x)); R["distinct_comp_id"] = len(set(x for x in fv["comp_id"].to_pylist() if x))
R["items_with_uniprot"] = len(set(i for i, k in zip(fv["item_id"].to_pylist(), fv["facet_kind"].to_pylist()) if k == "uniprot"))
R["items_with_pmid"] = len(set(i for i, x in zip(fv["item_id"].to_pylist(), fv["pmid"].to_pylist()) if x))
json.dump(R, open(outp, "w"), indent=1); print(json.dumps(R, indent=1))
