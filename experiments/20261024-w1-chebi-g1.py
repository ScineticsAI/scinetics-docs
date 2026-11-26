#!/usr/bin/env python3
"""Stream ChEBI 2026-10 SDF views with source-location evidence."""

import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import re

ROOT = Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S12_chebi/2026-10')
VIEWS = ('chebi.sdf.gz', 'chebi_3_stars.sdf.gz', 'chebi_lite.sdf.gz', 'chebi_lite_3_stars.sdf.gz')
FIELDS = ('ChEBI ID', 'ChEBI NAME', 'STAR', 'SMILES', 'INCHI', 'INCHIKEY')
TAG = re.compile(r'^> <([^>]+)>')
VERSION = 'w1-chebi-sdf-fields-v1'


def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def tags(raw):
    values = {}
    active = None
    content = []
    def save():
        if active is not None:
            value = '\n'.join(content).strip()
            if active in values:
                values[active].append(value)
            else:
                values[active] = [value]
    for line in raw.decode('utf-8', errors='replace').splitlines():
        match = TAG.match(line)
        if match:
            save()
            active = match.group(1)
            content = []
        elif active is not None and not line.strip():
            save()
            active = None
            content = []
        elif active is not None:
            content.append(line)
    save()
    return values


def records(path):
    with gzip.open(path, 'rb') as f:
        start = 0
        data = bytearray()
        ordinal = 0
        while line := f.readline():
            data.extend(line)
            if line.strip() == b'$$$$':
                ordinal += 1
                yield ordinal, start, f.tell(), bytes(data), False
                data.clear()
                start = f.tell()
        if data:
            yield ordinal + 1, start, f.tell(), bytes(data), True


def main():
    p = argparse.ArgumentParser()
    p.add_argument('view', choices=VIEWS)
    p.add_argument('--out', required=True, type=Path)
    p.add_argument('--limit', type=int, default=0)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    src = ROOT / args.view
    out = args.out / (args.view + '.jsonl.gz')
    counts = Counter()
    tag_counts = Counter()
    seen = set()
    with gzip.open(out, 'wt', encoding='utf-8') as f:
        for ordinal, start, end, raw, partial in records(src):
            fields = tags(raw)
            tag_counts.update(fields.keys())
            projected = {key: fields.get(key, []) for key in FIELDS}
            source_id = (projected['ChEBI ID'][0].strip() if len(projected['ChEBI ID']) == 1 else None)
            duplicate_id = source_id in seen if source_id else False
            if source_id:
                seen.add(source_id)
            status = 'review' if partial or not source_id or duplicate_id else 'candidate'
            counts[status] += 1
            item = {'source_path': str(src), 'view': args.view, 'ordinal': ordinal,
                    'uncompressed_start': start, 'uncompressed_end': end,
                    'raw_record_sha256': hashlib.sha256(raw).hexdigest(),
                    'fields': projected, 'source_id': source_id,
                    'partial_tail': partial, 'duplicate_id_in_view': duplicate_id,
                    'status': status, 'rule_version': VERSION}
            f.write(json.dumps(item, ensure_ascii=False, sort_keys=True) + '\n')
            if args.limit and ordinal >= args.limit:
                break
    receipt = {'source_path': str(src), 'source_sha256': sha256(src), 'source_size': src.stat().st_size,
               'output_path': str(out), 'output_sha256': sha256(out), 'view': args.view,
               'counts': dict(counts), 'records': sum(counts.values()), 'limit': args.limit,
               'tags': dict(tag_counts), 'completed_at': datetime.now(timezone.utc).isoformat(),
               'rule_version': VERSION}
    (args.out / (args.view + '.receipt.json')).write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'view': args.view, 'records': receipt['records'], 'counts': receipt['counts']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
