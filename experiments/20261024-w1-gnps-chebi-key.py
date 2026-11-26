#!/usr/bin/env python3
"""Candidate-only exact native InChIKey join of audited GNPS and ChEBI views."""
import argparse
import gzip
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
GNPS = ROOT / 'msp-full-v2'
CHEBI = ROOT / 'chebi-full-v1/chebi.sdf.gz.jsonl.gz'
KEY = re.compile(r'^[A-Z]{14}-[A-Z]{10}-[A-Z]$')
RULE = 'w1-gnps-chebi-native-exact-inchi-key-candidate-v1'


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as stream:
        for part in iter(lambda: stream.read(8 << 20), b''):
            h.update(part)
    return h.hexdigest()


def valid(values):
    return values[0].strip() if len(values) == 1 and KEY.fullmatch(values[0].strip()) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0)
    args = ap.parse_args()
    assert args.limit >= 0
    assert all(x['result'] == 'PASS' for x in json.loads((GNPS / 'independent-audit.json').read_text()))
    assert json.loads((ROOT / 'chebi-full-v1/independent-audit.json').read_text())['views']['chebi.sdf.gz']['result'] == 'PASS'
    out = ROOT / ('gnps-chebi-key-v1/pilot' if args.limit else 'gnps-chebi-key-v1/full')
    out.mkdir(parents=True, exist_ok=True)
    index = defaultdict(list)
    count = Counter()
    with gzip.open(CHEBI, 'rt') as source:
        for line in source:
            row = json.loads(line)
            count['chebi_rows'] += 1
            key = valid(row['fields'].get('INCHIKEY', [])) if row['status'] == 'candidate' else None
            if key:
                index[key].append((row['source_id'], row['ordinal'], row['raw_record_sha256']))
                count['chebi_valid_key_rows'] += 1
            else:
                count['chebi_invalid_or_missing_key_rows'] += 1
    assert count['chebi_rows'] == 199794
    paths = [GNPS / f'{name}.native.jsonl.gz' for name in ('gnps-all', 'gnps-library')]
    edge_path = out / 'edges.jsonl.gz'
    with gzip.open(edge_path, 'wt') as edges:
        for path in paths:
            source_name = path.name.removesuffix('.native.jsonl.gz')
            with gzip.open(path, 'rt') as source:
                for line in source:
                    row = json.loads(line)
                    if args.limit and count[f'{source_name}_rows'] >= args.limit:
                        break
                    count[f'{source_name}_rows'] += 1
                    key = valid(row['fields'].get('inchikey', [])) if row['status'] == 'candidate' else None
                    if not key:
                        count[f'{source_name}_invalid_or_missing_key'] += 1
                        continue
                    count[f'{source_name}_valid_key'] += 1
                    hits = index.get(key, ())
                    if hits:
                        count[f'{source_name}_matched_records'] += 1
                    for chebi_id, chebi_ordinal, chebi_sha in hits:
                        edge = {'rule_version': RULE, 'relation': 'native_inchikey_exact_candidate',
                                'inchikey': key, 'gnps_source': source_name,
                                'gnps_source_path': row['source_path'], 'gnps_source_sha256': row['source_sha256'],
                                'gnps_ordinal': row['ordinal'], 'gnps_byte_start': row['byte_start'],
                                'gnps_byte_end': row['byte_end'], 'gnps_record_sha256': row['raw_record_sha256'],
                                'chebi_id': chebi_id, 'chebi_ordinal': chebi_ordinal,
                                'chebi_record_sha256': chebi_sha}
                        edges.write(json.dumps(edge, sort_keys=True) + '\n')
                        count['candidate_edges'] += 1
    receipt = {'status': 'PRODUCED_NEEDS_INDEPENDENT_AUDIT', 'rule_version': RULE,
               'limit_per_gnps_source': args.limit, 'gnps_paths': [str(p) for p in paths],
               'gnps_sha256': [sha(p) for p in paths], 'chebi_path': str(CHEBI), 'chebi_sha256': sha(CHEBI),
               'edge_path': str(edge_path), 'edge_sha256': sha(edge_path), 'counts': dict(count)}
    (out / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({'status': receipt['status'], 'counts': receipt['counts']}))


if __name__ == '__main__':
    main()
