#!/usr/bin/env python3
"""T9-17 step 1 (light): Ensembl fasta headers -> explicit external identifiers per gene and per transcript.
Reads OUT07/side/fasta_tx.parquet (T9-07 side table of the Ensembl 116 cDNA + ncRNA fasta L1 records).  Writes BR/ens-gene-xrefs.parquet, BR/ens-tx-seq.parquet, results/ens_xref.json.
usage: ens_xref.py [OUTDIR_FOR_RESULTS]"""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyarrow as pa, pyarrow.parquet as pq
import c17

def main():
    res = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)) + '/../results'
    t = pq.read_table(c17.OUT07 + '/side/fasta_tx.parquet').to_pylist()
    byg = collections.defaultdict(lambda: collections.defaultdict(set))
    txrows = []
    n_xref = collections.Counter()
    for r in t:
        g = r['gene'].split('.')[0]; k, a = c17.parse_desc_xref(r['description'])
        if k:
            byg[g][k].add(a); n_xref[k] += 1
        txrows.append({'tx': r['tx'], 'tx_noversion': r['tx'].split('.')[0], 'gene': g, 'kind': r['kind'], 'record_id': r['record_id'], 'ordinal': r['ordinal'],
                       'gene_biotype': r['gene_biotype'], 'tx_biotype': r['tx_biotype'], 'symbol': r['symbol'], 'seq_len': r['seq_len'], 'seq_sha256': r['seq_sha256'],
                       'xref_db': k, 'xref_acc': a})
    rows = []; conflict = collections.Counter()
    for g, d in sorted(byg.items()):
        for k, s in sorted(d.items()):
            if len(s) > 1: conflict[k] += 1
            for a in sorted(s):
                rows.append({'gene': g, 'xref_db': k, 'xref_acc': a, 'n_values_for_gene_db': len(s)})
    c17.atomic_write(pa.Table.from_pylist(rows), c17.BR + '/ens-gene-xrefs.parquet')
    c17.atomic_write(pa.Table.from_pylist(txrows), c17.BR + '/ens-tx-seq.parquet')
    genes = {r['gene'].split('.')[0] for r in t}
    out = {'fasta_rows': len(t), 'genes_in_fasta': len(genes), 'transcripts_with_xref_by_db': dict(n_xref),
           'genes_with_xref_by_db': dict(collections.Counter(k for g in byg for k in byg[g])), 'genes_with_conflicting_values_by_db': dict(conflict), 'xref_rows': len(rows)}
    json.dump(out, open(res + '/ens_xref.json', 'w'), indent=1); print(json.dumps(out, indent=1))

if __name__ == '__main__':
    main()
