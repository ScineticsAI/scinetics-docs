#!/usr/bin/env python3
"""Independently reconstruct every FANTOM5 library-column edge from raw sources."""
import argparse
import collections
import gzip
import hashlib
import json
import re
from pathlib import Path


def digest_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as source:
        for chunk in iter(lambda: source.read(8 * 1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def main(outdir):
    summary = json.loads((outdir / 'summary.json').read_text())
    files = summary['source_files']
    bad = []
    for key, item in files.items():
        actual = digest_file(item['path'])
        if actual != item['frozen_sha256']:
            bad.append(f'{key}: source SHA changed')
    source = Path(files['mapping']['path'])
    lines = source.read_bytes().splitlines(keepends=True)
    maps = {}
    names = collections.defaultdict(list)
    offset = 0
    for n, line in enumerate(lines, 1):
        fields = line.rstrip(b'\r\n').decode().split('\t')
        if len(fields) != 2 or not re.fullmatch(r'CNhs\d+', fields[1]) or fields[1] in maps:
            bad.append(f'mapping invalid line {n}')
            continue
        maps[fields[1]] = (fields[0], n, offset, hashlib.sha256(line).hexdigest())
        names[fields[0]].append(fields[1])
        offset += len(line)
    columns = {}
    for view in ('enhancer', 'cage'):
        with gzip.open(files[view]['path'], 'rb') as source:
            for n, raw in enumerate(source, 1):
                if not raw.startswith(b'##'):
                    break
        fields = raw.rstrip(b'\r\n').decode().split('\t')
        expected_first = 'Id' if view == 'enhancer' else '00Annotation'
        if fields[0] != expected_first:
            bad.append(f'{view}: first heading')
        seen = set()
        for index, field in enumerate(fields[1:], 2):
            tokens = re.findall(r'(?<![A-Za-z0-9])CNhs\d+(?![A-Za-z0-9])', field)
            if len(tokens) != 1 or (view == 'enhancer' and field != tokens[0]):
                bad.append(f'{view}: malformed column {index}')
                continue
            key = tokens[0]
            if key in seen:
                bad.append(f'{view}: duplicate library {key}')
            seen.add(key)
            columns[(view, index)] = (key, field, n, hashlib.sha256(raw).hexdigest())
    edges_path = outdir / 'edges.jsonl'
    seen = set()
    with open(edges_path, 'rb') as source:
        for number, raw in enumerate(source, 1):
            edge = json.loads(raw)
            view, index, key = edge['view'], edge['column_index_1based'], edge['library_id']
            if (view, index) in seen:
                bad.append(f'duplicate output column {view}:{index}')
            seen.add((view, index))
            matrix = columns.get((view, index))
            mapping = maps.get(key)
            if not matrix or matrix[0] != key or not mapping:
                bad.append(f'edge {number}: key mismatch')
                continue
            if (edge['sample_name'], edge['mapping_line'], edge['mapping_byte_offset'], edge['mapping_line_sha256']) != mapping:
                bad.append(f'edge {number}: mapping line mismatch')
            if (edge['header_text'], edge['header_line'], edge['header_line_sha256']) != matrix[1:]:
                bad.append(f'edge {number}: matrix header mismatch')
            if edge['mapping_source_sha256'] != files['mapping']['frozen_sha256'] or edge['matrix_source_sha256'] != files[view]['frozen_sha256'] or edge['assembly'] != 'hg19':
                bad.append(f'edge {number}: provenance mismatch')
    if seen != set(columns):
        bad.append(f'column output coverage {len(seen)}/{len(columns)}')
    if digest_file(edges_path) != summary['edge_sha256']:
        bad.append('edge output digest mismatch')
    missing = {view: sorted(set(maps) - {v[0] for (w, _), v in columns.items() if w == view}) for view in ('enhancer', 'cage')}
    duplicate_names = {n: ids for n, ids in names.items() if len(ids) > 1}
    if missing != summary['unmapped_mapping_ids'] or duplicate_names != summary['duplicate_sample_names']:
        bad.append('exception ledger mismatch')
    result = {'status': 'PASS' if not bad else 'FAIL', 'source_sha256_checked': list(files),
              'mapping_rows': len(lines), 'matrix_columns': dict(collections.Counter(view for view, _ in columns)),
              'edge_rows': len(seen), 'unmapped_mapping_ids': missing,
              'duplicate_sample_names': duplicate_names, 'issues': bad[:100]}
    (outdir / 'independent-audit.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps(result, ensure_ascii=False))
    if bad:
        raise SystemExit(1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    main(args.out)
