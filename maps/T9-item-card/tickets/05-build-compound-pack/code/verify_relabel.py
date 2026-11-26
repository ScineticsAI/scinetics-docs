"""Verify the relabel: (1) table covers every item of items/build3 exactly once; (2) per-verdict counts; (3) on the 12 rebuild units,
a registry-mode build with the desk registry (tag lickcheck) has identical content_sha256/n_bytes/facets_kept_by_kind to build3 and
identical license fields to the relabel table; (4) ledger arithmetic. Writes OUT/relabel_checks.json."""
import glob, json, os, collections
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
OUT = os.environ.get("T905_OUT", "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111"); TAG = "build3"
R = {}
n_items = n_rel = 0; verdict = collections.Counter(); lids = collections.Counter(); mism = 0; units_missing = []
for f in sorted(glob.glob(f"{OUT}/items/{TAG}/u*.parquet")):
    u = os.path.basename(f); a = pq.read_table(f, columns=["item_id"]); n_items += a.num_rows
    rf = f"{OUT}/relabel/{TAG}/{u}"
    if a.num_rows == 0: continue
    if not os.path.exists(rf): units_missing.append(u); continue
    b = pq.read_table(rf); n_rel += b.num_rows
    if a["item_id"].to_pylist() != b["item_id"].to_pylist(): mism += 1
    for v in pc.value_counts(b["license_verdict"]).to_pylist(): verdict[v["values"]] += v["counts"]
    for v in pc.value_counts(b["license_id"]).to_pylist(): lids[v["values"]] += v["counts"]
R["table"] = dict(items_in_build=n_items, rows_in_relabel=n_rel, units_missing=units_missing, units_with_item_id_order_mismatch=mism, verdict=dict(verdict), license_id=dict(lids))
# (3) body unchanged on 12 units
same = n = bad = 0; lic_bad = 0
for f in sorted(glob.glob(f"{OUT}/items/lickcheck/u*.parquet")):
    u = os.path.basename(f)
    cols = ["item_id", "content_sha256", "n_bytes", "facets_kept_by_kind", "facets_total_by_kind", "recipe_code_sha256"]
    a = pq.read_table(f"{OUT}/items/{TAG}/{u}", columns=cols); b = pq.read_table(f, columns=cols)
    n += a.num_rows
    if not a.equals(b): bad += 1
    lc = pq.read_table(f, columns=["item_id", "license_id", "license_ids", "license_verdict", "license_mode"]); rl = pq.read_table(f"{OUT}/relabel/{TAG}/{u}", columns=["item_id", "license_id", "license_ids", "license_verdict", "license_mode"])
    if not lc.equals(rl): lic_bad += 1
R["body_unchanged_check"] = dict(units=len(glob.glob(f"{OUT}/items/lickcheck/u*.parquet")), items_compared=n, units_with_any_difference=bad, units_where_relabel_differs_from_registry_mode_build=lic_bad,
                                 compared_columns="item_id, content_sha256, n_bytes, facets_kept_by_kind, facets_total_by_kind, recipe_code_sha256")
st = [json.load(open(f)) for f in glob.glob(f"{OUT}/stats/lickcheck/u*.json")]
R["registry_mode_with_desk_registry_on_12_units"] = dict(records=sum(s["records"] for s in st), items=sum(s["items"] for s in st), core_withheld=sum(s["core_withheld"] for s in st))
c = json.load(open(f"{OUT}/checks.json"))["coverage"]
R["ledger"] = dict(denominator=c["denominator_l1_records"], items=c["items"], dup_cid=c["dup_cid"], missing_core=c["missing_core"], core_withheld_now=0, difference=c["denominator_l1_records"] - c["items"] - c["dup_cid"] - c["missing_core"])
json.dump(R, open(OUT + "/relabel_checks.json", "w"), indent=1); print(json.dumps(R, indent=1))
