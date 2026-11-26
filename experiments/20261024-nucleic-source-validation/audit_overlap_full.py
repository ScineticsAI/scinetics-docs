#!/usr/bin/env python3
"""Audit all overlap edges and a reproducible source-row sample."""
import collections
import gzip
import hashlib
import json
from pathlib import Path

from encode_ensembl_overlap import records, source_dir

ROOT = Path('/nas/nas1/shared/wzc-nucleic-source-validation-20261024/encode-ensembl-overlap-full-a1')


def main():
    summary = json.loads((ROOT / 'summary.json').read_text())
    issues = collections.Counter()
    sample = []
    count = 0
    digest = hashlib.sha256()
    prev_ccre = None
    genes_for_ccre = set()
    with gzip.open(ROOT / 'edges.jsonl.gz', 'rb') as stream:
        for line in stream:
            digest.update(line)
            edge = json.loads(line)
            count += 1
            ccre_id = edge['ccre_source_record_id']
            if ccre_id != prev_ccre:
                genes_for_ccre.clear()
                prev_ccre = ccre_id
            gene_id = edge['gene_source_record_id']
            if gene_id in genes_for_ccre:
                issues['duplicate_pair'] += 1
            genes_for_ccre.add(gene_id)
            overlap = min(edge['ccre_end'], edge['gene_end']) - max(edge['ccre_start'], edge['gene_start'])
            if overlap <= 0 or overlap != edge['overlap_bases']:
                issues['bad_overlap'] += 1
            if edge['assembly'] != 'GRCh38' or edge['ccre_chromosome'] not in ({str(i) for i in range(1,23)} | {'X','Y','MT'}):
                issues['bad_assembly_or_chromosome'] += 1
            if edge['ccre_source_snapshot_sha256'] != summary['ccre_source_sha256'] or edge['gene_source_snapshot_sha256'] != summary['gene_source_sha256']:
                issues['source_snapshot_mismatch'] += 1
            if int(hashlib.sha256((ccre_id + ':' + gene_id).encode()).hexdigest()[:8], 16) % 1024 == 0:
                sample.append(edge)
    if count != summary['counts']['candidate_edges']:
        issues['edge_count_mismatch'] += 1
    if digest.hexdigest() != summary['edge_uncompressed_sha256']:
        issues['edge_sha_mismatch'] += 1
    ccre_targets = {x['ccre_source_record_id'] for x in sample}
    gene_targets = {x['gene_source_record_id'] for x in sample}
    ccre_dir, ccre_receipt = source_dir('GRCh38-cCREs.bed')
    gene_dir, gene_receipt = source_dir('Homo_sapiens.GRCh38.116.gtf.gz')
    ccre_rows = {row['source_record_id']: row for row in records(ccre_dir, ccre_receipt) if row['source_record_id'] in ccre_targets}
    gene_rows = {row['source_record_id']: row for row in records(gene_dir, gene_receipt) if row['source_record_id'] in gene_targets}
    for edge in sample:
        c = ccre_rows.get(edge['ccre_source_record_id'])
        g = gene_rows.get(edge['gene_source_record_id'])
        if c is None or c['raw_record_sha256'] != edge['ccre_raw_record_sha256'] or c['start'] != edge['ccre_start'] or c['end'] != edge['ccre_end']:
            issues['ccre_sample_mismatch'] += 1
        if g is None or g['raw_record_sha256'] != edge['gene_raw_record_sha256'] or g['start'] - 1 != edge['gene_start'] or g['end'] != edge['gene_end']:
            issues['gene_sample_mismatch'] += 1
    source_accounting = (summary['gene_g1_rows'] == summary['gene_g1_expected_rows'] and
                         summary['counts']['ccre_rows'] == summary['ccre_g1_expected_rows'] and
                         sum(summary['counts'].get(k, 0) for k in ('ccre_zero_gene_overlap','ccre_one_gene_overlap','ccre_multi_gene_overlap','ccre_noncanonical_chromosome','ccre_bad_coordinates','ccre_not_parsed')) == summary['counts']['ccre_rows'])
    if not source_accounting:
        issues['source_denominator_mismatch'] += 1
    report = {'schema': 'encode-ensembl-overlap-full-independent-audit-v1',
              'state': 'PASS' if not issues else 'FAIL', 'edge_rows': count,
              'edge_uncompressed_sha256': digest.hexdigest(),
              'sampled_edges': len(sample), 'sampled_ccre_rows_found': len(ccre_rows),
              'sampled_gene_rows_found': len(gene_rows), 'issues': dict(issues),
              'boundary': 'All edges checked for arithmetic, source snapshot, output hash and within-cCRE duplicate pairs; deterministic 1/1024 edge sample checked against both G1 original rows. No target-gene evidence.'}
    (ROOT / 'independent-audit.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps(report, sort_keys=True))
    if issues:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
