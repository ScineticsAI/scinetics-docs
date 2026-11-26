#!/usr/bin/env python3
"""Independently verify EPD-to-GTF candidate edges against both G1/raw views."""
import collections
import gzip
import hashlib
import json
import pathlib

OUT = pathlib.Path('/nas/nas1/shared/wzc-nucleic-source-validation-20261024/epd-ensembl-candidate-a1')
EPD = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nucleic-native-v1/epdnew.jsonl.gz')
GTF = pathlib.Path('/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/raw/ensembl-116-human-grch38/gtf/homo_sapiens/Homo_sapiens.GRCh38.116.gtf.gz')


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def main():
    summary = json.loads((OUT / 'summary.json').read_text())
    epd = {}
    with gzip.open(EPD, 'rt') as f:
        for line in f:
            x = json.loads(line)
            epd[x['offset']] = x
    edges = []
    needed_lines = set()
    with gzip.open(OUT / 'edges.jsonl.gz', 'rt') as f:
        for line in f:
            x = json.loads(line)
            edges.append(x)
            needed_lines.add(x['ensembl_feature']['gtf_line'])
    gtf_lines = {}
    with gzip.open(GTF, 'rb') as f:
        for number, line in enumerate(f, 1):
            if number in needed_lines:
                gtf_lines[number] = line
    problems = collections.Counter()
    by_type = collections.Counter()
    conflicting = collections.Counter()
    for edge in edges:
        offset = edge['epd_source_offset']
        source = epd.get(offset)
        if source is None or source['id'] != edge['epd_id']:
            problems['epd_locator_or_id'] += 1
        feature = edge['ensembl_feature']
        line = gtf_lines.get(feature['gtf_line'])
        if line is None or sha_bytes(line) != feature['raw_line_sha256']:
            problems['gtf_line_sha'] += 1
        else:
            fields = line.decode().rstrip('\n').split('\t')
            if fields[2] != feature['feature_type'] or fields[0] != feature['chromosome'] or fields[6] != feature['strand'] or int(fields[3]) != feature['start_1based'] or int(fields[4]) != feature['end_1based']:
                problems['gtf_fields'] += 1
        by_type[feature['feature_type']] += 1
        if edge['chromosome_consistent'] is False:
            conflicting['chromosome'] += 1
        if edge['strand_consistent'] is False:
            conflicting['strand'] += 1
    unmatched = 0
    with gzip.open(OUT / 'unmatched.jsonl.gz', 'rt') as f:
        for _ in f:
            unmatched += 1
    if sha(OUT / 'edges.jsonl.gz') != summary['edge_output_sha256'] or sha(OUT / 'unmatched.jsonl.gz') != summary['unmatched_output_sha256']:
        problems['output_sha'] += 1
    if len(edges) != summary['edges'] or dict(by_type) != summary['edges_by_feature']:
        problems['output_accounting'] += 1
    if unmatched != summary['outcomes']['without_explicit_ensembl_id'] + summary['outcomes']['explicit_id_unmatched']:
        problems['unmatched_accounting'] += 1
    report = dict(status='PASS' if not problems else 'FAIL', epd_records=len(epd),
                  candidate_edges=len(edges), unique_gtf_lines=len(gtf_lines), unmatched=unmatched,
                  by_feature=dict(by_type), conflicts=dict(conflicting), problems=dict(problems),
                  boundary='Source locator, GTF source-line hash, field and output checks; accession equality remains a candidate biological relationship.')
    (OUT / 'independent-audit.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps(report, sort_keys=True))
    if problems:
        raise SystemExit(1)


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


if __name__ == '__main__':
    main()
