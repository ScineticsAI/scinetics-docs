#!/usr/bin/env python3
"""T9-04 checks driver: same-seed rebuild equality, different-seed control, replay vs reader, protected floor (line level),
exactness of protected prefix hits, license negative control. Writes ../results/checks.json. usage: checks.py PROCS"""
import glob, hashlib, json, os, subprocess, sys, time
from pathlib import Path
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
PY = '/nas/nas8/users/wzc/envs/scinetics-data/bin/python'
B = '/nas/nas3/users/wzc/datasets/training-items-v1/prot-pack-s20261111'
RES = HERE.parent / 'results'
CHK = '/nas/nas3/users/wzc/datasets/training-items-v1/prot-pack-s20261111-checks'
RES.mkdir(exist_ok=True)
out = {}


def run(args, env=None):
    t = time.time()
    r = subprocess.run([PY, '-I'] + args, cwd=str(HERE), capture_output=True, text=True, env=env)
    return r.returncode, r.stdout[-600:], r.stderr[-600:], round(time.time() - t, 1)


def build(dst, seed, flt, extra=()):
    return run(['build_part.py', '--out', dst, '--seed', str(seed), '--build-id', 'chk', '--protected-dir', B + '/protected',
                '--part-filter', flt, '--procs', sys.argv[1]] + list(extra))


def tab_hash(files, cols=None):
    h = hashlib.sha256()
    for f in sorted(files):
        t = pq.read_table(f)
        h.update(os.path.basename(f).encode())
        h.update(str(t.num_rows).encode())
        for c in t.column_names:
            h.update(c.encode()); h.update(str(t[c].to_pylist()).encode() if c != 'build_id' else b'')
    return h.hexdigest()


# (a) same-seed rebuild of 28 Swiss-Prot parts + TrEMBL unit 808a... (1.09M records)
for name, flt in (('swiss', 'uniprot-swiss-prot'), ('trembl_808a', 'input-808a26734df1944d')):
    d = '%s/same-seed-%s' % (CHK, name)
    rc = build(d, 20261111, flt, ['--line-check'])
    out['rebuild_' + name] = {'rc': rc[0], 'sec': rc[3], 'tail': rc[1]}
    for sub in ('items/B/prot-pack-v1', 'facets/B/prot-pack-v1', 'coverage'):
        new = sorted(glob.glob('%s/%s/*.parquet' % (d, sub)))
        old = [B + '/' + sub + '/' + os.path.basename(f) for f in new]
        ok = all(os.path.exists(o) for o in old)
        out['rebuild_%s_%s' % (name, sub.split('/')[0])] = {'files': len(new), 'old_exist': ok,
                       'identical_tables': (tab_hash(new) == tab_hash(old)) if ok else None,
                       'items': sum(pq.ParquetFile(f).metadata.num_rows for f in new)}
    # protected floor
    st = [json.load(open(f)) for f in glob.glob(d + '/stats/*.json')]
    hits = [h for s in st for h in s.get('line_hit_hashes', [])]
    out['floor_' + name] = {'train_items_lines_checked_incl_whole_body': sum(s.get('lines_checked', 0) for s in st),
                            'line_or_body_prefix_hits_in_built_train_items': len(hits),
                            'protected_core_withheld_items': sum(s.get('protected_hits', 0) for s in st),
                            'prot_hit_hashes': [h for s in st for h in s.get('prot_hit_hashes', [])]}
# exact confirmation of prefix hits
full = set(json.load(open(B + '/protected/seqB_full.json')))
for name in ('swiss', 'trembl_808a'):
    hs = out['floor_' + name].pop('prot_hit_hashes')
    out['floor_' + name]['withheld_prefix_hits_confirmed_exact_vs_full_digest_list'] = sum(1 for h in hs if h in full)
    out['floor_' + name]['withheld_prefix_hits_total'] = len(hs)
# (b) different seed control
d = CHK + '/seed-20261112-trembl_808a'
rc = build(d, 20261112, 'input-808a26734df1944d')
new = sorted(glob.glob(d + '/items/B/prot-pack-v1/*.parquet'))
rows_diff = 0; trunc = 0; n = 0
for f in new:
    a = pq.read_table(f, columns=['item_id', 'content_sha256', 'facets_truncated']).to_pydict()
    b = pq.read_table(B + '/items/B/prot-pack-v1/' + os.path.basename(f), columns=['item_id', 'content_sha256', 'facets_truncated']).to_pydict()
    for i in range(len(a['item_id'])):
        n += 1
        trunc += b['facets_truncated'][i]
        if a['content_sha256'][i] != b['content_sha256'][i]:
            rows_diff += 1
out['seed_control'] = {'rc': rc[0], 'items': n, 'items_with_truncation_in_seed_20261111': trunc, 'items_whose_hash_differs_under_seed_20261112': rows_diff}
# (c) replay
for name, sub in (('swiss', 'uniprot-swiss-prot'), ('trembl', 'uniprot-trembl')):
    rc = run(['replay.py', B, '1000', '7', str(RES / ('replay_%s.json' % name)), sub])
    out['replay_' + name] = json.load(open(RES / ('replay_%s.json' % name))) if rc[0] == 0 else {'rc': rc}
# (d) license negative control on one Swiss-Prot part
d = CHK + '/license-control'
ov = json.dumps({'uniprot-swiss-prot|crossref': ['cc-by-nc-4.0', 'HOLD', 5]})
rc = build(d, 20261111, 'input-6e3bca6ea9b6f35dpart-00000.parquet', ['--license-override', ov])
it = pq.read_table(glob.glob(d + '/items/B/prot-pack-v1/*.parquet')[0]).to_pydict()
fc = pq.read_table(glob.glob(d + '/facets/B/prot-pack-v1/*.parquet')[0]).to_pydict()
base = pq.read_table(B + '/items/B/prot-pack-v1/uniprot-swiss-prot__input-6e3bca6ea9b6f35d__part-00000.parquet').to_pydict()
bmap = dict(zip(base['item_id'], base['content_sha256']))
out['license_control'] = {'rc': rc[0], 'items': len(it['item_id']), 'items_with_withheld_license': sum(1 for x in it['withheld_license'] if x > 0),
    'facet_rows_state_withheld_license': sum(1 for s in fc['state'] if s == 'withheld_license'),
    'crossref_rows_still_rendered': sum(1 for k, s in zip(fc['facet_kind'], fc['state']) if k == 'crossref' and s == 'rendered'),
    'license_ids_seen': sorted({l for ls in it['license_ids'] for l in ls}),
    'body_hash_changed_vs_normal_build': sum(1 for i, h in zip(it['item_id'], it['content_sha256']) if bmap.get(i) != h)}
json.dump(out, open(RES / 'checks.json', 'w'), indent=1)
print(json.dumps(out)[:2500])
