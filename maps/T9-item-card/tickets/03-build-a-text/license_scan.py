#!/usr/bin/env python3
"""Read-only: recorded licence strings in L1 metadata of the A groups. usage: license_scan.py OUT.json
Full scan of the licence field for pes2o-v3 (extra_fields_json metadata.oa_license), pmc-common-pile (metadata.license),
biorxiv-abstracts-api-partial (payload.license); for every other group: licence-like column names in every unit's first file and
licence-like keys in the extra_fields_json of the first row group of every unit (all keys seen, counted)."""
import collections, glob, json, multiprocessing as mp, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_a as B, pyarrow.parquet as pq, pyarrow as pa
pa.set_cpu_count(1)
W = ("licen", "right", "copyright")
def walk(d, p, acc):
    for k, v in d.items():
        if isinstance(v, dict): walk(v, p + k + ".", acc)
        elif any(w in k.lower() for w in W): acc[p + k][str(v)[:120]] += 1
def job(u):
    ds = u["ds"]; acc = collections.defaultdict(collections.Counter); cols = set(); rows = 0
    files = sorted(glob.glob(u["output"] + "/records/*.parquet"))
    full = ds in ("pes2o-v3", "pmc-common-pile", "biorxiv-abstracts-api-partial")
    for fi, f in enumerate(files if full else files[:1]):
        pf = pq.ParquetFile(f); names = pf.schema_arrow.names; pay = "payload" in names
        keys = [x.name for x in pf.schema_arrow.field("payload").type] if pay else names
        cols |= {k for k in keys if any(w in k.lower() for w in W)}
        rg = range(pf.metadata.num_row_groups) if full else [0]
        for g in rg:
            want = [("payload." if pay else "") + c for c in keys if c == "extra_fields_json" or (c in cols)]
            if not want: break
            t = pf.read_row_group(g, columns=want, use_threads=False)
            if pay: p = t.column("payload").combine_chunks(); get = lambda c: p.field(c).to_pylist()
            else: get = lambda c: t.column(c).to_pylist()
            for c in keys:
                if c in cols and c != "extra_fields_json":
                    for v in get(c): acc["col:" + c][str(v)[:120]] += 1
            if "extra_fields_json" in keys:
                for x in get("extra_fields_json"):
                    rows += 1
                    try: walk(json.loads(x or "{}"), "extra.", acc)
                    except Exception: acc["extra.<unparsable>"]["x"] += 1
    return ds, {k: dict(v) for k, v in acc.items()}, sorted(cols), rows, len(files)
if __name__ == "__main__":
    units = [u for u in B.list_units(list(B.CFG)) if not u["skip"]]
    res = collections.defaultdict(lambda: dict(fields=collections.defaultdict(collections.Counter), cols=set(), rows=0, units=0))
    with mp.Pool(int(os.environ.get("RESOURCE_CPU_CORES", 16))) as p:
        for ds, acc, cols, rows, nf in p.imap_unordered(job, units, chunksize=1):
            r = res[ds]; r["cols"] |= set(cols); r["rows"] += rows; r["units"] += 1
            for k, v in acc.items(): r["fields"][k].update(v)
    out = {ds: dict(units=r["units"], extra_rows_parsed=r["rows"], licence_like_columns=sorted(r["cols"]),
                    fields={k: dict(v.most_common(40)) | {"<n_distinct>": len(v)} for k, v in r["fields"].items()}) for ds, r in res.items()}
    json.dump(out, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("done", {ds: o["units"] for ds, o in out.items()})
