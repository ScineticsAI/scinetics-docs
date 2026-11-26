#!/usr/bin/env python3
"""Link audited MoleculeNet task records to computed structure-key candidates."""
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
STRUCT = ROOT / 'moleculenet-structures-v1/full'
BACE = ROOT / 'moleculenet-bace-mol-v1/full'
G1 = ROOT / 'moleculenet-full-v1'
OUT = ROOT / 'moleculenet-task-key-bridge-v1'
RULE = 'w1-moleculenet-task-computed-key-candidate-v1'


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(8 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    g1 = json.loads((G1 / 'independent-audit.json').read_text())
    assert g1['files'] == 15 and all(r['result'] == 'PASS' for r in g1['results'])
    files = sorted(STRUCT.glob('*.independent-audit.json'))
    assert len(files) == 15
    assert json.loads((BACE / 'independent-audit.json').read_text())['status'] == 'PASS'
    OUT.mkdir(parents=True, exist_ok=True)
    groups = defaultdict(lambda: {'tasks': set(), 'rows': 0})
    counts = Counter()
    inputs = []
    edges = OUT / 'edges.jsonl.gz'
    with gzip.open(edges, 'wt') as output:
        for audit_path in files:
            name = audit_path.name.removesuffix('.independent-audit.json')
            original = STRUCT / name
            if name == 'bace.csv.native.jsonl.gz':
                original = BACE / 'rows.jsonl.gz'
                audit = json.loads((BACE / 'independent-audit.json').read_text())
            else:
                audit = json.loads(audit_path.read_text())
            assert audit['status'] == 'PASS' and sha(original) == audit['output_sha256']
            task = name.removesuffix('.native.jsonl.gz')
            inputs.append({'task': task, 'view_path': str(original), 'view_sha256': audit['output_sha256'],
                           'source_rows': audit['counts']['rows']})
            with gzip.open(original, 'rt') as source:
                for line in source:
                    row = json.loads(line)
                    counts['source_rows'] += 1
                    if row['status'] != 'candidate' or not row['computed_inchikey']:
                        counts['non_candidate_rows'] += 1
                        continue
                    item = {'rule_version': RULE, 'task': task, 'source_path': row['source_path'],
                            'source_sha256': row['source_sha256'], 'ordinal': row['ordinal'],
                            'g1_row_sha256': row['g1_row_sha256'],
                            'structure_view_path': str(original), 'structure_view_sha256': audit['output_sha256'],
                            'computed_inchikey': row['computed_inchikey'],
                            'canonical_isomeric_smiles': row['canonical_isomeric_smiles'],
                            'relation': 'source_task_record_computed_key_candidate'}
                    output.write(json.dumps(item, sort_keys=True, ensure_ascii=False) + '\n')
                    counts['candidate_edges'] += 1
                    group = groups[row['computed_inchikey']]
                    group['tasks'].add(task)
                    group['rows'] += 1
    group_path = OUT / 'cross-task-key-groups.jsonl.gz'
    with gzip.open(group_path, 'wt') as output:
        for key in sorted(groups):
            group = groups[key]
            if len(group['tasks']) < 2:
                continue
            output.write(json.dumps({'computed_inchikey': key, 'tasks': sorted(group['tasks']),
                                     'candidate_source_rows': group['rows']}, sort_keys=True) + '\n')
            counts['cross_task_keys'] += 1
            counts['cross_task_source_rows'] += group['rows']
    assert counts['source_rows'] == g1['records']
    summary = {'status': 'PRODUCED_NEEDS_INDEPENDENT_AUDIT', 'rule_version': RULE,
               'inputs': inputs, 'counts': dict(counts), 'distinct_computed_keys': len(groups),
               'edges_path': str(edges), 'edges_sha256': sha(edges),
               'groups_path': str(group_path), 'groups_sha256': sha(group_path)}
    (OUT / 'receipt.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps({'status': summary['status'], 'counts': summary['counts'],
                      'distinct_computed_keys': len(groups)}))


if __name__ == '__main__':
    main()
