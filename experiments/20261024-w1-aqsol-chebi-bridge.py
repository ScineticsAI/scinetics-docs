#!/usr/bin/env python3
"""Exact native InChIKey candidate joins; no chemistry normalization or entity merge."""

from collections import Counter, defaultdict
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import re

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
AQ = ROOT / 'native-v1/aqsol.native.jsonl.gz'
CH = ROOT / 'chebi-full-v1/chebi.sdf.gz.jsonl.gz'
OUT = ROOT / 'aqsol-chebi-exact-v1'
KEY = re.compile(r'^[A-Z]{14}-[A-Z]{10}-[A-Z]$')


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def read(path):
    with gzip.open(path, 'rt', encoding='utf-8') as stream:
        for line in stream:
            yield json.loads(line)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    index = defaultdict(list)
    ch_counts = Counter()
    for row in read(CH):
        ch_counts['rows'] += 1
        values = set(row['fields'].get('INCHIKEY', []))
        if not values:
            ch_counts['no_key'] += 1
        for value in values:
            if KEY.fullmatch(value):
                index[value].append((row['source_id'], row['ordinal'], row['uncompressed_start'], row['uncompressed_end'], row['source_path']))
                ch_counts['valid_key_values'] += 1
            else:
                ch_counts['invalid_key_values'] += 1
    counts = Counter()
    matched = OUT / 'candidate-edges.jsonl.gz'
    unmatched = OUT / 'unmatched-observations.jsonl.gz'
    with gzip.open(matched, 'wt', encoding='utf-8') as edges, gzip.open(unmatched, 'wt', encoding='utf-8') as misses:
        for row in read(AQ):
            counts['aqsol_rows'] += 1
            key = row['raw_fields'].get('InChIKey', '')
            hits = index.get(key, []) if KEY.fullmatch(key) else []
            if not KEY.fullmatch(key):
                reason = 'missing_key' if not key else 'invalid_key'
                counts[reason] += 1
            elif not hits:
                reason = 'no_exact_hit'
                counts[reason] += 1
            else:
                counts['matched_observations'] += 1
                if len(hits) > 1:
                    counts['multi_hit_observations'] += 1
                for chebi_id, ordinal, start, end, source in hits:
                    edge = {'aqsol_id': row['raw_fields']['ID'], 'aqsol_ordinal': row['ordinal'],
                            'aqsol_source_path': row['source_path'], 'inchikey_literal': key,
                            'chebi_id': chebi_id, 'chebi_ordinal': ordinal, 'chebi_source_path': source,
                            'chebi_uncompressed_start': start, 'chebi_uncompressed_end': end,
                            'relation': 'exact_inchikey_candidate', 'rule_version': 'w1-aqsol-chebi-exact-v1'}
                    edges.write(json.dumps(edge, ensure_ascii=False, sort_keys=True) + '\n')
                    counts['candidate_edges'] += 1
            if not hits:
                misses.write(json.dumps({'aqsol_id': row['raw_fields']['ID'], 'aqsol_ordinal': row['ordinal'],
                                          'inchikey_literal': key, 'reason': reason}, sort_keys=True) + '\n')
    report = {'result': 'PRODUCTION_PENDING_AUDIT', 'aqsol_input': str(AQ), 'aqsol_sha256': sha(AQ),
              'chebi_input': str(CH), 'chebi_sha256': sha(CH), 'chebi_counts': dict(ch_counts),
              'counts': dict(counts), 'edge_output': str(matched), 'edge_sha256': sha(matched),
              'unmatched_output': str(unmatched), 'unmatched_sha256': sha(unmatched),
              'completed_at': datetime.now(timezone.utc).isoformat()}
    (OUT / 'receipt.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'chebi': dict(ch_counts), 'aqsol': dict(counts)}))


if __name__ == '__main__':
    main()
