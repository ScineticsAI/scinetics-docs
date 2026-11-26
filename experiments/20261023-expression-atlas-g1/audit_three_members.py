#!/usr/bin/env python3
"""Independent three-way audit of the original gzip members used by finalizer."""
import concurrent.futures,hashlib,json,os,time,zlib
from pathlib import Path
BASE=Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1')
FILES=[BASE/'expression-atlas-human-g1-v1/native-ids.jsonl.gz',BASE/'expression-atlas-human-g1-parallel-v1/shard-00/native-ids.jsonl.gz',BASE/'expression-atlas-human-g1-parallel-v1/shard-01/native-ids.jsonl.gz']
SUMMARY=BASE/'expression-atlas-human-g1-final-v1/summary.json'
OUT=Path('/nas/nas1/shared/wzc-expression-atlas-g1-audit-20261023/three-member-audit.json')
def scan(p):
 h=hashlib.sha256();d=None;members=0;lines=raw_bytes=plain_bytes=0
 with open(p,'rb') as f:
  while True:
   b=f.read(8*1024*1024)
   if not b:break
   h.update(b);raw_bytes+=len(b);pending=b
   while pending:
    if d is None:d=zlib.decompressobj(31)
    plain=d.decompress(pending);plain_bytes+=len(plain);lines+=plain.count(b'\n')
    if d.eof:
     members+=1;pending=d.unused_data;d=None
    else:
     if d.unconsumed_tail:pending=d.unconsumed_tail
     else:pending=b''
 if d is not None and not d.eof:raise RuntimeError(f'incomplete gzip member at EOF: {p}')
 if members<1:raise RuntimeError(f'no gzip member: {p}')
 return {'path':str(p),'compressed_bytes':raw_bytes,'compressed_sha256':h.hexdigest(),'uncompressed_bytes':plain_bytes,'newline_rows':lines,'gzip_members':members,'all_members_crc_eof_pass':True}
def main():
 t=time.time();summary=json.load(open(SUMMARY));expected_rows=summary['native_id_rows'];expected_out=summary['outputs']['native-ids.jsonl.gz'];
 def run(p):return scan(p)
 with concurrent.futures.ThreadPoolExecutor(max_workers=int(os.environ.get('RESOURCE_CPU_CORES','3'))) as pool:results=list(pool.map(run,FILES))
 report={'schema':'expression-atlas-three-gzip-member-parallel-audit-v1','inputs':results,'compressed_bytes_sum':sum(x['compressed_bytes'] for x in results),'merged_output_compressed_bytes':expected_out['size_bytes'],'newline_rows_sum':sum(x['newline_rows'] for x in results),'expected_rows_from_final_summary':expected_rows,'output_sha_from_final_summary':expected_out['sha256'],'all_member_eof_crc_pass':all(x['all_members_crc_eof_pass'] for x in results),'pass':sum(x['newline_rows'] for x in results)==expected_rows and sum(x['compressed_bytes'] for x in results)==expected_out['size_bytes'] and all(x['all_members_crc_eof_pass'] for x in results),'elapsed_seconds':round(time.time()-t,3),'parallelism':'3 separate gzip input files; no byte-range splitting'}
 if report['pass']:OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(report,indent=2))
 if not report['pass']:raise SystemExit(2)
if __name__=='__main__':main()
