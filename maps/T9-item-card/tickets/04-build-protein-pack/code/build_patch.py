#!/usr/bin/env python3
"""T9-04 patch segment: build prot-pack recipe 2 items (no protected `seq` facet) for the records the main build left out as
core_withheld. Only records whose sequence is in the protected registry are processed; every other facet renders as before.
Output (additive, next to the main build): items/B/prot-pack-v2-nosec/, facets/B/prot-pack-v2-nosec/, coverage-patch/, stats-patch/.
usage: build_patch.py --out BUILD --seed N --build-id ID --protected-dir DIR [--procs P] [--out-suffix X]"""
import argparse, glob, hashlib, json, multiprocessing as mp, os, sys, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
import build_part as bp
import protpack as PP
import render_v2 as R2

SEG = 'prot-pack-v2-nosec'
ITEM_TYPES = dict(bp.ITEM_TYPES, seq_withheld=pa.bool_())
ITEM_COLS = list(ITEM_TYPES)


def process(job):
    dataset, unit, part, src_out = job
    cfg = bp.G['cfg']
    out = Path(cfg['out'])
    stem = '%s__%s__%s' % (dataset, Path(unit).name[:40], part.replace('.parquet', ''))
    fin = out / 'items' / 'B' / SEG / (stem + '.parquet')
    if fin.exists():
        return {'part': stem, 'skipped': True}
    rec = pq.read_table(unit + '/records/' + part, columns=['record_id', 'ordinal', 'accession', 'entry_name', 'description',
                        'organism', 'taxid', 'sequence', 'length', 'src_status', 'src_gene_names', 'src_keywords'])
    py = rec.to_pydict()
    n = rec.num_rows
    hit = []
    for i in range(n):
        if not py['sequence'][i]:
            continue
        ld = hashlib.sha256((PP.RI.PROT_BEGIN + py['sequence'][i] + PP.RI.PROT_END).encode()).digest()
        p = np.uint64(int.from_bytes(ld[:8], 'big'))
        k = np.searchsorted(bp.G['protB'], p)
        if (k < len(bp.G['protB']) and bp.G['protB'][k] == p) or hashlib.sha256(py['sequence'][i].encode()).hexdigest() in bp.G['protA']:
            hit.append(i)
    ids = [py['record_id'][i] for i in hit]
    lo = (0, min(ids)); hi = (0, max(ids))
    # children: read the id range (index prune by record_id); keep only hit records
    feats = bp.group(bp.read_children(unit, 'features', lo, hi, ['record_id', 'key', 'location', 'qualifiers']), ['key', 'location', 'qualifiers'])
    xrefs = bp.group(bp.read_children(unit, 'xrefs', lo, hi, ['record_id', 'database', 'id', 'rest']), ['database', 'id', 'rest'])
    lines = bp.group(bp.read_children(unit, 'lines', lo, hi, ['record_id', 'tag', 'text'], ['CC', 'RN', 'RX', 'RT']), ['tag', 'text'])
    items = {k: [] for k in ITEM_COLS}
    facets = {k: [] for k in bp.FACET_COLS}
    cover = []
    stats = dict(items=0, bytes=0, tokens=0, tok_items=0, protected_hit_records=len(hit), line_checks=0, floor_hits=0, floor_hit_hashes=[])
    seed = cfg['seed']
    for i in hit:
        r = {k: py[k][i] for k in py}
        rid = r['record_id']; ordn = int(r['ordinal']); acc = r['accession']
        ln = lines.get(rid, [])
        cc = PP.cc_blocks([t for tag, t in ln if tag == 'CC'])
        refs = PP.refs_from_lines([(tag, t) for tag, t in ln if tag in ('RN', 'RX', 'RT')])
        F = PP.make_facets(r, feats.get(rid, []), cc, refs, xrefs.get(rid, []), dataset, bp.G['override'])
        F[0]['state'] = 'withheld_protected'
        if F[1]['state'] != 'rendered':
            cover.append((ordn, 'excl', 'core_withheld')); continue
        item_id = 'B:uniprot:' + acc
        kept, total, keptn = PP.truncate(F, item_id, seed)
        body = R2.render({'anchor_value': acc}, kept)
        b = body.encode(); ch = hashlib.sha256(b).hexdigest()
        evs = [f['ev'] for f in kept]; lics = sorted({f['lic'][0] for f in kept})
        strict = max((f['lic'] for f in kept), key=lambda l: l[2])
        ntok = None
        if dataset in cfg['tok_all'] or int(hashlib.sha256(('tok|' + item_id).encode()).hexdigest()[:8], 16) % cfg['tok_mod'] == 0:
            ntok = bp.tokcount(body); stats['tokens'] += ntok; stats['tok_items'] += 1
        split = PP.split_of('uniprot', acc)
        if split == 'train':     # protected floor on the new bodies: lines >= 32 chars and whole body
            for l in [x for x in body.split('\n') if len(x) >= 32] + [body]:
                h = hashlib.sha256(l.encode()).digest()
                p = np.uint64(int.from_bytes(h[:8], 'big')); k = np.searchsorted(bp.G['protB'], p)
                stats['line_checks'] += 1
                if k < len(bp.G['protB']) and bp.G['protB'][k] == p:
                    stats['floor_hits'] += 1; stats['floor_hit_hashes'].append(h.hex())
        row = dict(item_id=item_id, logical_id=item_id, item_type='B', anchor_ns='uniprot', anchor_value=acc, chunk_idx=None,
                   n_chunks=None, provenance='rendered', recipe_id='prot-pack', recipe_version=2,
                   recipe_code_sha256=R2.SELF_SHA256, content_sha256=ch, n_chars=len(body), n_bytes=len(b), n_tokens_text=ntok,
                   facets_total_by_kind=json.dumps(total, sort_keys=True), facets_kept_by_kind=json.dumps(keptn, sort_keys=True),
                   facets_truncated=any(total.get(k, 0) > keptn.get(k, 0) for k in total), withheld_protected=1,
                   withheld_license=sum(1 for f in F if f['state'] == 'withheld_license'), evidence_best=min(evs), evidence_worst=max(evs),
                   license_id=strict[0], license_ids=lics, split=split, exposure_group='ent:uniprot:' + acc,
                   parent_ids=['uniprot:' + acc] + ['pdb:' + f['payload']['id'].lower() for f in kept if f['facet_kind'] == 'structure'],
                   build_id=cfg['build_id'], build_seed=seed, l1_dataset=dataset, l1_key=rid.split(':')[0], l1_ordinal=ordn,
                   reviewed=(r['src_status'] == 'Reviewed'), seq_withheld=True)
        for k in ITEM_COLS:
            items[k].append(row[k])
        if dataset in cfg['facets_all'] or int(hashlib.sha256(('fac|' + item_id).encode()).hexdigest()[:8], 16) % cfg['facet_mod'] == 0:
            for idx, f in enumerate(kept):
                fr = PP.fragment(f)
                for k, v in (('item_id', item_id), ('facet_idx', idx), ('facet_kind', f['facet_kind']), ('l1_dataset', dataset), ('l1_record_id', rid),
                             ('l2_ref', None), ('span_start', None), ('span_end', None), ('render_key', f['render_key']), ('evidence_level', f['ev']),
                             ('license_id', f['lic'][0]), ('state', 'rendered'), ('fragment_sha256', hashlib.sha256(fr.encode()).hexdigest() if fr else None)):
                    facets[k].append(v)
            for f in F:
                if f['state'] != 'rendered':
                    for k, v in (('item_id', item_id), ('facet_idx', -1), ('facet_kind', f['facet_kind']), ('l1_dataset', dataset), ('l1_record_id', rid),
                                 ('l2_ref', None), ('span_start', None), ('span_end', None), ('render_key', f['render_key']), ('evidence_level', f['ev']),
                                 ('license_id', f['lic'][0]), ('state', f['state']), ('fragment_sha256', None)):
                        facets[k].append(v)
        stats['items'] += 1; stats['bytes'] += len(b)
        cover.append((ordn, 'item', 'seq_withheld'))
    runs = []
    for ordn, d, rs in cover:
        if runs and runs[-1][3] == d and runs[-1][4] == rs and runs[-1][2] + 1 == ordn:
            runs[-1][2] = ordn
        else:
            runs.append([dataset, ordn, ordn, d, rs])
    for d in ('items/B/' + SEG, 'facets/B/' + SEG, 'coverage-patch', 'stats-patch'):
        (out / d).mkdir(parents=True, exist_ok=True)
    tmp = '.tmp-%d' % os.getpid()
    order = sorted(range(len(items['item_id'])), key=lambda j: items['item_id'][j])
    pq.write_table(pa.table({k: pa.array([items[k][j] for j in order], type=ITEM_TYPES[k]) for k in ITEM_COLS}), str(out / 'items/B' / SEG / (stem + tmp)), compression='zstd', compression_level=6)
    pq.write_table(pa.table({k: pa.array(facets[k], type=bp.FACET_TYPES[k]) for k in bp.FACET_COLS}), str(out / 'facets/B' / SEG / (stem + tmp)), compression='zstd', compression_level=6)
    pq.write_table(pa.table({'l1_dataset': [r[0] for r in runs], 'unit': [Path(unit).name] * len(runs), 'row_lo': [r[1] for r in runs], 'row_hi': [r[2] for r in runs],
                             'disposition': [r[3] for r in runs], 'reason': [r[4] for r in runs]}), str(out / 'coverage-patch' / (stem + '.parquet')), compression='zstd')
    os.replace(out / 'facets/B' / SEG / (stem + tmp), out / 'facets/B' / SEG / (stem + '.parquet'))
    os.replace(out / 'items/B' / SEG / (stem + tmp), fin)
    stats.update(part=stem, dataset=dataset)
    (out / 'stats-patch' / (stem + '.json')).write_text(json.dumps(stats))
    return stats


def safe(j):
    try:
        return process(j)
    except Exception:
        return {'part': str(j), 'error': traceback.format_exc()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--seed', type=int, default=20261111); ap.add_argument('--build-id', required=True)
    ap.add_argument('--protected-dir', required=True); ap.add_argument('--procs', type=int, default=48)
    ap.add_argument('--stats-from', required=True, help='main build dir: parts with protected_hits>0 in stats/')
    a = ap.parse_args()
    cfg = dict(out=a.out, seed=a.seed, build_id=a.build_id, protected_dir=a.protected_dir, tok_mod=100, facet_mod=200,
               tok_all=['uniprot-swiss-prot'], facets_all=['uniprot-swiss-prot'], license_override={})
    want = set()
    for f in glob.glob(a.stats_from + '/stats/*.json'):
        d = json.load(open(f))
        if d.get('protected_hits', 0) > 0:
            want.add(d['part'])
    jobs = []
    for ds, unit, part in bp.list_parts(['uniprot-swiss-prot', 'uniprot-trembl']):
        stem = '%s__%s__%s' % (ds, Path(unit).name[:40].replace('/', '_'), part.replace('.parquet', ''))
        if stem in want:
            jobs.append((ds, unit, part, None))
    print('parts with protected hits: %d (of stats %d)' % (len(jobs), len(want)), flush=True)
    t0 = time.time(); items = 0; errs = 0
    with mp.get_context('fork').Pool(a.procs, initializer=bp.init, initargs=(cfg,)) as pool:
        for st in pool.imap_unordered(safe, jobs):
            if 'error' in st:
                errs += 1; print('ERROR', st['error'][-600:], flush=True)
            else:
                items += st.get('items', 0)
    print('done items=%d errors=%d seconds=%.1f' % (items, errs, time.time() - t0), flush=True)
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
