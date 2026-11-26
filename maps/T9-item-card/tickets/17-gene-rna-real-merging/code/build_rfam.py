#!/usr/bin/env python3
"""T9-17: Rfam family entity items (recipe rfam-family v1, anchor ns `rfam`).  Facets: the family record of Rfam.cm (INFERNAL block, cross-checked against the HMMER3 block), the aggregate of its
Rfam.full_region rows, the Ensembl genes whose description names the family (explicit identifier) and the RNAcentral sequences identical to a transcript of those genes (exact hash).
usage: build_rfam.py OUT [--tag T] [--links-tag T]"""
import os, sys
if os.environ.get('PYTHONHASHSEED') != '0':
    os.environ['PYTHONHASHSEED'] = '0'; os.execv(sys.executable, [sys.executable, '-s'] + sys.argv)
import argparse, collections, glob, hashlib, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data')
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import c17, rnalib17 as RL
import genelib as GL
import build_rna as BR

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--tag', default='main'); ap.add_argument('--links-tag', default='main')
    ap.add_argument('--registry', default=HERE + '/../item-license-registry.t917.json'); a = ap.parse_args()
    out, T = a.out, a.tag; t0 = time.time()
    reg = json.load(open(a.registry))['by_source']
    fams = pq.read_table(c17.BR + '/rfam-families.parquet').to_pylist()
    xr = [r for r in pq.read_table(c17.BR + '/ens-gene-xrefs.parquet').to_pylist() if r['xref_db'] == 'rfam']
    genes_of = collections.defaultdict(set)
    for r in xr: genes_of[r['xref_acc']].add(r['gene'])
    meta = {}
    for r in pq.read_table(c17.BR + '/ens-tx-seq.parquet').to_pylist():
        meta.setdefault(r['gene'], (r['symbol'], r['gene_biotype']))
    rna_of_gene = collections.defaultdict(dict)
    for f in sorted(glob.glob('%s/links-%s/b*.parquet' % (out, a.links_tag))):
        for r in pq.read_table(f).to_pylist():
            rna_of_gene[r['gene']][r['rna_sid']] = r
    import duckdb
    need = sorted({r['rna_record_id'] for d in rna_of_gene.values() for r in d.values()})
    con = duckdb.connect(); import pyarrow as _pa
    con.register('need', _pa.table({'r': need}))
    rl = {r[0]: (r[1], r[2]) for r in con.execute("select record_id, tclass, length from read_parquet('%s/side/rna_bucket/g*/b*.parquet') where record_id in (select r from need)" % out).fetchall()}
    assert len(rl) == len(need), (len(rl), len(need))
    sc = None
    from tokenizers import Tokenizer
    from ops.pool_mvp_v1 import screen_v1 as S
    sc = S.Screener('/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1'); tok = Tokenizer.from_file(BR.TOK)
    cols = {k: [] for k in BR.ITEM_TYPES}; extra = {'n_genes': [], 'n_rna': [], 'n_regions': []}; ev = {k: [] for k in BR.EV_SCHEMA.names}; st = collections.Counter(); led = []
    for f in sorted(fams, key=lambda f: f['acc']):
        acc = f['acc']
        if not f['in_cm']:
            st['excluded_not_in_cm'] += 1; led.append((acc, 'excluded', 'no_family_record_in_Rfam.cm')); continue
        gs = sorted(genes_of.get(acc, set()))
        rn = {}
        for g in gs:
            for sid, r in rna_of_gene.get(g, {}).items(): rn[sid] = r
        genes = [(g, meta.get(g, (None, 'unknown'))[0], meta.get(g, (None, 'unknown'))[1]) for g in gs[:RL.FAM_CAP]]
        fam = {k: f[k] for k in ('acc', 'name', 'desc', 'clen', 'ga', 'tc', 'nc')}
        fam.update({k: (f[k] if f['n_regions'] else 0) for k in ('n_regions', 'n_seqs', 'bit_min', 'bit_max', 'bit_mean', 'n_truncated')})
        body = RL.render_rfam_family_v1(fam, genes, len(gs), [(sid, rl[rn[sid]['rna_record_id']][0], rl[rn[sid]['rna_record_id']][1]) for sid in sorted(rn)[:RL.FAM_CAP]], len(rn))
        b_ = body.encode(); ch = hashlib.sha256(b_).hexdigest()
        item_id = 'B:rfam:%s' % acc; sp = GL.split_of('rfam', acc)
        key, o = f['cm_record'].split(':v2:')[0], int(f['cm_record'].split(':')[-1])
        lic = sorted(['%s:%s' % (reg[x]['tag'], x) for x in (['rfam'] + (['ensembl'] if gs else []) + (['rnacentral'] if rn else []))])
        row = {'item_id': item_id, 'logical_id': item_id, 'item_type': 'B', 'anchor_ns': 'rfam', 'anchor_value': acc, 'chunk_idx': None, 'n_chunks': None, 'provenance': 'rendered',
               'recipe_id': 'rfam-family', 'recipe_version': 1, 'recipe_code_sha256': RL.SELF_SHA256, 'content_sha256': ch, 'n_chars': len(body), 'n_bytes': len(b_), 'n_tokens_text': len(tok.encode(body).ids),
               'facets_total_by_kind': json.dumps({'family': 1, 'region_aggregate': 1, 'gene': len(gs), 'rna': len(rn)}, sort_keys=True),
               'facets_kept_by_kind': json.dumps({'family': 1, 'region_aggregate': 1, 'gene': len(genes), 'rna': min(len(rn), RL.FAM_CAP)}, sort_keys=True),
               'facets_truncated': len(gs) > RL.FAM_CAP or len(rn) > RL.FAM_CAP, 'withheld_protected': 0, 'withheld_license': 0, 'evidence_best': 2, 'evidence_worst': 2,
               'license_id': 'CLEAN_ALLOW', 'license_ids': lic, 'split': sp, 'exposure_group': 'ent:rfam:%s' % acc, 'parent_ids': ['rfam:%s' % acc] + ['ensembl_gene:%s' % g for g in gs[:RL.FAM_CAP]],
               'build_id': 't9-17-gene-rna-merge-20261112', 'build_seed': c17.SEED, 'l1_dataset': 'nas4-supplemental', 'l1_key': key, 'l1_ordinal': o, 'reviewed': False,
               'license_verdict': 'CLEAN_ALLOW', 'license_mode': 'registry:t917_user_decision_20261112', 'n_facets': 2 + len(genes) + min(len(rn), RL.FAM_CAP), 'seq_len': None, 'seq_shown': None}
        for k in cols: cols[k].append(row[k])
        extra['n_genes'].append(len(gs)); extra['n_rna'].append(len(rn)); extra['n_regions'].append(fam['n_regions'])
        st['items'] += 1; st['bytes'] += len(b_); st['tokens'] += row['n_tokens_text']; st['regions_represented_by_aggregate'] += fam['n_regions']
        if gs: st['with_gene'] += 1
        if rn: st['with_rna'] += 1
        if not f['in_regions']: st['no_regions'] += 1
        for chn, res, evd in sc.screen_body(body):
            st['%s:%s' % (chn, res)] += 1
            if res != 'PASS_SCOPED': ev['item_id'].append(item_id); ev['split'].append(sp); ev['channel'].append(chn); ev['result'].append(res); ev['evidence'].append(evd or '')
        led.append((acc, 'item', None))
    types = dict(BR.ITEM_TYPES); types.update({'n_genes': pa.int64(), 'n_rna': pa.int64(), 'n_regions': pa.int64()})
    allc = dict(cols); allc.update(extra)
    tbl = pa.table({k: pa.array(v, type=types[k]) for k, v in allc.items()})
    for sub, tb in (('items-%s/rfam-family-v1' % T, tbl), ('events-%s' % T, pa.table({k: pa.array(v, type=BR.EV_SCHEMA.field(k).type) for k, v in ev.items()}))):
        d = '%s/%s' % (out, sub); os.makedirs(d, exist_ok=True)
        pq.write_table(tb, '%s/rfam.parquet.tmp' % d, compression='zstd'); os.replace('%s/rfam.parquet.tmp' % d, '%s/rfam.parquet' % d)
    st = dict(st); st['seconds'] = round(time.time() - t0, 1); st['families_listed'] = len(fams)
    os.makedirs('%s/stats-%s' % (out, T), exist_ok=True); json.dump(st, open('%s/stats-%s/rfam.json' % (out, T), 'w'), indent=1); print(json.dumps(st, indent=1))

if __name__ == '__main__':
    main()
