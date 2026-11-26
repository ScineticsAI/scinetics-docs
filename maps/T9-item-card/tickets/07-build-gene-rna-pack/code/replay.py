#!/usr/bin/env python3
"""T9-07 replay: rebuild sampled item bodies from L1 through ops/l1_v3/reader.py (a read path different from the bulk builders), twice each,
and compare with the built item table (bytes, sha256, n_bytes).

usage: replay.py --out OUT --tag T --kind rna|gene --n N --seed S --json RESULT.json [--procs P] [--tamper]
Sampling: item_ids sorted by sha256("<seed>|<item_id>"), first N (global over all parts).  Independent re-implementations: the GTF block is parsed from the raw
GTF text of the L1 records (not the side tables); GO / InterPro / Pfam come from reader.children(record, 'xrefs'); the DNA window is cut from the chunk records.
Shared with the builders: genelib.truncate / render_* (the recipe itself) and the bridge file ensg-to-uniprot.parquet (L2 input).
--tamper flips one letter of every rebuilt sequence: negative control, all samples must then FAIL.
"""
import argparse, collections, glob, hashlib, json, multiprocessing as mp, os, re, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data/ops'); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data')
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import genelib as GL
import licreg_t907 as LR
from l1_v3 import reader

DS = 'nas4-supplemental'
ATTR = re.compile(r'(\w+) "([^"]*)";')
G = {}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def rec(rid):
    return reader.read_record(rid, dataset=DS, columns=None)


def raw_text(r):
    b = r['raw_record']
    return b.decode('utf-8') if isinstance(b, (bytes, bytearray)) else b


def fasta_of(rid):
    r = rec(rid)
    txt = raw_text(r).split('\n')
    return txt[0].lstrip('>'), ''.join(x.strip() for x in txt[1:])


HDR = re.compile(r'^(?P<tx>\S+) (?P<kind>\S+) (?P<locus>\S+) gene:(?P<gene>\S+) gene_biotype:(?P<gb>\S+) transcript_biotype:(?P<tb>\S+)(?: gene_symbol:(?P<sym>\S+))?(?: description:(?P<desc>.*))?$')


def replay_rna(item):
    rid = '%s:%012d' % (item['l1_key'], item['l1_ordinal'])
    r = rec(rid)
    lines = raw_text(r).split('\n')
    h = lines[0].lstrip('>')
    seq = ''.join(x.strip() for x in lines[1:])
    if item['anchor_ns'] == 'rnacentral':
        acc, rest = h.split(' ', 1); sub = None
    else:
        acc = h.split(' ', 1)[0]; rest = h[len(acc):].strip()
        sub = 'SSU ' if 'SSURef' in r['source_uri'] else 'LSU '
    if G['tamper']:
        seq = ('A' if seq[0] != 'A' else 'C') + seq[1:]
    return GL.render_rna_pack_v1({'ns': item['anchor_ns'], 'accession': acc, 'header_rest': rest, 'length': len(seq), 'sequence': seq, 'subunit': sub})


def parse_gtf_line(txt):
    f = txt.rstrip('\n').split('\t')
    a, tags = {}, []
    for k, v in ATTR.findall(f[8]):
        if k == 'tag':
            tags.append(v)
        else:
            a[k] = v
    return f, a, tags


def replay_gene(item, frows):
    g = item['anchor_value']
    F = []
    L_ENS = G['reg'].get('ensembl'); L_UP = G['reg'].get('uniprot')
    lo, hi = item['gtf_row_lo'], item['gtf_row_hi']
    gtf = {}
    gene_attr = None; gene_f = None
    tx = {}
    if lo is not None:
        key = item['l1_key']
        for o in range(lo, hi + 1):
            f, a, tags = parse_gtf_line(raw_text(rec('%s:v2:%012d' % (key, o))))
            ft = f[2]; ln = int(f[4]) - int(f[3]) + 1
            if ft == 'gene':
                gene_f, gene_attr = f, a
            else:
                t = tx.setdefault(a['transcript_id'], {'exon': 0, 'exon_len': 0, 'cds_len': None, 'protein': None, 'utr5': None, 'utr3': None, 'row': None, 'tags': [], 'attrs': {}})
                if ft == 'transcript':
                    t['row'] = o; t['attrs'] = a; t['tags'] = tags
                elif ft == 'exon':
                    t['exon'] += 1; t['exon_len'] += ln
                elif ft == 'CDS':
                    t['cds_len'] = (t['cds_len'] or 0) + ln
                    if a.get('protein_id'):
                        t['protein'] = a['protein_id'] + ('.' + a['protein_version'] if a.get('protein_version') else '')
                elif ft == 'five_prime_utr':
                    t['utr5'] = (t['utr5'] or 0) + ln
                elif ft == 'three_prime_utr':
                    t['utr3'] = (t['utr3'] or 0) + ln
    # fasta records of the gene (listed by the side map, contents read through the reader)
    fl = G['fasta_by_gene'].get(g, [])
    fdata = {}
    for r0 in fl:
        h, s = fasta_of(r0['record_id'])
        m = HDR.match(h)
        fdata[r0['record_id']] = (m.groupdict(), s)
    fsorted = sorted(fdata.items(), key=lambda kv: kv[1][0]['tx'])
    fasta_by_tx = {k_[1][0]['tx'].split('.')[0]: (k_[0], k_[1]) for k_ in fdata.items()}
    gtf_ids = {k for k, t in tx.items() if t['row'] is not None}
    # --- annot
    sym = (gene_attr or {}).get('gene_name') or next((m['sym'] for rid, (m, s) in fsorted if m.get('sym')), None)
    desc = GL.ws(next((m['desc'] for rid, (m, s) in fsorted if m.get('desc')), None) or '') or None
    if gene_f:
        gver = gene_attr.get('gene_version'); biotype = gene_attr.get('gene_biotype'); source = gene_attr.get('gene_source')
        chrom, gs, ge, strand = gene_f[0], int(gene_f[3]), int(gene_f[4]), gene_f[6]
        loc = 'chromosome %s:%d-%d (strand %s)' % (chrom, gs, ge, strand); span = ge - gs + 1
    else:
        m0 = fsorted[0][1][0]
        gver = m0['gene'].split('.')[1] if '.' in m0['gene'] else None; biotype = m0['gb']; source = 'not in the Ensembl GTF'
        lc = m0['locus'].split(':')
        los = [int(m['locus'].split(':')[3]) for rid, (m, s) in fsorted]; his = [int(m['locus'].split(':')[4]) for rid, (m, s) in fsorted]
        loc = '%s %s:%d-%d (strand %s; span of the listed transcripts)' % (lc[0], lc[2], min(los), max(his), '-' if lc[5] == '-1' else '+'); span = max(his) - min(los) + 1
        chrom = None
    n_tx_total = len(gtf_ids) + sum(1 for k in fasta_by_tx if k not in gtf_ids)
    has_dna = gene_f is not None and chrom in G['chunks']
    F.append({'facet_kind': 'annot', 'key': 'annot', 'render_key': '', 'ev': 2 if 'havana' in (source or '') else 3,
              'payload': {'gene_id_ver': g + ('.' + gver if gver else ''), 'symbol': sym, 'biotype': biotype, 'location': loc, 'source': source, 'span': span,
                          'description': desc, 'n_tx_total': n_tx_total, 'no_dna': not has_dna, 'release': GL.RELEASE}, 'lic': L_ENS})
    # --- transcripts
    allt = {}
    for tid, t in tx.items():
        if t['row'] is None:
            continue
        a = t['attrs']
        allt[tid] = {'tx_id_ver': tid + ('.' + a['transcript_version'] if a.get('transcript_version') else ''), 'name': a.get('transcript_name'), 'biotype': a.get('transcript_biotype'),
                     'n_exon': t['exon'] or None, 'spliced_len': t['exon_len'] or None, 'cds_len': t['cds_len'], 'protein': t['protein'], 'utr5': t['utr5'], 'utr3': t['utr3'],
                     'tags': sorted(x for x in t['tags'] if x in GL.NOTABLE_TAGS)}, 2 if 'havana' in (a.get('transcript_source') or '') else 3
    for k, (rid, (m, s)) in fasta_by_tx.items():
        if k not in gtf_ids:
            tv = m['tx'].split('.')[1] if '.' in m['tx'] else None
            allt[k] = {'tx_id_ver': k + ('.' + tv if tv else ''), 'name': None, 'biotype': m['tb'], 'n_exon': None, 'spliced_len': len(s), 'cds_len': None, 'protein': None,
                       'utr5': None, 'utr3': None, 'tags': []}, 3
    for tid, (p, e) in allt.items():
        F.append({'facet_kind': 'transcript', 'key': tid, 'render_key': tid, 'ev': e, 'payload': p, 'lic': L_ENS})
    # --- UniProt (bridge rows are the L2 input; GO/InterPro/Pfam re-read from L1 xrefs)
    ups = []
    for r in G['bridge'].get(g, []):
        pay = {'accession': r['accession'], 'entry_name': r['entry_name'], 'reviewed': r['reviewed'], 'name': r['protein_name']}
        if r['merge_status'] == 'merged':
            F.append({'facet_kind': 'protein_link', 'key': r['accession'], 'render_key': r['accession'], 'ev': 2 if r['reviewed'] else 3, 'payload': pay, 'lic': L_UP})
            ups.append(r)
        else:
            F.append({'facet_kind': 'candidate', 'key': r['accession'], 'render_key': r['accession'], 'ev': 5, 'payload': pay, 'lic': L_UP})
    best = {}
    for r in ups:
        xr = reader.children(r['record_id'], 'xrefs', columns=['database', 'id', 'rest']).to_pylist()
        seen = set()
        for x in xr:
            db, i, rest = x['database'], x['id'], x['rest']
            if db == 'GO':
                m = re.match(r'([CFP]):(.*?);\s*([A-Z]+)', rest or '')
                if m and i not in seen:
                    seen.add(i)
                    cand = ('go', i, 2 if m.group(3) in GL.GO_EXPERIMENTAL else 3, {'id': i, 'aspect': m.group(1), 'term': m.group(2).strip(), 'code': m.group(3)}, r['record_id'])
                else:
                    continue
            elif db in ('InterPro', 'Pfam'):
                cand = ('domain', '%s:%s' % (db, i), 2 if r['reviewed'] else 3, {'db': db, 'id': i, 'name': (rest or '').split(';')[0].strip().rstrip('.')}, r['record_id'])
            else:
                continue
            k = (cand[0], cand[1])
            if k not in best or (cand[2], cand[4]) < (best[k][2], best[k][4]):
                best[k] = cand
    for (kind, key), c in best.items():
        F.append({'facet_kind': kind, 'key': key, 'render_key': key, 'ev': c[2], 'payload': c[3], 'lic': L_UP})
    # --- sequences
    tsf = [f for f in frows if f['facet_kind'] == 'tseq']
    if tsf:
        h, s = fasta_of(tsf[0]['l1_record_id'])
        m = HDR.match(h)
        sh = s[:GL.SEQ_MAX]
        if G['tamper']:
            sh = ('A' if sh[0] != 'A' else 'C') + sh[1:]
        F.append({'facet_kind': 'tseq', 'key': m['tx'].split('.')[0], 'render_key': '', 'ev': 2, 'lic': L_ENS,
                  'payload': {'tx_id_ver': m['tx'], 'canonical': any('Ensembl_canonical' in (tx.get(m['tx'].split('.')[0], {'tags': []})['tags']) for _ in [0]), 'length': len(s), 'shown': len(sh), 'sequence': sh}})
    if has_dna:
        wlo, whi, shown = GL.gene_dna_window(gs, ge, strand)
        parts = []
        for c in G['chunks'][chrom]:
            cs, ce = c['start'] + 1, c['end']
            if ce >= wlo and cs <= whi:
                s = rec(c['record_id'])['payload']['sequence']
                x, y = max(wlo, cs), min(whi, ce)
                parts.append((x, s[x - cs:y - cs + 1]))
        s = ''.join(p[1] for p in sorted(parts))
        s = GL.revcomp(s) if strand == '-' else s
        if G['tamper']:
            s = ('A' if s[0] != 'A' else 'C') + s[1:]
        F.append({'facet_kind': 'gseq', 'key': g, 'render_key': '', 'ev': 2, 'lic': L_ENS, 'payload': {'chrom': chrom, 'lo': wlo, 'hi': whi, 'shown': shown, 'sequence': s}})
    kept, total, kept_n = GL.truncate(F, item['item_id'], item['build_seed'])
    bf = []
    for i, f in enumerate(sorted(kept, key=lambda f: (GL.ORDER_GENE.index(f['facet_kind']), f['render_key'], f['key']))):
        bf.append({'facet_idx': i, 'facet_kind': f['facet_kind'], 'render_key': f['render_key'], 'payload': f['payload'], 'state': 'rendered'})
    return GL.render_gene_pack_v1({}, bf)


def init(cfg):
    G.update(cfg)
    G['reg'] = LR.load_registry(cfg['registry'])
    out = cfg['out']
    fx = pq.read_table(out + '/side/fasta_tx.parquet', columns=['record_id', 'gene', 'tx']).to_pylist()
    d = collections.defaultdict(list)
    for r in fx:
        d[r['gene'].split('.')[0]].append(r)
    G['fasta_by_gene'] = d
    ch = pq.read_table(out + '/side/dna_chunks.parquet', columns=['record_id', 'chrom', 'chunk_index', 'start', 'end']).to_pylist()
    c = collections.defaultdict(list)
    for r in ch:
        c[r['chrom']].append(r)
    G['chunks'] = c
    b = collections.defaultdict(list)
    for r in pq.read_table(cfg['bridge'] + '/ensg-to-uniprot.parquet').to_pylist():
        b[r['ensg']].append(r)
    G['bridge'] = b


def work(a):
    item, frows = a
    try:
        t0 = time.time()
        f = replay_rna if item['recipe_id'] == 'rna-pack' else None
        b1 = (replay_rna(item) if f else replay_gene(item, frows)).encode('utf-8')
        b2 = (replay_rna(item) if f else replay_gene(item, frows)).encode('utf-8')
        return {'item_id': item['item_id'], 'twice_equal': b1 == b2, 'sha_equal': sha(b1) == item['content_sha256'], 'n_bytes_equal': len(b1) == item['n_bytes'],
                'seconds': round(time.time() - t0, 2), 'n_bytes': len(b1)}
    except Exception as e:
        import traceback
        return {'item_id': item['item_id'], 'error': traceback.format_exc()[-500:]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--tag', default='main'); ap.add_argument('--kind', required=True, choices=['rna', 'gene'])
    ap.add_argument('--n', type=int, default=200); ap.add_argument('--seed', type=int, default=7); ap.add_argument('--json', required=True)
    ap.add_argument('--procs', type=int, default=0); ap.add_argument('--tamper', action='store_true'); ap.add_argument('--part-filter', default='')
    ap.add_argument('--bridge', default='/nas/nas6/users/wzc/datasets/_l2_bridges/20261111-t907-gene-rna')
    ap.add_argument('--registry', default=str(HERE.parent / 'item-license-registry.json'))
    a = ap.parse_args()
    W = a.procs or int(float(os.environ.get('RESOURCE_CPU_CORES', 4)))
    sub = 'rna-pack-v1' if a.kind == 'rna' else 'gene-pack-v1'
    fs = sorted(f for f in glob.glob('%s/items-%s/B/%s/*.parquet' % (a.out, a.tag, sub)) if a.part_filter in os.path.basename(f))
    # sampling rule: item_ids ordered by sha256("<seed>|<item_id>"), first N.  Streamed: a bounded heap per part (never materialises the 46M ids as one list)
    import heapq
    top = []
    for f in fs:
        for x in pq.read_table(f, columns=['item_id']).column(0).to_pylist():
            h = hashlib.sha256(('%d|%s' % (a.seed, x)).encode()).hexdigest()
            if len(top) < a.n:
                heapq.heappush(top, (-int(h, 16), x))
            elif -int(h, 16) > top[0][0]:
                heapq.heapreplace(top, (-int(h, 16), x))
    pick = {x for _, x in top}
    items = []
    for f in fs:
        t = pq.read_table(f)
        m = pc.is_in(t['item_id'], value_set=pa.array(sorted(pick)))
        if pc.any(m).as_py():
            items += t.filter(m).to_pylist()
    items.sort(key=lambda r: r['item_id'])
    fr = collections.defaultdict(list)
    if a.kind == 'gene':
        ft = pq.read_table('%s/facets-%s/B/gene-pack-v1/part-0.parquet' % (a.out, a.tag)).to_pylist()
        for r in ft:
            if r['item_id'] in pick:
                fr[r['item_id']].append(r)
    cfg = {'out': a.out, 'tamper': a.tamper, 'bridge': a.bridge, 'registry': a.registry}
    res = []
    with mp.Pool(W, initializer=init, initargs=(cfg,)) as pool:
        for r in pool.imap_unordered(work, [(it, fr.get(it['item_id'], [])) for it in items]):
            res.append(r)
    ok = sum(1 for r in res if r.get('twice_equal') and r.get('sha_equal') and r.get('n_bytes_equal'))
    summ = {'kind': a.kind, 'tag': a.tag, 'n_sampled': len(items), 'seed': a.seed, 'pass': ok, 'fail': len(res) - ok, 'errors': sum(1 for r in res if 'error' in r), 'tamper': a.tamper,
            'twice_equal': sum(1 for r in res if r.get('twice_equal')), 'sha_equal': sum(1 for r in res if r.get('sha_equal')),
            'by_split': dict(collections.Counter(it['split'] for it in items)), 'failures': [r for r in res if not (r.get('twice_equal') and r.get('sha_equal') and r.get('n_bytes_equal'))][:20]}
    json.dump(summ, open(a.json, 'w'), indent=1)
    print(json.dumps({k: v for k, v in summ.items() if k != 'failures'}), flush=True)
    if summ['failures']:
        print(json.dumps(summ['failures'][:3])[:1500])


if __name__ == '__main__':
    main()
