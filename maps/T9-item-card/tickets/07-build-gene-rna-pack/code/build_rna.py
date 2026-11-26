#!/usr/bin/env python3
"""T9-07 J5b: rna-pack v1 items for RNAcentral 27.0 (anchor ns `rnacentral`) and SILVA 138.1 (ns `silva`).

usage: build_rna.py --out OUT [--tag T] [--seed N] [--registry JSON] [--units-file JSON] [--dump-mod K] [--limit-parts K]
Shards the global part list by RESOURCE_SHARD_INDEX / RESOURCE_SHARD_COUNT; a Pool inside the node.  A part whose outputs exist is skipped
(rename-into-place), so a crashed run resumes.  `--tag` selects the output tree (items-<tag>/...), so a same-seed rebuild writes to a separate tree.
Per record: render, hash, protected screens (screen-v1 text13 / molecule / nucleotide / pdb channels + exact sha against DeepSTARR val/test and BEACON/GUE),
coverage run per record.  Held items stay in the item table; the exact hits are listed in events (additive patch built later).
"""
import os, sys
if os.environ.get('PYTHONHASHSEED') != '0':          # screen-v1 token hash needs PYTHONHASHSEED=0
    os.environ['PYTHONHASHSEED'] = '0'
    os.execv(sys.executable, [sys.executable, '-s'] + sys.argv)
import argparse, glob, hashlib, json, multiprocessing as mp, re, time, traceback
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data')
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import genelib as GL
import licreg_t907 as LR
pa.set_cpu_count(1)

B1 = '/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/20261101/'
SOURCES = [  # tag, namespace, source id (registry), unit dir
    ('rnacentral', 'rnacentral', 'rnacentral', B1 + 'input-9648aba423ff66ac'),
    ('silva-ssu', 'silva', 'silva', B1 + 'input-599cc951defbabc8'),
    ('silva-lsu', 'silva', 'silva', B1 + 'input-21414b5e6a35aa65')]
TOK = '/nas/nas8/users/wzc/models/Qwen3.5-27B-h100-replica-20261023/tokenizer.json'
ITEM_TYPES = {'item_id': pa.string(), 'logical_id': pa.string(), 'item_type': pa.string(), 'anchor_ns': pa.string(), 'anchor_value': pa.string(),
              'chunk_idx': pa.int64(), 'n_chunks': pa.int64(), 'provenance': pa.string(), 'recipe_id': pa.string(), 'recipe_version': pa.int64(),
              'recipe_code_sha256': pa.string(), 'content_sha256': pa.string(), 'n_chars': pa.int64(), 'n_bytes': pa.int64(), 'n_tokens_text': pa.int64(),
              'facets_total_by_kind': pa.string(), 'facets_kept_by_kind': pa.string(), 'facets_truncated': pa.bool_(), 'withheld_protected': pa.int64(),
              'withheld_license': pa.int64(), 'evidence_best': pa.int64(), 'evidence_worst': pa.int64(), 'license_id': pa.string(),
              'license_ids': pa.list_(pa.string()), 'split': pa.string(), 'exposure_group': pa.string(), 'parent_ids': pa.list_(pa.string()),
              'build_id': pa.string(), 'build_seed': pa.int64(), 'l1_dataset': pa.string(), 'l1_key': pa.string(), 'l1_ordinal': pa.int64(),
              'reviewed': pa.bool_(), 'license_verdict': pa.string(), 'license_mode': pa.string(), 'n_facets': pa.int64(),
              'seq_len': pa.int64(), 'seq_shown': pa.int64()}
COV_SCHEMA = pa.schema([('l1_dataset', pa.string()), ('unit_key', pa.string()), ('row_lo', pa.int64()), ('row_hi', pa.int64()),
                        ('disposition', pa.string()), ('reason', pa.string()), ('item_count', pa.int64())])
EV_SCHEMA = pa.schema([('item_id', pa.string()), ('split', pa.string()), ('channel', pa.string()), ('result', pa.string()), ('evidence', pa.string())])
G = {}
norm = lambda s: re.sub(r'\s+', '', s).upper().replace('U', 'T')


def init(cfg):
    G['cfg'] = cfg
    from tokenizers import Tokenizer
    from ops.pool_mvp_v1 import screen_v1 as S
    G['tok'] = Tokenizer.from_file(TOK)
    G['sc'] = S.Screener('/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1')
    reg = json.load(open(cfg['out'] + '/protected/nuc_sha256.json'))
    G['ds'] = reg['deepstarr_valtest']; G['bg'] = reg['beacon_gue']
    G['reg'] = LR.load_registry(cfg['registry'])
    G['recipe_sha'] = GL.SELF_SHA256


def jobs(units_file=None):
    out = []
    for tag, ns, src, U in SOURCES:
        for p in sorted(glob.glob(U + '/records/part-*.parquet')):
            out.append((tag, ns, src, U, os.path.basename(p)))
    if units_file:
        keep = set(json.load(open(units_file)))
        out = [j for j in out if '%s__%s' % (j[0], j[4].replace('.parquet', '')) in keep]
    return out


def dump_rows(cfg, tag, name, part_idx):
    return None


def process(job):
    tag, ns, src, U, part = job
    cfg = G['cfg']; out = cfg['out']; T = cfg['tag']
    stem = '%s__%s' % (tag, part.replace('.parquet', ''))
    fin = '%s/items-%s/B/rna-pack-v1/%s.parquet' % (out, T, stem)
    if os.path.exists(fin):
        return {'part': stem, 'skipped': True}
    t0 = time.time()
    t = pq.read_table(U + '/records/' + part, columns=['record_id', 'ordinal', 'payload'])
    rids = t.column('record_id').to_pylist(); ords = [int(x) for x in t.column('ordinal').to_pylist()]
    P = t.column('payload')
    hdr = pc.struct_field(P, 'sequence_header').to_pylist(); seq = pc.struct_field(P, 'sequence').to_pylist(); sid = pc.struct_field(P, 'source_record_id').to_pylist()
    lid, cls, strict = G['reg'].get(src, LR.UNREGISTERED)
    key = rids[0].split(':')[0]          # full 64-hex L1 key (record_id prefix)
    cols = {k: [] for k in ITEM_TYPES}
    cov = []; ev = {k: [] for k in EV_SCHEMA.names}; toks = ([], []); st = {}
    def bump(k, n=1): st[k] = st.get(k, 0) + n
    sc, tok = G['sc'], G['tok']
    for i in range(len(rids)):
        s, h, acc = seq[i], hdr[i], sid[i]
        o = ords[i]
        reason = None
        if cls != 'ALLOW':
            reason = 'core_withheld:license_hold'
        elif not s:
            reason = 'missing_core:empty_sequence'
        elif ns == 'rnacentral':
            m = GL.RNAC_HDR.match(h or '')
            if not m or m.group(1) != acc:
                reason = 'missing_core:header'
            else:
                rest = m.group(2); sub = None
        else:
            sub = 'SSU ' if tag == 'silva-ssu' else 'LSU '
            rest = (h or '')[len(acc):].strip()
            if not (h or '').startswith(acc):
                reason = 'missing_core:header'
        if reason:
            cov.append((o, 'excluded', reason)); bump('excl:' + reason); continue
        body = GL.render_rna_pack_v1({'ns': ns, 'accession': acc, 'header_rest': rest, 'length': len(s), 'sequence': s, 'subunit': sub})
        b = body.encode('utf-8'); ch = hashlib.sha256(b).hexdigest()
        av = acc if ns == 'rnacentral' else ('SSU:' if tag == 'silva-ssu' else 'LSU:') + acc      # SILVA accessions repeat across the SSU and LSU files (6 found in the first build): subunit is part of the anchor
        item_id = 'B:%s:%s' % (ns, av); split = GL.split_of(ns, av)
        shown = min(len(s), GL.RNA_MAX)
        row = {'item_id': item_id, 'logical_id': item_id, 'item_type': 'B', 'anchor_ns': ns, 'anchor_value': av, 'chunk_idx': None, 'n_chunks': None,
               'provenance': 'rendered', 'recipe_id': 'rna-pack', 'recipe_version': 1, 'recipe_code_sha256': G['recipe_sha'], 'content_sha256': ch,
               'n_chars': len(body), 'n_bytes': len(b), 'n_tokens_text': None, 'facets_total_by_kind': '{"annot": 1, "seq": 1}',
               'facets_kept_by_kind': '{"annot": 1, "seq": 1}', 'facets_truncated': False, 'withheld_protected': 0, 'withheld_license': 0,
               'evidence_best': 2, 'evidence_worst': 2, 'license_id': lid, 'license_ids': [lid], 'split': split, 'exposure_group': 'ent:%s:%s' % (ns, av),
               'parent_ids': ['%s:%s' % (ns, av)], 'build_id': cfg['build_id'], 'build_seed': cfg['seed'], 'l1_dataset': 'nas4-supplemental',
               'l1_key': key, 'l1_ordinal': o, 'reviewed': False, 'license_verdict': cls, 'license_mode': cfg['license_mode'], 'n_facets': 2,
               'seq_len': len(s), 'seq_shown': shown}
        for k in cols:
            cols[k].append(row[k])
        cov.append((o, 'item', None)); bump('items'); bump('bytes', len(b)); bump('chars', len(body)); bump('seq_chars', len(s))
        if len(s) > GL.RNA_MAX:
            bump('truncated_display')
        # ---- protected screens over the body (all splits)
        full = hashlib.sha256(norm(s).encode()).hexdigest(); shn = hashlib.sha256(norm(s[:GL.RNA_MAX]).encode()).hexdigest()
        for hx in {full, shn}:
            for nm, reg in (('deepstarr_valtest', G['ds']), ('beacon_gue', G['bg'])):
                if hx in reg:
                    ev['item_id'].append(item_id); ev['split'].append(split); ev['channel'].append('seq_sha:' + nm); ev['result'].append('HIT_EXACT')
                    ev['evidence'].append(str(reg[hx])); bump('hit:seq_sha:' + nm)
        for chn, res, evd in sc.screen_body(body):
            bump('%s:%s' % (chn, res))
            if res != 'PASS_SCOPED':
                ev['item_id'].append(item_id); ev['split'].append(split); ev['channel'].append(chn); ev['result'].append(res); ev['evidence'].append(evd or '')
        if int(ch[:8], 16) % 1000 == 0:                      # deterministic 0.1% token sample
            toks[0].append(item_id); toks[1].append(len(tok.encode(body).ids))
    # ---- write
    tbl = pa.table({k: pa.array(v, type=ITEM_TYPES[k]) for k, v in cols.items()})
    if tbl.num_rows:
        tbl = tbl.take(pc.sort_indices(tbl['item_id']))
    # coverage runs
    runs = []
    for o, d, r in cov:
        if runs and runs[-1][4] == d and runs[-1][5] == r and runs[-1][3] + 1 == o:
            runs[-1][3] = o; runs[-1][6] += 1
        else:
            runs.append(['nas4-supplemental', key, o, o, d, r, 1])
    ctab = pa.Table.from_pylist([dict(zip(COV_SCHEMA.names, r)) for r in runs], schema=COV_SCHEMA)
    for sub, tb in (('items-%s/B/rna-pack-v1' % T, tbl), ('coverage-%s' % T, ctab), ('events-%s' % T, pa.table({k: pa.array(v, type=EV_SCHEMA.field(k).type) for k, v in ev.items()})),
                    ('tokens-%s' % T, pa.table({'item_id': pa.array(toks[0], pa.string()), 'n_tokens': pa.array(toks[1], pa.int64())}))):
        d = '%s/%s' % (out, sub); os.makedirs(d, exist_ok=True)
        pq.write_table(tb, '%s/%s.parquet.tmp' % (d, stem), compression='zstd')
    sd = '%s/stats-%s' % (out, T); os.makedirs(sd, exist_ok=True)
    st.update({'part': stem, 'records': len(rids), 'seconds': round(time.time() - t0, 1)})
    json.dump(st, open('%s/%s.json.tmp' % (sd, stem), 'w'))
    for sub in ('coverage-%s' % T, 'events-%s' % T, 'tokens-%s' % T, 'items-%s/B/rna-pack-v1' % T):     # items last: its presence marks the part as done
        os.replace('%s/%s/%s.parquet.tmp' % (out, sub, stem), '%s/%s/%s.parquet' % (out, sub, stem))
    os.replace('%s/%s.json.tmp' % (sd, stem), '%s/%s.json' % (sd, stem))
    return st


def work(job):
    try:
        return process(job)
    except Exception:
        return {'part': str(job), 'error': traceback.format_exc()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--tag', default='main'); ap.add_argument('--seed', type=int, default=GL.SEED)
    ap.add_argument('--registry', default=str(HERE.parent / 'item-license-registry.json')); ap.add_argument('--units-file', default=None)
    ap.add_argument('--limit-parts', type=int, default=0); ap.add_argument('--procs', type=int, default=0)
    ap.add_argument('--license-mode', default='registry:t907_desk_approved_unverified'); ap.add_argument('--build-id', default='t9-07-gene-rna-20261111')
    a = ap.parse_args()
    sh, ns = int(os.environ.get('RESOURCE_SHARD_INDEX', 0)), int(os.environ.get('RESOURCE_SHARD_COUNT', 1))
    W = a.procs or int(float(os.environ.get('RESOURCE_CPU_CORES', 8)))
    J = jobs(a.units_file)
    if a.limit_parts:
        J = J[:a.limit_parts]
    mine = [j for i, j in enumerate(J) if i % ns == sh]
    print('parts total', len(J), 'mine', len(mine), 'procs', W, flush=True)
    cfg = {'out': a.out, 'tag': a.tag, 'seed': a.seed, 'registry': a.registry, 'license_mode': a.license_mode, 'build_id': a.build_id}
    t0 = time.time(); n = 0; err = 0
    with mp.Pool(W, initializer=init, initargs=(cfg,)) as pool:
        for r in pool.imap_unordered(work, mine):
            n += 1
            if 'error' in r:
                err += 1; print('ERROR', r['part'], r['error'][-600:], flush=True)
            else:
                print('part', r['part'], 'skipped' if r.get('skipped') else '%d rec %.0fs' % (r['records'], r['seconds']), '%d/%d' % (n, len(mine)), flush=True)
    print('finished', n, 'errors', err, round(time.time() - t0), 's', flush=True)
    sys.exit(1 if err else 0)


if __name__ == '__main__':
    main()
