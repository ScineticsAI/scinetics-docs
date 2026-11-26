#!/usr/bin/env python3
"""T9-07 J1: Ensembl 116 GTF (L1 v2 unit, canonical copy) -> side tables.

usage: gtf_side.py OUT            (OUT = item output dir; writes OUT/side/gtf/part-*.parquet then genes/transcripts)
Stage A (parallel over the 50 record parts): one row per GTF data line with the fields the pack needs + the L1 ordinal.
Stage B (main process): genes.parquet, transcripts.parquet by group-by. Re-run safe: finished files are skipped.
Reads only L1. Writes only under OUT/side.
"""
import glob, os, re, sys, json, time, multiprocessing as mp
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq

UNIT = glob.glob('/nas/nas6/users/wzc/datasets/nas4-supplemental/l1/20261103-night/input-f4301b154031bee98c9a*')[0]
ATTR = re.compile(r'(\w+) "([^"]*)";')
COLS = ['ordinal', 'feature', 'chrom', 'start', 'end', 'strand', 'gene_id', 'gene_version', 'gene_name', 'gene_source', 'gene_biotype',
        'tx_id', 'tx_version', 'tx_name', 'tx_source', 'tx_biotype', 'tags', 'exon_number', 'protein_id', 'protein_version', 'source']
SCHEMA = pa.schema([('ordinal', pa.int64()), ('feature', pa.string()), ('chrom', pa.string()), ('start', pa.int64()), ('end', pa.int64()),
                    ('strand', pa.string())] + [(c, pa.string()) for c in COLS[6:]])


def parse_part(fp):
    t = pq.read_table(fp, columns=['ordinal', 'payload'])
    rows = {c: [] for c in COLS}
    for o, p in zip(t.column('ordinal').to_pylist(), t.column('payload').to_pylist()):
        f = p['fields']
        if p['line_kind'] != 'data' or len(f) != 9:
            rows['ordinal'].append(int(o)); rows['feature'].append('#' + str(p['line_kind']))
            for c in COLS[2:]:
                rows[c].append(None)
            continue
        a = {}
        tags = []
        for k, v in ATTR.findall(f[8]):
            if k == 'tag':
                tags.append(v)
            else:
                a[k] = v
        rows['ordinal'].append(int(o)); rows['feature'].append(f[2]); rows['chrom'].append(f[0])
        rows['start'].append(int(f[3])); rows['end'].append(int(f[4])); rows['strand'].append(f[6])
        rows['gene_id'].append(a.get('gene_id')); rows['gene_version'].append(a.get('gene_version')); rows['gene_name'].append(a.get('gene_name'))
        rows['gene_source'].append(a.get('gene_source')); rows['gene_biotype'].append(a.get('gene_biotype'))
        rows['tx_id'].append(a.get('transcript_id')); rows['tx_version'].append(a.get('transcript_version')); rows['tx_name'].append(a.get('transcript_name'))
        rows['tx_source'].append(a.get('transcript_source')); rows['tx_biotype'].append(a.get('transcript_biotype'))
        rows['tags'].append('|'.join(sorted(tags)) or None); rows['exon_number'].append(a.get('exon_number'))
        rows['protein_id'].append(a.get('protein_id')); rows['protein_version'].append(a.get('protein_version')); rows['source'].append(f[1])
    return pa.table(rows, schema=SCHEMA)


def stage_a_job(args):
    fp, dst = args
    if os.path.exists(dst):
        return dst, 0
    t = parse_part(fp)
    pq.write_table(t, dst + '.tmp', compression='zstd')
    os.replace(dst + '.tmp', dst)
    return dst, t.num_rows


def main():
    out = sys.argv[1]
    d = out + '/side/gtf'
    os.makedirs(d, exist_ok=True)
    fs = sorted(glob.glob(UNIT + '/records/part-*.parquet'))
    W = int(float(os.environ.get('RESOURCE_CPU_CORES', 8)))
    t0 = time.time()
    with mp.Pool(min(W, 24)) as pool:
        res = pool.map(stage_a_job, [(f, '%s/part-%05d.parquet' % (d, i)) for i, f in enumerate(fs)])
    print('stage A', len(res), 'parts', round(time.time() - t0, 1), 's', flush=True)
    t = pa.concat_tables([pq.read_table(f) for f in sorted(glob.glob(d + '/part-*.parquet'))])
    print('rows', t.num_rows, flush=True)
    # ---- genes: the 'gene' feature rows
    g = t.filter(pc.equal(t['feature'], 'gene'))
    pq.write_table(g.select(['ordinal', 'chrom', 'start', 'end', 'strand', 'gene_id', 'gene_version', 'gene_name', 'gene_source', 'gene_biotype', 'source']),
                   out + '/side/genes.parquet.tmp', compression='zstd'); os.replace(out + '/side/genes.parquet.tmp', out + '/side/genes.parquet')
    # ---- transcripts: transcript rows + exon/CDS aggregates
    x = t.filter(pc.equal(t['feature'], 'transcript'))
    xt = x.select(['ordinal', 'chrom', 'start', 'end', 'strand', 'gene_id', 'gene_version', 'tx_id', 'tx_version', 'tx_name', 'tx_source', 'tx_biotype', 'tags'])
    ln = pc.add(pc.subtract(t['end'], t['start']), 1)
    t2 = t.append_column('len', ln)
    ex = t2.filter(pc.equal(t2['feature'], 'exon')).group_by('tx_id').aggregate([('len', 'sum'), ('len', 'count')])
    ex = ex.rename_columns(['tx_id', 'exon_len', 'n_exon'])
    cd = t2.filter(pc.equal(t2['feature'], 'CDS')).group_by('tx_id').aggregate([('len', 'sum'), ('protein_id', 'min'), ('protein_version', 'min')])
    cd = cd.rename_columns(['tx_id', 'cds_len', 'protein_id', 'protein_version'])
    for feat, nm in (('five_prime_utr', 'utr5_len'), ('three_prime_utr', 'utr3_len')):
        u = t2.filter(pc.equal(t2['feature'], feat)).group_by('tx_id').aggregate([('len', 'sum')]).rename_columns(['tx_id', nm])
        xt = xt.join(u, 'tx_id', join_type='left outer')
    xt = xt.join(ex, 'tx_id', join_type='left outer').join(cd, 'tx_id', join_type='left outer')
    pq.write_table(xt, out + '/side/transcripts.parquet.tmp', compression='zstd'); os.replace(out + '/side/transcripts.parquet.tmp', out + '/side/transcripts.parquet')
    # ---- feature census
    cen = t.group_by('feature').aggregate([('ordinal', 'count')]).to_pylist()
    json.dump({'rows': t.num_rows, 'genes': g.num_rows, 'transcripts': x.num_rows, 'feature_counts': cen,
               'rows_without_gene_id': int(pc.sum(pc.is_null(t['gene_id']).cast(pa.int64())).as_py()), 'seconds': round(time.time() - t0, 1)},
              open(out + '/side/gtf_stats.json', 'w'), indent=1)
    print('done', round(time.time() - t0, 1), flush=True)


if __name__ == '__main__':
    main()
