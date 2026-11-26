"""pmc-oa final ledger (additive; items/ untouched): record-level dispositions after license_hold and isolation_hold, plus manifest of files with sha256, checks.json.
A record is excluded when ALL its chunks are held (license: all chunks of the record; isolation: all chunks). Partially isolation-held records stay referenced (counted)."""
import collections, glob, hashlib, json, os, sys
import pyarrow as pa, pyarrow.parquet as pq
OUT = sys.argv[1]
items = {}; rec_chunks = collections.Counter()
for f in sorted(glob.glob(OUT + "/items/*.parquet")):
    t = pq.read_table(f, columns=["item_id", "l1_record_id", "split"]).to_pylist()
    for x in t: items[x["item_id"]] = (x["l1_record_id"], x["split"]); rec_chunks[x["l1_record_id"]] += 1
lic = set()
for _f in glob.glob(OUT + "/patch/license_hold/*.parquet"): lic |= set(pq.read_table(_f)["item_id"].to_pylist())
iso = set()
for f in glob.glob(OUT + "/patch/isolation_hold/*.parquet"): iso |= set(pq.read_table(f)["item_id"].to_pylist())
held = lic | iso; by_rec = collections.Counter(items[i][0] for i in held if i in items)
full_lic = collections.Counter(items[i][0] for i in lic); full_iso = collections.Counter(items[i][0] for i in iso if i not in lic)
excl_rec = {r for r, n in by_rec.items() if n == rec_chunks[r]}
lic_rec = {r for r in excl_rec if full_lic[r] > 0}; iso_only = excl_rec - lic_rec
base = collections.Counter()
for f in glob.glob(OUT + "/coverage/*.parquet"):
    t = pq.read_table(f).to_pylist()
    for r in t: base[r["reason"]] += r["n"]
total = sum(base.values()); item_rec = base["item"]
res = dict(total_records=total, catalog_records=318669, difference=318669 - total, base_reasons=dict(base),
           items=len(items), license_held_items=len(lic), isolation_held_items=len(iso), isolation_held_items_not_license_held=len(iso - lic), held_items_union=len(held),
           records_fully_held_license=len(lic_rec), records_fully_held_isolation_only=len(iso_only), records_partially_held=sum(1 for r, n in by_rec.items() if n < rec_chunks[r]),
           final_item_referenced_records=item_rec - len(excl_rec),
           final_reasons=dict(base, item=item_rec - len(excl_rec), license_hold=len(lic_rec), isolation_hold=len(iso_only)))
res["final_sum"] = sum(res["final_reasons"].values()); res["final_difference"] = 318669 - res["final_sum"]
iso_split = collections.Counter(items[i][1] for i in iso if i in items)
res["isolation_held_by_split"] = dict(iso_split); res["license_held_by_split"] = dict(collections.Counter(items[i][1] for i in lic))
res["items_by_split"] = dict(collections.Counter(v[1] for v in items.values()))
json.dump(res, open(OUT + "/checks_r2.json", "w"), indent=1)
man = []
for f in sorted(glob.glob(OUT + "/**/*", recursive=True)):
    if os.path.isfile(f) and "_superseded" not in f and not f.endswith("manifest.json") and not f.endswith("manifest_r2.json"):
        man.append(dict(path=os.path.relpath(f, OUT), bytes=os.path.getsize(f), sha256=hashlib.sha256(open(f, "rb").read()).hexdigest()))
json.dump(dict(build_id="t9-09-pmc-oa-20261111", seed=20261111, files=man), open(OUT + "/manifest_r2.json", "w"), indent=1)
print(json.dumps(res, indent=1))
