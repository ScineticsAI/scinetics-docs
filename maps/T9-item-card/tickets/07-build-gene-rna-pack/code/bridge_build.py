#!/usr/bin/env python3
"""T9-07 J3b: build the reinforcement bridge ENSG -> UniProt (Swiss-Prot + TrEMBL) from the L1 xrefs scan (side/uniprot_x) + record metadata via reader.py.

Output (new directory, additive): /nas/nas6/users/wzc/datasets/_l2_bridges/20261111-t907-gene-rna/
  ensg-to-uniprot.parquet      one row per (ENSG, UniProt record): explicit Ensembl cross-reference of the UniProt record (DR Ensembl ... ENSG)
  uniprot-annotations.parquet  GO / InterPro / Pfam rows of the linked records (copied from L1 xrefs; not new facts)
  manifest.json                inputs, counts, code hash
Merge status: 'merged' = the UniProt record names exactly one human gene (versionless ENSG); 'candidate_multi_gene' = it names several.
usage: bridge_build.py OUT BRIDGE_DIR
"""
import glob, hashlib, json, os, re, sys, time
sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data/ops'); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data')
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
from l1_v3 import reader

ENSG = re.compile(r'(ENSG\d{11})(?:\.(\d+))?')
ENSP = re.compile(r'(ENSP\d{11})(?:\.(\d+))?')


def name_of(desc, entry_name):
    for tag in ('RecName: Full=', 'SubName: Full=', 'AltName: Full='):
        i = (desc or '').find(tag)
        if i >= 0:
            s = desc[i + len(tag):]
            return re.split(r';\s|;$|\s\{ECO', s)[0].strip()
    return entry_name


def main():
    out, bdir = sys.argv[1], sys.argv[2]
    os.makedirs(bdir, exist_ok=True)
    t0 = time.time()
    fs = sorted(glob.glob(out + '/side/uniprot_x/*.parquet'))
    tabs = [pq.read_table(f) for f in fs]
    n_files_empty = sum(1 for t in tabs if t.num_rows == 0)
    t = pa.concat_tables([x for x in tabs if x.num_rows])
    ens = t.filter(pc.equal(t['database'], 'Ensembl')).to_pydict()
    rows = []
    for rid, co, enst, rest in zip(ens['record_id'], ens['child_ordinal'], ens['id'], ens['rest']):
        mg = ENSG.search(rest or '')
        if not mg:
            continue
        mp = ENSP.search(rest or '')
        iso = re.search(r'\[([^\]]+)\]', rest or '')
        rows.append((rid, co, enst, mp.group(1) if mp else None, mg.group(1), mg.group(2), iso.group(1) if iso else None))
    print('ensembl rows with ENSG', len(rows), flush=True)
    recs = sorted({r[0] for r in rows})
    meta = {}
    for rid, row, ch, raw in reader.read_batch(recs, columns=['accession', 'entry_name', 'description', 'src_status', 'taxid']):
        meta[rid] = (row['accession'], row['entry_name'], row['src_status'], name_of(row['description'], row['entry_name']), row['taxid'], row['_dataset'])
    assert len(meta) == len(recs), (len(meta), len(recs))
    genes_of = {}
    for r in rows:
        genes_of.setdefault(r[0], set()).add(r[4])
    # one row per (ENSG, record): collapse transcripts/isoforms into counts and keep the first ENST/ENSP in byte order
    agg = {}
    for rid, co, enst, ensp, g, gv, iso in rows:
        k = (g, rid)
        a = agg.setdefault(k, {'enst': [], 'ensp': set(), 'gv': set(), 'iso': set()})
        a['enst'].append(enst); a['ensp'].add(ensp or ''); a['gv'].add(gv or ''); a['iso'].add(iso or '')
    cols = {c: [] for c in ['ensg', 'ensg_version_in_uniprot', 'record_id', 'dataset', 'accession', 'entry_name', 'reviewed', 'protein_name', 'taxid',
                            'n_transcripts', 'first_enst', 'first_ensp', 'n_genes_of_record', 'merge_status', 'source_rule']}
    for (g, rid) in sorted(agg):
        a = agg[(g, rid)]; m = meta[rid]
        n = len(genes_of[rid])
        cols['ensg'].append(g); cols['ensg_version_in_uniprot'].append(','.join(sorted(a['gv'] - {''})) or None); cols['record_id'].append(rid)
        cols['dataset'].append(m[5]); cols['accession'].append(m[0]); cols['entry_name'].append(m[1]); cols['reviewed'].append(m[2] == 'Reviewed')
        cols['protein_name'].append(m[3]); cols['taxid'].append(m[4]); cols['n_transcripts'].append(len(a['enst']))
        cols['first_enst'].append(sorted(a['enst'])[0]); cols['first_ensp'].append(sorted(a['ensp'] - {''})[0] if a['ensp'] - {''} else None)
        cols['n_genes_of_record'].append(n); cols['merge_status'].append('merged' if n == 1 else 'candidate_multi_gene')
        cols['source_rule'].append('t907_uniprot_dr_ensembl_gene_v1')
    bt = pa.table(cols)
    pq.write_table(bt, bdir + '/ensg-to-uniprot.parquet.tmp', compression='zstd'); os.replace(bdir + '/ensg-to-uniprot.parquet.tmp', bdir + '/ensg-to-uniprot.parquet')
    keep = pc.is_in(t['record_id'], value_set=pa.array(recs))
    an = t.filter(pc.and_(keep, pc.not_equal(t['database'], 'Ensembl')))
    pq.write_table(an, bdir + '/uniprot-annotations.parquet.tmp', compression='zstd'); os.replace(bdir + '/uniprot-annotations.parquet.tmp', bdir + '/uniprot-annotations.parquet')
    ds = bt.group_by('dataset').aggregate([('ensg', 'count')]).to_pylist()
    st = bt.group_by('merge_status').aggregate([('ensg', 'count')]).to_pylist()
    man = {'built_by': 'T9-07 bridge_build.py', 'code_sha256': hashlib.sha256(open(__file__, 'rb').read()).hexdigest(),
           'inputs': 'L1 v3 uniprot-swiss-prot + uniprot-trembl xrefs children (scan files side/uniprot_x, %d files, %d empty)' % (len(fs), n_files_empty),
           'rule': 'explicit Ensembl cross-reference of the UniProt record naming an ENSG gene id (version stripped); no name or sequence matching',
           'rows_ensg_record': bt.num_rows, 'distinct_ensg': len(set(cols['ensg'])), 'distinct_records': len(recs), 'by_dataset': ds, 'by_merge_status': st,
           'annotation_rows': an.num_rows, 'note': 'additive bridge for item layer T9-07; older bridges not modified; nas4_gene_transcript__uniprot_swiss (Swiss-Prot only, 197,308 version-unbound rows) is untouched',
           'seconds': round(time.time() - t0, 1)}
    json.dump(man, open(bdir + '/manifest.json', 'w'), indent=1)
    print(json.dumps(man, indent=1))


if __name__ == '__main__':
    main()
