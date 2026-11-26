#!/usr/bin/env python3
"""Attach audited same-record SMILES/key evidence to GNPS→ChEBI candidates."""
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
BRIDGE = ROOT / 'gnps-chebi-key-v1/full'
VALIDATION = ROOT / 'gnps-key-consistency-v1/full'
OUT = ROOT / 'gnps-chebi-key-evidence-v1'
RULE = 'gnps-chebi-native-key-with-smiles-consistency-evidence-v1'


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(8 << 20), b''):
            h.update(block)
    return h.hexdigest()


def evidence(anomaly):
    if anomaly is None:
        return 'same_record_smiles_key_match'
    status = anomaly['status']
    if status == 'mismatch':
        native = anomaly['native_inchikey_literal'][0].strip()
        computed = anomaly['computed_inchikey']
        return ('key_layer_diff_same_connectivity' if native[:14] == computed[:14]
                else 'key_layer_diff_connectivity')
    return status


def main():
    assert json.loads((BRIDGE / 'independent-audit.json').read_text())['status'] == 'PASS'
    upstream = BRIDGE / 'edges.jsonl.gz'
    anomalies = {}
    inputs = []
    for name in ('gnps-all', 'gnps-library'):
        folder = VALIDATION / name
        audit = json.loads((folder / 'independent-audit.json').read_text())
        assert audit['status'] == 'PASS' and audit['records'] == (2090500 if name == 'gnps-all' else 16100)
        path = folder / 'anomalies.jsonl.gz'
        assert sha(path) == audit['anomalies_sha256']
        items = {}
        with gzip.open(path, 'rt') as source:
            for line in source:
                row = json.loads(line)
                assert row['ordinal'] not in items
                items[row['ordinal']] = row
        anomalies[name] = items
        inputs.append({'name': name, 'path': str(path), 'sha256': audit['anomalies_sha256'],
                       'audit_path': str(folder / 'independent-audit.json')})
    OUT.mkdir(parents=True, exist_ok=True)
    output = OUT / 'edges.jsonl.gz'
    counts = Counter()
    with gzip.open(upstream, 'rt') as source, gzip.open(output, 'wt') as sink:
        for line in source:
            row = json.loads(line)
            name = row['gnps_source']
            anomaly = anomalies[name].get(row['gnps_ordinal'])
            if anomaly:
                assert anomaly['raw_record_sha256'] == row['gnps_record_sha256']
                assert anomaly['byte_start'] == row['gnps_byte_start'] and anomaly['byte_end'] == row['gnps_byte_end']
            status = evidence(anomaly)
            row['same_record_structure_evidence'] = status
            row['evidence_rule_version'] = RULE
            sink.write(json.dumps(row, sort_keys=True) + '\n')
            counts[f'{name}:{status}'] += 1
            counts['candidate_edges'] += 1
    assert counts['candidate_edges'] == 503849
    receipt = {'status': 'PRODUCED_NEEDS_INDEPENDENT_AUDIT', 'rule_version': RULE,
               'input_edge_path': str(upstream), 'input_edge_sha256': sha(upstream),
               'anomaly_inputs': inputs, 'output_path': str(output), 'output_sha256': sha(output),
               'counts': dict(counts)}
    (OUT / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({'status': receipt['status'], 'counts': receipt['counts']}), flush=True)


if __name__ == '__main__':
    main()
