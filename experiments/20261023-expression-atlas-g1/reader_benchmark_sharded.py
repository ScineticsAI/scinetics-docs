#!/usr/bin/env python3
"""Two-node, eight-process fixed-prefix benchmark honoring resource shard env."""
import concurrent.futures, json, os, sys, time
from pathlib import Path
import reader_benchmark as rb

def main():
    manifest=json.loads(Path(sys.argv[1]).read_text())
    files=manifest['trial_8']
    shard=int(os.environ['RESOURCE_SHARD_INDEX']);shards=int(os.environ['RESOURCE_SHARD_COUNT'])
    if shards!=2 or len(files)!=8:raise RuntimeError('expected exactly two shards over eight fixed files')
    assigned=files[shard*4:(shard+1)*4]
    workers=int(os.environ.get('RESOURCE_CPU_CORES','4'))
    limit=int(sys.argv[2]) if len(sys.argv)>2 else 30_000_000
    started=time.monotonic()
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:
        result=list(pool.map(lambda_items,[(x,limit) for x in assigned]))
    elapsed=time.monotonic()-started
    rows=[x for group in result for x in group]
    total=sum(x['sample_rows'] for x in rows);bad=sum(x['bad_rows'] for x in rows)
    report={'schema':'expression-atlas-reader-benchmark-8cpu-v1','shard_index':shard,'shard_count':shards,'workers':workers,
        'rows_per_file_limit':limit,'files':len(rows),'rows_total':total,'bad_rows':bad,
        'compressed_bytes_read_estimate':sum(x['compressed_bytes_read_estimate'] for x in rows),
        'elapsed_seconds':round(elapsed,4),'rows_per_second':round(total/max(elapsed,1e-6),2),
        'workers_detail':rows,'quality_pass':len(rows)==4 and total==4*limit and bad==0,
        'source_manifest_file_count':len(files),'workload_sha256':manifest['source_manifest_sha256']}
    out=Path(os.environ['RESOURCE_RUN_DIR'])/'reader-benchmark-8cpu.json';out.write_text(json.dumps(report,indent=2)+'\n')
    metrics={'at':time.time(),'completed':total,'accepted':total-bad,'rejected':bad,'failed':0,'throughput':report['rows_per_second'],
        'unit':'matrixmarket_prefix_records_per_second','queue_remaining':0,'quality_gate':report['quality_pass']}
    (Path(os.environ['RESOURCE_RUN_DIR'])/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
    print(json.dumps(report))
    if not report['quality_pass']:raise SystemExit(2)

def lambda_items(payload):
    item,limit=payload
    return [rb.read_prefix(item,limit)]

if __name__=='__main__':main()
