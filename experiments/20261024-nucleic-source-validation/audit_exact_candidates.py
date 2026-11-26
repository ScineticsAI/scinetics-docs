#!/usr/bin/env python3
"""Independent candidate-edge output and source-key audit."""
import collections
import gzip
import hashlib
import json
import pathlib

BASE = pathlib.Path('/nas/nas1/shared/wzc-nucleic-source-validation-20261024/exact-sequence-full-a1')
G1 = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261022_parallel_production/nucleic')
TARGET_RUNS = ('599cc951defbabc8', '21414b5e6a35aa65', '3cc121805c1a58bf', '9b5fd9765e0835c0')


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(4 * 1024 * 1024), b''):
            digest.update(b)
    return digest.hexdigest()


def main():
    summary = json.loads((BASE / 'summary.json').read_text())
    manifest = json.loads((BASE / 'frozen-manifest.json').read_text())
    g1rec = json.loads((G1 / '9648aba423ff66ac' / 'receipt.json').read_text())
    target = set()
    for run in TARGET_RUNS:
        receipt = json.loads((G1 / run / 'receipt.json').read_text())
        for part in receipt['parts']:
            with gzip.open(G1 / run / part['name'], 'rt') as f:
                for line in f:
                    rec = json.loads(line)
                    if rec.get('status') == 'source_parsed':
                        target.add((run, rec['source_record_id'], rec['sequence_sha256']))
    part_receipts = sorted((BASE / 'parts').glob('*.receipt.json'))
    issues = collections.Counter()
    rows = 0
    by_target = collections.Counter()
    seen = set()
    expected_part_names = {p['name'] for p in g1rec['parts']}
    got_part_names = set()
    source_part_map = {p['name']: p for p in g1rec['parts']}
    for p in part_receipts:
        receipt = json.loads(p.read_text())
        name = pathlib.Path(receipt['source_part']).name
        got_part_names.add(name)
        out = pathlib.Path(receipt['output'])
        if out.stat().st_size != receipt['output_bytes'] or sha(out) != receipt['output_sha256']:
            issues['output_hash_or_size'] += 1
        if receipt['source_part_sha256'] != source_part_map[name]['sha256']:
            issues['source_part_hash_binding'] += 1
        local_rows = 0
        with gzip.open(out, 'rt') as f:
            for line in f:
                edge = json.loads(line)
                local_rows += 1
                rows += 1
                key = (edge['subject_source_record_id'], edge['object_source_record_id'])
                if key in seen:
                    issues['duplicate_pair'] += 1
                seen.add(key)
                if edge['source_part'] != name:
                    issues['wrong_source_part'] += 1
                if (edge['target_source_run'], edge['object_source_record_id'], edge['sequence_sha256']) not in target:
                    issues['wrong_target_sequence'] += 1
                by_target[edge['target_source_run']] += 1
        if local_rows != receipt['candidate_edges']:
            issues['part_edge_count'] += 1
    if got_part_names != expected_part_names:
        issues['part_set_diff'] = len(got_part_names ^ expected_part_names)
    if rows != summary['candidate_edges'] or dict(by_target) != summary['candidate_edges_by_target']:
        issues['aggregate_count'] += 1
    if summary['review_rows_excluded'] != g1rec['needs_review']:
        issues['review_count'] += 1
    report = dict(status='PASS' if not issues else 'FAIL', source_parts=len(expected_part_names),
                  output_parts=len(part_receipts), candidate_edges=rows, unique_pairs=len(seen),
                  target_records=len(target), by_target=dict(by_target), issues=dict(issues),
                  boundary='All output gzip/sha/rows and target source-record keys rechecked; RNAcentral source-record key semantics rely on G1 receipt plus production parser, no biological identity acceptance.')
    (BASE / 'independent-audit.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps(report, sort_keys=True))
    if issues:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
