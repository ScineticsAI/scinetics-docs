#!/usr/bin/env python3
"""Independent full-Rfam and SILVA accession join confirmation."""
import collections
import gzip
import hashlib
import json
import pathlib
import re

OUT = pathlib.Path('/nas/nas1/shared/wzc-nucleic-source-validation-20261024/rfam-silva-full-a1')
RFAM = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nucleic-native-v2/rfam_regions.jsonl.gz')
G1 = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261022_parallel_production/nucleic')
RUNS = ('599cc951defbabc8', '21414b5e6a35aa65')
PATTERN = re.compile(r'^(.+\.\d+)\.\d+$')


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    summary = json.loads((OUT / 'summary.json').read_text())
    target = set()
    for run in RUNS:
        receipt = json.loads((G1 / run / 'receipt.json').read_text())
        for part in receipt['parts']:
            with gzip.open(G1 / run / part['name'], 'rt') as f:
                for line in f:
                    x = json.loads(line)
                    match = PATTERN.match(x['native_id'])
                    if match and x.get('status') == 'source_parsed':
                        target.add((match[1], run, x['source_record_id'], x['native_id']))
    edges = []
    by_offset = collections.defaultdict(list)
    with gzip.open(OUT / 'edges.jsonl.gz', 'rt') as f:
        for line in f:
            x = json.loads(line)
            edges.append(x)
            by_offset[x['rfam_source_offset']].append(x)
    problems = collections.Counter()
    source_rows = 0
    found_offsets = set()
    with gzip.open(RFAM, 'rt') as f:
        for line in f:
            x = json.loads(line)
            source_rows += 1
            if x['offset'] in by_offset:
                found_offsets.add(x['offset'])
                for edge in by_offset[x['offset']]:
                    if edge['rfam_family'] != x['id'] or edge['rfam_sequence_accession'] != x['fields'][1]:
                        problems['rfam_source_field'] += 1
    for edge in edges:
        target_key = (edge['rfam_sequence_accession'], edge['silva_source_run'], edge['silva_source_record_id'], edge['silva_native_id'])
        if target_key not in target:
            problems['silva_source_field'] += 1
    if len(found_offsets) != len(by_offset):
        problems['rfam_missing_offsets'] += len(by_offset) - len(found_offsets)
    if len(edges) != summary['candidate_edges'] or source_rows != summary['rfam_source_records'] or sha(OUT / 'edges.jsonl.gz') != summary['output_sha256']:
        problems['summary_or_sha'] += 1
    report = dict(status='PASS' if not problems else 'FAIL', candidate_edges=len(edges),
                  rfam_source_rows=source_rows, silva_target_records=len(target),
                  distinct_rfam_source_offsets=len(by_offset), problems=dict(problems),
                  boundary='Full Rfam G1 source rows and SILVA G1 target keys checked; accession.version equality remains candidate evidence.')
    (OUT / 'independent-audit.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps(report, sort_keys=True))
    if problems:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
