#!/usr/bin/env python3
"""T9-17 (e): GAF vs GPA (annotation rows) and GAF vs GPI (gene-product objects) of the GOA gcrp files.
usage: cmp_goa.py stage1 OUT   (sharded by RESOURCE_SHARD_INDEX/COUNT; Pool inside)  -> OUT/side/goa_cmp/{gaf,gpa,gpi}/t#####/b##.npy
       cmp_goa.py stage2 OUT   -> results JSON  (per bucket; Pool inside)
Row keys (python tuple hash, PYTHONHASHSEED=0): GAF (object_id, qualifier, go_id, references, with_from, date, assigned_by, annotation_extension);
GPA (object, qualifier, go, reference, with, date, assigned_by, extension).  Evidence: GAF 3-letter code vs GPA ECO id, paired on keys unique on both sides.
Objects: GAF (object_id) with tuple (symbol, name, synonyms, type, taxon); GPI (id) with (symbol, name, synonyms, type, taxon).
A python hash is 64 bit; the chance of one collision among 5.6e8 keys is below 1%; reported as a limit."""
import os, sys
if os.environ.get('PYTHONHASHSEED') != '0':
    os.environ['PYTHONHASHSEED'] = '0'; os.execv(sys.executable, [sys.executable, '-s'] + sys.argv)
import collections, glob, json, multiprocessing as mp, time, traceback, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pyarrow.parquet as pq
import c17
NB = 64
SRC_UNITS = '/nas/nas6/users/wzc/datasets/training-items-v1/t9-10-prot-facets-20261111/src_units.parquet'

def tasks():
    su = pq.read_table(SRC_UNITS).to_pylist(); T = []
    gaf = [r['output'] for r in su if r['rule'] == 'gaf']; gpa = [r for r in su if r['rule'].startswith('out:gpa')][0]['output']; gpi = [r for r in su if r['rule'].startswith('out:gpi')][0]['output']
    for i in range(0, len(gaf), 4): T.append(('gaf', [f for u in gaf[i:i + 4] for f in sorted(glob.glob(u + '/records/part-*.parquet'))]))
    for side, u in (('gpa', gpa), ('gpi', gpi)):
        fs = sorted(glob.glob(u + '/records/part-*.parquet'))
        for i in range(0, len(fs), 8): T.append((side, fs[i:i + 8]))
    return T

def task(a):
    out, ti, side, fs = a
    d = '%s/side/goa_cmp/%s/t%05d' % (out, side, ti)
    if os.path.exists(d + '.done'): return ti, side, None
    keys = [[] for _ in range(NB)]; objs = [[] for _ in range(NB)]; ev = collections.Counter(); st = collections.Counter()
    for f in fs:
        if side == 'gaf':
            t = pq.read_table(f, columns=['payload']).column('payload').to_pylist()
            for p in t:
                if p['row_kind'] != 'annotation': st['gaf_not_annotation'] += 1; continue
                if p['database'] != 'UniProtKB': st['gaf_not_uniprotkb'] += 1; continue
                k = hash((p['object_id'], p['qualifier'], p['go_id'], p['references'], p['with_from'], p['date'], p['assigned_by'], p['annotation_extension'])) & 0xFFFFFFFFFFFFFFFF
                e = zlib.crc32((p['evidence_code'] or '').encode()) & 0xFFFF; ev[('gaf', e, p['evidence_code'])] += 1
                keys[k & (NB - 1)].append((k, e)); st['gaf_rows'] += 1
                oh = hash(p['object_id']) & 0xFFFFFFFFFFFFFFFF
                objs[oh & (NB - 1)].append((oh, hash((p['object_symbol'], p['object_name'], p['object_synonyms'], p['object_type'], p['taxon'])) & 0xFFFFFFFFFFFFFFFF))
        elif side == 'gpa':
            t = pq.read_table(f, columns=['payload']).column('payload').to_pylist()
            for p in t:
                x = p['extra_fields']; f1 = p['fields']['field_1']
                if f1.startswith('!') or f1.startswith('gpa-version') or len(x) < 10: st['gpa_not_data'] += 1; continue
                k = hash((x[0], x[1], x[2], x[3], x[5], x[7], x[8], x[9])) & 0xFFFFFFFFFFFFFFFF
                e = zlib.crc32((x[4] or '').encode()) & 0xFFFF; ev[('gpa', e, x[4])] += 1
                keys[k & (NB - 1)].append((k, e)); st['gpa_rows'] += 1
                if x[6]: st['gpa_interacting_taxon_nonempty'] += 1
                if len(x) > 10 and x[10]: st['gpa_properties_nonempty'] += 1
                if x[9]: st['gpa_extension_nonempty'] += 1
                if f1 != 'UniProtKB': st['gpa_db_not_uniprotkb'] += 1
        else:
            t = pq.read_table(f, columns=['payload']).column('payload').to_pylist()
            for p in t:
                d_ = p['fields']; f1 = d_['field_1']
                if f1.startswith('!') or f1.startswith('gpi-version') or f1.startswith('#') or p['source_field_count'] < 9: st['gpi_not_data'] += 1; continue
                st['gpi_rows'] += 1
                oh = hash(d_['field_2']) & 0xFFFFFFFFFFFFFFFF
                objs[oh & (NB - 1)].append((oh, hash((d_['field_3'], d_['field_4'], d_['field_5'], d_['field_6'], d_['field_7'])) & 0xFFFFFFFFFFFFFFFF))
                if f1 != 'UniProtKB': st['gpi_db_not_uniprotkb'] += 1
                if d_['field_8']: st['gpi_parent_nonempty'] += 1
                if d_['field_9']: st['gpi_xrefs_nonempty'] += 1
                if d_['field_10']: st['gpi_properties_nonempty'] += 1
    os.makedirs(d, exist_ok=True)
    for b in range(NB):
        if keys[b]: np.save('%s/k%02d.npy' % (d, b), np.array(keys[b], dtype=np.uint64))
        if objs[b]: np.save('%s/o%02d.npy' % (d, b), np.array(objs[b], dtype=np.uint64))
    json.dump({'st': dict(st), 'ev': [[k[0], k[1], k[2], v] for k, v in ev.items()]}, open(d + '.json.tmp', 'w')); os.replace(d + '.json.tmp', d + '.done')
    return ti, side, dict(st)

def w1(a):
    try: return task(a)
    except Exception: return a[1], a[2], {'error': traceback.format_exc()}

def stage1(out):
    sh, ns = int(os.environ.get('RESOURCE_SHARD_INDEX', 0)), int(os.environ.get('RESOURCE_SHARD_COUNT', 1)); W = int(float(os.environ.get('RESOURCE_CPU_CORES', 8)))
    T = [(out, i, s, fs) for i, (s, fs) in enumerate(tasks())]; mine = [t for t in T if t[1] % ns == sh]
    print('tasks', len(T), 'mine', len(mine), 'procs', W, flush=True); t0 = time.time(); err = 0
    with mp.Pool(W) as pool:
        for ti, side, st in pool.imap_unordered(w1, mine):
            if st and 'error' in st: err += 1; print('ERROR', ti, st['error'][-500:], flush=True)
            elif ti % 20 == 0: print('task', ti, side, round(time.time() - t0), flush=True)
    print('finished', len(mine), 'errors', err, round(time.time() - t0), flush=True); sys.exit(1 if err else 0)

def load(out, side, kind, b):
    fs = sorted(glob.glob('%s/side/goa_cmp/%s/t*/%s%02d.npy' % (out, side, kind, b)))
    return np.concatenate([np.load(f) for f in fs]) if fs else np.zeros((0, 2), np.uint64)

def b2(a):
    out, b = a
    r = collections.Counter(); pairs = collections.Counter()
    g, p = load(out, 'gaf', 'k', b), load(out, 'gpa', 'k', b)
    ug, ig, cg = np.unique(g[:, 0], return_index=True, return_counts=True); up, ip, cp = np.unique(p[:, 0], return_index=True, return_counts=True)
    r['gaf_rows'] = len(g); r['gpa_rows'] = len(p); r['gaf_distinct_keys'] = len(ug); r['gpa_distinct_keys'] = len(up)
    common, a_, b_ = np.intersect1d(ug, up, return_indices=True)
    r['keys_in_both'] = len(common); r['keys_only_gaf'] = len(ug) - len(common); r['keys_only_gpa'] = len(up) - len(common)
    r['keys_count_equal'] = int((cg[a_] == cp[b_]).sum()); r['rows_in_keys_only_gaf'] = int(cg.sum() - cg[a_].sum()); r['rows_in_keys_only_gpa'] = int(cp.sum() - cp[b_].sum())
    u = (cg[a_] == 1) & (cp[b_] == 1)
    for e1, e2 in zip(g[ig[a_[u]], 1], p[ip[b_[u]], 1]): pairs[(int(e1), int(e2))] += 1
    og, oh = load(out, 'gaf', 'o', b), load(out, 'gpi', 'o', b)
    ug2, i2 = np.unique(og[:, 0], return_index=True); uh, j2 = np.unique(oh[:, 0], return_index=True)
    r['gaf_objects'] = len(ug2); r['gpi_objects'] = len(uh); r['gpi_object_rows'] = len(oh)
    c2, x, y = np.intersect1d(ug2, uh, return_indices=True)
    r['objects_in_both'] = len(c2); r['gaf_objects_not_in_gpi'] = len(ug2) - len(c2); r['gpi_objects_not_in_gaf'] = len(uh) - len(c2)
    r['objects_in_both_attrs_equal'] = int((og[i2[x], 1] == oh[j2[y], 1]).sum())
    return dict(r), {'%d,%d' % k: v for k, v in pairs.items()}

def stage2(out, res):
    t0 = time.time(); R = collections.Counter(); P = collections.Counter()
    with mp.Pool(min(NB, int(float(os.environ.get('RESOURCE_CPU_CORES', 8))))) as pool:
        for r, p in pool.imap_unordered(b2, [(out, b) for b in range(NB)]):
            R.update(r); P.update(p)
    names = {}; S = collections.Counter()
    for f in glob.glob(out + '/side/goa_cmp/*/t*.done'):
        d = json.load(open(f)); S.update(d['st'])
        for side, e, nm, n in d['ev']: names[(side, e)] = nm
    mp_ = collections.defaultdict(dict)
    for k, v in P.items():
        a, b = [int(x) for x in k.split(',')]; mp_[names.get(('gaf', a))][names.get(('gpa', b))] = v
    res_ = {'counts': dict(R), 'stage1_stats': dict(S), 'evidence_pairs_on_unique_keys_gaf_code__gpa_eco': {k: v for k, v in sorted(mp_.items(), key=lambda x: str(x[0]))}, 'seconds': round(time.time() - t0, 1),
            'limit': 'row key = python 64-bit hash of the field tuple; equality of hashes, not of strings'}
    json.dump(res_, open(res, 'w'), indent=1); print(json.dumps({'counts': res_['counts']}, indent=1))

if __name__ == '__main__':
    stage1(sys.argv[2]) if sys.argv[1] == 'stage1' else stage2(sys.argv[2], sys.argv[3])
