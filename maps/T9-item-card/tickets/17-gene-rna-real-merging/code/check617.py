#!/usr/bin/env python3
"""T9-17: independent check of the newly merged HGNC / GeneID gene-UniProt pairs (not in the T9-07 bridge, no DR Ensembl line to agree with):
compare the UniProt record's own gene names (L1 column src_gene_names, read through reader.py) with the Ensembl gene symbol of the header (gene_symbol).  Also the real agreement figure of the new rule with the DR Ensembl lines.
usage: check617.py RESULT.json"""
import json, os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data/ops'); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data')
import pyarrow.parquet as pq
import c17
from l1_v3 import reader
rows = pq.read_table(c17.BR + '/gene-to-uniprot-xref.parquet').to_pylist()
sym = {}
for r in pq.read_table(c17.BR + '/ens-tx-seq.parquet').to_pylist():
    if r['symbol']: sym.setdefault(r['gene'], r['symbol'])
new = [r for r in rows if r['merge_status'] == 'merged' and not r['in_t907_bridge']]
dr = [r for r in rows if r['record_dr_ensembl_genes']]
R = {'pairs_total': len(rows), 'pairs_with_dr_ensembl_line': len(dr), 'dr_pairs_agreeing': sum(1 for r in dr if r['agrees_with_dr_ensembl']), 'dr_pairs_naming_another_gene': sum(1 for r in dr if r['agrees_with_dr_ensembl'] is False),
     'new_merged_pairs': len(new), 'new_merged_genes': len({r['ensg'] for r in new}), 'new_merged_pairs_with_dr_ensembl_line': sum(1 for r in new if r['record_dr_ensembl_genes'])}
recs = sorted({r['record_id'] for r in new}); gn = {}
for rid, row, ch, raw in reader.read_batch(recs, columns=['src_gene_names']): gn[rid] = row['src_gene_names']
ok = bad = nosym = 0; ex = []
for r in new:
    s = sym.get(r['ensg']); names = gn.get(r['record_id']) or ''
    toks = {t.upper() for t in re.split(r'[\s;,=/{}|]+', names if isinstance(names, str) else ' '.join(map(str, names))) if t}
    if not s: nosym += 1; continue
    if s.upper() in toks: ok += 1
    else: bad += 1; ex.append((r['ensg'], s, str(names)[:80]))
R.update({'symbol_check_n': ok + bad, 'symbol_in_uniprot_gene_names': ok, 'symbol_not_found': bad, 'pairs_without_ensembl_symbol': nosym, 'examples_not_found': ex[:8]})
json.dump(R, open(sys.argv[1], 'w'), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
