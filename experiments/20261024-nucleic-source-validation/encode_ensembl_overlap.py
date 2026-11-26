#!/usr/bin/env python3
"""Project GRCh38 cCRE-gene interval overlaps as evidence-only candidate edges."""
import argparse
import collections
import gzip
import hashlib
import json
import pathlib
import time

BASE = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261022_parallel_production/nucleic')
BIN = 100_000


def source_dir(needle):
    for directory in BASE.iterdir():
        receipt_path = directory / 'receipt.json'
        if receipt_path.exists():
            receipt = json.loads(receipt_path.read_text())
            if needle in receipt['source']:
                return directory, receipt
    raise RuntimeError(f'G1 source not found: {needle}')


def records(directory, receipt):
    for part in receipt['parts']:
        with gzip.open(directory / part['name'], 'rt') as handle:
            for line in handle:
                yield json.loads(line)


def canonical_chrom(value):
    chrom = value.removeprefix('chr')
    if chrom in {str(n) for n in range(1, 23)} | {'X', 'Y', 'MT'}:
        return chrom
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', required=True)
    parser.add_argument('--limit', type=int, default=0)
    args = parser.parse_args()
    started = time.time()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    gene_dir, gene_receipt = source_dir('Homo_sapiens.GRCh38.116.gtf.gz')
    ccre_dir, ccre_receipt = source_dir('GRCh38-cCREs.bed')
    bins = collections.defaultdict(list)
    gene_rows = 0
    index_genes = 0
    for row in records(gene_dir, gene_receipt):
        gene_rows += 1
        if row.get('status') != 'source_parsed' or row.get('feature_type') != 'gene':
            continue
        chrom = canonical_chrom(row.get('chromosome', ''))
        if not chrom:
            continue
        start = row['start'] - 1
        end = row['end']
        if start < 0 or end <= start:
            raise ValueError('Invalid GTF gene coordinates')
        gene = {'source_record_id': row['source_record_id'], 'source_snapshot_sha256': row['source_snapshot_sha256'],
                'raw_record_sha256': row['raw_record_sha256'], 'chromosome': chrom,
                'start_0based': start, 'end_0based': end,
                'gene_id': next((r['source_id'] for r in row.get('references', []) if r.get('role') == 'gene_id'), None)}
        index_genes += 1
        for tile in range(start // BIN, (end - 1) // BIN + 1):
            bins[(chrom, tile)].append((index_genes, gene))
    counts = collections.Counter()
    output = out / 'edges.jsonl.gz'
    hasher = hashlib.sha256()
    with gzip.open(output, 'wt', compresslevel=3) as sink:
        for row in records(ccre_dir, ccre_receipt):
            counts['ccre_rows'] += 1
            if args.limit and counts['ccre_rows'] > args.limit:
                counts['ccre_rows'] -= 1
                break
            if row.get('status') != 'source_parsed' or row.get('kind') != 'regulatory_region':
                counts['ccre_not_parsed'] += 1
                continue
            chrom = canonical_chrom(row.get('chromosome', ''))
            if not chrom:
                counts['ccre_noncanonical_chromosome'] += 1
                continue
            start, end = row['start'], row['end']
            if start < 0 or end <= start:
                counts['ccre_bad_coordinates'] += 1
                continue
            seen = set()
            matches = 0
            for tile in range(start // BIN, (end - 1) // BIN + 1):
                for index, gene in bins.get((chrom, tile), ()):
                    if index in seen:
                        continue
                    seen.add(index)
                    length = min(end, gene['end_0based']) - max(start, gene['start_0based'])
                    if length <= 0:
                        continue
                    edge = {'relation': 'spatial_overlap_candidate', 'assembly': 'GRCh38',
                            'coordinate_system': '0-based-half-open',
                            'ccre_source_record_id': row['source_record_id'],
                            'ccre_source_snapshot_sha256': row['source_snapshot_sha256'],
                            'ccre_raw_record_sha256': row['raw_record_sha256'],
                            'ccre_id': row['source_fields'][3], 'ccre_chromosome': chrom,
                            'ccre_start': start, 'ccre_end': end,
                            'gene_source_record_id': gene['source_record_id'],
                            'gene_source_snapshot_sha256': gene['source_snapshot_sha256'],
                            'gene_raw_record_sha256': gene['raw_record_sha256'],
                            'gene_id': gene['gene_id'], 'gene_start': gene['start_0based'],
                            'gene_end': gene['end_0based'], 'overlap_bases': length}
                    encoded = json.dumps(edge, separators=(',', ':'), ensure_ascii=False) + '\n'
                    sink.write(encoded)
                    hasher.update(encoded.encode())
                    counts['candidate_edges'] += 1
                    matches += 1
            counts['ccre_zero_gene_overlap' if matches == 0 else 'ccre_one_gene_overlap' if matches == 1 else 'ccre_multi_gene_overlap'] += 1
    summary = {'schema': 'encode-ensembl-spatial-overlap-v1', 'limit': args.limit,
               'gene_source': gene_receipt['source'], 'gene_source_sha256': gene_receipt['expected_source_sha256'],
               'gene_g1_rows': gene_rows, 'gene_g1_expected_rows': gene_receipt['records'],
               'index_genes': index_genes, 'ccre_source': ccre_receipt['source'],
               'ccre_source_sha256': ccre_receipt['expected_source_sha256'],
               'ccre_g1_expected_rows': ccre_receipt['records'], 'counts': dict(counts),
               'edge_uncompressed_sha256': hasher.hexdigest(), 'edge_compressed_bytes': output.stat().st_size,
               'elapsed_seconds': round(time.time() - started, 2),
               'boundary': 'Genomic interval overlap only; no target-gene or regulation assertion.'}
    (out / 'summary.json').write_text(json.dumps(summary, indent=2, sort_keys=True) + '\n')
    print(json.dumps(summary, sort_keys=True), flush=True)
    if gene_rows != gene_receipt['records'] or (not args.limit and counts['ccre_rows'] != ccre_receipt['records']):
        raise SystemExit('G1 input denominator mismatch')


if __name__ == '__main__':
    main()
