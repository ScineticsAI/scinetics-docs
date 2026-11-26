#!/usr/bin/env python3
"""Compare four Atlas staging objects to G0 raw objects by device/inode."""
import json
import os
import pathlib
import time

ROOT = pathlib.Path('/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1')
RAW = ROOT / 'raw/human-rna/expression-atlas-human/single_cell'
STAGING = ROOT / 'staging/expression-atlas-2026-09-16/objects/single_cell'
OUT = pathlib.Path('/nas/nas1/shared/wzc-nucleic-source-validation-20261024/atlas-h5ad-staging-identity-a1.json')
ACCESSIONS = ('E-CURD-120','E-CURD-126','E-CURD-98','E-MTAB-9841')


def main():
    rows = []
    for accession in ACCESSIONS:
        name = accession + '.project.h5ad'
        raw = RAW / accession / name
        staged = STAGING / accession / name
        raw_stat, staged_stat = os.stat(raw), os.stat(staged)
        rows.append({'accession': accession, 'raw_path': str(raw), 'staging_path': str(staged),
                     'raw_size': raw_stat.st_size, 'staging_size': staged_stat.st_size,
                     'raw_device': raw_stat.st_dev, 'staging_device': staged_stat.st_dev,
                     'raw_inode': raw_stat.st_ino, 'staging_inode': staged_stat.st_ino,
                     'raw_link_count': raw_stat.st_nlink, 'staging_link_count': staged_stat.st_nlink,
                     'same_physical_inode': (raw_stat.st_dev,raw_stat.st_ino)==(staged_stat.st_dev,staged_stat.st_ino)})
    result = {'schema':'atlas-h5ad-staging-identity-v1',
              'checked_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
              'rows':rows,'all_same_physical_inode':all(x['same_physical_inode'] for x in rows),
              'boundary':'Same device/inode proves staging and raw are hardlinks, not independent recovery copies. Existing G0 SHA belongs to this same inode.'}
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'out':str(OUT),'all_same_physical_inode':result['all_same_physical_inode']}))


if __name__=='__main__':main()
