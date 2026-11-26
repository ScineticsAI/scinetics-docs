#!/usr/bin/env python3
"""T9-17 review item 10: re-render sampled gene-pack v3 bodies from L1 text and compare sha256 / n_bytes with the item table.
Path: builds on T9-07 replay.py (its replay_gene source is read with inspect and patched by exact text replacements, see PATCHES): GTF block parsed from raw GTF records, fasta records, DNA chunks, GO/InterPro/Pfam from reader.children(...,'xrefs'),
all through ops/l1_v3/reader.py with an explicit L1_V3_CATALOG (recorded in the result).  The new facets are re-derived here: rfam from the Ensembl fasta header read from L1; rna_link from the sha256 of the transcript sequences read from L1,
looked up among the pass-1 spill hashes (a copy of L1 sequences hashed by rna_pass1.py) and the final ledger-f (record -> entry); protein_link_x / candidate from the UniProt xref rows (scan side files, a filter of the L1 xrefs) with the merge rule re-implemented here,
record metadata and GO/InterPro/Pfam through the reader.  SHARED with the build: genelib3.py (truncate, render_gene_pack_v3, fragment = the recipe itself), genelib.py, c17.parse_desc_xref / norm, the T9-07 bridge file (L2 input), side/fasta_tx.parquet (gene -> transcripts, header parse), ens-gene-xrefs.parquet (which Ensembl genes carry an id), rfam-families.parquet (names).
usage: replay_gene3.py OUT N_CAND N_NEW N_SAME SEED RESULT.json [--tamper]   (single-threaded per process; Pool)"""
import os, sys
os.environ.setdefault('L1_V3_CATALOG', '/nas/nas3/users/wzc/datasets/_catalog-v3-draft')
for k in ('OMP_NUM_THREADS', 'ARROW_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[k] = '1'
if os.environ.get('PYTHONHASHSEED') != '0':
    os.environ['PYTHONHASHSEED'] = '0'; os.execv(sys.executable, [sys.executable, '-s'] + sys.argv)
import collections, glob, hashlib, inspect, json, multiprocessing as mp, random, re, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); T7 = HERE + '/../../07-build-gene-rna-pack/code'
sys.path.insert(0, HERE); sys.path.insert(0, T7); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data/ops'); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data')
import pyarrow as pa, pyarrow.parquet as pq
import duckdb
import c17, genelib as GL, genelib3 as G3
import replay as RP
from gene_bridge2_names import name_of
RG = RP.G
NEW = r'''
    # ------------------------------------------------------------ T9-17 facets re-derived from L1 text
    xid = {}
    for rid_, (m_, s_) in fsorted:
        k_, a_ = c17.parse_desc_xref(m_.get('desc'))
        if k_: xid.setdefault(k_, set()).add(a_)
    for acc in sorted(xid.get('rfam', ())):
        F.append({'facet_kind': 'rfam', 'key': acc, 'render_key': acc, 'ev': 2, 'payload': {'acc': acc, 'name': RG['rfam_name'].get(acc) or 'name not in Rfam.cm'}, 'lic': L_ENS})
    seen_ = set()
    for rid_, (m_, s_) in sorted(fsorted, key=lambda kv: kv[1][0]['tx']):
        h_ = hashlib.sha256(c17.norm(s_).encode()).hexdigest()
        for (rr_, sid_) in sorted(RG['rna_by_sha'].get(h_, [])):
            if (sid_, m_['tx']) in seen_: continue
            seen_.add((sid_, m_['tx']))
            st_ = 'merged' if len(RG['genes_by_sha'].get(h_, ())) == 1 else 'candidate_multi_locus'
            F.append({'facet_kind': 'rna_link', 'key': sid_ + '|' + m_['tx'], 'render_key': sid_ + '|' + m_['tx'], 'ev': 2 if st_ == 'merged' else 5,
                      'payload': {'sid': sid_, 'tx': m_['tx'], 'entry': RG['entry_of'][rr_], 'status': st_}, 'lic': L_ENS})
    old_recs = {r['record_id'] for r in RG['bridge'].get(g, [])}
    cand_ = {}
    for db_, k_ in (('HGNC', 'hgnc'), ('GeneID', 'ncbi_gene')):
        for acc in sorted(xid.get(k_, ())):
            for rid2 in RG['recs_of'].get((db_, acc), ()):
                cand_.setdefault(rid2, {'HGNC': set(), 'GeneID': set()})[db_].add(acc)
    for rid2, mt in sorted(cand_.items()):
        if rid2 in old_recs: continue
        ok_ = True
        for db_, ids_ in RG['ids_of_rec'][rid2].items():
            for i_ in ids_:
                gs_ = RG['genes_of_id'].get((db_, i_), ())
                if g in gs_ and (len(ids_) != 1 or len(gs_) != 1): ok_ = False      # only identifiers carried by this gene count (same rule as the bridge, written again here)
        dre_ = RG['dre'].get(rid2, set())
        merged_ = ok_ and (not dre_ or g in dre_)
        row_ = RG['meta'][rid2]
        pay = {'accession': row_['accession'], 'entry_name': row_['entry_name'], 'reviewed': row_['src_status'] == 'Reviewed', 'name': name_of(row_['description'], row_['entry_name'])}
        if merged_:
            pay['via'] = ('HGNC ' + ','.join(sorted(mt['HGNC']))) if mt['HGNC'] else ('NCBI Gene ' + ','.join(sorted(mt['GeneID'])))
            F.append({'facet_kind': 'protein_link_x', 'key': pay['accession'], 'render_key': pay['accession'], 'ev': 2 if pay['reviewed'] else 3, 'payload': pay, 'lic': L_UP})
            ups.append({'record_id': rid2, 'reviewed': pay['reviewed']})
        else:
            F.append({'facet_kind': 'candidate', 'key': pay['accession'], 'render_key': pay['accession'], 'ev': 5, 'payload': pay, 'lic': L_UP})
    # ------------------------------------------------------------
'''
def patched():
    src = inspect.getsource(RP.replay_gene)
    def rep(a, b):
        nonlocal src
        assert src.count(a) == 1, a; src = src.replace(a, b)
    rep("    best = {}\n", NEW + "    best = {}\n")
    rep("GL.truncate(", "G3.truncate("); rep("GL.ORDER_GENE.index", "G3.ORDER_GENE.index"); rep("GL.render_gene_pack_v1(", "G3.render_gene_pack_v3(")
    ns = dict(RP.__dict__); ns.update({'G3': G3, 'c17': c17, 'hashlib': hashlib, 'name_of': name_of, 'RG': RG})
    exec(compile(src, 'replay_gene_patched', 'exec'), ns)
    return ns['replay_gene']

def init(cfg):
    RP.init(cfg['rp'])
    RG['rfam_name'] = {r['acc']: r['name'] for r in pq.read_table(c17.BR + '/rfam-families.parquet').to_pylist()}
    RG.update(cfg['pre'])
    x2 = collections.defaultdict(lambda: collections.defaultdict(set)); recs_of = collections.defaultdict(set); dre = collections.defaultdict(set)
    ids_of_rec = collections.defaultdict(lambda: collections.defaultdict(set))
    for f in sorted(glob.glob(cfg['out'] + '/side/uniprot_x2/*.parquet')):
        t = pq.read_table(f, columns=['record_id', 'database', 'id', 'rest'])
        for rid, db, i, rest in zip(t['record_id'].to_pylist(), t['database'].to_pylist(), t['id'].to_pylist(), t['rest'].to_pylist()):
            if db in ('HGNC', 'GeneID'): ids_of_rec[rid][db].add(i); recs_of[(db, i)].add(rid)
            elif db == 'Ensembl':
                m = re.search(r'(ENSG\d{11})', rest or '')
                if m: dre[rid].add(m.group(1))
    RG['ids_of_rec'] = ids_of_rec; RG['recs_of'] = recs_of; RG['dre'] = dre
    go = collections.defaultdict(set)
    for r in pq.read_table(c17.OUT07 + '/side/fasta_tx.parquet', columns=['gene', 'description']).to_pylist():
        k, a = c17.parse_desc_xref(r['description'])
        if k in ('hgnc', 'ncbi_gene'): go[('HGNC' if k == 'hgnc' else 'GeneID', a)].add(r['gene'].split('.')[0])
    RG['genes_of_id'] = go
    RG['fn'] = patched()

def sha_of_gene(a):
    g, rids = a
    out = []
    for rid in rids:
        r = RP.rec(rid); txt = RP.raw_text(r).split('\n'); s = ''.join(x.strip() for x in txt[1:]); out.append(hashlib.sha256(c17.norm(s).encode()).hexdigest())
    return out

def work(a):
    item, frows, tamper = a
    try:
        RG['tamper'] = tamper
        b1 = RG['fn'](item, frows).encode('utf-8'); b2 = RG['fn'](item, frows).encode('utf-8')
        return {'item_id': item['item_id'], 'twice_equal': b1 == b2, 'sha_equal': hashlib.sha256(b1).hexdigest() == item['content_sha256'], 'n_bytes_equal': len(b1) == item['n_bytes']}
    except Exception:
        return {'item_id': item['item_id'], 'error': traceback.format_exc()[-600:]}

def main():
    out, nc, nn, ns_, seed, res = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]; tamper = '--tamper' in sys.argv
    con = duckdb.connect(); con.execute("PRAGMA threads=4"); q = lambda s: con.execute(s).fetchall()
    it = "read_parquet('%s/items-gf/B/gene-pack-v3/part-0.parquet')" % out; fa = "read_parquet('%s/facets-gf/B/gene-pack-v3/part-0.parquet')" % out
    chg = "read_parquet('%s/patch/gene_v3_changed.parquet')" % out
    excl = {r[0] for r in q("select distinct item_id from %s where state='withheld_protected'" % fa)} | {r[0] for r in q("select item_id from read_parquet('%s/patch/gene_v3_deductions.parquet')" % out)}
    newk = {r[0] for r in q("select distinct item_id from %s where facet_kind in ('rna_link','rfam','protein_link_x')" % fa)}
    px = {r[0] for r in q("select distinct item_id from %s where facet_kind='protein_link_x'" % fa)}; rf = {r[0] for r in q("select distinct item_id from %s where facet_kind='rfam'" % fa)}
    chgs = {r[0] for r in q("select item_id from %s" % chg)}; allg = [r[0] for r in q("select item_id from %s" % it)]
    key = lambda x: hashlib.sha256(('%d|%s' % (seed, x)).encode()).hexdigest()
    cand_only = sorted((chgs - newk) - excl, key=key)[:nc]
    newpool = sorted((chgs & newk) - excl, key=key)
    forced = sorted((px - excl), key=key)[:40] + sorted((rf - excl), key=key)[:40]
    new = list(dict.fromkeys(forced + newpool))[:nn]
    same = sorted((set(allg) - chgs) - excl, key=key)[:ns_]
    pick = cand_only + new + same
    strat = {x: 'candidate_only_changed' for x in cand_only}; strat.update({x: 'changed_new_facet_kind' for x in new}); strat.update({x: 'unchanged' for x in same})
    items = pq.read_table(out + '/items-gf/B/gene-pack-v3/part-0.parquet').to_pylist(); items = [r for r in items if r['item_id'] in strat]
    fr = collections.defaultdict(list)
    for r in pq.read_table(out + '/facets-gf/B/gene-pack-v3/part-0.parquet').to_pylist():
        if r['item_id'] in strat: fr[r['item_id']].append(r)
    # pre-pass: transcript sequence hashes of the sampled genes from L1 (reader), then spill/ledger lookups
    RP.G['fasta_by_gene'] = None
    fx = pq.read_table(c17.OUT07 + '/side/fasta_tx.parquet', columns=['record_id', 'gene']).to_pylist(); byg = collections.defaultdict(list)
    for r in fx: byg[r['gene'].split('.')[0]].append(r['record_id'])
    shas = set()
    from l1_v3 import reader
    with mp.Pool(int(float(os.environ.get('RESOURCE_CPU_CORES', 8)))) as pool:
        for hs in pool.imap_unordered(sha_of_gene, [(g_['anchor_value'], byg.get(g_['anchor_value'], [])) for g_ in items]): shas |= set(hs)
    con.register('need', pa.table({'h': sorted(shas)}))
    held = set()
    for f in ('rna', 'rna_broad'):
        t = pq.read_table('%s/patch/isolation_hold/%s.parquet' % (c17.OUT07, f)); held |= {'%s:%012d' % (k, o) for k, o in zip(t['l1_key'].to_pylist(), t['l1_ordinal'].to_pylist())}
    rows = q("select record_id, sid, sha from read_parquet('%s/side/rna_bucket/g*/b*.parquet') where sha in (select h from need)" % out)
    rna_by_sha = collections.defaultdict(list); need_rec = set()
    for rid, sid, h in rows:
        if rid in held: continue
        rna_by_sha[h].append((rid, sid)); need_rec.add(rid)
    con.register('nr', pa.table({'r': sorted(need_rec)}))
    entry_of = dict(q("select record_id, rep_sid from read_parquet('%s/ledger-f/*.parquet') where record_id in (select r from nr)" % out))
    genes_by_sha = collections.defaultdict(set)
    for r in pq.read_table(c17.OUT07 + '/side/fasta_tx.parquet', columns=['gene', 'seq_sha256']).to_pylist():
        if r['seq_sha256'] in shas: genes_by_sha[r['seq_sha256']].add(r['gene'].split('.')[0])
    # metadata of candidate UniProt records needed: loaded lazily in workers is costly; resolve here
    rec_need = set()
    x2 = glob.glob(out + '/side/uniprot_x2/*.parquet'); xr = collections.defaultdict(set)
    for f in x2:
        t = pq.read_table(f, columns=['record_id', 'database', 'id'])
        for rid, db, i in zip(t['record_id'].to_pylist(), t['database'].to_pylist(), t['id'].to_pylist()):
            if db in ('HGNC', 'GeneID'): xr[(db, i)].add(rid)
    ens = collections.defaultdict(dict)
    for r in pq.read_table(c17.OUT07 + '/side/fasta_tx.parquet', columns=['gene', 'description']).to_pylist():
        k, a = c17.parse_desc_xref(r['description'])
        if k: ens[r['gene'].split('.')[0]][k] = a
    for it_ in items:
        e = ens.get(it_['anchor_value'], {})
        for db, k in (('HGNC', 'hgnc'), ('GeneID', 'ncbi_gene')):
            if k in e: rec_need |= xr.get((db, e[k]), set())
    meta = {}
    for rid, row, ch, raw in reader.read_batch(sorted(rec_need), columns=['accession', 'entry_name', 'description', 'src_status']): meta[rid] = {k: row[k] for k in ('accession', 'entry_name', 'description', 'src_status')}
    cfg = {'out': out, 'pre': {'rna_by_sha': dict(rna_by_sha), 'entry_of': entry_of, 'genes_by_sha': dict(genes_by_sha), 'meta': meta},
           'rp': {'out': c17.OUT07, 'tamper': tamper, 'bridge': '/nas/nas6/users/wzc/datasets/_l2_bridges/20261111-t907-gene-rna', 'registry': T7 + '/../item-license-registry.json'}}
    W = int(float(os.environ.get('RESOURCE_CPU_CORES', 8))); t0 = time.time()
    with mp.Pool(W, initializer=init, initargs=(cfg,)) as pool:
        r = list(pool.imap_unordered(work, [(it_, fr.get(it_['item_id'], []), tamper) for it_ in items]))
    st = collections.defaultdict(lambda: collections.Counter())
    for x in r:
        s = strat[x['item_id']]; st[s]['n'] += 1
        if 'error' in x: st[s]['error'] += 1
        elif x['twice_equal'] and x['sha_equal'] and x['n_bytes_equal']: st[s]['equal'] += 1
        else: st[s]['unequal'] += 1
    o = {'tamper': tamper, 'seed': seed, 'catalog_used': os.environ['L1_V3_CATALOG'], 'n': len(r), 'by_stratum': {k: dict(v) for k, v in st.items()}, 'equal': sum(v['equal'] for v in st.values()), 'unequal': sum(v['unequal'] for v in st.values()),
         'errors': sum(v['error'] for v in st.values()), 'forced_protein_link_x_genes_in_sample': len([x for x in new if x in px]), 'forced_rfam_genes_in_sample': len([x for x in new if x in rf]),
         'failures_first5': [x for x in r if 'error' in x or not (x['twice_equal'] and x['sha_equal'] and x['n_bytes_equal'])][:5], 'seconds': round(time.time() - t0, 1)}
    json.dump(o, open(res, 'w'), indent=1); print(json.dumps({k: v for k, v in o.items() if k != 'failures_first5'}, indent=1)); print(json.dumps(o['failures_first5'])[:2500])

if __name__ == '__main__':
    main()
