#!/usr/bin/env python3
"""Project source-declared FANTOM5 library IDs onto matrix header columns."""
import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path('/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/raw/fantom5-2019-12-20-human-hg19')
FILES = {
    'mapping': ('Enhancers/Human.sample_name2library_id.txt', '335d77fcb12fbfca516f799ec2cd8e92a49f2d39f333229e1b8a22beec378903'),
    'enhancer': ('Enhancers/human_permissive_enhancers_phase_1_and_2_expression_tpm_matrix.txt.gz', '085563c6dfa2288ade0fb42a64a133fcdaff63cecd21675eab7828c3399c4542'),
    'cage': ('CAGE_peaks/hg19.cage_peak_phase1and2combined_tpm.osc.txt.gz', 'b1f7577ca4337675f2f80d87a531ba26d6db068e63290b842019f6d4325e5ad6'),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def mapping_rows(limit=None):
    rows = []
    offset = 0
    with open(ROOT / FILES['mapping'][0], 'rb') as source:
        for n, raw in enumerate(source, 1):
            fields = raw.rstrip(b'\r\n').decode('utf-8').split('\t')
            if len(fields) != 2 or not fields[1].startswith('CNhs') or not fields[1][4:].isdigit():
                raise ValueError(f'invalid map line {n}')
            rows.append({'library_id': fields[1], 'sample_name': fields[0], 'mapping_line': n,
                         'mapping_byte_offset': offset, 'mapping_line_sha256': sha(raw)})
            offset += len(raw)
            if limit and n >= limit:
                break
    return rows


def header_rows(view, limit=None):
    path = ROOT / FILES[view][0]
    with gzip.open(path, 'rb') as source:
        for n, raw in enumerate(source, 1):
            if not raw.startswith(b'##'):
                break
    fields = raw.rstrip(b'\r\n').decode('utf-8').split('\t')
    if fields[0] != ('Id' if view == 'enhancer' else '00Annotation'):
        raise ValueError(f'wrong {view} header first field')
    rows = []
    for index, field in enumerate(fields[1:], 2):
        if view == 'enhancer':
            library = field
        else:
            bits = [part for part in field.split('.') if part.startswith('CNhs') and part[4:].isdigit()]
            if len(bits) != 1:
                raise ValueError(f'wrong CAGE library token: {field}')
            library = bits[0]
        if not library.startswith('CNhs') or not library[4:].isdigit():
            raise ValueError(f'invalid matrix library: {field}')
        rows.append({'library_id': library, 'view': view, 'column_index_1based': index,
                     'header_line': n, 'header_text': field, 'header_line_sha256': sha(raw)})
        if limit and len(rows) >= limit:
            break
    return rows


def write_jsonl(path, rows):
    h = hashlib.sha256()
    with open(path, 'wb') as out:
        for row in rows:
            raw = (json.dumps(row, sort_keys=True, ensure_ascii=False) + '\n').encode()
            out.write(raw)
            h.update(raw)
    return h.hexdigest()


def run(outdir, pilot):
    outdir.mkdir(parents=True, exist_ok=False)
    limit = 100 if pilot else None
    mappings = mapping_rows(limit)
    if len({r['library_id'] for r in mappings}) != len(mappings):
        raise ValueError('duplicate mapping library ID')
    names = collections.defaultdict(list)
    for row in mappings:
        names[row['sample_name']].append(row['library_id'])
    m = {r['library_id']: r for r in mappings}
    columns = {view: header_rows(view, limit) for view in ('enhancer', 'cage')}
    for view, rows in columns.items():
        if len({r['library_id'] for r in rows}) != len(rows):
            raise ValueError(f'duplicate {view} ID')
    if pilot:
        # The first 100 columns are independent of the first 100 map lines.
        # Inspect syntax only; full membership is checked in production.
        edges = []
        missing = {}
    else:
        missing = {view: sorted(set(m) - {c['library_id'] for c in rows}) for view, rows in columns.items()}
        edges = []
        for view, rows in columns.items():
            for c in rows:
                if c['library_id'] not in m:
                    raise ValueError(f'{view} column not in mapping: {c["library_id"]}')
                edges.append({'relation': 'declared_library_column_candidate', 'assembly': 'hg19',
                              'source_version': 'FANTOM5 human hg19 2019-12-20',
                              'mapping_source_path': str(ROOT / FILES['mapping'][0]),
                              'mapping_source_sha256': FILES['mapping'][1],
                              'matrix_source_path': str(ROOT / FILES[view][0]),
                              'matrix_source_sha256': FILES[view][1], **m[c['library_id']], **c})
    edge_sha = write_jsonl(outdir / 'edges.jsonl', edges)
    dup_names = {name: ids for name, ids in names.items() if len(ids) > 1}
    result = {'status': 'PASS', 'mode': 'pilot100' if pilot else 'full', 'assembly': 'hg19',
              'source_files': {key: {'path': str(ROOT / rel), 'frozen_sha256': digest} for key, (rel, digest) in FILES.items()},
              'mapping_rows': len(mappings), 'mapping_unique_ids': len(m), 'mapping_unique_names': len(names),
              'duplicate_sample_names': dup_names,
              'matrix_columns': {view: len(rows) for view, rows in columns.items()},
              'matrix_header_lines': {view: rows[0]['header_line'] for view, rows in columns.items()},
              'unmapped_mapping_ids': missing, 'edge_rows': len(edges), 'edge_sha256': edge_sha}
    (outdir / 'summary.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    print(json.dumps(run(args.out, args.pilot), ensure_ascii=False))
