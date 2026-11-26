#!/usr/bin/env python3
"""Freeze pending G0 files after a serial checkpoint and assign byte-balanced shards."""
import gzip, hashlib, json, os, shutil, sqlite3, sys, time
from collections import Counter
from pathlib import Path

ROOT=Path('/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1')
HASHDB=Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nas4-content-hash-v2/file-hashes.sqlite')
OUT=Path(sys.argv[1]); COUNT=int(sys.argv[2]); PREFIX='raw/human-rna/expression-atlas-human/'
SERIAL=Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/expression-atlas-human-g1-v1')

def canonical_sha(d):return hashlib.sha256(json.dumps(d,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def main():
    ck=json.loads((SERIAL/'checkpoint.json').read_text())
    rows=[]
    local_db=Path('/tmp')/f'expression-atlas-shard-manifest-{os.getpid()}.sqlite'
    shutil.copyfile(HASHDB,local_db)
    if hashlib.sha256(local_db.read_bytes()).hexdigest()!='6ba2801471f9f07aa4e9ac7bbe771b6fb67a8e667b24bf6bf7d4556b168d239e':raise RuntimeError('copied G0 hash DB SHA mismatch')
    c=sqlite3.connect(str(local_db))
    for row in c.execute('SELECT path,size,mtime_ns,sha256,state FROM files WHERE path LIKE ? ORDER BY path',(PREFIX+'%',)):
        rows.append({'path':row[0],'size':int(row[1]),'mtime_ns':int(row[2]),'sha256':row[3],'g0_state':row[4]})
    c.close()
    if len(rows)!=18354 or sum(x['size'] for x in rows)!=461222218544 or any(x['g0_state']!='ok' or not x['sha256'] for x in rows):raise RuntimeError('G0 denominator/hash mismatch')
    prior=[]
    with gzip.open(SERIAL/'files.jsonl.gz','rt') as f:
        for line in f:prior.append(json.loads(line))
    ckpaths={x['source_path'] for x in prior}
    if len(prior)!=ck['completed_files'] or len(ckpaths)!=ck['completed_files'] or sum(int(x['source_size']) for x in prior)!=ck['completed_bytes']:raise RuntimeError('serial files/checkpoint mismatch')
    errors=[x for x in prior if x.get('parser_state') not in ('COMPLETE','NEEDS_REVIEW')]
    bypath={x['path']:x for x in rows}
    retry={x['source_path'] for x in errors}
    pending=[x for x in rows if x['path'] not in ckpaths or x['path'] in retry]
    shards={str(i):[] for i in range(COUNT)}; totals=[0]*COUNT
    for x in sorted(pending,key=lambda v:(-v['size'],v['path'])):
        target=min(range(COUNT),key=lambda i:(totals[i],i))
        shards[str(target)].append(x);totals[target]+=x['size']
    body={'schema':'expression-atlas-shards-v1','created_epoch':time.time(),'source_prefix':PREFIX,'g0_file_count':len(rows),'g0_source_bytes':sum(x['size'] for x in rows),
          'serial_prefix_checkpoint':ck,'serial_prefix_file_count':len(prior),'serial_prefix_error_paths':sorted(retry),'pending_file_count':len(pending),'pending_source_bytes':sum(x['size'] for x in pending),
          'shard_count':COUNT,'assignment':'deterministic largest-file-first greedy by G0 source bytes; errors from serial prefix retried',
          'shard_bytes':{str(i):totals[i] for i in range(COUNT)},'shard_file_counts':{str(i):len(shards[str(i)]) for i in range(COUNT)},'shards':shards}
    body['manifest_sha256']=canonical_sha(body)
    OUT.parent.mkdir(parents=True,exist_ok=True);tmp=OUT.with_suffix('.tmp');tmp.write_text(json.dumps(body,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n');tmp.replace(OUT)
    print(json.dumps({'manifest':str(OUT),'manifest_sha256':body['manifest_sha256'],'serial_prefix_files':len(prior),'prefix_errors':len(retry),'pending_files':len(pending),'pending_bytes':sum(x['size'] for x in pending),'shard_counts':body['shard_file_counts'],'shard_bytes':body['shard_bytes']},ensure_ascii=False))

if __name__=='__main__':main()
