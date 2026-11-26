#!/usr/bin/env python3
"""Bounded MatrixMarket prefix-throughput benchmark; emits no source-derived corpus."""
import argparse, concurrent.futures, gzip, json, os, resource, time
from pathlib import Path

ROOT = Path('/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1')

def read_prefix(item, row_limit):
    rel, expected_size, expected_sha, expected_nnz = item
    path = ROOT / rel
    st = path.stat()
    if st.st_size != expected_size:
        raise RuntimeError(f'source size changed: {rel}: {st.st_size} != {expected_size}')
    started = time.monotonic()
    seen = bad = 0
    minr = minc = None
    maxr = maxc = 0
    with gzip.open(path, 'rb') as f:
        banner = f.readline().rstrip(b'\r\n').decode('ascii', 'replace')
        parts = banner.lower().split()
        if len(parts) != 5 or parts[:3] != ['%%matrixmarket', 'matrix', 'coordinate']:
            raise RuntimeError(f'unsupported banner {rel}: {banner}')
        field = parts[3]
        line = f.readline()
        while line.startswith(b'%'):
            line = f.readline()
        dims = [int(x) for x in line.split()]
        if len(dims) != 3 or dims[2] != expected_nnz:
            raise RuntimeError(f'dimension/nnz mismatch in header: {rel} {dims}')
        nrows, ncols, _ = dims
        expected_width = 2 if field == 'pattern' else 3
        while seen < row_limit:
            raw = f.readline()
            if not raw:
                break
            if not raw.strip():
                continue
            seen += 1
            cols = raw.split()
            if len(cols) != expected_width:
                bad += 1
                continue
            try:
                r, c = int(cols[0]), int(cols[1])
                if r < 1 or r > nrows or c < 1 or c > ncols:
                    bad += 1
                minr = r if minr is None else min(minr, r)
                minc = c if minc is None else min(minc, c)
                maxr = max(maxr, r); maxc = max(maxc, c)
                if field != 'pattern':
                    float(cols[2])
            except Exception:
                bad += 1
        compressed_bytes_read = f.fileobj.tell()
    return {'path': rel, 'source_sha256_g0': expected_sha, 'source_size': expected_size,
            'declared_nnz': expected_nnz, 'sample_rows': seen, 'row_limit': row_limit,
            'bad_rows': bad, 'row_min': minr, 'row_max': maxr, 'col_min': minc,
            'col_max': maxc, 'compressed_bytes_read_estimate': compressed_bytes_read,
            'elapsed_seconds': round(time.monotonic()-started, 4), 'pass': seen == row_limit and bad == 0}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--manifest', required=True)
    ap.add_argument('--trial', type=int, choices=(2, 4), required=True)
    ap.add_argument('--rows-per-file', type=int, default=30_000_000)
    args = ap.parse_args()
    manifest = json.loads(Path(args.manifest).read_text())
    files = manifest[f'trial_{args.trial}']
    if len(files) != 4:
        raise RuntimeError('each trial must contain four distinct files')
    buckets = [files[i::args.trial] for i in range(args.trial)]
    started = time.monotonic()
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.trial) as pool:
        futures = [pool.submit(lambda_items, bucket, args.rows_per_file) for bucket in buckets]
        outputs = [f.result() for f in futures]
    elapsed = time.monotonic()-started
    rows = sum(r['sample_rows'] for worker in outputs for r in worker)
    errors = sum(r['bad_rows'] for worker in outputs for r in worker)
    all_rows = [r for worker in outputs for r in worker]
    report = {'schema':'expression-atlas-reader-benchmark-v1','trial':args.trial,
              'workers':args.trial,'rows_per_file_limit':args.rows_per_file,
              'files':len(all_rows),'rows_total':rows,'errors':errors,
              'compressed_bytes_read_estimate':sum(r['compressed_bytes_read_estimate'] for r in all_rows),
              'elapsed_seconds':round(elapsed,4),'rows_per_second':round(rows/max(elapsed,1e-6),2),
              'workers_detail':all_rows,'quality_pass':len(all_rows)==4 and rows==4*args.rows_per_file and errors==0,
              'resource_usage_self':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    out=Path(os.environ['RESOURCE_RUN_DIR'])/'reader-benchmark.json'
    out.write_text(json.dumps(report,indent=2)+'\n')
    metric={'at':time.time(),'completed':rows,'accepted':rows-errors,'rejected':errors,'failed':0,
            'throughput':report['rows_per_second'],'unit':'matrixmarket_prefix_records_per_second',
            'queue_remaining':0,'quality_gate':report['quality_pass']}
    (Path(os.environ['RESOURCE_RUN_DIR'])/'metrics.json').write_text(json.dumps(metric,indent=2)+'\n')
    print(json.dumps(report))
    if not report['quality_pass']:
        raise SystemExit(2)

def lambda_items(items, rows):
    return [read_prefix(item, rows) for item in items]

if __name__ == '__main__':
    main()
