#!/usr/bin/env python3
"""Parallel but independent all-row RDKit replay of GNPS key consistency."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED
import gzip
import hashlib
import json
from pathlib import Path
import re

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
PATTERN = re.compile(r'[A-Z]{14}-[A-Z]{10}-[A-Z]\Z')


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while data := f.read(4 * 1024 * 1024):
            h.update(data)
    return h.hexdigest()


def check_batch(batch):
    from rdkit import Chem, RDLogger
    RDLogger.DisableLog('rdApp.*')
    counts = Counter()
    results = []
    for row in batch:
        smi_values = row['fields'].get('smiles', [])
        key_values = row['fields'].get('inchikey', [])
        smi = smi_values[0].strip() if len(smi_values) == 1 else ''
        native = key_values[0].strip() if len(key_values) == 1 else ''
        computed = None
        if len(smi_values) != 1 or not smi or smi.upper() == 'N/A':
            status = 'no_single_smiles'
        elif len(key_values) != 1 or not PATTERN.fullmatch(native):
            status = 'no_single_full_key'
        else:
            molecule = Chem.MolFromSmiles(smi)
            if molecule is None:
                status = 'rdkit_parse_failed'
            else:
                try:
                    computed = Chem.inchi.MolToInchiKey(molecule)
                except Exception:
                    status = 'rdkit_key_failed'
                else:
                    status = 'match' if computed == native else 'mismatch'
        counts[status] += 1
        want = None if status == 'match' else {
            'ordinal': row['ordinal'], 'byte_start': row['byte_start'], 'byte_end': row['byte_end'],
            'raw_record_sha256': row['raw_record_sha256'], 'status': status,
            'smiles_literal': smi_values, 'native_inchikey_literal': key_values,
            'computed_inchikey': computed}
        results.append((row['ordinal'], want))
    return dict(counts), results


def batches(path, limit):
    batch = []
    total = 0
    with gzip.open(path, 'rt') as source:
        for line in source:
            if limit and total >= limit:
                break
            batch.append(json.loads(line))
            total += 1
            if len(batch) == 1000:
                yield batch
                batch = []
    if batch:
        yield batch


def main(name, label, workers):
    folder = ROOT / f'gnps-key-consistency-v1/{label}/{name}'
    receipt = json.loads((folder / 'receipt.json').read_text())
    assert receipt['status'] == 'PRODUCED_NEEDS_INDEPENDENT_AUDIT'
    assert sha(receipt['g1_path']) == receipt['g1_sha256']
    assert sha(receipt['anomalies_path']) == receipt['anomalies_sha256']
    assert any(item['source'] == name and item['result'] == 'PASS' for item in json.loads((ROOT / 'msp-full-v2/independent-audit.json').read_text()))
    anomalies = {}
    with gzip.open(receipt['anomalies_path'], 'rt') as source:
        for line in source:
            item = json.loads(line)
            assert item['ordinal'] not in anomalies
            anomalies[item['ordinal']] = item
    counts = Counter()
    seen = 0
    pending = set()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        def consume(futures):
            nonlocal seen
            for future in futures:
                summary, expected = future.result()
                counts.update(summary)
                for ordinal, want in expected:
                    got = anomalies.pop(ordinal, None)
                    assert got == want, (name, ordinal, got, want)
                    seen += 1
        for batch in batches(receipt['g1_path'], receipt['limit']):
            pending.add(pool.submit(check_batch, batch))
            if len(pending) >= workers * 2:
                complete, pending = wait(pending, return_when=FIRST_COMPLETED)
                consume(complete)
        while pending:
            complete, pending = wait(pending, return_when=FIRST_COMPLETED)
            consume(complete)
    assert seen == receipt['records'] and not anomalies
    assert dict(counts) == receipt['counts'], (dict(counts), receipt['counts'])
    result = {'status': 'PASS', 'source_name': name, 'scope': label, 'records': seen,
              'counts': dict(counts), 'anomalies_sha256': receipt['anomalies_sha256'],
              'g1_sha256': receipt['g1_sha256'], 'rule_version': receipt['rule_version'],
              'audit': 'independent parallel full G1 replay'}
    (folder / 'independent-audit.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source', choices=['gnps-all', 'gnps-library'])
    parser.add_argument('label', choices=['pilot', 'full'])
    parser.add_argument('--workers', type=int, default=16)
    args = parser.parse_args()
    main(args.source, args.label, args.workers)
