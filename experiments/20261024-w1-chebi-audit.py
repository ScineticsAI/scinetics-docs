#!/usr/bin/env python3
"""Independent full-source ChEBI SDF/output accounting and shared-field audit."""

from collections import Counter, defaultdict
import gzip
import hashlib
from itertools import zip_longest
import json
from pathlib import Path
import re

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
OUT = ROOT / 'chebi-full-v1'
VIEWS = ('chebi.sdf.gz', 'chebi_3_stars.sdf.gz', 'chebi_lite.sdf.gz', 'chebi_lite_3_stars.sdf.gz')
FIELD = re.compile(rb'^> <([^>]+)>\s*$')


def source_records(src):
    with gzip.open(src, 'rb') as f:
        start = 0
        acc = bytearray()
        while line := f.readline():
            acc.extend(line)
            if line.strip() == b'$$$$':
                yield start, f.tell(), bytes(acc)
                start = f.tell()
                acc.clear()
        if acc:
            yield start, f.tell(), bytes(acc)


def raw_fields(raw):
    lines = raw.splitlines()
    values = {}
    for i, line in enumerate(lines):
        match = FIELD.match(line)
        if match:
            key = match.group(1).decode('utf-8', 'replace')
            value = []
            for nextline in lines[i + 1:]:
                if not nextline.strip():
                    break
                value.append(nextline.decode('utf-8', 'replace'))
            values.setdefault(key, []).append('\n'.join(value).strip())
    return values


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    catalog = {r['absolute_path']: r for r in map(json.loads, (ROOT / 'absolute-source-paths.jsonl').open())}
    rows = {}
    shared = defaultdict(dict)
    for view in VIEWS:
        receipt = json.loads((OUT / (view + '.receipt.json')).read_text())
        src = Path(receipt['source_path'])
        if 'sha256:' + digest(src) != catalog[str(src)]['latest_receipt_hash']:
            raise AssertionError(f'{view}: G0 digest mismatch')
        if digest(src) != receipt['source_sha256']:
            raise AssertionError(f'{view}: parser source digest mismatch')
        output = OUT / (view + '.jsonl.gz')
        if digest(output) != receipt['output_sha256']:
            raise AssertionError(f'{view}: output digest mismatch')
        counts = Counter()
        ids = set()
        with gzip.open(output, 'rt', encoding='utf-8') as f:
            records = (json.loads(line) for line in f)
            for ordinal, (src_rec, rec) in enumerate(zip_longest(source_records(src), records), 1):
                if src_rec is None or rec is None:
                    raise AssertionError(f'{view}: source/output count mismatch at {ordinal}')
                start, end, raw = src_rec
                native = raw_fields(raw)
                if rec['ordinal'] != ordinal or rec['uncompressed_start'] != start or rec['uncompressed_end'] != end or rec['raw_record_sha256'] != hashlib.sha256(raw).hexdigest():
                    raise AssertionError(f'{view}: source position or raw digest mismatch at {ordinal}')
                for key, value in rec['fields'].items():
                    if value != native.get(key, []):
                        raise AssertionError(f'{view}: field {key} mismatch at {ordinal}')
                key = rec['source_id']
                if key:
                    if key in ids and not rec['duplicate_id_in_view']:
                        raise AssertionError(f'{view}: duplicate ID unmarked at {ordinal}')
                    ids.add(key)
                    triad = tuple((native.get(k) or [''])[0] for k in ('ChEBI ID', 'ChEBI NAME', 'STAR'))
                    shared[key][view] = triad
                counts[rec['status']] += 1
        if sum(counts.values()) != receipt['records'] or dict(counts) != receipt['counts']:
            raise AssertionError(f'{view}: receipt accounting mismatch')
        rows[view] = {'source_records': receipt['records'], 'counts': dict(counts), 'unique_ids': len(ids), 'result': 'PASS'}
    conflicts = []
    for chebi_id, view_values in shared.items():
        if len(set(view_values.values())) > 1:
            conflicts.append({'chebi_id': chebi_id, 'views': view_values})
    result = {'views': rows, 'union_ids': len(shared), 'shared_name_star_conflicts': conflicts,
              'boundary': 'Raw SDF record/field/offset and output integrity; not chemical identity or structure validation.'}
    (OUT / 'independent-audit.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'views': rows, 'union_ids': len(shared), 'shared_name_star_conflicts': len(conflicts)}))


if __name__ == '__main__':
    main()
