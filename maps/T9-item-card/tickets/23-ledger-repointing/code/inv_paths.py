"""T9-23 step 1e: collect every distinct filesystem path that T9 files cite as an L1 unit (v2 or v3 form): A stats .l1_output (all stats json),
t9-10 src_units.output, t9-10 parts.unit, t9-16 ppi_interface ledger record_id (path#row -> unit dir).  out: results/cited_paths.csv (source,path)."""
import json, glob, csv, sys, os, re, duckdb
R6 = '/nas/nas6/users/wzc/datasets/training-items-v1/'
rows = set()
for f in glob.glob(R6 + 'a-20261111-r1/stats/*/*.json'):
    try:
        v = json.load(open(f)).get('l1_output')
        if isinstance(v, str): rows.add(('A stats.l1_output', v))
    except Exception: pass
con = duckdb.connect(); con.execute('set threads=1')
for src, q in (('t9-10 src_units.output', f"select distinct output from '{R6}t9-10-prot-facets-20261111/src_units.parquet'"),
               ('t9-10 parts.unit', f"select distinct unit from '{R6}t9-10-prot-facets-20261111/parts.parquet'"),
               ('t9-16 ppi_interface ledger record_id (unit dir)', f"select distinct regexp_replace(record_id,'/records/.*$','') from '{R6}t9-16-facets-20261112/ledger/ppi_interface/*.parquet'")):
    for (p,) in con.execute(q).fetchall(): rows.add((src, p))
w = csv.writer(open(sys.argv[1], 'w')); w.writerow(['source', 'path', 'exists'])
for s, p in sorted(rows): w.writerow([s, p, os.path.exists(p)])
print(len(rows))
