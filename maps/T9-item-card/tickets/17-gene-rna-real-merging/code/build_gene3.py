#!/usr/bin/env python3
"""T9-17 (generated from T9-07 build_gene.py by mk_build_gene3.py): gene-pack v3 items = T9-07 gene items plus protein_link_x / rna_link / rfam facets.  Original docstring: gene-pack v1 items (anchor ns `ensembl_gene`) from Ensembl 116 (GTF + cDNA/ncRNA fasta + primary-assembly DNA, all L1 v2) and the
reinforcement bridge ENSG -> UniProt (GO / InterPro / Pfam facets come from the linked UniProt records' own cross-reference lines).

usage: build_gene.py --out OUT --bridge DIR [--tag T] [--seed N] [--registry JSON] [--genes-file JSON]
Single process (86k genes).  Writes items-<T>/B/gene-pack-v3/part-0.parquet, facets-<T>/..., disp-<T>/{gtf,fasta,dna}.parquet (run-length dispositions),
events-<T>, stats-<T>/gene.json.  Atomic rename; skipped if the item file exists.  Reads L1 + side tables only.
"""
import os, sys
if os.environ.get('PYTHONHASHSEED') != '0':
    os.environ['PYTHONHASHSEED'] = '0'
    os.execv(sys.executable, [sys.executable, '-s'] + sys.argv)
import argparse, bisect, collections, glob, hashlib, json, re, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent.parent / '07-build-gene-rna-pack' / 'code')); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data')
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import genelib as GL
import genelib3 as G3
import c17
import build_rna as BR            # ITEM_TYPES, COV_SCHEMA, EV_SCHEMA

FACET_SCHEMA = pa.schema([('item_id', pa.string()), ('facet_idx', pa.int64()), ('facet_kind', pa.string()), ('facet_key', pa.string()), ('l1_dataset', pa.string()),
                          ('l1_record_id', pa.string()), ('aux_record_id', pa.string()), ('l2_ref', pa.string()), ('span_start', pa.int64()), ('span_end', pa.int64()),
                          ('render_key', pa.string()), ('evidence_level', pa.int64()), ('license_id', pa.string()), ('state', pa.string()), ('fragment_sha256', pa.string())])
GENE_TYPES = dict(BR.ITEM_TYPES); GENE_TYPES.pop('seq_len'); GENE_TYPES.pop('seq_shown')
GENE_TYPES.update({'n_facets': pa.int64(), 'gtf_row_lo': pa.int64(), 'gtf_row_hi': pa.int64(), 'in_gtf': pa.bool_(), 'n_tokens': pa.int64()})
SIDE = lambda out, n: pq.read_table('%s/side/%s' % (out, n))
SRC = c17.OUT07          # read-only inputs of T9-07 (side tables, protected registry)
ENSEMBL_DS = 'nas4-supplemental'
GO_RE = re.compile(r'([CFP]):(.*?);\s*([A-Z]+)')
IUPAC = set('ACGTNRYKMSWBDHVacgtnrykmswbdhv')


def strip_ver(x):
    return x.split('.')[0] if x else x


def uniprot_facets(record_id, reviewed, xrefs):
    """UniProt record xref rows (database, id, rest) -> go / domain facet candidates (shared by builder and replay)."""
    out = []
    base = 2 if reviewed else 3
    seen = set()
    for db, i, rest in xrefs:
        if db == 'GO':
            m = GO_RE.match(rest or '')
            if m and i not in seen:
                seen.add(i)
                out.append({'facet_kind': 'go', 'key': i, 'render_key': i, 'ev': 2 if m.group(3) in GL.GO_EXPERIMENTAL else 3,
                            'payload': {'id': i, 'aspect': m.group(1), 'term': m.group(2).strip(), 'code': m.group(3)}, 'record_id': record_id})
        elif db in ('InterPro', 'Pfam'):
            nm = (rest or '').split(';')[0].strip().rstrip('.')
            out.append({'facet_kind': 'domain', 'key': '%s:%s' % (db, i), 'render_key': '%s:%s' % (db, i), 'ev': base,
                        'payload': {'db': db, 'id': i, 'name': nm}, 'record_id': record_id})
    return out


def dedup_best(fs):
    """one facet per (kind, key): best evidence, then smallest record id (deterministic)."""
    best = {}
    for f in fs:
        k = (f['facet_kind'], f['key'])
        if k not in best or (f['ev'], f['record_id']) < (best[k]['ev'], best[k]['record_id']):
            best[k] = f
    return list(best.values())


def clean_desc(d):
    return GL.ws(d) if d else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--bridge', required=True); ap.add_argument('--tag', default='main')
    ap.add_argument('--seed', type=int, default=GL.SEED); ap.add_argument('--registry', default=str(HERE.parent / 'item-license-registry.t917.json'))
    ap.add_argument('--genes-file', default=None); ap.add_argument('--build-id', default='t9-17-gene-rna-merge-20261112')
    ap.add_argument('--license-mode', default='registry:t917_user_decision_20261112')
    ap.add_argument('--withhold-protected', action='store_true', default=True, help='patch mode (recipe gene-pack v2): sequence blocks whose sha is in the protected registry are not rendered')
    ap.add_argument('--recipe-version', type=int, default=3); ap.add_argument('--links-tag', default='main')
    a = ap.parse_args()
    out, T, seed = a.out, a.tag, a.seed
    fin = '%s/items-%s/B/gene-pack-v3/part-0.parquet' % (out, T)
    if os.path.exists(fin):
        print('exists, skipped', fin); return
    t0 = time.time()
    reg = json.load(open(a.registry))['by_source']
    L = lambda k: ('%s:%s' % (reg[k]['tag'], k), 'ALLOW', 0 if reg[k]['tag'] == 'CLEAN_ALLOW' else 1)
    L_ENS, L_UP, L_RNA, L_RFAM = L('ensembl'), L('uniprot'), L('rnacentral'), L('rfam')
    # ------------------------------------------------------------------ side tables
    genes = {r['gene_id']: r for r in SIDE(SRC, 'genes.parquet').to_pylist()}
    txg = SIDE(SRC, 'transcripts.parquet').to_pylist()
    fx = SIDE(SRC, 'fasta_tx.parquet').to_pylist()
    dch = SIDE(SRC, 'dna_chunks.parquet').to_pylist()
    gtf_cols = pa.concat_tables([pq.read_table(f, columns=['ordinal', 'feature', 'gene_id', 'tx_id']) for f in sorted(glob.glob(SRC + '/side/gtf/part-*.parquet'))])
    # gene blocks (contiguous ordinal ranges)
    grp = gtf_cols.filter(pc.is_valid(gtf_cols['gene_id'])).group_by('gene_id').aggregate([('ordinal', 'min'), ('ordinal', 'max'), ('ordinal', 'count')]).to_pylist()
    block = {r['gene_id']: (r['ordinal_min'], r['ordinal_max']) for r in grp}
    noncontig = [g for r in grp for g in [r['gene_id']] if r['ordinal_max'] - r['ordinal_min'] + 1 != r['ordinal_count']]
    # unit keys
    gtf_unit = glob.glob('/nas/nas6/users/wzc/datasets/nas4-supplemental/l1/20261103-night/input-f4301b154031bee98c9a*')[0]
    gtf_key = [x for x in pq.read_table(glob.glob(gtf_unit + '/records/part-00000.parquet')[0], columns=['record_id']).column(0).to_pylist()[:1]][0].split(':')[0]
    rid_gtf = lambda o: '%s:v2:%012d' % (gtf_key, o)
    # ------------------------------------------------------------------ transcripts by gene
    fas = {strip_ver(r['tx']): r for r in fx}
    tx_by_gene = collections.defaultdict(dict)
    for r in txg:
        d = {'tx': r['tx_id'], 'ver': r['tx_version'], 'name': r['tx_name'], 'biotype': r['tx_biotype'], 'source': r['tx_source'], 'tags': r['tags'],
             'n_exon': r['n_exon'], 'spliced': r['exon_len'], 'cds': r['cds_len'], 'protein': (r['protein_id'] + ('.' + r['protein_version'] if r['protein_version'] else '')) if r['protein_id'] else None,
             'utr5': r['utr5_len'], 'utr3': r['utr3_len'], 'gtf_ord': r['ordinal'], 'fasta': fas.get(r['tx_id']), 'in_gtf': True}
        tx_by_gene[r['gene_id']][r['tx_id']] = d
    gene_ids = set(genes)
    for r in fx:
        g0, t0_ = strip_ver(r['gene']), strip_ver(r['tx'])
        gene_ids.add(g0)
        if t0_ not in tx_by_gene[g0]:
            tx_by_gene[g0][t0_] = {'tx': t0_, 'ver': r['tx'].split('.')[1] if '.' in r['tx'] else None, 'name': None, 'biotype': r['tx_biotype'], 'source': None, 'tags': None,
                                   'n_exon': None, 'spliced': r['seq_len'], 'cds': None, 'protein': None, 'utr5': None, 'utr3': None, 'gtf_ord': None, 'fasta': r, 'in_gtf': False}
    fasta_by_gene = collections.defaultdict(list)
    for r in fx:
        fasta_by_gene[strip_ver(r['gene'])].append(r)
    gl = sorted(gene_ids)
    if a.genes_file:
        keep = set(json.load(open(a.genes_file))); gl = [g for g in gl if g in keep]
    # ------------------------------------------------------------------ bridge
    br = pq.read_table(a.bridge + '/ensg-to-uniprot.parquet').to_pylist()
    ann = pq.read_table(a.bridge + '/uniprot-annotations.parquet').to_pylist()
    br_by = collections.defaultdict(list)
    for r in br:
        br_by[r['ensg']].append(r)
    ann_by = collections.defaultdict(list)
    for r in ann:
        ann_by[r['record_id']].append((r['database'], r['id'], r['rest']))
    # --- T9-17 additions
    xb = pq.read_table(c17.BR + '/gene-to-uniprot-xref.parquet').to_pylist()
    xr_by = collections.defaultdict(list)
    for r in xb:
        if not r['in_t907_bridge']:
            xr_by[r['ensg']].append(r)
    for r in pq.read_table(c17.BR + '/uniprot-annotations-xref.parquet').to_pylist():
        ann_by[r['record_id']].append((r['database'], r['id'], r['rest']))
    rna_by = collections.defaultdict(list)
    for f_ in sorted(glob.glob(out + '/links-%s/b*.parquet' % a.links_tag)):
        for r in pq.read_table(f_).to_pylist():
            rna_by[r['gene']].append(r)
    xg = collections.defaultdict(list)
    for r in pq.read_table(c17.BR + '/ens-gene-xrefs.parquet').to_pylist():
        if r['xref_db'] == 'rfam': xg[r['gene']].append(r['xref_acc'])
    fam = {r['acc']: r for r in pq.read_table(c17.BR + '/rfam-families.parquet').to_pylist()}
    # ------------------------------------------------------------------ canonical transcript with a sequence, windows
    def pick_canon(txs):
        cand = [t for t in txs.values() if t['fasta']]
        if not cand:
            return None
        def rank(t):
            tg = (t['tags'] or '').split('|')
            return (0 if 'Ensembl_canonical' in tg else (1 if 'MANE_Select' in tg else 2), -t['fasta']['seq_len'], t['tx'])
        return sorted(cand, key=rank)[0]
    canon = {g: pick_canon(tx_by_gene[g]) for g in gl}
    chunks_by_chrom = collections.defaultdict(list)
    for r in dch:
        chunks_by_chrom[r['chrom']].append(r)
    for c in chunks_by_chrom.values():
        c.sort(key=lambda r: r['chunk_index'])
    windows = collections.defaultdict(list)       # chrom -> [(lo, hi, gene)]
    gwin = {}
    for g in gl:
        gr = genes.get(g)
        if gr and gr['chrom'] in chunks_by_chrom:
            lo, hi, shown = GL.gene_dna_window(gr['start'], gr['end'], gr['strand'])
            windows[gr['chrom']].append((lo, hi, g)); gwin[g] = (gr['chrom'], lo, hi, shown)
    for c in windows.values():
        c.sort()
    # ---- read the genome chunks once, copy window pieces
    pieces = collections.defaultdict(list)
    chunk_used = set()
    DNA = glob.glob('/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/20261102-schema-v2-scale/input-f7cbc93039e4ce374f4c*')[0]
    for fp in sorted(glob.glob(DNA + '/records/part-*.parquet')):
        tb = pq.read_table(fp, columns=['record_id', 'ordinal', 'payload'])
        P = tb.column('payload'); cr = pc.struct_field(P, 'source_record_id').to_pylist(); ss = pc.struct_field(P, 'sequence_start').to_pylist()
        se = pc.struct_field(P, 'sequence_end').to_pylist(); sq = pc.struct_field(P, 'sequence').to_pylist(); rids = tb.column('record_id').to_pylist()
        for i in range(tb.num_rows):
            ws_ = windows.get(cr[i])
            if not ws_:
                continue
            cs, ce = ss[i] + 1, se[i]                      # 1-based closed chunk coordinates
            j = bisect.bisect_left(ws_, (cs - GL.SEQ_MAX - 1, '', ''))
            while j < len(ws_) and ws_[j][0] <= ce:
                lo, hi, g = ws_[j]
                if hi >= cs:
                    x, y = max(lo, cs), min(hi, ce)
                    pieces[g].append((x, sq[i][x - cs:y - cs + 1], rids[i]))
                    chunk_used.add(rids[i])
                j += 1
    gdna = {}
    bad_dna = 0
    for g, (chrom, lo, hi, shown) in gwin.items():
        ps = sorted(pieces.get(g, []))
        s = ''.join(p[1] for p in ps)
        if len(s) != hi - lo + 1 or not set(s) <= IUPAC:
            bad_dna += 1; continue
        gdna[g] = (GL.revcomp(s) if genes[g]['strand'] == '-' else s, ps[0][2])
    # ---- transcript sequences of canonical transcripts
    need = {}
    for g, c in canon.items():
        if c:
            need[c['fasta']['record_id']] = g
    tseq = {}
    FU = {'cdna': '/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/20261101/input-4e1da794434cd9b1', 'ncrna': '/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/20261101/input-7d9b89c805173172'}
    for U in FU.values():
        for fp in sorted(glob.glob(U + '/records/part-*.parquet')):
            tb = pq.read_table(fp, columns=['record_id', 'payload'])
            for rid, s in zip(tb.column('record_id').to_pylist(), pc.struct_field(tb.column('payload'), 'sequence').to_pylist()):
                if rid in need:
                    tseq[need[rid]] = s
    print('prepared', len(gl), 'genes; windows', len(gwin), 'dna ok', len(gdna), 'bad dna', bad_dna, 'tseq', len(tseq), round(time.time() - t0), 's', flush=True)
    # ------------------------------------------------------------------ build items
    from tokenizers import Tokenizer
    from ops.pool_mvp_v1 import screen_v1 as S
    tok = Tokenizer.from_file(BR.TOK)
    sc = S.Screener('/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1')
    preg = json.load(open(SRC + '/protected/nuc_sha256.json'))
    cols = {k: [] for k in GENE_TYPES}; frows = []; ev = {k: [] for k in BR.EV_SCHEMA.names}
    tx_disp = {}      # fasta record_id -> 'item' | 'facet_truncated'
    gtf_tx_kept = {}  # (gene, tx) -> bool
    gtf_gene_item = set()
    st = collections.Counter(); hubs = []
    for g in gl:
        gr = genes.get(g); txs = tx_by_gene[g]; fl = fasta_by_gene.get(g, [])
        item_id = 'B:ensembl_gene:%s' % g
        F = []
        def add(kind, key, payload, rk, ev_, lic, rec=None, aux=None, l2=None, span=(None, None)):
            F.append({'facet_kind': kind, 'key': key, 'payload': payload, 'render_key': rk, 'ev': ev_, 'lic': lic, 'record_id': rec, 'aux': aux, 'l2': l2, 'span': span, 'state': 'rendered' if lic[1] == 'ALLOW' else 'withheld_license'})
        # --- annot
        fa0 = sorted(fl, key=lambda r: r['tx'])[0] if fl else None
        sym = (gr['gene_name'] if gr and gr['gene_name'] else None) or (next((r['symbol'] for r in sorted(fl, key=lambda r: r['tx']) if r['symbol']), None))
        if gr:
            gver = gr['gene_version']; biotype = gr['gene_biotype']; source = gr['gene_source']
            loc = 'chromosome %s:%d-%d (strand %s)' % (gr['chrom'], gr['start'], gr['end'], gr['strand']); span = gr['end'] - gr['start'] + 1
            arec = rid_gtf(gr['ordinal'])
        else:
            gver = fa0['gene'].split('.')[1] if '.' in fa0['gene'] else None; biotype = fa0['gene_biotype']; source = 'not in the Ensembl GTF'
            lc = fa0['locus'].split(':')
            los = [int(strip_ver(x['locus'].split(':')[3])) for x in fl]; his = [int(x['locus'].split(':')[4]) for x in fl]
            loc = '%s %s:%d-%d (strand %s; span of the listed transcripts)' % (lc[0], lc[2], min(los), max(his), '-' if lc[5] == '-1' else '+'); span = max(his) - min(los) + 1
            arec = fa0['record_id']
        desc = clean_desc(next((r['description'] for r in sorted(fl, key=lambda r: r['tx']) if r['description']), None))
        ev_an = 2 if (source or '').find('havana') >= 0 else 3
        add('annot', 'annot', {'gene_id_ver': g + ('.' + gver if gver else ''), 'symbol': sym, 'biotype': biotype, 'location': loc, 'source': source, 'span': span,
                               'description': desc, 'n_tx_total': len(txs), 'no_dna': (g not in gwin), 'release': GL.RELEASE},
            '', ev_an, L_ENS, rec=arec, aux=fa0['record_id'] if (fa0 and (not gr or not gr['gene_name'] or desc)) else None)
        # --- transcripts
        for tid, t in sorted(txs.items()):
            lic = L_ENS
            tags = sorted(x for x in (t['tags'] or '').split('|') if x in GL.NOTABLE_TAGS)
            tver = t['ver'] or (t['fasta']['tx'].split('.')[1] if t['fasta'] and '.' in t['fasta']['tx'] else None)
            rec = rid_gtf(t['gtf_ord']) if t['gtf_ord'] is not None else t['fasta']['record_id']
            add('transcript', tid, {'tx_id_ver': tid + ('.' + tver if tver else ''), 'name': t['name'], 'biotype': t['biotype'], 'n_exon': t['n_exon'], 'spliced_len': t['spliced'],
                                    'cds_len': t['cds'], 'protein': t['protein'], 'utr5': t['utr5'], 'utr3': t['utr3'], 'tags': tags}, tid,
                2 if ((t['source'] or '').find('havana') >= 0) else 3, lic, rec=rec)
        # --- UniProt links
        merged_recs = []
        for r in sorted(br_by.get(g, []), key=lambda r: r['accession']):
            pay = {'accession': r['accession'], 'entry_name': r['entry_name'], 'reviewed': r['reviewed'], 'name': r['protein_name']}
            l2 = 'bridge:ensg-to-uniprot.parquet#%s|%s' % (g, r['accession'])
            if r['merge_status'] == 'merged':
                add('protein_link', r['accession'], pay, r['accession'], 2 if r['reviewed'] else 3, L_UP, rec=r['record_id'], l2=l2)
                merged_recs.append(r)
            else:
                add('candidate', r['accession'], pay, r['accession'], 5, L_UP, rec=r['record_id'], l2=l2)
        for r in sorted(xr_by.get(g, []), key=lambda r: r['accession']):
            pay = {'accession': r['accession'], 'entry_name': r['entry_name'], 'reviewed': r['reviewed'], 'name': r['protein_name'], 'via': ('HGNC ' + r['hgnc_ids']) if r['hgnc_ids'] else ('NCBI Gene ' + r['ncbi_gene_ids'])}
            l2 = 'bridge:gene-to-uniprot-xref.parquet#%s|%s' % (g, r['accession'])
            if r['merge_status'] == 'merged':
                add('protein_link_x', r['accession'], pay, r['accession'], 2 if r['reviewed'] else 3, L_UP, rec=r['record_id'], l2=l2)
                merged_recs.append(r)
            else:
                add('candidate', r['accession'], pay, r['accession'], 5, L_UP, rec=r['record_id'], l2=l2)
        seen_rna = set()
        for r in sorted(rna_by.get(g, []), key=lambda r: (r['rna_sid'], r['tx'])):
            if (r['rna_sid'], r['tx']) in seen_rna: continue
            seen_rna.add((r['rna_sid'], r['tx']))
            add('rna_link', r['rna_sid'] + '|' + r['tx'], {'sid': r['rna_sid'], 'tx': r['tx'], 'entry': r['rep_sid'], 'status': r['link_status']}, r['rna_sid'] + '|' + r['tx'],
                2 if r['link_status'] == 'merged' else 5, L_RNA, rec=r['rna_record_id'], l2='bridge:links-%s#%s|%s' % (a.links_tag, r['rna_sid'], r['tx']))
        for acc in sorted(set(xg.get(g, []))):
            fr = fam.get(acc)
            add('rfam', acc, {'acc': acc, 'name': (fr['name'] if fr and fr['name'] else 'name not in Rfam.cm')}, acc, 2, L_RFAM, rec=(fr['cm_record'] if fr else None), l2='bridge:ens-gene-xrefs.parquet#%s|%s' % (g, acc))
        up = []
        for r in merged_recs:
            up += uniprot_facets(r['record_id'], r['reviewed'], ann_by.get(r['record_id'], []))
        for f in dedup_best(up):
            add(f['facet_kind'], f['key'], f['payload'], f['render_key'], f['ev'], L_UP, rec=f['record_id'], l2='bridge:uniprot-annotations.parquet#%s' % f['record_id'])
        # --- sequences
        c = canon[g]
        wp = []
        def prot(seq_):
            hx = hashlib.sha256(GL.ws(seq_).upper().replace('U', 'T').encode()).hexdigest()
            return a.withhold_protected and (hx in preg['deepstarr_valtest'] or hx in preg['beacon_gue'])
        if c is not None and g in tseq and prot(tseq[g][:GL.SEQ_MAX]):
            wp.append(('tseq', c['tx']))
        elif c is not None and g in tseq:
            s = tseq[g]; shown = s[:GL.SEQ_MAX]
            add('tseq', c['tx'], {'tx_id_ver': c['fasta']['tx'], 'canonical': 'Ensembl_canonical' in (c['tags'] or ''), 'length': len(s), 'shown': len(shown), 'sequence': shown},
                '', 2, L_ENS, rec=c['fasta']['record_id'])
        if g in gdna and prot(gdna[g][0]):
            wp.append(('gseq', g))
        elif g in gdna:
            s, r0 = gdna[g]; chrom, lo, hi, shown = gwin[g]
            add('gseq', g, {'chrom': chrom, 'lo': lo, 'hi': hi, 'shown': shown, 'sequence': s}, '', 2, L_ENS, rec=r0, span=(lo, hi))
        # --- licence: withheld facets are dropped from F before truncation (counted)
        wl = [f for f in F if f['state'] != 'rendered']
        F = [f for f in F if f['state'] == 'rendered']
        kept, total, kept_n = G3.truncate(F, item_id, seed)
        keptset = {id(f) for f in kept}
        body_facets = []
        for i, f in enumerate(sorted(kept, key=lambda f: (G3.ORDER_GENE.index(f['facet_kind']), f['render_key'], f['key']))):
            f['idx'] = i
            body_facets.append({'facet_idx': i, 'facet_kind': f['facet_kind'], 'render_key': f['render_key'], 'payload': f['payload'], 'state': 'rendered'})
        body = G3.render_gene_pack_v3({}, body_facets)
        b = body.encode('utf-8'); ch = hashlib.sha256(b).hexdigest()
        lics = sorted({f['lic'][0] for f in kept}, key=lambda x: x); lstrict = max(kept, key=lambda f: f['lic'][2])['lic']
        evs = [f['ev'] for f in kept]
        split = GL.split_of('ensembl_gene', g)
        n_tok = len(tok.encode(body).ids)
        row = {'item_id': item_id, 'logical_id': item_id, 'item_type': 'B', 'anchor_ns': 'ensembl_gene', 'anchor_value': g, 'chunk_idx': None, 'n_chunks': None,
               'provenance': 'rendered', 'recipe_id': 'gene-pack', 'recipe_version': a.recipe_version, 'recipe_code_sha256': hashlib.sha256((GL.SELF_SHA256 + G3.SELF_SHA256).encode()).hexdigest(), 'content_sha256': ch,
               'n_chars': len(body), 'n_bytes': len(b), 'n_tokens_text': None, 'facets_total_by_kind': json.dumps(total, sort_keys=True),
               'facets_kept_by_kind': json.dumps(kept_n, sort_keys=True), 'facets_truncated': any(total[k] > kept_n.get(k, 0) for k in total),
               'withheld_protected': len(wp), 'withheld_license': len(wl), 'evidence_best': min(evs), 'evidence_worst': max(evs), 'license_id': lstrict[0], 'license_ids': lics,
               'split': split, 'exposure_group': 'ent:ensembl_gene:%s' % g, 'parent_ids': ['ensembl_gene:%s' % g] + sorted({'uniprot:%s' % f['key'] for f in kept if f['facet_kind'] in ('protein_link', 'protein_link_x', 'candidate')}) + sorted({'rnacentral:%s' % f['payload']['sid'] for f in kept if f['facet_kind'] == 'rna_link'}),
               'build_id': a.build_id, 'build_seed': seed, 'l1_dataset': ENSEMBL_DS, 'l1_key': (arec.split(':')[0]), 'l1_ordinal': int(arec.split(':')[-1]), 'reviewed': False,
               'license_verdict': 'CLEAN_ALLOW', 'license_mode': a.license_mode, 'n_facets': len(kept),
               'gtf_row_lo': block[g][0] if g in block else None, 'gtf_row_hi': block[g][1] if g in block else None, 'in_gtf': g in genes, 'n_tokens': n_tok}
        for k in cols:
            cols[k].append(row[k])
        st['items'] += 1; st['bytes'] += len(b); st['chars'] += len(body); st['tokens'] += n_tok
        if row['facets_truncated']:
            st['truncated_items'] += 1
        for kd in total:
            st['facet_total:' + kd] += total[kd]; st['facet_kept:' + kd] += kept_n.get(kd, 0)
        hubs.append((len(F), g))
        for f in sorted(kept, key=lambda f: f['idx']):
            frows.append({'item_id': item_id, 'facet_idx': f['idx'], 'facet_kind': f['facet_kind'], 'facet_key': f['key'], 'l1_dataset': 'uniprot' if f['facet_kind'] in ('protein_link', 'protein_link_x', 'candidate', 'go', 'domain') else ENSEMBL_DS,
                          'l1_record_id': f['record_id'], 'aux_record_id': f['aux'], 'l2_ref': f['l2'], 'span_start': f['span'][0], 'span_end': f['span'][1], 'render_key': f['render_key'],
                          'evidence_level': f['ev'], 'license_id': f['lic'][0], 'state': 'rendered', 'fragment_sha256': hashlib.sha256(G3.fragment(f).encode()).hexdigest()})
        for j, (kd, ky) in enumerate(wp):
            frows.append({'item_id': item_id, 'facet_idx': len(kept) + j, 'facet_kind': kd, 'facet_key': ky, 'l1_dataset': ENSEMBL_DS, 'l1_record_id': None, 'aux_record_id': None, 'l2_ref': None,
                          'span_start': None, 'span_end': None, 'render_key': '', 'evidence_level': 2, 'license_id': L_ENS[0], 'state': 'withheld_protected', 'fragment_sha256': None})
        # transcript dispositions
        for tid, t in txs.items():
            kt = any(f['facet_kind'] == 'transcript' and f['key'] == tid for f in kept)
            gtf_tx_kept[(g, tid)] = kt
            if t['fasta']:
                used = kt or (c is not None and c['tx'] == tid and g in tseq)
                tx_disp[t['fasta']['record_id']] = 'item' if used else 'facet_truncated'
        # screens
        for chn, res, evd in sc.screen_body(body):
            st['%s:%s' % (chn, res)] += 1
            if res != 'PASS_SCOPED':
                ev['item_id'].append(item_id); ev['split'].append(split); ev['channel'].append(chn); ev['result'].append(res); ev['evidence'].append(evd or '')
        for f in kept:
            if f['facet_kind'] in ('tseq', 'gseq'):
                seqn = GL.ws(f['payload']['sequence']).upper().replace('U', 'T'); hx = hashlib.sha256(seqn.encode()).hexdigest()
                for nm in ('deepstarr_valtest', 'beacon_gue'):
                    if hx in preg[nm]:
                        ev['item_id'].append(item_id); ev['split'].append(split); ev['channel'].append('seq_sha:' + nm + ':' + f['facet_kind']); ev['result'].append('HIT_EXACT'); ev['evidence'].append(preg[nm][hx])
    # ------------------------------------------------------------------ write
    def put(sub, name, tb):
        d = '%s/%s' % (out, sub); os.makedirs(d, exist_ok=True)
        pq.write_table(tb, '%s/%s.tmp' % (d, name), compression='zstd')
    tbl = pa.table({k: pa.array(v, type=GENE_TYPES[k]) for k, v in cols.items()}); tbl = tbl.take(pc.sort_indices(tbl['item_id']))
    ft = pa.Table.from_pylist(frows, schema=FACET_SCHEMA)
    ft = ft.take(pc.sort_indices(ft, sort_keys=[('item_id', 'ascending'), ('facet_idx', 'ascending')]))
    # dispositions of GTF rows (by ordinal)
    gt = gtf_cols.to_pylist()
    gd = []
    gene_has_item = {g for g in gl}
    for r in gt:
        o, ft_, g_, tx_ = r['ordinal'], r['feature'], r['gene_id'], r['tx_id']
        if g_ is None:
            d = ('excluded', 'no_anchor')
        elif g_ not in gene_has_item:
            d = ('excluded', 'out_of_recipe')
        elif ft_ == 'gene':
            d = ('item', None)
        elif ft_ in ('start_codon', 'stop_codon', 'Selenocysteine'):
            d = ('excluded', 'out_of_recipe')
        elif ft_ == 'transcript' or tx_ is not None:
            d = ('item', None) if gtf_tx_kept.get((g_, tx_), False) else ('excluded', 'facet_truncated')
        else:
            d = ('excluded', 'out_of_recipe')
        gd.append((o, d[0], d[1]))
    gd.sort()
    def runs(rows, ds, key):
        rr = []
        for o, d, r in rows:
            if rr and rr[-1][4] == d and rr[-1][5] == r and rr[-1][3] + 1 == o:
                rr[-1][3] = o; rr[-1][6] += 1
            else:
                rr.append([ds, key, o, o, d, r, 1])
        return rr
    cov_gtf = runs(gd, ENSEMBL_DS, gtf_key)
    fd = []
    for r in fx:
        fd.append((r['ordinal'], r['kind'], r['record_id'], tx_disp.get(r['record_id'], 'facet_truncated')))
    cov_f = []
    for kind in ('cdna', 'ncrna'):
        rows = sorted((o, 'item' if d == 'item' else 'excluded', None if d == 'item' else 'facet_truncated') for o, k, rid, d in fd if k == kind)
        key = [rid for o, k, rid, d in fd if k == kind][0].split(':')[0]
        cov_f += runs(rows, ENSEMBL_DS, key)
    dk = dch[0]['record_id'].split(':')[0]
    cov_d = runs(sorted((r['ordinal'], 'item' if r['record_id'] in chunk_used else 'excluded', None if r['record_id'] in chunk_used else 'out_of_recipe') for r in dch), ENSEMBL_DS, dk)
    cov = pa.Table.from_pylist([dict(zip(BR.COV_SCHEMA.names, r)) for r in cov_gtf + cov_f + cov_d], schema=BR.COV_SCHEMA)
    evt = pa.table({k: pa.array(v, type=BR.EV_SCHEMA.field(k).type) for k, v in ev.items()})
    put('facets-%s/B/gene-pack-v3' % T, 'part-0.parquet', ft); put('coverage-%s' % T, 'gene-pack.parquet', cov); put('events-%s' % T, 'gene-pack.parquet', evt)
    sd = '%s/stats-%s' % (out, T); os.makedirs(sd, exist_ok=True)
    st = dict(st); st.update({'genes': len(gl), 'genes_in_gtf': sum(1 for g in gl if g in genes), 'genes_fasta_only': sum(1 for g in gl if g not in genes), 'with_gseq': len(gdna), 'with_tseq': len(tseq),
                              'bad_dna': bad_dna, 'noncontiguous_gtf_blocks': len(noncontig), 'bridge_genes_with_proteins': sum(1 for g in gl if g in br_by),
                              'chunks_used': len(chunk_used), 'seconds': round(time.time() - t0, 1), 'top_hubs_candidates': sorted(hubs, reverse=True)[:5]})
    json.dump(st, open('%s/gene.json' % sd, 'w'), indent=1, default=str)
    put('items-%s/B/gene-pack-v3' % T, 'part-0.parquet', tbl)
    for sub, name in (('facets-%s/B/gene-pack-v3' % T, 'part-0.parquet'), ('coverage-%s' % T, 'gene-pack.parquet'), ('events-%s' % T, 'gene-pack.parquet'), ('items-%s/B/gene-pack-v3' % T, 'part-0.parquet')):
        os.replace('%s/%s/%s.tmp' % (out, sub, name), '%s/%s/%s' % (out, sub, name))
    print(json.dumps(st, indent=1, default=str)[:3000])


if __name__ == '__main__':
    main()
