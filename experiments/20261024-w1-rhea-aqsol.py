#!/usr/bin/env python3
"""First W1 native-record projection; source identities and raw fields are preserved."""

import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone

SOURCES = {
    'rhea': Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S37_rhea/142/rhea-reaction-smiles.tsv'),
    'aqsol': Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S25_aqsoldb/official/curated-solubility-dataset.csv'),
}
VERSION = 'w1-rhea-aqsol-native-v1'


def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def rhea(src):
    with src.open(newline='') as f:
        for ordinal, raw in enumerate(f, 1):
            row = raw.rstrip('\r\n').split('\t')
            if len(row) != 2 or row[1].count('>>') != 1 or not row[0].isdigit():
                yield {'ordinal': ordinal, 'status': 'review', 'raw_line': raw.rstrip('\r\n')}
                continue
            left, right = row[1].split('>>')
            if not left or not right:
                yield {'ordinal': ordinal, 'status': 'review', 'raw_line': raw.rstrip('\r\n')}
                continue
            yield {'ordinal': ordinal, 'status': 'candidate', 'rhea_id': row[0],
                   'reaction_smiles': row[1],
                   'participants': [{'side': side, 'position': pos, 'smiles_literal': smiles}
                                    for side, text in (('left', left), ('right', right))
                                    for pos, smiles in enumerate(text.split('.'), 1)]}


def aqsol(src):
    with src.open(newline='') as f:
        reader = csv.DictReader(f)
        for ordinal, raw in enumerate(reader, 1):
            status = 'candidate'
            try:
                float(raw['Solubility'])
                if not all(raw.get(k) for k in ('ID', 'SMILES', 'InChIKey')):
                    status = 'review'
            except (ValueError, TypeError):
                status = 'review'
            yield {'ordinal': ordinal, 'physical_end_line': reader.line_num,
                   'status': status, 'source_id': raw.get('ID'), 'raw_fields': raw}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('source', choices=SOURCES)
    p.add_argument('--out', required=True, type=Path)
    args = p.parse_args()
    src = SOURCES[args.source]
    args.out.mkdir(parents=True, exist_ok=True)
    digest = sha256(src)
    counts = {'candidate': 0, 'review': 0}
    dest = args.out / (args.source + '.native.jsonl.gz')
    with gzip.open(dest, 'wt', encoding='utf-8') as f:
        for rec in (rhea(src) if args.source == 'rhea' else aqsol(src)):
            rec.update(source_path=str(src), source_sha256=digest, rule_version=VERSION)
            counts[rec['status']] += 1
            f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + '\n')
    receipt = {'source': args.source, 'source_path': str(src), 'source_sha256': digest,
               'source_size': src.stat().st_size, 'output_path': str(dest),
               'output_sha256': sha256(dest), 'counts': counts,
               'source_records': sum(counts.values()), 'completed_at': datetime.now(timezone.utc).isoformat(),
               'rule_version': VERSION,
               'boundary': 'Native record and source-side candidate representation, no RDKit validation or cross-source identity merge.'}
    (args.out / (args.source + '.receipt.json')).write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'source': args.source, 'source_records': receipt['source_records'], **counts}))


if __name__ == '__main__':
    main()
