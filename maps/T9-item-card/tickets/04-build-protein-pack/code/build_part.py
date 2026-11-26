#!/usr/bin/env python3
"""T9-04 worker: build protein-pack items for assigned L1 v3 records parts.

usage (via executor, one process per node):
  build_part.py --out DIR --seed N --build-id ID [--limit-parts K] [--datasets a,b] [--procs P]
Shards the global part list by RESOURCE_SHARD_INDEX / RESOURCE_SHARD_COUNT, then runs a Pool inside the node.
Re-run safe: a part whose output already exists (renamed into place) is skipped.
"""
import argparse, glob, hashlib, json, multiprocessing as mp, os, sys, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import protpack as PP

UNITS = '/nas/nas3/users/wzc/datasets/_catalog/l1-v3/units.parquet'
TOK = '/nas/nas8/users/wzc/models/Qwen3.5-27B-h100-replica-20261023/tokenizer.json'
G = {}   # per-process globals
pa.set_cpu_count(1)
pa.set_io_thread_count(2)


def list_parts(datasets):
    u = pq.read_table(UNITS, columns=['dataset', 'v3_unit', 'records'])
    jobs = []
    for r in u.to_pylist():
        if r['dataset'] not in datasets:
            continue
        for p in sorted(glob.glob(r['v3_unit'] + '/records/part-*.parquet')):
            jobs.append((r['dataset'], r['v3_unit'], os.path.basename(p)))
    jobs.sort(key=lambda j: (j[0], j[1], j[2]))
    return jobs


def init(cfg):
    G['cfg'] = cfg
    from tokenizers import Tokenizer
    G['tok'] = Tokenizer.from_file(TOK)
    G['protA'] = set(json.load(open(cfg['protected_dir'] + '/seqA_sha256.json')))
    G['protB'] = np.load(cfg['protected_dir'] + '/seqB_prefix.npy', mmap_mode='r')            # sorted uint64 of line-hash prefixes
    G['protB_full'] = None   # prefix hit is treated as protected (conservative); hits are verified against seqB_full.json afterwards
    G['lineB'] = G['protB']
    G['override'] = {tuple(k.split('|')): tuple(v) for k, v in cfg.get('license_override', {}).items()}


def tokcount(s):
    return len(G['tok'].encode(s).ids)


def read_children(unit, sub, lo, hi, cols, tagfilter=None):
    """rows of child table `sub` whose record_id is in [lo, hi] using index.parquet pointers."""
    idx = pq.read_table(unit + '/index.parquet', columns=['record_id', sub + '_shard', sub + '_row_group'],
                        filters=[('record_id', '>=', lo[1]), ('record_id', '<=', hi[1])])
    pairs = sorted(set(zip(idx[sub + '_shard'].to_pylist(), idx[sub + '_row_group'].to_pylist())))
    pairs = [(a, b) for a, b in pairs if a is not None]
    tabs = []
    for shard, rg in pairs:
        pf = G.setdefault('pf', {})
        key = unit + '/' + shard
        if key not in pf:
            if len(pf) > 64:
                pf.clear()
            pf[key] = pq.ParquetFile(key)
        t = pf[key].read_row_group(rg, columns=cols)
        tabs.append(t)
    if not tabs:
        return None
    t = pa.concat_tables(tabs)
    m = pc.and_(pc.greater_equal(t['record_id'], lo[1]), pc.less_equal(t['record_id'], hi[1]))
    t = t.filter(m)
    if tagfilter is not None:
        t = t.filter(pc.is_in(t['tag'], value_set=pa.array(tagfilter)))
    return t


def group(t, cols):
    d = {}
    if t is None or t.num_rows == 0:
        return d
    py = t.to_pydict()
    rid = py['record_id']
    colv = [py[c] for c in cols]
    for i, r in enumerate(rid):
        d.setdefault(r, []).append(tuple(c[i] for c in colv))
    return d


def process_part(job):
    dataset, unit, part = job
    cfg = G['cfg']
    out = Path(cfg['out'])
    stem = '%s__%s__%s' % (dataset, Path(unit).name[:40].replace('/', '_'), part.replace('.parquet', ''))
    fin_items = out / 'items' / 'B' / 'prot-pack-v1' / (stem + '.parquet')
    if fin_items.exists():
        return {'part': stem, 'skipped': True}
    t0 = time.time()
    rec = pq.read_table(unit + '/records/' + part, columns=['record_id', 'ordinal', 'accession', 'entry_name', 'description',
                        'organism', 'taxid', 'sequence', 'length', 'src_status', 'src_gene_names', 'src_keywords'])
    n = rec.num_rows
    ids = rec['record_id'].to_pylist()
    lo = (int(rec['ordinal'][0].as_py()), min(ids))
    hi = (int(rec['ordinal'][n - 1].as_py()), max(ids))
    ords = rec['ordinal'].to_pylist()
    lo = (min(ords), lo[1]); hi = (max(ords), hi[1])
    feats = group(read_children(unit, 'features', lo, hi, ['record_id', 'key', 'location', 'qualifiers']), ['key', 'location', 'qualifiers'])
    xrefs = group(read_children(unit, 'xrefs', lo, hi, ['record_id', 'database', 'id', 'rest']), ['database', 'id', 'rest'])
    lines = group(read_children(unit, 'lines', lo, hi, ['record_id', 'tag', 'text'], ['CC', 'RN', 'RX', 'RT']), ['tag', 'text'])
    t_read = time.time() - t0
    t1 = time.time()
    py = rec.to_pydict()
    items, facets, cover = {k: [] for k in ITEM_COLS}, {k: [] for k in FACET_COLS}, []
    seed = cfg['seed']
    tok_all = dataset in cfg['tok_all']
    nsamp = 0
    stats = dict(items=0, bytes=0, chars=0, tokens=0, tok_items=0, core_withheld=0, no_seq=0, protected_hits=0, tok_s=0.0)
    run_start = None
    for i in range(n):
        r = {k: py[k][i] for k in py}
        rid = r['record_id']
        ordn = int(r['ordinal'])
        acc = r['accession']
        if not acc or not r['sequence']:
            stats['no_seq'] += 1
            cover.append((ordn, 'excl', 'no_anchor' if not acc else 'empty_text'))
            continue
        ln = lines.get(rid, [])
        cc = PP.cc_blocks([t for tag, t in ln if tag == 'CC'])
        refs = PP.refs_from_lines([(tag, t) for tag, t in ln if tag in ('RN', 'RX', 'RT')])
        F = PP.make_facets(r, feats.get(rid, []), cc, refs, xrefs.get(rid, []), dataset, G['override'])
        item_id = 'B:uniprot:' + acc
        # protected: exact sequence hash (registry A) or exact rendered sequence line (registry B)
        seqf = F[0]
        wp = 0
        s_hash = hashlib.sha256(r['sequence'].encode()).hexdigest()
        line_hash = hashlib.sha256((PP.RI.PROT_BEGIN + r['sequence'] + PP.RI.PROT_END).encode()).digest()
        pref = np.uint64(int.from_bytes(line_hash[:8], 'big'))
        hitB = False
        k = np.searchsorted(G['protB'], pref)
        if k < len(G['protB']) and G['protB'][k] == pref:
            hitB = line_hash.hex() in G['protB_full'] if G['protB_full'] is not None else True
        if hitB:
            stats.setdefault('prot_hit_hashes', []).append(line_hash.hex())
        if s_hash in G['protA'] or hitB:
            seqf['state'] = 'withheld_protected'
            stats['protected_hits'] += 1
        withheld_lic = sum(1 for f in F if f['state'] == 'withheld_license')
        withheld_prot = 1 if seqf['state'] == 'withheld_protected' else 0
        if seqf['state'] != 'rendered' or F[1]['state'] != 'rendered':
            stats['core_withheld'] += 1
            cover.append((ordn, 'excl', 'core_withheld'))
            continue
        kept, total, keptn = PP.truncate(F, item_id, seed)
        itrow = {'item_id': item_id, 'anchor_ns': 'uniprot', 'anchor_value': acc, 'recipe_id': 'prot-pack', 'recipe_version': 1,
                 'anchor_ns': 'uniprot'}
        body = PP.render({'anchor_value': acc}, kept)
        b = body.encode('utf-8')
        ch = hashlib.sha256(b).hexdigest()
        evs = [f['ev'] for f in kept]
        lics = sorted({f['lic'][0] for f in kept}, key=str)
        strict = max((f['lic'] for f in kept), key=lambda l: l[2])
        truncated = any(total.get(kd, 0) > keptn.get(kd, 0) for kd in total)
        ntok = None
        if tok_all or int(hashlib.sha256(('tok|' + item_id).encode()).hexdigest()[:8], 16) % cfg['tok_mod'] == 0:
            ts = time.time(); ntok = tokcount(body); stats['tok_s'] += time.time() - ts
            stats['tokens'] += ntok; stats['tok_items'] += 1
        pids = ['uniprot:' + acc] + ['pdb:' + f['payload']['id'].lower() for f in kept if f['facet_kind'] == 'structure']
        row = dict(item_id=item_id, logical_id=item_id, item_type='B', anchor_ns='uniprot', anchor_value=acc,
                   chunk_idx=None, n_chunks=None, provenance='rendered', recipe_id='prot-pack', recipe_version=1,
                   recipe_code_sha256=PP.RECIPE_CODE_SHA256, content_sha256=ch, n_chars=len(body), n_bytes=len(b),
                   n_tokens_text=ntok, facets_total_by_kind=json.dumps(total, sort_keys=True),
                   facets_kept_by_kind=json.dumps(keptn, sort_keys=True), facets_truncated=truncated,
                   withheld_protected=withheld_prot, withheld_license=withheld_lic, evidence_best=min(evs), evidence_worst=max(evs),
                   license_id=strict[0], license_ids=lics, split=PP.split_of('uniprot', acc),
                   exposure_group='ent:uniprot:' + acc, parent_ids=pids, build_id=cfg['build_id'], build_seed=seed,
                   l1_dataset=dataset, l1_key=rid.split(':')[0], l1_ordinal=ordn, reviewed=(r['src_status'] == 'Reviewed'))
        for kk in ITEM_COLS:
            items[kk].append(row[kk])
        # facet rows: all L1-own kept facets for Swiss-Prot and for a 1/facet_mod sample; withheld ones as status rows
        if dataset in cfg['facets_all'] or int(hashlib.sha256(('fac|' + item_id).encode()).hexdigest()[:8], 16) % cfg['facet_mod'] == 0:
            idx = 0
            for f in kept:
                fr = PP.fragment(f)
                facets['item_id'].append(item_id); facets['facet_idx'].append(idx); idx += 1
                facets['facet_kind'].append(f['facet_kind']); facets['l1_dataset'].append(dataset); facets['l1_record_id'].append(rid)
                facets['l2_ref'].append(None); facets['span_start'].append(None); facets['span_end'].append(None)
                facets['render_key'].append(f['render_key']); facets['evidence_level'].append(f['ev'])
                facets['license_id'].append(f['lic'][0]); facets['state'].append('rendered')
                facets['fragment_sha256'].append(hashlib.sha256(fr.encode()).hexdigest() if fr else None)
            for f in F:
                if f['state'] != 'rendered':
                    facets['item_id'].append(item_id); facets['facet_idx'].append(-1); facets['facet_kind'].append(f['facet_kind'])
                    facets['l1_dataset'].append(dataset); facets['l1_record_id'].append(rid); facets['l2_ref'].append(None)
                    facets['span_start'].append(None); facets['span_end'].append(None); facets['render_key'].append(f['render_key'])
                    facets['evidence_level'].append(f['ev']); facets['license_id'].append(f['lic'][0]); facets['state'].append(f['state'])
                    facets['fragment_sha256'].append(None)
        if cfg.get('line_check') and row['split'] == 'train':
            lines_ = [l for l in body.split('\n') if len(l) >= 32] + [body]
            for l in lines_:
                h = hashlib.sha256(l.encode()).digest()
                p = np.uint64(int.from_bytes(h[:8], 'big'))
                k2 = np.searchsorted(G['lineB'], p)
                stats['lines_checked'] = stats.get('lines_checked', 0) + 1
                if k2 < len(G['lineB']) and G['lineB'][k2] == p:
                    stats.setdefault('line_hit_hashes', []).append(h.hex()); stats.setdefault('line_hit_items', []).append(item_id)
        stats['items'] += 1; stats['bytes'] += len(b); stats['chars'] += len(body)
        cover.append((ordn, 'item', ''))
    # coverage runs
    runs = []
    for ordn, d, rs in cover:
        if runs and runs[-1][3] == d and runs[-1][4] == rs and runs[-1][2] + 1 == ordn:
            runs[-1][2] = ordn
        else:
            runs.append([dataset, ordn, ordn, d, rs])
    t_render = time.time() - t1
    tmp = '.tmp-%d' % os.getpid()
    out_items = out / 'items' / 'B' / 'prot-pack-v1'
    out_fac = out / 'facets' / 'B' / 'prot-pack-v1'
    out_cov = out / 'coverage'
    for d in (out_items, out_fac, out_cov, out / 'stats'):
        d.mkdir(parents=True, exist_ok=True)
    order = sorted(range(len(items['item_id'])), key=lambda j: items['item_id'][j])
    tbl = pa.table({k: pa.array([items[k][j] for j in order], type=ITEM_TYPES[k]) for k in ITEM_COLS})
    pq.write_table(tbl, str(out_items / (stem + tmp)), compression='zstd', compression_level=6)
    ftbl = pa.table({k: pa.array(facets[k], type=FACET_TYPES[k]) for k in FACET_COLS})
    pq.write_table(ftbl, str(out_fac / (stem + tmp)), compression='zstd', compression_level=6)
    ctbl = pa.table({'l1_dataset': [r[0] for r in runs], 'unit': [Path(unit).name] * len(runs), 'row_lo': [r[1] for r in runs],
                     'row_hi': [r[2] for r in runs], 'disposition': [r[3] for r in runs], 'reason': [r[4] for r in runs]})
    pq.write_table(ctbl, str(out_cov / (stem + '.parquet')), compression='zstd')
    os.replace(out_fac / (stem + tmp), out_fac / (stem + '.parquet'))
    os.replace(out_items / (stem + tmp), fin_items)       # items last: its presence marks the part done
    stats.update(part=stem, dataset=dataset, records=n, t_read=round(t_read, 2), t_render=round(t_render, 2),
                 facet_rows=len(facets['item_id']), n_runs=len(runs))
    (out / 'stats' / (stem + '.json')).write_text(json.dumps(stats))
    return stats


S, I, B = pa.string(), pa.int64(), pa.bool_()
ITEM_TYPES = dict(item_id=S, logical_id=S, item_type=S, anchor_ns=S, anchor_value=S, chunk_idx=I, n_chunks=I, provenance=S,
                  recipe_id=S, recipe_version=I, recipe_code_sha256=S, content_sha256=S, n_chars=I, n_bytes=I, n_tokens_text=I,
                  facets_total_by_kind=S, facets_kept_by_kind=S, facets_truncated=B, withheld_protected=I, withheld_license=I,
                  evidence_best=I, evidence_worst=I, license_id=S, license_ids=pa.list_(S), split=S, exposure_group=S,
                  parent_ids=pa.list_(S), build_id=S, build_seed=I, l1_dataset=S, l1_key=S, l1_ordinal=I, reviewed=B)
ITEM_COLS = list(ITEM_TYPES)
FACET_TYPES = dict(item_id=S, facet_idx=I, facet_kind=S, l1_dataset=S, l1_record_id=S, l2_ref=S, span_start=I, span_end=I,
                   render_key=S, evidence_level=I, license_id=S, state=S, fragment_sha256=S)
FACET_COLS = list(FACET_TYPES)


def safe(job):
    try:
        return process_part(job)
    except Exception:
        return {'part': str(job), 'error': traceback.format_exc()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--seed', type=int, default=20261111)
    ap.add_argument('--build-id', required=True); ap.add_argument('--limit-parts', type=int, default=0)
    ap.add_argument('--datasets', default='uniprot-swiss-prot,uniprot-trembl'); ap.add_argument('--procs', type=int, default=0)
    ap.add_argument('--protected-dir', required=True); ap.add_argument('--tok-mod', type=int, default=100)
    ap.add_argument('--facet-mod', type=int, default=200); ap.add_argument('--license-override', default='')
    ap.add_argument('--part-filter', default=''); ap.add_argument('--line-check', action='store_true')
    a = ap.parse_args()
    cfg = dict(out=a.out, seed=a.seed, build_id=a.build_id, protected_dir=a.protected_dir, tok_mod=a.tok_mod,
               facet_mod=a.facet_mod, line_check=a.line_check, tok_all=['uniprot-swiss-prot'], facets_all=['uniprot-swiss-prot'],
               license_override=json.loads(a.license_override) if a.license_override else {})
    jobs = list_parts(a.datasets.split(','))
    if a.part_filter:
        jobs = [j for j in jobs if a.part_filter in (j[0] + j[1] + j[2])]
    if a.limit_parts:
        jobs = jobs[:a.limit_parts]
    si, sc = int(os.environ.get('RESOURCE_SHARD_INDEX', 0)), int(os.environ.get('RESOURCE_SHARD_COUNT', 1))
    # shard by record-weighted round robin over parts (parts are similar size): index mod count
    jobs = [j for k, j in enumerate(jobs) if k % sc == si]
    procs = a.procs or int(float(os.environ.get('RESOURCE_CPU_CORES', os.cpu_count())))
    runid = os.environ.get('RESOURCE_RUN_DIR', '')
    print('shard %d/%d parts=%d procs=%d' % (si, sc, len(jobs), procs), flush=True)
    t0 = time.time(); done = 0; items = 0; errs = 0
    ctx = mp.get_context('fork')
    with ctx.Pool(procs, initializer=init, initargs=(cfg,)) as pool:
        for st in pool.imap_unordered(safe, jobs):
            done += 1
            if 'error' in st:
                errs += 1; print('ERROR', st['error'][-800:], flush=True)
            else:
                items += st.get('items', 0)
            if runid and done % 5 == 0:
                json.dump({'completed': done, 'accepted': items, 'failed': errs, 'queue_remaining': len(jobs) - done,
                           'throughput': items / max(time.time() - t0, 1e-9), 'unit': 'items_per_second',
                           'at': time.time()}, open(runid + '/metrics.json.tmp', 'w'))
                os.replace(runid + '/metrics.json.tmp', runid + '/metrics.json')
    print('done parts=%d items=%d errors=%d seconds=%.1f' % (done, items, errs, time.time() - t0), flush=True)
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
