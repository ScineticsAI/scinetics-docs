#!/usr/bin/env python3
"""T9-17 step 3: gene -> UniProt links by explicit HGNC / NCBI GeneID identifiers (Ensembl header description  <->  UniProt `DR HGNC` / `DR GeneID` line).
usage: gene_bridge2.py OUT        reads OUT/side/uniprot_x2 (uniprot_scan2.py), BR/ens-gene-xrefs.parquet, the T9-07 bridge (read only); writes BR/gene-to-uniprot-xref.parquet,
BR/uniprot-annotations-xref.parquet, BR/manifest.json and results/gene_bridge2.json (agreement with the DR Ensembl links of T9-07).
Merge status per (ENSG, UniProt record): merged = the record names exactly one HGNC id (or GeneID), that id is carried by exactly one Ensembl gene, and the record's own DR Ensembl lines (if any) name the same gene; otherwise candidate (not merged).
`in_t907_bridge` marks pairs the T9-07 bridge already has; the facet builder adds only the pairs it lacks."""
import collections, glob, hashlib, json, os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data/ops'); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data')
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import c17
from l1_v3 import reader
ENSG = re.compile(r'(ENSG\d{11})')

def name_of(desc, entry_name):
    for tag in ('RecName: Full=', 'SubName: Full=', 'AltName: Full='):
        i = (desc or '').find(tag)
        if i >= 0:
            return re.split(r';\s|;$|\s\{ECO', desc[i + len(tag):])[0].strip()
    return entry_name

def main():
    out = sys.argv[1]; t0 = time.time()
    fs = sorted(glob.glob(out + '/side/uniprot_x2/*.parquet'))
    t = pa.concat_tables([x for x in (pq.read_table(f) for f in fs) if x.num_rows])
    d = t.to_pydict()
    xr = pq.read_table(c17.BR + '/ens-gene-xrefs.parquet').to_pylist()
    genes_of = collections.defaultdict(set)         # (db, acc) -> ensg
    for r in xr:
        if r['xref_db'] in ('hgnc', 'ncbi_gene'): genes_of[(r['xref_db'], r['xref_acc'])].add(r['gene'])
    rec_ids = collections.defaultdict(lambda: collections.defaultdict(set))    # record -> db -> ids
    rec_ens = collections.defaultdict(set)
    for rid, db, i, rest in zip(d['record_id'], d['database'], d['id'], d['rest']):
        if db == 'HGNC': rec_ids[rid]['hgnc'].add(i)
        elif db == 'GeneID': rec_ids[rid]['ncbi_gene'].add(i)
        elif db == 'Ensembl':
            m = ENSG.search(rest or '')
            if m: rec_ens[rid].add(m.group(1))
    old = pq.read_table(c17.OUT07.replace('training-items-v1/t9-07-gene-rna-20261111', '_l2_bridges/20261111-t907-gene-rna') + '/ensg-to-uniprot.parquet').to_pylist()
    old_pairs = {(r['ensg'], r['record_id']): r for r in old}
    old_ann_recs = {r for (g, r) in old_pairs}
    rows = []
    for rid, dbs in rec_ids.items():
        for db, ids in dbs.items():
            for i in ids:
                gs = genes_of.get((db, i), set())
                for g in gs:
                    rows.append((g, rid, db, i, len(ids), len(gs)))
    # keep one row per (gene, record) with all supporting xrefs
    agg = {}
    for g, rid, db, i, nids, ngs in rows:
        a = agg.setdefault((g, rid), {'hgnc': [], 'ncbi_gene': [], 'ok': True})
        a[db].append(i)
        if nids != 1 or ngs != 1: a['ok'] = False
    recs = sorted({rid for (g, rid) in agg})
    meta = {}
    for rid, row, ch, raw in reader.read_batch(recs, columns=['accession', 'entry_name', 'description', 'src_status', 'taxid']):
        meta[rid] = (row['accession'], row['entry_name'], row['src_status'], name_of(row['description'], row['entry_name']), row['taxid'], row['_dataset'])
    assert len(meta) == len(recs), (len(meta), len(recs))
    cols = {c: [] for c in ['ensg', 'record_id', 'dataset', 'accession', 'entry_name', 'reviewed', 'protein_name', 'taxid', 'xref_rule', 'hgnc_ids', 'ncbi_gene_ids',
                            'merge_status', 'in_t907_bridge', 'record_dr_ensembl_genes', 'agrees_with_dr_ensembl']}
    for (g, rid) in sorted(agg):
        a = agg[(g, rid)]; m = meta[rid]
        dre = sorted(rec_ens.get(rid, set()))
        cols['ensg'].append(g); cols['record_id'].append(rid); cols['dataset'].append(m[5]); cols['accession'].append(m[0]); cols['entry_name'].append(m[1])
        cols['reviewed'].append(m[2] == 'Reviewed'); cols['protein_name'].append(m[3]); cols['taxid'].append(m[4])
        cols['xref_rule'].append('+'.join(k for k in ('hgnc', 'ncbi_gene') if a[k])); cols['hgnc_ids'].append(','.join(sorted(a['hgnc'])) or None); cols['ncbi_gene_ids'].append(','.join(sorted(a['ncbi_gene'])) or None)
        cols['merge_status'].append('merged' if (a['ok'] and (not dre or g in dre)) else ('candidate_ambiguous_xref' if not a['ok'] else 'candidate_conflict_with_dr_ensembl')); cols['in_t907_bridge'].append((g, rid) in old_pairs)
        cols['record_dr_ensembl_genes'].append(','.join(dre) or None); cols['agrees_with_dr_ensembl'].append((g in rec_ens.get(rid, set())) if rec_ens.get(rid) else None)
    bt = pa.table(cols)
    c17.atomic_write(bt, c17.BR + '/gene-to-uniprot-xref.parquet')
    keep = pc.is_in(t['record_id'], value_set=pa.array(recs))
    an = t.filter(pc.and_(keep, pc.is_in(t['database'], value_set=pa.array(['GO', 'InterPro', 'Pfam']))))
    c17.atomic_write(an, c17.BR + '/uniprot-annotations-xref.parquet')
    bd = bt.to_pydict(); C = collections.Counter()
    for i in range(bt.num_rows):
        C['rows'] += 1; C['status:' + bd['merge_status'][i]] += 1; C['in_t907:%s' % bd['in_t907_bridge'][i]] += 1
        C['agree:%s' % bd['agrees_with_dr_ensembl'][i]] += 1; C['rule:' + bd['xref_rule'][i]] += 1
    new_genes = {bd['ensg'][i] for i in range(bt.num_rows) if bd['merge_status'][i] == 'merged' and not bd['in_t907_bridge'][i]}
    old_merged_genes = {r['ensg'] for r in old if r['merge_status'] == 'merged'}
    res = {'xref_rows_kept': t.num_rows, 'records_with_a_matching_xref': len(recs), 'pairs': bt.num_rows, 'counts': dict(C), 'genes_with_new_merged_link': len(new_genes),
           'of_which_gene_had_no_t907_merged_link': len(new_genes - old_merged_genes), 'genes_merged_in_t907': len(old_merged_genes),
           'annotation_rows': an.num_rows, 'seconds': round(time.time() - t0, 1)}
    json.dump(res, open(HERE + '/../results/gene_bridge2.json', 'w'), indent=1); print(json.dumps(res, indent=1))
    json.dump({'built_by': 'T9-17 gene_bridge2.py', 'code_sha256': hashlib.sha256(open(__file__, 'rb').read()).hexdigest(), 'rule': 'explicit HGNC / NCBI GeneID cross-reference of the UniProt record = identifier named in the Ensembl description; no name or sequence matching', 'counts': res},
              open(c17.BR + '/manifest.json', 'w'), indent=1)

if __name__ == '__main__':
    main()
