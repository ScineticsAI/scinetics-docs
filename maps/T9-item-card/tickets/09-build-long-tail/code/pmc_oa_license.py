"""pmc-oa items: join item (pmcid, article_version) to the metadata fragments' license_code; hold recorded NC/SA/ND (additive patch/license_hold) and write coverage-final + checks.
usage: pmc_oa_license.py OUT"""
import collections, glob, json, os, re, sys
import pyarrow as pa, pyarrow.parquet as pq
OUT = sys.argv[1]
CAT = "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/pmc-oa-xml-txt-partial.parquet"
lic = {}; n_meta = 0; codes = collections.Counter(); dup = 0
for r in pq.read_table(CAT, columns=["output"]).to_pylist():
    for f in sorted(glob.glob(r["output"] + "/records/*.parquet")):
        t = pq.read_table(f, columns=["record_kind", "payload"]); kind = t["record_kind"].to_pylist(); p = t["payload"].combine_chunks().field("nodes").to_pylist()
        for k, nodes in zip(kind, p):
            if k != "source-metadata-fragment": continue
            d = {}
            for n in nodes:
                if n["name"] in ("pmcid", "version", "license_code", "pmid") and n["kind"] != "object" and n["name"] not in d: d[n["name"]] = n["text"]
            n_meta += 1
            key = (d.get("pmcid"), d.get("version"))
            if key in lic and lic[key] != d.get("license_code"): dup += 1
            lic[key] = d.get("license_code"); codes[d.get("license_code")] += 1
HOLD = re.compile(r"(^|[ -])(NC|SA|ND)($|[ -])", re.I)
held_rows = []; dist = collections.Counter(); nomatch = 0; nitems = 0; recs_held = set(); recs = set()
for f in sorted(glob.glob(OUT + "/items/*.parquet")):
    t = pq.read_table(f, columns=["item_id", "l1_record_id", "l1_part", "l1_row", "pmcid", "article_version", "split"]).to_pylist()
    for x in t:
        nitems += 1; recs.add(x["l1_record_id"]); c = lic.get((x["pmcid"], x["article_version"]), "__no_metadata__")
        dist[c] += 1
        if c == "__no_metadata__": nomatch += 1
        elif c and HOLD.search(c):
            held_rows.append((x["item_id"], x["l1_record_id"], x["l1_part"], x["l1_row"], x["split"], c)); recs_held.add(x["l1_record_id"])
os.makedirs(OUT + "/patch/license_hold", exist_ok=True)
pq.write_table(pa.table({k: [r[i] for r in held_rows] for i, k in enumerate(["item_id", "l1_record_id", "l1_part", "l1_row", "split", "recorded_license"])}), OUT + "/patch/license_hold/license_hold.parquet", compression="zstd")
res = dict(metadata_records=n_meta, metadata_distinct_pmcid_version=len(lic), conflicting_duplicates=dup, license_code_distribution_metadata=dict(codes.most_common()), items=nitems, items_by_license_code=dict(dist.most_common()),
           items_without_metadata_match=nomatch, held_items=len(held_rows), held_records=len(recs_held), item_records=len(recs), rule="license_code containing NC, SA or ND as a hyphen/space-delimited token -> license_hold")
json.dump(res, open(OUT + "/checks_license.json", "w"), indent=1); print(json.dumps(res, indent=1))
