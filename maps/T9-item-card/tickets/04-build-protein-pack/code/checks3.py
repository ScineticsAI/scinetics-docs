#!/usr/bin/env python3
"""T9-04: (a) fresh-vs-main item tables compared column by column (which columns differ), (b) seed isolation rerun (categoriser fixed:
the trailing '.' of the Cross-references line was not stripped). usage: checks3.py"""
import glob, hashlib, json, os, subprocess, sys
from pathlib import Path
import pyarrow.parquet as pq
HERE = Path(__file__).resolve().parent
B = '/nas/nas3/users/wzc/datasets/training-items-v1/prot-pack-s20261111'
C2 = B + '-checks2'
RES = HERE.parent / 'results'
out = {}
for name in ('swiss', 'trembl_808a'):
    cols_diff, n = {}, 0
    for f in sorted(glob.glob('%s/fresh-%s/items/B/prot-pack-v1/*.parquet' % (C2, name))):
        a = pq.read_table(f); b = pq.read_table(B + '/items/B/prot-pack-v1/' + os.path.basename(f))
        assert a.num_rows == b.num_rows; n += a.num_rows
        for c in a.column_names:
            if a[c].to_pylist() != b[c].to_pylist():
                cols_diff[c] = cols_diff.get(c, 0) + 1
    h = []
    for f in sorted(glob.glob('%s/fresh-%s/items/B/prot-pack-v1/*.parquet' % (C2, name))):
        a = pq.read_table(f).drop(['recipe_code_sha256']); b = pq.read_table(B + '/items/B/prot-pack-v1/' + os.path.basename(f)).drop(['recipe_code_sha256'])
        h.append(a.equals(b))
    a_rc = set(pq.read_table(f, columns=['recipe_code_sha256'])['recipe_code_sha256'][0].as_py() for f in glob.glob('%s/fresh-%s/items/B/prot-pack-v1/*.parquet' % (C2, name)))
    b_rc = set(pq.read_table(f, columns=['recipe_code_sha256'])['recipe_code_sha256'][0].as_py() for f in glob.glob(B + '/items/B/prot-pack-v1/uniprot-swiss-prot*.parquet')[:3])
    out[name] = {'rows': n, 'files_with_column_differences': cols_diff, 'files_equal_when_recipe_code_sha256_dropped': sum(h), 'files': len(h),
                 'recipe_code_sha256_fresh': sorted(a_rc), 'recipe_code_sha256_main_sample': sorted(b_rc)}
r = subprocess.run(['/nas/nas8/users/wzc/envs/scinetics-data/bin/python', '-I', 'seed_isolate.py', B, B + '-checks/seed-20261112-trembl_808a', str(RES / 'seed_isolate.json'), '1000'], cwd=str(HERE), capture_output=True, text=True)
out['seed_isolate'] = json.load(open(RES / 'seed_isolate.json')) if r.returncode == 0 else {'err': r.stderr[-500:]}
json.dump(out, open(RES / 'checks3.json', 'w'), indent=1)
print(json.dumps(out)[:2000])
