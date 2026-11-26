#!/usr/bin/env python3
"""Independently align FANTOM5 G1 rows to raw matrix bytes and BED IDs."""
import argparse
import gzip
import hashlib
import json
import pathlib

BASE = pathlib.Path('/nas/nas1/shared/wzc-nucleic-source-validation-20261024')


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--kind', choices=['cage', 'enhancer'], required=True)
    args = ap.parse_args()
    out = BASE / ('fantom-' + args.kind + '-full-a1')
    summary = json.loads((out / 'summary.json').read_text())
    if summary['state'] != 'COMPLETE':
        raise ValueError('Production output not complete')
    bed_ids = set()
    with gzip.open(summary['bed_source'], 'rb') as f:
        for line in f:
            bed_ids.add(line.rstrip(b'\r\n').split(b'\t')[3])
    issues = {}
    row_count = 0
    matrix_offset = 0
    with gzip.open(summary['source_matrix'], 'rb') as raw, gzip.open(out / 'rows.jsonl.gz', 'rt') as derived:
        header_seen = False
        for line_number, line in enumerate(raw, 1):
            start = matrix_offset
            matrix_offset += len(line)
            if args.kind == 'cage' and line.startswith(b'##'):
                continue
            if not header_seen:
                header_seen = True
                continue
            ident = line.split(b'\t', 1)[0]
            if args.kind == 'cage' and ident.startswith((b'01STAT:', b'02STAT:')):
                continue
            output_line = derived.readline()
            if not output_line:
                issues['missing_output_row'] = issues.get('missing_output_row', 0) + 1
                continue
            rec = json.loads(output_line)
            row_count += 1
            if rec['source_offset'] != start or rec['source_line'] != line_number:
                issues['offset_or_line'] = issues.get('offset_or_line', 0) + 1
            if rec['raw_record_sha256'] != hashlib.sha256(line).hexdigest() or rec['native_id'].encode() != ident:
                issues['raw_row_or_id'] = issues.get('raw_row_or_id', 0) + 1
            if ident not in bed_ids:
                issues['missing_bed_id'] = issues.get('missing_bed_id', 0) + 1
        if derived.readline():
            issues['extra_output_rows'] = issues.get('extra_output_rows', 0) + 1
    if row_count != summary['matrix_data_rows'] or len(bed_ids) != summary['bed_ids'] or sha(out / 'rows.jsonl.gz') != summary['output_sha256']:
        issues['summary_or_sha'] = issues.get('summary_or_sha', 0) + 1
    result = dict(status='PASS' if not issues else 'FAIL', kind=args.kind,
                  source_rows=row_count, bed_ids=len(bed_ids), issues=issues,
                  boundary='All raw-row offsets, hashes, IDs and gzip EOF independently aligned; numeric values rely on production parser check, no sample biological semantics accepted.')
    (out / 'independent-audit.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps(result, sort_keys=True))
    if issues:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
