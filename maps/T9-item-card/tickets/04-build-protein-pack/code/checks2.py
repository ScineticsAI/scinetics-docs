#!/usr/bin/env python3
"""T9-04 follow-up checks: (1) fresh same-seed rebuild into new dirs (no skip) + table hash comparison, (2) fresh patch rebuild,
(3) patch floor + exact confirmation, (4) final coverage ledger (coverage-final/), (5) replay of patch items, (6) seed isolation.
usage: checks2.py PROCS"""
import glob, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
import duckdb, pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
PY = '/nas/nas8/users/wzc/envs/scinetics-data/bin/python'
B = '/nas/nas3/users/wzc/datasets/training-items-v1/prot-pack-s20261111'
C2 = '/nas/nas3/users/wzc/datasets/training-items-v1/prot-pack-s20261111-checks2'
RES = HERE.parent / 'results'
procs = sys.argv[1]
out = {}


def run(args):
    t = time.time(); r = subprocess.run([PY, '-I'] + args, cwd=str(HERE), capture_output=True, text=True)
    return r.returncode, r.stdout[-400:], r.stderr[-400:], round(time.time() - t, 1)


def tab_hash(files):
    h = hashlib.sha256()
    for f in sorted(files):
        t = pq.read_table(f); h.update(os.path.basename(f).encode()); h.update(str(t.num_rows).encode())
        for c in t.column_names:
            h.update(c.encode()); h.update(b'' if c == 'build_id' else str(t[c].to_pylist()).encode())
    return h.hexdigest()


assert not os.path.exists(C2), 'fresh dir must not exist'
# (1) fresh rebuild of the main pack subset
for name, flt in (('swiss', 'uniprot-swiss-prot'), ('trembl_808a', 'input-808a26734df1944d')):
    d = '%s/fresh-%s' % (C2, name)
    rc = run(['build_part.py', '--out', d, '--seed', '20261111', '--build-id', 'chk', '--protected-dir', B + '/protected', '--part-filter', flt, '--procs', procs])
    built = int(rc[1].split('items=')[1].split()[0]) if 'items=' in rc[1] else None
    out['fresh_' + name] = {'rc': rc[0], 'sec': rc[3], 'builder_stdout_tail': rc[1].strip().splitlines()[-1] if rc[1].strip() else ''}
    for sub in ('items/B/prot-pack-v1', 'facets/B/prot-pack-v1', 'coverage'):
        new = sorted(glob.glob('%s/%s/*.parquet' % (d, sub))); old = [B + '/' + sub + '/' + os.path.basename(f) for f in new]
        out['fresh_%s_%s' % (name, sub.split('/')[0])] = {'files': len(new), 'rows': sum(pq.ParquetFile(f).metadata.num_rows for f in new),
              'table_hash_new': tab_hash(new)[:16], 'table_hash_main': tab_hash(old)[:16], 'identical': tab_hash(new) == tab_hash(old)}
# (2) fresh patch rebuild (whole patch, new dir)
d = C2 + '/fresh-patch'
rc = run(['build_patch.py', '--out', d, '--seed', '20261111', '--build-id', 'prot-pack-s20261111-patch1', '--protected-dir', B + '/protected', '--procs', procs, '--stats-from', B])
out['fresh_patch'] = {'rc': rc[0], 'sec': rc[3], 'tail': rc[1].strip().splitlines()[-1]}
for sub in ('items/B/prot-pack-v2-nosec', 'facets/B/prot-pack-v2-nosec', 'coverage-patch'):
    new = sorted(glob.glob('%s/%s/*.parquet' % (d, sub))); old = [B + '/' + sub + '/' + os.path.basename(f) for f in new]
    out['fresh_patch_' + sub.split('/')[0]] = {'files': len(new), 'rows': sum(pq.ParquetFile(f).metadata.num_rows for f in new),
          'identical': tab_hash(new) == tab_hash(old), 'main_files': len(glob.glob(B + '/' + sub + '/*.parquet'))}
# (3) patch floor
st = [json.load(open(f)) for f in glob.glob(B + '/stats-patch/*.json')]
full = set(json.load(open(B + '/protected/seqB_full.json')))
hits = [h for s in st for h in s['floor_hit_hashes']]
out['patch_floor'] = {'patch_items': sum(s['items'] for s in st), 'records_with_protected_sequence': sum(s['protected_hit_records'] for s in st),
                      'train_lines_ge32_plus_whole_body_checked': sum(s['line_checks'] for s in st), 'prefix_hits': len(hits),
                      'exact_hits_vs_full_digest_list': sum(1 for h in hits if h in full)}
# (4) final coverage ledger
con = duckdb.connect(); con.execute("PRAGMA threads=16; PRAGMA memory_limit='40GB'")
os.makedirs(B + '/coverage-final', exist_ok=True)
con.execute("""COPY (SELECT l1_dataset, unit, row_lo, row_hi, disposition, reason FROM read_parquet('%s/coverage/*.parquet') WHERE reason <> 'core_withheld'
   UNION ALL SELECT l1_dataset, unit, row_lo, row_hi, disposition, reason FROM read_parquet('%s/coverage-patch/*.parquet') ORDER BY 1,2,3)
   TO '%s/coverage-final/ledger.parquet.tmp' (FORMAT parquet, COMPRESSION zstd)""" % (B, B, B))
os.replace(B + '/coverage-final/ledger.parquet.tmp', B + '/coverage-final/ledger.parquet')
L = "read_parquet('%s/coverage-final/ledger.parquet')" % B
out['coverage_final'] = {'by_disposition': con.execute("SELECT l1_dataset, disposition, reason, sum(row_hi-row_lo+1) FROM %s GROUP BY 1,2,3 ORDER BY 1,2,3" % L).fetchall(),
                         'total': con.execute("SELECT sum(row_hi-row_lo+1) FROM %s" % L).fetchone()[0], 'l1_denominator': 575748 + 149430635}
out['coverage_final']['difference'] = out['coverage_final']['l1_denominator'] - out['coverage_final']['total']
# overlap check: no ordinal claimed twice
out['coverage_final']['overlapping_runs'] = con.execute("""SELECT count(*) FROM (SELECT row_lo, row_hi, lag(row_hi) OVER (PARTITION BY l1_dataset, unit ORDER BY row_lo) ph FROM %s) WHERE ph >= row_lo""" % L).fetchone()[0]
# (5) replay of patch items
rc = run(['replay.py', B, '1000', '7', str(RES / 'replay_patch.json'), '', 'prot-pack-v2-nosec'])
out['replay_patch'] = json.load(open(RES / 'replay_patch.json')) if rc[0] == 0 else {'rc': rc}
# (6) seed isolation
rc = run(['seed_isolate.py', B, '/nas/nas3/users/wzc/datasets/training-items-v1/prot-pack-s20261111-checks/seed-20261112-trembl_808a', str(RES / 'seed_isolate.json'), '1000'])
out['seed_isolate'] = json.load(open(RES / 'seed_isolate.json')) if rc[0] == 0 else {'rc': rc}
json.dump(out, open(RES / 'checks2.json', 'w'), indent=1, default=str)
print(json.dumps(out, default=str)[:3000])
