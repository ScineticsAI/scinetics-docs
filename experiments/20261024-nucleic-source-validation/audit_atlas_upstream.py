#!/usr/bin/env python3
"""Read-only upstream preflight for four truncated Atlas H5AD originals."""
import hashlib
import json
import time
from pathlib import Path

import requests

ACCESSIONS = ('E-CURD-120', 'E-CURD-126', 'E-CURD-98', 'E-MTAB-9841')
BASE = 'https://ftp.ebi.ac.uk/pub/databases/microarray/data/atlas/sc_experiments'
RAW = Path('/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/raw/human-rna/expression-atlas-human/single_cell')
OUT = Path('/nas/nas1/shared/wzc-nucleic-source-validation-20261024/atlas-h5ad-upstream-preflight-a1.json')


def main():
    rows = []
    for accession in ACCESSIONS:
        url = f'{BASE}/{accession}/{accession}.project.h5ad'
        local = RAW / accession / f'{accession}.project.h5ad'
        head = requests.head(url, allow_redirects=True, timeout=30)
        head.raise_for_status()
        remote_size = int(head.headers['Content-Length'])
        local_size = local.stat().st_size
        start = remote_size - 64
        response = requests.get(url, headers={'Range': f'bytes={start}-{remote_size-1}'}, stream=True, timeout=30)
        response.raise_for_status()
        with response:
            remote_tail = next(response.iter_content(64), b'')
        with local.open('rb') as handle:
            handle.seek(-64, 2)
            local_tail = handle.read(64)
        rows.append({
            'accession': accession, 'url': url, 'upstream_status': head.status_code,
            'upstream_size': remote_size, 'upstream_etag': head.headers.get('ETag'),
            'upstream_last_modified': head.headers.get('Last-Modified'),
            'upstream_range_status': response.status_code,
            'upstream_range_content_range': response.headers.get('Content-Range'),
            'local_path': str(local), 'local_size': local_size,
            'tail64_equal': remote_tail == local_tail,
            'upstream_tail64_sha256': hashlib.sha256(remote_tail).hexdigest(),
            'local_tail64_sha256': hashlib.sha256(local_tail).hexdigest(),
            'repairable_by_same_url': remote_size > local_size,
        })
    result = {'schema': 'atlas-h5ad-upstream-preflight-v1',
              'checked_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
              'rows': rows, 'same_url_download_authorized_by_preflight': all(x['repairable_by_same_url'] for x in rows),
              'boundary': 'HTTP metadata and 64-byte range equality do not prove whole-file equality or a valid HDF5; same-sized upstream cannot repair missing EOF.'}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'out': str(OUT), 'same_url_download_authorized_by_preflight': result['same_url_download_authorized_by_preflight'], 'rows': len(rows)}))


if __name__ == '__main__':
    main()
