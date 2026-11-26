#!/usr/bin/env python3
"""Read-only current-source and official-version gap ledger for four H5AD files."""
import datetime
import html
import json
import re
from pathlib import Path

import requests

ACCS = ('E-CURD-120', 'E-CURD-126', 'E-CURD-98', 'E-MTAB-9841')
BASE = 'https://ftp.ebi.ac.uk/pub/databases/microarray/data/atlas/sc_experiments'
ROOT = Path('/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1')
G1 = Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/expression-atlas-human-g1-final-v1/audit/independent-audit.json')
OUT = Path('/nas/nas1/shared/wzc-nucleic-source-validation-20261024/atlas-h5ad-same-version-gap-a2.json')


def main():
    old = json.loads(G1.read_text())['documented_source_truncation_checks']
    by_acc = {Path(x['source_path']).name.split('.project.h5ad')[0]: x for x in old}
    rows = []
    for acc in ACCS:
        name = acc + '.project.h5ad'
        raw = ROOT / 'raw/human-rna/expression-atlas-human/single_cell' / acc / name
        stage = ROOT / 'staging/expression-atlas-2026-09-16/objects/single_cell' / acc / name
        raw_s, stage_s = raw.stat(), stage.stat()
        official_dir = f'{BASE}/{acc}/'
        official_url = official_dir + name
        head = requests.head(official_url, timeout=30, allow_redirects=True)
        head.raise_for_status()
        listing = requests.get(official_dir, timeout=30)
        listing.raise_for_status()
        links = [html.unescape(x) for x in re.findall(r'href="([^"]+)"', listing.text)]
        relevant = [x for x in links if '.h5ad' in x.lower() or x.lower().endswith(('.md5', '.sha256', '.sha512'))]
        remote_size = int(head.headers['Content-Length'])
        prior = by_acc[acc]
        required = int(prior['stored_eof'])
        row = {'accession': acc, 'release_scope': 'Single Cell Expression Atlas sc_experiments snapshot 2026-09-16',
               'raw_path': str(raw), 'raw_bytes': raw_s.st_size,
               'raw_sha256_prior_full_read': prior['recomputed_source_sha256'],
               'raw_g1_error': prior['hdf5_error'], 'hdf5_stored_eof': required,
               'minimum_missing_bytes': required - raw_s.st_size,
               'staging_path': str(stage), 'staging_bytes': stage_s.st_size,
               'staging_same_inode': (raw_s.st_dev, raw_s.st_ino) == (stage_s.st_dev, stage_s.st_ino),
               'official_url': official_url, 'official_http_status': head.status_code,
               'official_content_length': remote_size, 'official_etag': head.headers.get('ETag'),
               'official_last_modified': head.headers.get('Last-Modified'),
               'official_directory_h5ad_and_digest_links': relevant,
               'official_file_shorter_than_hdf5_stored_eof': remote_size < required,
               'same_url_current_version_can_repair': remote_size >= required and remote_size > raw_s.st_size,
               'same_version_complete_copy_registered_in_scanned_project': False,
               'status': 'ERROR_truncated_source_no_verified_same_version_recovery'}
        rows.append(row)
    report = {'schema': 'atlas-h5ad-same-version-gap-v2',
              'checked_utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
              'rows': rows, 'status': 'ERROR_4_UNRECOVERED',
              'local_project_search_scope': 'NAS4 xdc-cpt-v1 raw/staging/processed/processing-v1/processing-v3/p_a1/p_a2 exact four filenames to depth 9: eight paths, raw and staging same inode per accession, no distinct copy',
              'additional_bounded_search': 'NAS1 shared and NAS7 AI4AI experiments/data to depth 5 no exact files; earlier owner-related NAS1/3/5/6/7/8 directory survey found no complete named copy; this is not exhaustive whole-cluster proof',
              'recovery_requirement': 'new EBI version or independent same-version complete copy with provenance/checksum; preserve NAS4 originals and rerun G0 then HDF5 G1 in a new attempt',
              'boundary': 'HEAD/listing and existing local full-hash G1 error establish unrecoverable current official URL and no verified local mirror; they do not prove no undiscovered private copy exists.'}
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({'out': str(OUT), 'status': report['status'],
                      'minimum_missing_bytes': {x['accession']: x['minimum_missing_bytes'] for x in rows}}))


if __name__ == '__main__':
    main()
