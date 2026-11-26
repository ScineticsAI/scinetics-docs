#!/usr/bin/env python3
"""T9-17 step 2: scan UniProt (Swiss-Prot + TrEMBL) L1 v3 `xrefs` children for explicit HGNC and NCBI GeneID cross-references that match an Ensembl header xref.
usage: uniprot_scan2.py OUT       (sharded by RESOURCE_SHARD_INDEX/COUNT over xrefs files; Pool inside)
A record is kept when it has a DR HGNC row (id = HGNC:nnn) whose id occurs in BR/ens-gene-xrefs.parquet (hgnc) or a DR GeneID row whose id occurs there (ncbi_gene).
For kept records the rows of databases HGNC, GeneID, Ensembl (ENSG rows), GO, InterPro, Pfam are written (OUT/side/uniprot_x2/).  Empty files are written too, so a rerun skips finished inputs. L1 read only."""
import glob, json, multiprocessing as mp, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import c17
KEEP_DB = ['HGNC', 'GeneID', 'GO', 'InterPro', 'Pfam']
G = {}

def files():
    u = pq.read_table(c17.UNITS_V3, columns=['dataset', 'v3_unit']).to_pylist(); out = []
    for r in u:
        if r['dataset'] in ('uniprot-swiss-prot', 'uniprot-trembl'):
            for f in sorted(glob.glob(r['v3_unit'] + '/xrefs/*.parquet')):
                out.append((r['dataset'], os.path.basename(r['v3_unit'].rstrip('/').split('/members')[0])[:22], f))
    out.sort(key=lambda x: (x[0], x[1], x[2])); return out

def init(out):
    t = pq.read_table(c17.BR + '/ens-gene-xrefs.parquet')
    G['hgnc'] = pa.array(sorted({a for d, a in zip(t['xref_db'].to_pylist(), t['xref_acc'].to_pylist()) if d == 'hgnc'}))
    G['ncbi'] = pa.array(sorted({a for d, a in zip(t['xref_db'].to_pylist(), t['xref_acc'].to_pylist()) if d == 'ncbi_gene'}))

def job(a):
    out, i, ds, unit, fp = a
    dst = '%s/side/uniprot_x2/%05d__%s__%s' % (out, i, unit, os.path.basename(fp))
    if os.path.exists(dst): return i, -1, 0
    t = pq.ParquetFile(fp).read(columns=['record_id', 'child_ordinal', 'database', 'id', 'rest']); n_in = t.num_rows
    hit = pc.or_(pc.and_(pc.equal(t['database'], 'HGNC'), pc.is_in(t['id'], value_set=G['hgnc'])), pc.and_(pc.equal(t['database'], 'GeneID'), pc.is_in(t['id'], value_set=G['ncbi'])))
    recs = pc.unique(t['record_id'].filter(hit)); inrec = pc.is_in(t['record_id'], value_set=recs)
    isens = pc.and_(pc.equal(t['database'], 'Ensembl'), pc.match_substring_regex(t['rest'], r'ENSG\d{11}'))
    keep = pc.and_(inrec, pc.or_(isens, pc.is_in(t['database'], value_set=pa.array(KEEP_DB))))
    o = t.filter(keep); c17.atomic_write(o, dst); return i, n_in, o.num_rows

def main():
    out = sys.argv[1]
    sh, ns = int(os.environ.get('RESOURCE_SHARD_INDEX', 0)), int(os.environ.get('RESOURCE_SHARD_COUNT', 1))
    W = int(float(os.environ.get('RESOURCE_CPU_CORES', 8)))
    F = files(); mine = [(out, i, ds, un, fp) for i, (ds, un, fp) in enumerate(F) if i % ns == sh]
    print('files total', len(F), 'mine', len(mine), flush=True)
    t0 = time.time(); tin = tout = 0
    with mp.Pool(min(W, 12), initializer=init, initargs=(out,)) as pool:
        for i, n_in, n_out in pool.imap_unordered(job, mine):
            if n_in >= 0: tin += n_in; tout += n_out
    os.makedirs(out + '/side', exist_ok=True)
    json.dump({'shard': sh, 'files': len(mine), 'xref_rows_read': tin, 'rows_kept': tout, 'seconds': round(time.time() - t0, 1)}, open('%s/side/uniprot_scan2_stats_%d.json' % (out, sh), 'w'))
    print('done', tin, tout, round(time.time() - t0), flush=True)

if __name__ == '__main__':
    main()
