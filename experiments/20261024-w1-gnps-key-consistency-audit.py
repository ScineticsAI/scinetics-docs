#!/usr/bin/env python3
"""Independent all-row replay of GNPS declared-key versus same-record SMILES check."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import re

from rdkit import Chem, RDLogger

RDLogger.DisableLog('rdApp.*')
ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
KEY = re.compile(r'[A-Z]{14}-[A-Z]{10}-[A-Z]\Z')


def file_sha(path):
    value = hashlib.sha256()
    with open(path, 'rb') as f:
        while block := f.read(4 * 1024 * 1024):
            value.update(block)
    return value.hexdigest()


def main(source_name, label):
    folder = ROOT / f'gnps-key-consistency-v1/{label}/{source_name}'
    receipt = json.loads((folder / 'receipt.json').read_text())
    assert receipt['status'] == 'PRODUCED_NEEDS_INDEPENDENT_AUDIT'
    assert file_sha(receipt['g1_path']) == receipt['g1_sha256']
    assert file_sha(receipt['anomalies_path']) == receipt['anomalies_sha256']
    audit = json.loads((ROOT / 'msp-full-v2/independent-audit.json').read_text())
    assert any(r['source'] == source_name and r['result'] == 'PASS' for r in audit)
    exception_rows = {}
    with gzip.open(receipt['anomalies_path'], 'rt') as f:
        for line in f:
            item = json.loads(line)
            ordinal = item['ordinal']
            assert ordinal not in exception_rows
            exception_rows[ordinal] = item
    counts = Counter()
    with gzip.open(receipt['g1_path'], 'rt') as f:
        for line in f:
            if receipt['limit'] and sum(counts.values()) >= receipt['limit']:
                break
            row = json.loads(line)
            smiles = row['fields'].get('smiles', [])
            original = row['fields'].get('inchikey', [])
            s = smiles[0].strip() if len(smiles) == 1 else ''
            k = original[0].strip() if len(original) == 1 else ''
            calculated = None
            if len(smiles) != 1 or not s or s.upper() == 'N/A':
                result = 'no_single_smiles'
            elif len(original) != 1 or not KEY.fullmatch(k):
                result = 'no_single_full_key'
            else:
                parsed = Chem.MolFromSmiles(s)
                if parsed is None:
                    result = 'rdkit_parse_failed'
                else:
                    try:
                        calculated = Chem.inchi.MolToInchiKey(parsed)
                    except Exception:
                        result = 'rdkit_key_failed'
                    else:
                        result = 'match' if calculated == k else 'mismatch'
            counts[result] += 1
            got = exception_rows.pop(row['ordinal'], None)
            if result == 'match':
                assert got is None, (row['ordinal'], got)
            else:
                assert got == {'ordinal': row['ordinal'], 'byte_start': row['byte_start'],
                               'byte_end': row['byte_end'], 'raw_record_sha256': row['raw_record_sha256'],
                               'status': result, 'smiles_literal': smiles,
                               'native_inchikey_literal': original, 'computed_inchikey': calculated}, row['ordinal']
    assert not exception_rows, f'unaccounted anomalies: {len(exception_rows)}'
    assert sum(counts.values()) == receipt['records']
    assert dict(counts) == receipt['counts'], (dict(counts), receipt['counts'])
    result = {'status': 'PASS', 'source_name': source_name, 'scope': label, 'records': receipt['records'],
              'counts': dict(counts), 'anomalies_sha256': receipt['anomalies_sha256'],
              'g1_sha256': receipt['g1_sha256'], 'rule_version': receipt['rule_version']}
    (folder / 'independent-audit.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source', choices=['gnps-all', 'gnps-library'])
    parser.add_argument('label', choices=['pilot', 'full'])
    args = parser.parse_args()
    main(args.source, args.label)
