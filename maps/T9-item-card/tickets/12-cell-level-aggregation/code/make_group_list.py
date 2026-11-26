"""T9-12 group list (before building). Reads out/scan/rows_*.parquet (stat-only scan job t912-scan) and writes group-list.csv and the numbers for group-list.md."""
import sys, csv, collections, json
sys.path.insert(0, "code")
import classify
import pyarrow.parquet as pq, pyarrow as pa
t = pa.concat_tables([pq.read_table(f"out/scan/rows_{i}.parquet") for i in (0, 1)]).to_pylist()
A = collections.defaultdict(lambda: dict(units=0, records=0, bytes=0, alias_units=0, alias_records=0))
for r in t:
    c = classify.classify(r["source_uri"]); k = (c["group"], c["kind"]); a = A[k]
    a["units"] += 1; a["records"] += r["records"]; a["bytes"] += r["bytes"]
    if r["dedup_class"]: a["alias_units"] += 1; a["alias_records"] += r["records"]
json.dump({f"{k[0]}|{k[1]}": v for k, v in A.items()}, open("out/group_numbers.json", "w"), indent=1)
tot = sum(v["records"] for v in A.values()); print("total", tot, sum(v["bytes"] for v in A.values()))
for k, v in sorted(A.items(), key=lambda x: -x[1]["records"]): print(k, v)
