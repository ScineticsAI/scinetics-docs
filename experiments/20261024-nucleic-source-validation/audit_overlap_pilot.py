#!/usr/bin/env python3
"""Independently check overlap pilot edges against original G1 source rows."""
import collections
import gzip
import hashlib
import json
from pathlib import Path

from encode_ensembl_overlap import BASE, source_dir, records

ROOT = Path('/nas/nas1/shared/wzc-nucleic-source-validation-20261024/encode-ensembl-overlap-pilot10k-a1')


def main():
    summary = json.loads((ROOT / 'summary.json').read_text())
    edges = []
    issues = collections.Counter()
    sha = hashlib.sha256()
    with gzip.open(ROOT / 'edges.jsonl.gz', 'rb') as stream:
        for line in stream:
            sha.update(line)
            edge = json.loads(line)
            edges.append(edge)
            expected = min(edge['ccre_end'], edge['gene_end']) - max(edge['ccre_start'], edge['gene_start'])
            if expected <= 0 or edge['overlap_bases'] != expected:
                issues['bad_overlap'] += 1
    if sha.hexdigest() != summary['edge_uncompressed_sha256']:
        issues['output_sha_mismatch'] += 1
    if len(edges) != summary['counts']['candidate_edges']:
        issues['edge_count_mismatch'] += 1
    unique = {(x['ccre_source_record_id'], x['gene_source_record_id']) for x in edges}
    if len(unique) != len(edges):
        issues['duplicate_edge'] += len(edges) - len(unique)
    ccre_dir, ccre_receipt = source_dir('GRCh38-cCREs.bed')
    ccre = {}
    for i, row in enumerate(records(ccre_dir, ccre_receipt)):
        if i >= 10_000:
            break
        ccre[row['source_record_id']] = row
    gene_ids = {x['gene_source_record_id'] for x in edges}
    gene_dir, gene_receipt = source_dir('Homo_sapiens.GRCh38.116.gtf.gz')
    genes = {}
    for row in records(gene_dir, gene_receipt):
        if row['source_record_id'] in gene_ids:
            genes[row['source_record_id']] = row
    for edge in edges:
        c = ccre.get(edge['ccre_source_record_id'])
        g = genes.get(edge['gene_source_record_id'])
        if not c:
            issues['ccre_missing'] += 1
        elif c['raw_record_sha256'] != edge['ccre_raw_record_sha256'] or c['start'] != edge['ccre_start'] or c['end'] != edge['ccre_end']:
            issues['ccre_field_mismatch'] += 1
        if not g:
            issues['gene_missing'] += 1
        elif g['raw_record_sha256'] != edge['gene_raw_record_sha256'] or g['start'] - 1 != edge['gene_start'] or g['end'] != edge['gene_end']:
            issues['gene_field_mismatch'] += 1
    report = {'schema': 'encode-ensembl-overlap-pilot-independent-audit-v1',
              'state': 'PASS' if not issues else 'FAIL', 'edges': len(edges),
              'unique_gene_target_ids': len(gene_ids), 'target_gene_rows_found': len(genes),
              'ccre_source_rows': len(ccre), 'issues': dict(issues)}
    (ROOT / 'independent-audit.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps(report, sort_keys=True))
    if issues:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
