#!/usr/bin/env python3
"""Copy one immutable H release into the new NAS through four disjoint rsync lists."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import time

source = Path('/mnt/h100t-30t/datasets/scinetics-tokens/l4-stage1-10b-p2')
base = Path('/root/nfsdata/teams/scinetics/datasets/l4')
stage = base / '.incoming-l4-stage1-10b-p2-20261120'
final = base / 'l4-stage1-10b-p2'
assert source.is_dir() and Path('/root/nfsdata').is_mount()
assert (source / 'delivery-10b-p2/manifest.json').is_file()
if final.exists():
    raise RuntimeError('final backup already exists')
base.mkdir(mode=0o750, parents=True, exist_ok=True)
stage.mkdir(mode=0o700, exist_ok=True)

files = []
for root, directories, names in os.walk(source):
    directories.sort()
    for name in sorted(names):
        path = Path(root) / name
        relative = path.relative_to(source)
        if '\n' in str(relative):
            raise RuntimeError('newline in filename')
        files.append((relative, path.lstat().st_size))
lanes = [([], 0) for _ in range(4)]
for relative, size in sorted(files, key=lambda item: -item[1]):
    lane = min(range(4), key=lambda index: lanes[index][1])
    lanes[lane][0].append(relative)
    lanes[lane] = (lanes[lane][0], lanes[lane][1] + size)


def copy(index):
    names, bytes_planned = lanes[index]
    command = ['rsync', '-rlt', '--whole-file', '--fsync', '--partial',
               '--files-from=-', str(source) + '/', str(stage) + '/']
    begin = time.time()
    result = subprocess.run(command, input=''.join(f'{name}\n' for name in names),
                            capture_output=True, text=True, timeout=600)
    return {'lane': index, 'files': len(names), 'bytes_planned': bytes_planned,
            'seconds': time.time()-begin, 'returncode': result.returncode,
            'stderr': result.stderr[-500:]}

started = time.time()
with ThreadPoolExecutor(max_workers=4) as pool:
    results = list(pool.map(copy, range(4)))
if any(result['returncode'] for result in results):
    raise RuntimeError(json.dumps(results))
manifest = json.loads((stage / 'delivery-10b-p2/manifest.json').read_text())
assert isinstance(manifest, dict)
assert (stage / 'export-10b-p2').is_dir()
assert source.stat().st_mtime < started - 3600
stage.rename(final)
print(json.dumps({'source': str(source), 'target': str(final),
                  'source_file_count': len(files), 'source_logical_bytes': sum(size for _,size in files),
                  'seconds': time.time()-started, 'lanes': results, 'manifest_readable': True,
                  'published_at': time.time()}), flush=True)
