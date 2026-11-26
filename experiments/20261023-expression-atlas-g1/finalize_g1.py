#!/usr/bin/env python3
"""Merge the serial prefix and two sharded Expression Atlas receipts."""
import collections, gzip, hashlib, json, os, shutil, sqlite3, tempfile, time
from pathlib import Path

HASHDB = Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nas4-content-hash-v2/file-hashes.sqlite')
SERIAL = Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/expression-atlas-human-g1-v1')
SHARDS = Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/expression-atlas-human-g1-parallel-v1')
OUT = Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/expression-atlas-human-g1-final-v1')
PREFIX = 'raw/human-rna/expression-atlas-human/'
N, BYTES = 18354, 461222218544
HASHDB_SHA = '6ba2801471f9f07aa4e9ac7bbe771b6fb67a8e667b24bf6bf7d4556b168d239e'

def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()

def read_jsonl_gz(path):
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        for line in f:
            yield json.loads(line)

def gzip_writer(path):
    raw = open(path, 'wb')
    gz = gzip.GzipFile(filename='', mode='wb', fileobj=raw, compresslevel=6, mtime=0)
    return raw, gz

def write_jsonl(gz, row):
    gz.write((json.dumps(row, ensure_ascii=False, separators=(',', ':')) + '\n').encode())

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    local_db = Path(tempfile.gettempdir()) / f'expression-atlas-final-g0-{os.getpid()}.sqlite'
    shutil.copyfile(HASHDB, local_db)
    if sha(local_db) != HASHDB_SHA:
        raise RuntimeError('G0 SQLite SHA mismatch')
    conn = sqlite3.connect(f'file:{local_db}?mode=ro', uri=True)
    expected_rows = conn.execute('select path,size,mtime_ns,sha256,state from files where path like ? order by path', (PREFIX + '%',)).fetchall()
    conn.close()
    if len(expected_rows) != N or sum(r[1] for r in expected_rows) != BYTES or any(r[4] != 'ok' for r in expected_rows):
        raise RuntimeError('G0 source denominator/state mismatch')
    expected = {r[0]: r for r in expected_rows}

    sources = [(SERIAL / 'files.jsonl.gz', 'serial-prefix')]
    sources += [(SHARDS / f'shard-{i:02d}' / 'files.jsonl.gz', f'shard-{i:02d}') for i in range(2)]
    candidates = collections.defaultdict(list)
    input_rows = collections.Counter()
    for path, label in sources:
        for row in read_jsonl_gz(path):
            rel = row.get('source_path')
            if rel not in expected:
                raise RuntimeError(f'unknown source path from {label}: {rel}')
            g = expected[rel]
            if (row.get('source_sha256'), row.get('source_size'), row.get('source_mtime_ns')) != (g[3], g[1], g[2]):
                raise RuntimeError(f'G0 binding mismatch from {label}: {rel}')
            candidates[rel].append((label, row))
            input_rows[label] += 1
    if set(candidates) != set(expected):
        missing = sorted(set(expected) - set(candidates))[:10]
        raise RuntimeError(f'file path coverage mismatch, missing={missing}, seen={len(candidates)}')

    chosen, replacements = {}, []
    for rel, versions in candidates.items():
        if len(versions) == 1:
            chosen[rel] = versions[0][1]
            continue
        if len(versions) != 2:
            raise RuntimeError(f'unexpected duplicate receipt count {len(versions)}: {rel}')
        serial = [x for x in versions if x[0] == 'serial-prefix']
        shard = [x for x in versions if x[0].startswith('shard-')]
        if len(serial) != 1 or len(shard) != 1 or serial[0][1].get('parser_state') != 'ERROR' or shard[0][1].get('parser_state') != 'COMPLETE':
            raise RuntimeError(f'duplicate is not an old-error/new-complete repair: {rel}')
        chosen[rel] = shard[0][1]
        replacements.append({'source_path': rel, 'replaced_state': 'ERROR', 'selected_state': 'COMPLETE', 'from': shard[0][0]})
    if len(replacements) != 5:
        raise RuntimeError(f'expected exactly 5 repaired serial errors, got {len(replacements)}')

    states = collections.Counter(r['parser_state'] for r in chosen.values())
    if states != {'COMPLETE': 18350, 'ERROR': 4}:
        raise RuntimeError(f'unexpected final parse states {dict(states)}')
    matrix_rows = [r for r in chosen.values() if r.get('parser_format') == 'matrix_market']
    matrix_bad = [r['source_path'] for r in matrix_rows if r.get('parser_state') != 'COMPLETE' or r.get('complete_eof') is not True or r.get('nnz_match') is not True or r.get('entries_read') != r.get('declared_nnz') or any(r.get(k, 0) for k in ('bad_width_rows', 'bad_coordinate_rows', 'bad_value_rows'))]
    if matrix_bad:
        raise RuntimeError(f'MatrixMarket EOF/nnz validation failed on {len(matrix_bad)} files: {matrix_bad[:5]}')

    files_out = OUT / 'files.jsonl.gz'
    raw, gz = gzip_writer(files_out)
    for rel in sorted(chosen):
        write_jsonl(gz, chosen[rel])
    gz.close(); raw.close()

    replacements_set = {x['source_path'] for x in replacements}
    ids_out = OUT / 'native-ids.jsonl.gz'
    id_inputs = [(SERIAL / 'native-ids.jsonl.gz', 'serial-prefix'), (SHARDS / 'shard-00' / 'native-ids.jsonl.gz', 'shard-00'), (SHARDS / 'shard-01' / 'native-ids.jsonl.gz', 'shard-01')]
    # Five repaired serial rows were parser errors and emitted zero IDs. Directly
    # concatenate their gzip members to preserve all ID records without parsing
    # and re-serializing hundreds of millions of lines.
    for rel in replacements_set:
        old = next(row for label, row in candidates[rel] if label == 'serial-prefix')
        if old.get('native_id_rows', 0) != 0:
            raise RuntimeError(f'cannot concatenate ID streams: replaced serial error emitted IDs: {rel}')
    id_total = sum(r.get('native_id_rows', 0) for r in chosen.values())
    shard_totals = [int(json.loads((SHARDS / f'shard-{i:02d}' / 'checkpoint.json').read_text())['ids_rows']) for i in range(2)]
    serial_total = int(json.loads((SERIAL / 'checkpoint.json').read_text())['ids_rows'])
    if id_total != serial_total + sum(shard_totals):
        raise RuntimeError(f'native ID row total differs from checkpoints: chosen={id_total}, checkpoint_sum={serial_total + sum(shard_totals)}')
    with open(ids_out, 'wb') as dst:
        for path, _ in id_inputs:
            with open(path, 'rb') as src:
                shutil.copyfileobj(src, dst, length=8 * 1024 * 1024)
    # Gzip supports concatenated members; consume the full output to verify CRC/EOF.
    with gzip.open(ids_out, 'rb') as f:
        for _ in iter(lambda: f.read(64 * 1024 * 1024), b''):
            pass

    source_byte_sum = sum(r['source_size'] for r in chosen.values())
    if len(chosen) != N or source_byte_sum != BYTES:
        raise RuntimeError('finalized raw file/path/byte denominator mismatch')
    output_info = {}
    for p in (files_out, ids_out):
        output_info[p.name] = {'path': str(p), 'size_bytes': p.stat().st_size, 'sha256': sha(p)}
    summary = {
        'schema': 'expression-atlas-human-g1-final-v1',
        'created_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'g0_hash_index_sha256': HASHDB_SHA,
        'manifest_sha256': '3fc3a21fb7ef0b57d4194bbde416f41591b68a1b1f8870dff66e4a883161fb4a',
        'source_file_count_expected': N,
        'source_file_count_processed': len(chosen),
        'source_bytes_expected': BYTES,
        'source_bytes_processed': source_byte_sum,
        'input_file_rows': dict(input_rows),
        'duplicate_paths_repaired': len(replacements),
        'duplicate_path_repairs': replacements,
        'source_states': dict(states),
        'complete_source_files': states['COMPLETE'],
        'source_files_with_internal_hdf5_truncation': states['ERROR'],
        'matrix_market_file_count': len(matrix_rows),
        'matrix_market_eof_nnz_pass': len(matrix_rows) - len(matrix_bad),
        'matrix_market_failures': matrix_bad,
        'native_id_rows': id_total,
        'native_id_source_path_counts_match': True,
        'coverage_pass': len(chosen) == N and source_byte_sum == BYTES and set(chosen) == set(expected),
        'clean_parse_pass': states == {'COMPLETE': N} and not matrix_bad,
        'interpretation': 'Coverage/receipt aggregation passed, but four G0-bound H5AD source files are internally truncated (physical EOF below HDF5 stored_eof); these remain ERROR and are not successful parses.',
        'outputs': output_info,
    }
    (OUT / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
    (OUT / 'repair-receipt.json').write_text(json.dumps({'replaced_serial_error_paths': replacements, 'source_error_paths': [r['source_path'] for r in chosen.values() if r.get('parser_state') == 'ERROR']}, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(summary, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
