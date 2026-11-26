#!/usr/bin/env python3
"""T9-07 J2: Ensembl 116 cDNA + ncRNA fasta records and DNA chunk map (L1 v2 units, canonical copies) -> side tables.
usage: fasta_side.py OUT     -> OUT/side/fasta_tx.parquet, OUT/side/dna_chunks.parquet, OUT/side/fasta_stats.json
Reads L1 only; writes under OUT/side. Re-run safe (atomic rename)."""
import glob, hashlib, json, os, re, sys, time
import pyarrow as pa, pyarrow.parquet as pq

B1 = '/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/20261101/'
UNITS = {'cdna': B1 + 'input-4e1da794434cd9b1', 'ncrna': B1 + 'input-7d9b89c805173172'}
DNA = glob.glob('/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/20261102-schema-v2-scale/input-f7cbc93039e4ce374f4c*')[0]
HDR = re.compile(r'^(?P<tx>\S+) (?P<kind>\S+) (?P<locus>\S+) gene:(?P<gene>\S+) gene_biotype:(?P<gb>\S+) transcript_biotype:(?P<tb>\S+)'
                 r'(?: gene_symbol:(?P<sym>\S+))?(?: description:(?P<desc>.*))?$')
norm = lambda s: s.upper().replace('U', 'T')


def main():
    out = sys.argv[1]
    os.makedirs(out + '/side', exist_ok=True)
    t0 = time.time()
    cols = {k: [] for k in ['kind', 'record_id', 'ordinal', 'tx', 'locus', 'gene', 'gene_biotype', 'tx_biotype', 'symbol', 'description', 'seq_len', 'seq_sha256', 'header_ok']}
    for kind, U in UNITS.items():
        for fp in sorted(glob.glob(U + '/records/part-*.parquet')):
            t = pq.read_table(fp, columns=['record_id', 'ordinal', 'payload'])
            for rid, o, p in zip(t.column('record_id').to_pylist(), t.column('ordinal').to_pylist(), t.column('payload').to_pylist()):
                h = p['sequence_header'] or ''
                m = HDR.match(h)
                s = p['sequence'] or ''
                cols['kind'].append(kind); cols['record_id'].append(rid); cols['ordinal'].append(int(o)); cols['header_ok'].append(m is not None)
                g = m.groupdict() if m else {}
                cols['tx'].append(g.get('tx') or p['source_record_id']); cols['locus'].append(g.get('locus')); cols['gene'].append(g.get('gene'))
                cols['gene_biotype'].append(g.get('gb')); cols['tx_biotype'].append(g.get('tb')); cols['symbol'].append(g.get('sym'))
                cols['description'].append(g.get('desc')); cols['seq_len'].append(len(s)); cols['seq_sha256'].append(hashlib.sha256(norm(s).encode()).hexdigest())
    t = pa.table(cols)
    pq.write_table(t, out + '/side/fasta_tx.parquet.tmp', compression='zstd'); os.replace(out + '/side/fasta_tx.parquet.tmp', out + '/side/fasta_tx.parquet')
    # DNA chunk map
    c = {k: [] for k in ['record_id', 'ordinal', 'chrom', 'header', 'chunk_index', 'start', 'end', 'seq_len', 'is_last']}
    for fp in sorted(glob.glob(DNA + '/records/part-*.parquet')):
        t = pq.read_table(fp, columns=['record_id', 'ordinal', 'payload'])
        import pyarrow.compute as pc
        P = t.column('payload')
        fld = lambda n: pc.struct_field(P, n)
        ln = pc.utf8_length(fld('sequence')).to_pylist()
        c['record_id'] += t.column('record_id').to_pylist(); c['ordinal'] += t.column('ordinal').to_pylist()
        for k, name in (('chrom', 'source_record_id'), ('header', 'sequence_header'), ('chunk_index', 'chunk_index'),
                        ('start', 'sequence_start'), ('end', 'sequence_end'), ('is_last', 'is_last_chunk')):
            c[k] += fld(name).to_pylist()
        c['seq_len'] += ln
    ct = pa.table(c)
    pq.write_table(ct, out + '/side/dna_chunks.parquet.tmp', compression='zstd'); os.replace(out + '/side/dna_chunks.parquet.tmp', out + '/side/dna_chunks.parquet')
    json.dump({'fasta_rows': len(cols['tx']), 'header_parsed': sum(cols['header_ok']), 'dna_chunks': len(c['record_id']), 'dna_bp': sum(c['seq_len']),
               'dna_chunk_len_mismatch': sum(1 for a, b, d in zip(c['start'], c['end'], c['seq_len']) if b - a != d), 'seconds': round(time.time() - t0, 1)},
              open(out + '/side/fasta_stats.json', 'w'), indent=1)
    print('done', round(time.time() - t0, 1), flush=True)


if __name__ == '__main__':
    main()
