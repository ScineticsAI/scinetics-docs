#!/usr/bin/env python3
"""Read-only, streaming archive-to-extracted-file content audit."""
import argparse
import hashlib
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import tarfile
import time

ARCHIVE = Path('/nas/nas6/jiaxianyan/RSI-BioMatrix-data/pubchemqc/b3lyp-jcim2017/postgrest-docker-compose-b3lyp_gin_and_ginp_index-20200725-230753.4168985229d8981ed5ed6c48ea92071c.tar.xz')
EXTRACTED = Path('/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchemqc') / ARCHIVE.name.removesuffix('.tar.xz')
LEDGER = Path('/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/control-v1/members/67671e22fef4a65d19e135ea.jsonl')
EXPECTED_ARCHIVE_SHA = 'aee32e5d4915e4ae47e1a972d367460fe0dc1e61c49a5c693f3d63bbe8b002d5'
BLOCK = 8 * 1024 * 1024


def safe_path(name):
    p = PurePosixPath(name)
    if p.is_absolute() or '..' in p.parts or '\\' in name or '\x00' in name:
        raise ValueError(f'unsafe member {name!r}')
    return Path(*p.parts)


def main(outdir):
    outdir.mkdir(parents=True, exist_ok=False)
    src_stat = ARCHIVE.stat()
    ledger = {}
    for line in LEDGER.read_text().splitlines():
        item = json.loads(line)
        if item['path'] in ledger:
            raise ValueError('duplicate ledger path')
        ledger[item['path']] = item
    errors = []
    seen = set()
    totals = {'regular': 0, 'directories': 0, 'links': 0, 'other': 0, 'regular_bytes': 0}
    start = time.time()
    with (outdir / 'members.jsonl').open('w') as out:
        with lzma.LZMAFile(ARCHIVE, 'rb') as decoder:
            with tarfile.open(fileobj=decoder, mode='r|') as tar:
                for member in tar:
                    rel = safe_path(member.name)
                    if member.isdir():
                        totals['directories'] += 1
                        continue
                    if member.name in seen:
                        raise ValueError(f'duplicate archive member {member.name}')
                    seen.add(member.name)
                    if member.issym() or member.islnk():
                        totals['links'] += 1
                        errors.append(f'link requires explicit mapping: {member.name}')
                        continue
                    if not member.isfile():
                        totals['other'] += 1
                        errors.append(f'unsupported member: {member.name}')
                        continue
                    totals['regular'] += 1
                    totals['regular_bytes'] += member.size
                    destination = EXTRACTED / rel
                    ledger_key = 'pubchemqc/' + ARCHIVE.name.removesuffix('.tar.xz') + '/' + member.name
                    prior = ledger.get(ledger_key)
                    h_source = hashlib.sha256()
                    h_target = hashlib.sha256()
                    read_source = read_target = 0
                    mismatch = False
                    source = tar.extractfile(member)
                    if source is None:
                        raise ValueError(f'cannot open archive member {member.name}')
                    if not destination.is_file() or destination.is_symlink():
                        mismatch = True
                        errors.append(f'missing/nonregular destination: {destination}')
                        with source:
                            while source.read(BLOCK):
                                pass
                    else:
                        with source, destination.open('rb') as target:
                            while True:
                                left = source.read(BLOCK)
                                right = target.read(BLOCK)
                                if not left and not right:
                                    break
                                h_source.update(left)
                                h_target.update(right)
                                read_source += len(left)
                                read_target += len(right)
                                if left != right:
                                    mismatch = True
                    source_sha = h_source.hexdigest()
                    target_sha = h_target.hexdigest()
                    if read_source != member.size or read_target != member.size or source_sha != target_sha:
                        mismatch = True
                    if prior is None or prior.get('sha256') != source_sha or prior.get('signature', [None])[0] != member.size:
                        mismatch = True
                    if mismatch:
                        errors.append(f'content/ledger mismatch: {member.name}')
                    row = {'archive_path': str(ARCHIVE), 'archive_sha256': EXPECTED_ARCHIVE_SHA,
                           'tar_member': member.name, 'tar_member_type': 'regular', 'tar_bytes': member.size,
                           'tar_content_sha256': source_sha, 'output_path': str(destination),
                           'output_bytes_read': read_target, 'output_content_sha256': target_sha,
                           'legacy_ledger_path': ledger_key, 'legacy_ledger_sha256': None if prior is None else prior.get('sha256'),
                           'status': 'PASS' if not mismatch else 'FAIL'}
                    out.write(json.dumps(row, sort_keys=True) + '\n')
                    if totals['regular'] % 100 == 0:
                        out.flush()
                        print(json.dumps({'files': totals['regular'], 'bytes': totals['regular_bytes'], 'elapsed_seconds': round(time.time()-start, 1)}), flush=True)
            # tar ends before the decompressor necessarily reaches its XZ footer.
            while decoder.read(BLOCK):
                pass
    expected_ledger = set(ledger)
    actual_ledger = {'pubchemqc/' + ARCHIVE.name.removesuffix('.tar.xz') + '/' + name for name in seen}
    if actual_ledger != expected_ledger:
        errors.append(f'ledger path difference: archive_only={len(actual_ledger-expected_ledger)} ledger_only={len(expected_ledger-actual_ledger)}')
    actual_outputs = set()
    for root, dirs, files in os.walk(EXTRACTED, followlinks=False):
        for file in files:
            path = Path(root) / file
            actual_outputs.add(str(path.relative_to(EXTRACTED)))
            if path.is_symlink():
                errors.append(f'symlink output {path}')
    if actual_outputs != seen:
        errors.append(f'output path difference: output_only={len(actual_outputs-seen)} archive_only={len(seen-actual_outputs)}')
    end_stat = ARCHIVE.stat()
    if (src_stat.st_size, src_stat.st_mtime_ns, src_stat.st_ino) != (end_stat.st_size, end_stat.st_mtime_ns, end_stat.st_ino):
        errors.append('archive stat changed during audit')
    h = hashlib.sha256()
    with (outdir / 'members.jsonl').open('rb') as source:
        for block in iter(lambda: source.read(BLOCK), b''):
            h.update(block)
    receipt = {'status': 'PASS' if not errors else 'FAIL', 'archive_path': str(ARCHIVE),
               'archive_frozen_sha256': EXPECTED_ARCHIVE_SHA, 'xz_stream_eof': True,
               'member_counts': totals, 'ledger_rows': len(ledger), 'output_files': len(actual_outputs),
               'members_jsonl_sha256': h.hexdigest(), 'seconds': round(time.time()-start, 2),
               'errors': errors[:100]}
    (outdir / 'summary.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt), flush=True)
    if errors:
        raise SystemExit(1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    main(args.out)
