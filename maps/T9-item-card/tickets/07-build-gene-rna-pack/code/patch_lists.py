#!/usr/bin/env python3
"""T9-07: turn the screening events of a build tag into the additive isolation patch.
usage: patch_lists.py --out OUT --tag main
Reads OUT/events-<tag>/*.parquet and the item tables.  Writes OUT/patch/:
  isolation_hold/rna.parquet      RNAcentral / SILVA items with an exact hit (any split): no body in the final set (core_withheld / isolation_hold)
  isolation_hold/gene.parquet     gene items held whole (text13 exact hit): their L1 records (GTF block + fasta records) are carved from the ledger
  gene_rerender.json              gene ids with an exact sequence hit: re-rendered without the protected sequence block (recipe gene-pack v2)
  summary.json                    counts by channel and split (exact = HIT_EXACT; neighbours are counted only)
"""
import argparse, collections, glob, json, os
import pyarrow as pa, pyarrow.parquet as pq
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--tag', default='main'); a = ap.parse_args()
O = a.out
ev = []
for f in sorted(glob.glob('%s/events-%s/*.parquet' % (O, a.tag))):
    ev += pq.read_table(f).to_pylist()
exact = [e for e in ev if e['result'] == 'HIT_EXACT']
neigh = collections.Counter((e['channel'], e['split']) for e in ev if e['result'] == 'HIT_NEIGHBOR')
by_item = collections.defaultdict(list)
for e in exact:
    by_item[e['item_id']].append(e)
rna = {k: v for k, v in by_item.items() if not k.startswith('B:ensembl_gene:')}
gene = {k: v for k, v in by_item.items() if k.startswith('B:ensembl_gene:')}
gene_seq = sorted(k.split(':')[-1] for k, v in gene.items() if any(e['channel'].startswith(('seq_sha', 'nucleotide')) for e in v))
gene_text = sorted(k.split(':')[-1] for k, v in gene.items() if k.split(':')[-1] not in set(gene_seq) and any(e['channel'].startswith('text13') for e in v))
os.makedirs(O + '/patch/isolation_hold', exist_ok=True)
# --- rna: need l1_key / ordinal from the item tables
need = set(rna)
rows = []
for f in sorted(glob.glob('%s/items-%s/B/rna-pack-v1/*.parquet' % (O, a.tag))):
    t = pq.read_table(f, columns=['item_id', 'l1_key', 'l1_ordinal', 'split', 'anchor_ns']).to_pylist()
    for r in t:
        if r['item_id'] in need:
            e = sorted(rna[r['item_id']], key=lambda e: e['channel'])[0]
            rows.append({'item_id': r['item_id'], 'l1_key': r['l1_key'], 'l1_ordinal': r['l1_ordinal'], 'split': r['split'], 'reason': 'isolation_hold',
                         'channel': ';'.join(sorted({x['channel'] for x in rna[r['item_id']]})), 'protected_id': e['evidence']})
assert len(rows) == len(need), (len(rows), len(need))
pq.write_table(pa.Table.from_pylist(rows), O + '/patch/isolation_hold/rna.parquet')
# --- gene text hold: GTF block + fasta records
gi = pq.read_table('%s/items-%s/B/gene-pack-v1/part-0.parquet' % (O, a.tag), columns=['anchor_value', 'l1_key', 'gtf_row_lo', 'gtf_row_hi', 'split']).to_pylist()
fx = pq.read_table(O + '/side/fasta_tx.parquet', columns=['record_id', 'ordinal', 'gene']).to_pylist()
fg = collections.defaultdict(list)
for r in fx:
    fg[r['gene'].split('.')[0]].append(r)
grows = []
for r in gi:
    if r['anchor_value'] in gene_text:
        if r['gtf_row_lo'] is not None:
            for o in range(r['gtf_row_lo'], r['gtf_row_hi'] + 1):
                grows.append({'item_id': 'B:ensembl_gene:' + r['anchor_value'], 'l1_key': r['l1_key'], 'l1_ordinal': o, 'split': r['split'], 'reason': 'isolation_hold', 'channel': 'text13', 'protected_id': ''})
        for x in fg[r['anchor_value']]:
            grows.append({'item_id': 'B:ensembl_gene:' + r['anchor_value'], 'l1_key': x['record_id'].split(':')[0], 'l1_ordinal': int(x['ordinal']), 'split': r['split'], 'reason': 'isolation_hold', 'channel': 'text13', 'protected_id': ''})
pq.write_table(pa.Table.from_pylist(grows, schema=pa.schema([('item_id', pa.string()), ('l1_key', pa.string()), ('l1_ordinal', pa.int64()), ('split', pa.string()), ('reason', pa.string()), ('channel', pa.string()), ('protected_id', pa.string())])),
               O + '/patch/isolation_hold/gene.parquet')
json.dump(gene_seq, open(O + '/patch/gene_rerender.json', 'w'))
sp = collections.Counter(r['split'] for r in rows)
summ = {'tag': a.tag, 'exact_items_rna': len(rna), 'exact_by_split_rna': dict(sp), 'exact_gene_seq_items': len(gene_seq), 'exact_gene_text_items': len(gene_text),
        'gene_text_items': gene_text, 'gene_text_evidence': [e['evidence'] for k, v in gene.items() for e in v if e['channel'].startswith('text13')],
        'neighbor_events_by_channel_split': {'%s|%s' % k: v for k, v in sorted(neigh.items())},
        'exact_events_by_channel': dict(collections.Counter(e['channel'] for e in exact)), 'protected_sets': 'DeepSTARR val/test sha (81,756), BEACON/GUE sha (151,224), screen-v1 text13 / molecule / pdb / 32-mer neighbours'}
json.dump(summ, open(O + '/patch/summary.json', 'w'), indent=1)
print(json.dumps(summ, indent=1))
