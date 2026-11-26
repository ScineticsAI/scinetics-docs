"""All numbers of the Answer from the finished tables. usage: numbers16.py OUT BANDS OUTJSON"""
import duckdb, glob, json, os, sys
out, bands, oj = sys.argv[1:4]
con = duckdb.connect(); con.execute("PRAGMA threads=16; PRAGMA memory_limit='60GB'")
R = {}
for base in (out, bands):
    for d in sorted(glob.glob(base + "/seg/*")):
        k = os.path.basename(d)
        r = con.execute("SELECT count(*), count(DISTINCT item_id), sum(n_bytes), sum(n_atoms), sum(n_heavy), sum(n_kept), count(*) FILTER (WHERE truncated), max(n_bytes), max(n_heavy) FROM read_parquet('%s/*.parquet', union_by_name=true)" % d).fetchone()
        R[("main:" if base == out else "bands:") + k] = dict(rows=r[0], items=r[1], text_bytes=int(r[2]), atoms=int(r[3] or 0), heavy=int(r[4] or 0), lines_kept=int(r[5] or 0), truncated_rows=r[6], max_section_bytes=r[7], max_heavy_atoms=r[8],
                                                       disk_bytes=sum(os.path.getsize(f) for f in glob.glob(d + "/*.parquet")), parts=len(glob.glob(d + "/*.parquet")))
R["disk_main"] = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(out) for f in fs)
R["disk_bands"] = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(bands) for f in fs)
json.dump(R, open(oj, "w"), indent=1); print(json.dumps(R, indent=1)[:6000])
