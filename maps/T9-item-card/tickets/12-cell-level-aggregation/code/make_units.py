"""T9-12 stage 0b: unit table of the scope (expression-atlas-human + change-seq): classification, alias resolution, reading target. -> out/units.parquet"""
import sys, glob, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classify
import pyarrow as pa, pyarrow.parquet as pq
CAT = "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/nas4-supplemental.parquet"
allrows = pq.read_table(CAT).to_pylist()
bykey = {r["key"]: r for r in allrows}
scope = pa.concat_tables([pq.read_table(f"out/scan/rows_{i}.parquet") for i in (0, 1)]).to_pylist()
scope.sort(key=lambda r: r["cat_row"])
out = []; bad = []
for r in scope:
    c = classify.classify(r["source_uri"])
    read_key, read_out, alias_of = r["key"], r["output"], None
    if r["dedup_class"]:
        ck = r["dedup_canonical_key"]; cr = bykey.get(ck)
        if cr is None or not os.path.isdir(cr["output"]) or cr["records"] != r["records"]:
            bad.append((r["key"], ck, cr and cr["records"], r["records"])); read_key = None; read_out = None
        else:
            read_key, read_out, alias_of = ck, cr["output"], ck
    elif not r["exists"]:
        bad.append((r["key"], None, None, r["records"])); read_key = None; read_out = None
    out.append(dict(cat_row=r["cat_row"], key=r["key"], source_uri=r["source_uri"], records=r["records"], bytes=r["bytes"], schema_version=r["schema_version"],
                    dedup_class=r["dedup_class"], group=c["group"], exp=c["exp"], kind=c["kind"], variant=c["variant"], read_key=read_key, read_output=read_out, alias_of=alias_of,
                    canonical_in_scope=bool(alias_of and alias_of in {x["key"] for x in scope})))
pq.write_table(pa.Table.from_pylist(out), "out/units.parquet")
print(len(out), "unresolved", len(bad), bad[:5])
