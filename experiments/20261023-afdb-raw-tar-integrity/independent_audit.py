#!/usr/bin/env python3
import concurrent.futures,hashlib,json,time
from pathlib import Path
M=Path('/nas/nas1/shared/wzc-afdb-raw-tar-integrity-20261023/source-manifest-v1.json')
P=Path('/nas/nas1/shared/wzc-afdb-raw-tar-integrity-20261023/production-v1/shards/shard-00')
OUT=Path('/nas/nas1/shared/wzc-afdb-raw-tar-integrity-20261023/independent-audit-v1.json')
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def main():
 t=time.time();m=json.load(open(M));q=dict(m);decl=q.pop('manifest_sha256');assert hashlib.sha256(json.dumps(q,sort_keys=True,separators=(',',':')).encode()).hexdigest()==decl
 items=m['files'];receipts={}
 for rp in (P/'receipts').glob('*.json'):
  r=json.load(open(rp));assert r['source_tar'] not in receipts;receipts[r['source_tar']]=r
 assert set(receipts)=={x['source_tar'] for x in items} and len(items)==1520
 assert sum(x['size_bytes'] for x in items)==74236965376
 for x in items:
  r=receipts[x['source_tar']];assert r['state']=='COMPLETE' and r['eof'] and r['manifest_sha256']==decl
  assert r['declared_sha256']==x['declared_sha256'] and r['actual_sha256']==x['declared_sha256'] and r['sha_match']
  assert r['source_size_bytes']==x['size_bytes'] and r['source_mtime_ns']==x['mtime_ns']
  st=Path(x['source_tar']).stat();assert (st.st_size,st.st_mtime_ns)==(x['size_bytes'],x['mtime_ns'])
 # Eight size-stratified deterministic samples per NAS root, independently re-read and hashed.
 selected=[]
 for root in m['roots']:
  bucket=sorted((x for x in items if x['source_tar'].startswith(root)),key=lambda x:(x['size_bytes'],x['source_tar']))
  for i in range(8):selected.append(bucket[round(i*(len(bucket)-1)/7)])
 def check(x):
  actual=sha(x['source_tar']);return {'source_tar':x['source_tar'],'size_bytes':x['size_bytes'],'recomputed_sha256':actual,'declared_sha256':x['declared_sha256'],'match':actual==x['declared_sha256']==receipts[x['source_tar']]['actual_sha256']}
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:samples=list(pool.map(check,selected))
 assert all(x['match'] for x in samples)
 report={'schema':'afdb-raw-source-tar-sha256-independent-audit-v1','manifest_sha256':decl,'source_files_expected':1520,'source_files_receipted':len(receipts),'source_bytes_expected':74236965376,'source_bytes_receipted':sum(x['source_size_bytes'] for x in receipts.values()),'receipt_states':{'COMPLETE':len(receipts)},'receipt_sha_matches':sum(x['sha_match'] for x in receipts.values()),'source_stat_rechecks':len(items),'independent_sample_files':len(samples),'independent_sample_bytes':sum(x['size_bytes'] for x in selected),'independent_sample_matches':sum(x['match'] for x in samples),'sample_details':samples,'pass':True,'scope':'raw source.tar byte SHA256 vs download.json declaration; no tar-member parsing, structure decoding, restore-view or entity bridge','elapsed_seconds':round(time.time()-t,3)}
 OUT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
