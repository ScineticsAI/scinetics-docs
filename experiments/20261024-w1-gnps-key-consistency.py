#!/usr/bin/env python3
"""Check native GNPS InChIKey against RDKit key computed from same-record SMILES."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED
import gzip
import hashlib
import json
from pathlib import Path
import re

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
G1 = ROOT / 'msp-full-v2'
OUT = ROOT / 'gnps-key-consistency-v1'
KEY = re.compile(r'^[A-Z]{14}-[A-Z]{10}-[A-Z]$')
RULE = 'gnps-same-record-smiles-native-inchikey-rdkit-2026.09.1-v1'


def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as source:
        for block in iter(lambda: source.read(8 << 20), b''):
            h.update(block)
    return h.hexdigest()


def classify_batch(batch):
    from rdkit import Chem, RDLogger
    RDLogger.DisableLog('rdApp.*')
    counts = Counter()
    anomalies = []
    for row in batch:
        values = row['fields']
        smiles = values.get('smiles', [])
        declared = values.get('inchikey', [])
        smi = smiles[0].strip() if len(smiles) == 1 else ''
        key = declared[0].strip() if len(declared) == 1 else ''
        computed = None
        if not smi or smi.upper() == 'N/A':
            status = 'no_single_smiles'
        elif not KEY.fullmatch(key):
            status = 'no_single_full_key'
        else:
            mol = Chem.MolFromSmiles(smi)
            if mol is None:
                status = 'rdkit_parse_failed'
            else:
                try:
                    computed = Chem.inchi.MolToInchiKey(mol)
                except Exception:
                    status = 'rdkit_key_failed'
                else:
                    status = 'match' if computed == key else 'mismatch'
        counts[status] += 1
        if status != 'match':
            anomalies.append({'ordinal': row['ordinal'], 'byte_start': row['byte_start'],
                              'byte_end': row['byte_end'], 'raw_record_sha256': row['raw_record_sha256'],
                              'status': status, 'smiles_literal': smiles, 'native_inchikey_literal': declared,
                              'computed_inchikey': computed})
    return dict(counts), anomalies


def batches(source, size, limit):
    batch = []
    with gzip.open(source, 'rt') as stream:
        for line in stream:
            if limit and (len(batch) + batches.total) >= limit:
                break
            batch.append(json.loads(line))
            if len(batch) == size:
                batches.total += len(batch)
                yield batch
                batch = []
    if batch:
        batches.total += len(batch)
        yield batch


def run(source_name, workers, limit):
    assert source_name in ('gnps-all', 'gnps-library')
    assert all(item['result'] == 'PASS' for item in json.loads((G1 / 'independent-audit.json').read_text()))
    path = G1 / f'{source_name}.native.jsonl.gz'
    out = OUT / ('pilot' if limit else 'full') / source_name
    out.mkdir(parents=True, exist_ok=True)
    anomalies_path = out / 'anomalies.jsonl.gz'
    counts = Counter()
    batches.total = 0
    pending = set()
    with ProcessPoolExecutor(max_workers=workers) as pool, gzip.open(anomalies_path, 'wt') as output:
        def consume(done):
            for task in done:
                part_counts, anomalies = task.result()
                counts.update(part_counts)
                for item in anomalies:
                    output.write(json.dumps(item, sort_keys=True, ensure_ascii=False) + '\n')
        for batch in batches(path, 1000, limit):
            pending.add(pool.submit(classify_batch, batch))
            if len(pending) >= workers * 2:
                done, pending = wait(pending, return_when=FIRST_COMPLETED)
                consume(done)
        while pending:
            done, pending = wait(pending, return_when=FIRST_COMPLETED)
            consume(done)
    expected = limit or (2090500 if source_name == 'gnps-all' else 16100)
    assert sum(counts.values()) == expected
    receipt = {'status': 'PRODUCED_NEEDS_INDEPENDENT_AUDIT', 'rule_version': RULE,
               'source_name': source_name, 'limit': limit, 'workers': workers,
               'g1_path': str(path), 'g1_sha256': digest(path), 'records': expected,
               'anomalies_path': str(anomalies_path), 'anomalies_sha256': digest(anomalies_path),
               'counts': dict(counts)}
    (out / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({'source': source_name, 'status': receipt['status'], 'counts': receipt['counts']}), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source', choices=['gnps-all', 'gnps-library'])
    parser.add_argument('--workers', type=int, default=8)
    parser.add_argument('--limit', type=int, default=0)
    args = parser.parse_args()
    run(args.source, args.workers, args.limit)
