#!/usr/bin/env python3
"""T9-07 J3: scan UniProt (Swiss-Prot + TrEMBL) L1 v3 `xrefs` children for human Ensembl gene links.

usage: uniprot_scan.py OUT      (sharded by RESOURCE_SHARD_INDEX/COUNT over xrefs files; a Pool inside the node)
For every xrefs file: records that have an Ensembl cross-reference whose `rest` carries an ENSG id (human gene) keep their rows of
databases Ensembl(ENSG rows only), GO, InterPro, Pfam. Output: OUT/side/uniprot_x/<n>__<unit16>__<file>.parquet (empty files are written too,
so a rerun skips finished inputs). Reads L1 only.
"""
import glob, os, sys, time, json, multiprocessing as mp
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq

UNITS = '/nas/nas3/users/wzc/datasets/_catalog/l1-v3/units.parquet'
KEEP_DB = ['GO', 'InterPro', 'Pfam']
SCHEMA = pa.schema([('record_id', pa.string()), ('child_ordinal', pa.int64()), ('database', pa.string()), ('id', pa.string()), ('rest', pa.string())])


def files():
    u = pq.read_table(UNITS, columns=['dataset', 'v3_unit']).to_pylist()
    out = []
    for r in u:
        if r['dataset'] in ('uniprot-swiss-prot', 'uniprot-trembl'):
            fs = sorted(glob.glob(r['v3_unit'] + '/xrefs/*.parquet'))
            for f in fs:
                out.append((r['dataset'], os.path.basename(r['v3_unit'].rstrip('/').split('/members')[0])[:22], f))
    out.sort(key=lambda x: (x[0], x[1], x[2]))
    return out


def job(a):
    out, i, ds, unit, fp = a
    dst = '%s/side/uniprot_x/%05d__%s__%s' % (out, i, unit, os.path.basename(fp))
    if os.path.exists(dst):
        return i, -1, 0
    pf = pq.ParquetFile(fp)
    ens_ids, rows = [], []
    t = pf.read(columns=['record_id', 'child_ordinal', 'database', 'id', 'rest'])
    n_in = t.num_rows
    isens = pc.and_(pc.equal(t['database'], 'Ensembl'), pc.match_substring_regex(t['rest'], r'ENSG\d{11}'))
    recs = pc.unique(t['record_id'].filter(isens))
    inrec = pc.is_in(t['record_id'], value_set=recs)
    keep = pc.and_(inrec, pc.or_(isens, pc.is_in(t['database'], value_set=pa.array(KEEP_DB))))
    o = t.filter(keep)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    pq.write_table(o, dst + '.tmp', compression='zstd')
    os.replace(dst + '.tmp', dst)
    return i, n_in, o.num_rows


def main():
    out = sys.argv[1]
    sh, ns = int(os.environ.get('RESOURCE_SHARD_INDEX', 0)), int(os.environ.get('RESOURCE_SHARD_COUNT', 1))
    W = int(float(os.environ.get('RESOURCE_CPU_CORES', 8)))
    F = files()
    mine = [(out, i, ds, un, fp) for i, (ds, un, fp) in enumerate(F) if i % ns == sh]
    print('files total', len(F), 'mine', len(mine), flush=True)
    t0 = time.time(); tot_in = tot_out = 0
    with mp.Pool(min(W, 12)) as pool:
        for i, n_in, n_out in pool.imap_unordered(job, mine):
            if n_in >= 0:
                tot_in += n_in; tot_out += n_out
            print('done file', i, n_in, n_out, round(time.time() - t0), 's', flush=True)
    json.dump({'shard': sh, 'files': len(mine), 'xref_rows_read': tot_in, 'rows_kept': tot_out, 'seconds': round(time.time() - t0, 1)},
              open('%s/side/uniprot_scan_stats_%d.json' % (out, sh), 'w'))


if __name__ == '__main__':
    main()
