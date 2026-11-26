#!/usr/bin/env python3
"""Read FANTOM5 expression matrices and link exact source IDs to BED regions."""
import argparse
import collections
import datetime as dt
import gzip
import hashlib
import json
import math
import pathlib
import sqlite3

ROOT = pathlib.Path('/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1')
G0 = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nas4-content-hash-v2/file-hashes.sqlite')
BASE = ROOT / 'raw/fantom5-2019-12-20-human-hg19'
FILES = {
    'cage': ('CAGE_peaks/hg19.cage_peak_phase1and2combined_coord.bed.gz',
             'CAGE_peaks/hg19.cage_peak_phase1and2combined_tpm.osc.txt.gz'),
    'enhancer': ('Enhancers/human_permissive_enhancers_phase_1_and_2.bed.gz',
                 'Enhancers/human_permissive_enhancers_phase_1_and_2_expression_tpm_matrix.txt.gz'),
}


def g0_sha(path):
    db = sqlite3.connect(f'file:{G0}?mode=ro&immutable=1', uri=True)
    rel = str(path.relative_to(ROOT))
    row = db.execute('SELECT size,sha256,state FROM files WHERE path=?', (rel,)).fetchone()
    if not row or row[2] != 'ok' or path.stat().st_size != row[0]:
        raise ValueError(f'G0/source stat mismatch: {path}')
    return row[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--kind', choices=FILES, required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--limit', type=int, default=0)
    args = ap.parse_args()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    bed = BASE / FILES[args.kind][0]
    matrix = BASE / FILES[args.kind][1]
    bed_sha = g0_sha(bed)
    matrix_sha = g0_sha(matrix)
    bed_ids = {}
    offset = 0
    duplicate_bed = 0
    with gzip.open(bed, 'rb') as f:
        for line in f:
            fields = line.rstrip(b'\r\n').split(b'\t')
            ident = fields[3].decode()
            if ident in bed_ids:
                duplicate_bed += 1
            bed_ids[ident] = dict(bed_line=len(bed_ids) + 1,
                                  bed_source_record_id=f'source-record:{bed_sha}:{offset}')
            offset += len(line)
    bed_count = len(bed_ids)
    seen = set()
    issues = collections.Counter()
    rows = data_columns = nonzero = 0
    offset = 0
    header_sha = None
    with gzip.open(matrix, 'rb') as f, gzip.open(out / 'rows.jsonl.gz', 'wt', compresslevel=6) as dest:
        for source_line, line in enumerate(f, 1):
            start = offset
            offset += len(line)
            if args.kind == 'cage' and line.startswith(b'##'):
                continue
            fields = line.rstrip(b'\r\n').split(b'\t')
            if data_columns == 0:
                data_columns = len(fields) - 1
                header_sha = hashlib.sha256(line).hexdigest()
                continue
            ident = fields[0].decode('utf-8', 'replace')
            if args.kind == 'cage' and ident.startswith(('01STAT:', '02STAT:')):
                continue
            rows += 1
            if len(fields) != data_columns + 1:
                issues['width_mismatch'] += 1
            if ident in seen:
                issues['duplicate_matrix_id'] += 1
            seen.add(ident)
            region = bed_ids.get(ident)
            if region is None:
                issues['matrix_id_not_in_bed'] += 1
            local_nonzero = 0
            invalid = 0
            for raw in fields[1:]:
                if raw == b'0':
                    continue
                try:
                    value = float(raw)
                    if not math.isfinite(value) or value < 0:
                        invalid += 1
                    elif value != 0:
                        local_nonzero += 1
                except ValueError:
                    invalid += 1
            if invalid:
                issues['rows_with_invalid_value'] += 1
                issues['invalid_values'] += invalid
            nonzero += local_nonzero
            record = dict(kind=args.kind, source_path=str(matrix), source_sha256=matrix_sha,
                          source_record_id=f'source-record:{matrix_sha}:{start}',
                          source_line=source_line, source_offset=start,
                          raw_record_sha256=hashlib.sha256(line).hexdigest(),
                          native_id=ident, data_columns=data_columns,
                          nonzero_values=local_nonzero, invalid_values=invalid,
                          bed_source_record_id=region['bed_source_record_id'] if region else None,
                          bed_line=region['bed_line'] if region else None,
                          relation='same_native_region_id_candidate' if region else None)
            dest.write(json.dumps(record, sort_keys=True) + '\n')
            if args.limit and rows >= args.limit:
                break
    missing_bed = None if args.limit else len(bed_ids.keys() - seen)
    if not args.limit:
        issues['bed_id_not_in_matrix'] = missing_bed
    summary = dict(state='PILOT' if args.limit else 'COMPLETE', kind=args.kind,
                   observed_at=dt.datetime.now(dt.timezone.utc).isoformat(),
                   source_matrix=str(matrix), matrix_g0_sha256=matrix_sha,
                   bed_source=str(bed), bed_g0_sha256=bed_sha,
                   bed_ids=bed_count, duplicate_bed_ids=duplicate_bed,
                   matrix_data_rows=rows, matrix_data_columns=data_columns,
                   matrix_header_sha256=header_sha, matrix_nonzero_values=nonzero,
                   issues=dict(issues), output_sha256=hashlib.sha256((out / 'rows.jsonl.gz').read_bytes()).hexdigest(),
                   boundary='Gzip, column/value and native-ID join only; sample semantics and cross-assembly gene links not accepted.')
    if not args.limit and (duplicate_bed or any(issues.values())):
        summary['state'] = 'REVIEW_REQUIRED'
    (out / 'summary.json').write_text(json.dumps(summary, indent=2, sort_keys=True) + '\n')
    print(json.dumps(summary, sort_keys=True))


if __name__ == '__main__':
    main()
