#!/usr/bin/env python3
"""Independent coverage, summary-counter and 128-file mmCIF reparse finalizer."""
import collections,gzip,hashlib,json,os,time
from pathlib import Path
import gemmi
BASE=Path('/nas/nas7/AI4AI/experiments/20261023_wwpdb_nonllm_v1')
ROOT=Path('/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/wwpdb')
FULL=BASE/'ref-accessions-full-v1'
RUN=Path(os.environ['RESOURCE_RUN_DIR'])
INVENTORY_SHA='cc35e405f5135b331f1b22a74805950c4fa3e301d918ca636b5b1dcceb235e94'
MANIFEST_SHA='997ebd97f1fccbad3cb5e69eb4224b627baf635a7367117852b954497ab7412c'
SUMMARY_SHA='754ca4f733eadc1d0a39ca6ac886461a30d461b0b46d7287213d54711f09f18e'
SAMPLE_SEED='20261023-wwpdb-independent-finalizer-v1'
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def semantic(v):
 if v in (None,'','.','?'):return None
 try:return gemmi.cif.as_string(v)
 except Exception:return str(v)
def getcat(block,name):
 t=block.find_mmcif_category(name+'.');tags=list(t.tags);result=[]
 for row in t:result.append({tag[len(name)+1:]:semantic(row[i]) for i,tag in enumerate(tags)})
 return result
def reparse(ir):
 path=ROOT/ir['path']
 doc=gemmi.cif.read_file(str(path));block=doc.sole_block() if len(doc)==1 else doc[0]
 refs=getcat(block,'_struct_ref');seqs=getcat(block,'_struct_ref_seq');diffs=getcat(block,'_struct_ref_seq_dif')
 eids={r[0] for r in block.find(['_entity.id'])};refids=[r.get('id') for r in refs if r.get('id') is not None]
 byid=collections.defaultdict(list)
 for r in refs:byid[r.get('id')].append(r)
 joins=[]
 for s in seqs:joins.append({'sequence_ref':s,'ref_match_count':len(byid.get(s.get('ref_id'),[])),'struct_refs':byid.get(s.get('ref_id'),[])})
 return {'source_file':ir['path'],'source_expected_size':ir['size'],'pdb_id':semantic(block.find_value('_entry.id')) or block.name,'entity_ids':sorted(eids),'struct_ref':refs,'struct_ref_seq':seqs,'struct_ref_seq_dif':diffs,'ref_sequence_joins':joins,'status':'complete'}
def count_record(rec,c,dbs):
 refs=rec.get('struct_ref',[]);seqs=rec.get('struct_ref_seq',[]);diffs=rec.get('struct_ref_seq_dif',[]);eids=set(rec.get('entity_ids',[]))
 if rec.get('status')!='complete':c['parse_failed']+=1;return
 refids=[r.get('id') for r in refs if r.get('id') is not None];byid=collections.defaultdict(list)
 for r in refs:byid[r.get('id')].append(r)
 c['struct_ref_rows']+=len(refs);c['struct_ref_seq_dif_rows']+=len(diffs);c['files_with_any_ref']+=int(bool(refs or seqs));c['files_without_ref']+=int(not(refs or seqs));c['duplicate_ref_ids']+=sum(n>1 for n in collections.Counter(refids).values())
 for r in refs:dbs[r.get('db_name') or '<missing>']+=1
 for s in seqs:
  matched=byid.get(s.get('ref_id'),[]);c['ref_seq_rows']+=1;c['orphan_ref_id']+=int(not matched)
  for r in matched:
   eid=r.get('entity_id');c['ref_entity_missing']+=int(eid is not None and eid not in eids)
   a1=r.get('pdbx_db_accession');a2=s.get('pdbx_db_accession');c['accession_value_conflict']+=int(bool(a1 and a2 and a1!=a2))
   c['missing_chain_field']+=int(s.get('pdbx_strand_id') is None)
   try:
    beg=int(s.get('seq_align_beg'));end=int(s.get('seq_align_end'));c['bad_seq_interval']+=int(beg<1 or end<beg)
   except Exception:c['missing_or_invalid_seq_interval']+=1
def main():
 t=time.time();invpath=BASE/'input-inventory.jsonl';mpath=FULL/'manifest.jsonl';sp=FULL/'summary.json';op=FULL/'references.jsonl'
 if sha(invpath)!=INVENTORY_SHA or sha(mpath)!=MANIFEST_SHA or sha(sp)!=SUMMARY_SHA:raise RuntimeError('input/manifest/summary SHA mismatch')
 inventory=[json.loads(l) for l in invpath.open()];manifest=[json.loads(l) for l in mpath.open()];summary=json.loads(sp.read_text())
 if len(inventory)!=259351 or len(manifest)!=259351 or summary['output_files']!=259351:raise RuntimeError('file denominator mismatch')
 if manifest!=inventory:raise RuntimeError('full output manifest differs from frozen source inventory')
 expected={r['path']:r for r in inventory};seen=set();row_count=0;status_counts=collections.Counter();counts=collections.Counter();dbs=collections.Counter();mismatches=[]
 samples=sorted(inventory,key=lambda r:hashlib.sha256((SAMPLE_SEED+'\0'+r['path']).encode()).digest())[:128];sample_by_path={r['path']:r for r in samples};sample_seen={}
 with op.open() as f:
  for line in f:
   rec=json.loads(line);row_count+=1;name=rec.get('source_file')
   if name not in expected or name in seen:raise RuntimeError(f'unknown or duplicate output path at line {row_count}: {name}')
   seen.add(name);ir=expected[name]
   if rec.get('source_expected_size')!=ir['size']:raise RuntimeError(f'output source-size mismatch: {name}')
   status_counts[rec.get('status')]+=1;counts['files_processed']+=1;count_record(rec,counts,dbs)
   if name in sample_by_path:sample_seen[name]=rec
 if row_count!=259351 or seen!=set(expected):raise RuntimeError(f'output EOF/path coverage mismatch rows={row_count} unique={len(seen)}')
 if dict(counts)!=summary['counters']:raise RuntimeError(f'counter mismatch independent={dict(counts)} worker={summary["counters"]}')
 if dict(dbs)!=summary['database_ref_rows']:raise RuntimeError('database_name counters mismatch')
 independent=[]
 for ir in samples:
  path=ROOT/ir['path'];st=path.stat()
  if st.st_size!=ir['size'] or st.st_mtime_ns!=ir['mtime_ns']:raise RuntimeError(f'sampled source stat mismatch: {ir["path"]}')
  actual=reparse(ir);out=sample_seen.get(ir['path'])
  if out is None or actual!=out:
   if len(mismatches)<10:mismatches.append({'path':ir['path'],'source_equals_worker':actual==out})
  independent.append({'path':ir['path'],'size':st.st_size,'status':actual['status'],'ref_count':len(actual['struct_ref']),'ref_seq_count':len(actual['struct_ref_seq']),'seq_dif_count':len(actual['struct_ref_seq_dif']),'match':actual==out})
 if mismatches:raise RuntimeError(f'independent CIF reparse mismatches: {mismatches[:3]}')
 output_sha=sha(op);output_bytes=op.stat().st_size
 report={'schema':'wwpdb-explicit-accession-finalizer-v1','at_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'inventory_sha256':INVENTORY_SHA,'full_manifest_sha256':MANIFEST_SHA,'worker_summary_sha256':SUMMARY_SHA,'output_jsonl_sha256':output_sha,'output_jsonl_bytes':output_bytes,'input_inventory_paths':len(inventory),'output_rows':row_count,'unique_output_paths':len(seen),'status_counts':dict(status_counts),'independently_recomputed_counters':dict(counts),'database_ref_rows':dict(dbs),'independent_cif_sample_n':len(independent),'independent_cif_sample_pass':sum(r['match'] for r in independent),'independent_cif_samples':independent,'elapsed_seconds':round(time.time()-t,3),'pass':row_count==len(seen)==259351 and len(independent)==128 and all(r['match'] for r in independent)}
 out=RUN/'independent-finalizer.json';out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False))
 if not report['pass']:raise SystemExit(2)
if __name__=='__main__':main()
