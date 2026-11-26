#!/usr/bin/env python3
"""Match landed DeepSTARR files to frozen Zenodo record keys, sizes, MD5."""
import datetime as dt
import hashlib
import json
import pathlib

ROOT = pathlib.Path('/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/raw/deepstarr-zenodo-5502060')
OUT = pathlib.Path('/nas/nas1/shared/wzc-nucleic-source-validation-20261024/deepstarr-zenodo-upstream-audit-a1.json')


def main():
    upstream = json.loads((ROOT / 'zenodo-record-5502060.json').read_text())
    declared = {f['key']: f for f in upstream['files']}
    actual = {p.name for p in ROOT.iterdir() if p.is_file() and not p.name.startswith('.') and p.name not in ('download.log', 'zenodo-record-5502060.json')}
    rows = []
    for name, spec in sorted(declared.items()):
        path = ROOT / name
        md5 = hashlib.md5()
        before = path.stat()
        with path.open('rb') as src:
            for block in iter(lambda: src.read(4 * 1024 * 1024), b''):
                md5.update(block)
        after = path.stat()
        want = spec['checksum'].removeprefix('md5:')
        rows.append(dict(path=str(path), bytes=after.st_size, declared_bytes=spec['size'],
                         md5=md5.hexdigest(), declared_md5=want,
                         matches=(before.st_size == after.st_size == spec['size'] and before.st_mtime_ns == after.st_mtime_ns and md5.hexdigest() == want)))
    exit_code = (ROOT / '.download-exit-code').read_text().strip()
    result = dict(state='PASS' if all(x['matches'] for x in rows) and not (set(declared) ^ actual) and exit_code == '0' else 'FAIL',
                  observed_at=dt.datetime.now(dt.timezone.utc).isoformat(),
                  declared_files=len(declared), landed_science_or_model_files=len(actual),
                  missing_keys=sorted(set(declared) - actual), extra_keys=sorted(actual - set(declared)),
                  download_exit_code_content=exit_code, record_id=upstream.get('id'),
                  files=rows, boundary='8 Zenodo-declared files validated; metadata/log/helper files are excluded; no scientific label semantics accepted.')
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'files'}, sort_keys=True))
    if result['state'] != 'PASS':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
