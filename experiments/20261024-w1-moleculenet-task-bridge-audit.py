#!/usr/bin/env python3
"""Rebuild MoleculeNet task→computed-key edges and cross-task groups."""
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

OUT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/moleculenet-task-key-bridge-v1')
ROOT = OUT.parent


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        while b := f.read(4 << 20):
            h.update(b)
    return h.hexdigest()


def main():
    receipt = json.loads((OUT / 'receipt.json').read_text())
    assert len(receipt['inputs']) == 15
    assert digest(Path(receipt['edges_path'])) == receipt['edges_sha256']
    assert digest(Path(receipt['groups_path'])) == receipt['groups_sha256']
    bace_inputs = [x for x in receipt['inputs'] if x['task'] == 'bace.csv']
    assert len(bace_inputs) == 1 and 'moleculenet-bace-mol-v1' in bace_inputs[0]['view_path']
    assert json.loads((ROOT / 'moleculenet-bace-mol-v1/full/independent-audit.json').read_text())['status'] == 'PASS'
    keys = defaultdict(lambda: {'tasks': set(), 'count': 0})
    counts = Counter()
    with gzip.open(receipt['edges_path'], 'rt') as edges:
        for item in receipt['inputs']:
            source = Path(item['view_path'])
            assert digest(source) == item['view_sha256']
            observed = 0
            with gzip.open(source, 'rt') as rows:
                for line in rows:
                    row = json.loads(line)
                    observed += 1
                    counts['source_rows'] += 1
                    if row['status'] != 'candidate' or not row['computed_inchikey']:
                        counts['non_candidate_rows'] += 1
                        continue
                    produced_line = edges.readline()
                    assert produced_line, f'missing edge at {item["task"]}:{observed}'
                    got = json.loads(produced_line)
                    expected = {'task': item['task'], 'source_path': row['source_path'],
                                'source_sha256': row['source_sha256'], 'ordinal': row['ordinal'],
                                'g1_row_sha256': row['g1_row_sha256'],
                                'structure_view_path': str(source), 'structure_view_sha256': item['view_sha256'],
                                'computed_inchikey': row['computed_inchikey'],
                                'canonical_isomeric_smiles': row['canonical_isomeric_smiles'],
                                'relation': 'source_task_record_computed_key_candidate'}
                    for key, val in expected.items():
                        assert got[key] == val, (item['task'], observed, key)
                    counts['candidate_edges'] += 1
                    group = keys[row['computed_inchikey']]
                    group['tasks'].add(item['task'])
                    group['count'] += 1
            assert observed == item['source_rows'], (item['task'], observed, item['source_rows'])
        assert not edges.readline(), 'extra candidate edges'
    with gzip.open(receipt['groups_path'], 'rt') as groups:
        for key in sorted(keys):
            item = keys[key]
            if len(item['tasks']) < 2:
                continue
            line = groups.readline()
            assert line, f'missing group {key}'
            got = json.loads(line)
            assert got == {'computed_inchikey': key, 'tasks': sorted(item['tasks']),
                           'candidate_source_rows': item['count']}, key
            counts['cross_task_keys'] += 1
            counts['cross_task_source_rows'] += item['count']
        assert not groups.readline(), 'extra groups'
    assert len(keys) == receipt['distinct_computed_keys']
    assert dict(counts) == receipt['counts'], (dict(counts), receipt['counts'])
    result = {'status': 'PASS', 'counts': dict(counts),
              'distinct_computed_keys': len(keys), 'edges_sha256': receipt['edges_sha256'],
              'groups_sha256': receipt['groups_sha256']}
    (OUT / 'independent-audit.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
