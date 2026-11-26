"""T9-23 step 1f: resolve_many (T2-27 ops/l1_v3/v2_resolver.py, read-only, no edit) on every distinct cited path, against one catalog.
usage: inv_resolve.py <catalog dir> <out.csv>.  Single thread.  Also reports whether a path equals units.v3_unit (v3-form citations)."""
import sys, csv, time
sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3')
import pyarrow.parquet as pq
import v2_resolver as R
cat = sys.argv[1]
v3units = set(pq.read_table(cat + '/units.parquet', columns=['v3_unit']).column(0).to_pylist())
rows = list(csv.DictReader(open('results/cited_paths.csv')))
w = csv.writer(open(sys.argv[2], 'w')); w.writerow(['source', 'path', 'exists', 'status', 'reason', 'is_v3_unit_in_catalog', 'catalog_members_sha256'])
t = time.time(); n = 0
for r in rows:
    res = R.resolve(r['path'], catalog_dir=cat)
    w.writerow([r['source'], r['path'], r['exists'], res.status, (res.reason or '')[:160], r['path'].split('/records/')[0] in v3units, res.catalog.get('members_sha256')])
    n += 1
    if n % 500 == 0: print(n, time.time() - t, flush=True)
print('done', n, time.time() - t)
