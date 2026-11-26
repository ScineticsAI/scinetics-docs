#!/usr/bin/env python3
"""Replay every GNPS→ChEBI edge and its audited same-record evidence label."""
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
OUT = ROOT / 'gnps-chebi-key-evidence-v1'


def digest(path):
    result = hashlib.sha256()
    with open(path, 'rb') as stream:
        while data := stream.read(4 * 1024 * 1024):
            result.update(data)
    return result.hexdigest()


def categorize(item):
    if item is None:
        return 'same_record_smiles_key_match'
    if item['status'] != 'mismatch':
        return item['status']
    original = item['native_inchikey_literal'][0].strip()
    calculation = item['computed_inchikey']
    return 'key_layer_diff_same_connectivity' if original.split('-', 1)[0] == calculation.split('-', 1)[0] else 'key_layer_diff_connectivity'


def main():
    receipt = json.loads((OUT / 'receipt.json').read_text())
    assert receipt['status'] == 'PRODUCED_NEEDS_INDEPENDENT_AUDIT'
    for stem in ('input_edge', 'output'):
        assert digest(receipt[f'{stem}_path']) == receipt[f'{stem}_sha256']
    assert json.loads((ROOT / 'gnps-chebi-key-v1/full/independent-audit.json').read_text())['status'] == 'PASS'
    anomalies = {}
    for input_file in receipt['anomaly_inputs']:
        name = input_file['name']
        report = json.loads(Path(input_file['audit_path']).read_text())
        assert report['status'] == 'PASS' and digest(input_file['path']) == report['anomalies_sha256']
        rows = {}
        with gzip.open(input_file['path'], 'rt') as stream:
            for line in stream:
                item = json.loads(line)
                assert item['ordinal'] not in rows
                rows[item['ordinal']] = item
        anomalies[name] = rows
    counts = Counter()
    with gzip.open(receipt['input_edge_path'], 'rt') as original, gzip.open(receipt['output_path'], 'rt') as annotated:
        for line in original:
            edge = json.loads(line)
            got = json.loads(next(annotated))
            name = edge['gnps_source']
            item = anomalies[name].get(edge['gnps_ordinal'])
            if item is not None:
                assert (item['raw_record_sha256'], item['byte_start'], item['byte_end']) == (
                    edge['gnps_record_sha256'], edge['gnps_byte_start'], edge['gnps_byte_end'])
            status = categorize(item)
            edge['same_record_structure_evidence'] = status
            edge['evidence_rule_version'] = receipt['rule_version']
            assert got == edge
            counts[f'{name}:{status}'] += 1
            counts['candidate_edges'] += 1
        assert next(annotated, None) is None
    assert dict(counts) == receipt['counts'], (dict(counts), receipt['counts'])
    result = {'status': 'PASS', 'rule_version': receipt['rule_version'], 'counts': dict(counts),
              'output_sha256': receipt['output_sha256'], 'scope': 'audited native-key edges and both audited consistency outputs'}
    (OUT / 'independent-audit.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
