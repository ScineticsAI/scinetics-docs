"""T9-19 retag table: per built kind the tag class (copied from licence-registry.t919.json, itself copied from the T9-13 retag table), item/section counts counted from the built tables."""
import glob, json, os, sys
import pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.environ.get("T919_OUT", "/nas/nas6/users/wzc/datasets/training-items-v1/t9-19-relmeas-20261112")
reg = json.load(open(HERE + "/../licence-registry.t919.json"))["sources"]
def cnt(pat, col):
    n = 0; c = {}
    for f in glob.glob(pat):
        t = pq.read_table(f, columns=[col]); n += t.num_rows
        for v in t[col].to_pylist(): c[v] = c.get(v, 0) + 1
    return n, c
rows = []
for kind, src, pat in (("ligand_affinity", "M03", O + "/seg/ligand_affinity/*.parquet"), ("bdb_measure", "C02", O + "/seg/bdb_measure/*.parquet"),
                       ("aseq", "M04", O + "/items/B/rel-pack-v1/aseq/*.parquet"), ("stab", "M05", O + "/items/B/rel-pack-v1/stab/*.parquet")):
    n, c = cnt(pat, "license_id"); rows.append(dict(kind=kind, source_row=src, rows=n, tag_counts=c, tag_class_registry=reg[src]["tag_class"], license_string=reg[src]["license_string"], evidence=reg[src]["evidence"]))
json.dump(dict(licence_use="internal non-commercial research only", source="licence-registry.t919.json (copied from 13-licence-verification/licence-retag-sources.json)", kinds=rows), open(HERE + "/../licence-retag.t919.json", "w"), indent=1, ensure_ascii=False)
with open(HERE + "/../licence-retag.t919.md", "w") as f:
    f.write("# T9-19 retag table (tag class per built kind; strings and evidence copied from the T9-13 table, not typed)\n\n| kind | T9-13 row | rows (sections or pages) | tag class | licence string found | evidence |\n|---|---|---:|---|---|---|\n")
    for r in rows: f.write("| %s | %s | %s | %s | %s | %s |\n" % (r["kind"], r["source_row"], format(r["rows"], ","), r["tag_class_registry"], r["license_string"].replace("|", "/").replace("\n", " "), r["evidence"].replace("|", "/")))
    f.write("\nAn item that carries several appended sections takes the strictest class among them (INTERNAL_RESEARCH_USER_APPROVED is stricter than CLEAN_ALLOW); the cpd-pack base item's own tag is in the T9-05 retag table.\n")
print([(r["kind"], r["rows"], r["tag_counts"]) for r in rows])
