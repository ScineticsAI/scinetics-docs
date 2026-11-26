#!/usr/bin/env python3
import gzip, hashlib, json, os, random, re, sys, time
from pathlib import Path

INV = Path('/nas/nas7/AI4AI/experiments/20261023_afdb_47proteomes_v1/input-inventory.jsonl')
OUT = Path('/nas/nas7/AI4AI/experiments/20261023_afdb_47proteomes_v1/production-v1')
ROOT = Path('/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/afdb-common')
DEST = Path(os.environ['RESOURCE_RUN_DIR']) / 'afdb47-full-finalizer.json'
EXPECTED = 1_107_224

def file_sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''): h.update(b)
    return h.hexdigest()

def main():
    started=time.time()
    inv_sha=file_sha(INV)
    inv={}
    total_bytes=0
    ext_counts={}
    proteomes=set()
    with INV.open() as f:
        for line in f:
            x=json.loads(line); p=x['path']
            if p in inv: raise RuntimeError('duplicate inventory path '+p)
            inv[p]=x; total_bytes+=int(x['size']); ext_counts[x['extension']]=ext_counts.get(x['extension'],0)+1; proteomes.add(x['proteome_dir'])
    seen=set(); status={}; empty_sha=0; bad_hash=0; meta_mismatch=0; extra=[]
    record_count=0; digest_payload=[]
    for part in sorted(OUT.glob('part-*.jsonl.gz')):
        with gzip.open(part,'rt') as f:
            for line in f:
                record_count+=1; r=json.loads(line); p=r['source_file']
                if p in seen: raise RuntimeError('duplicate output path '+p)
                seen.add(p)
                if p not in inv: extra.append(p); continue
                x=inv[p]
                if r.get('expected_size') != x['size'] or r.get('mtime_ns') != x['mtime_ns'] or r.get('size') != x['size'] or r.get('mtime_ns') != x['mtime_ns']:
                    meta_mismatch+=1
                sh=r.get('sha256','')
                if not sh: empty_sha+=1
                elif not re.fullmatch('[0-9a-f]{64}',sh): bad_hash+=1
                st=r.get('status','unknown'); status[st]=status.get(st,0)+1
    missing=set(inv)-seen
    # Independent raw byte/hash checks on a deterministic 128-file sample.
    ranked=sorted(inv.values(), key=lambda x: hashlib.sha256(('afdb47-full-independent-v1\0'+x['path']).encode()).digest())[:128]
    bypath={}
    for part in sorted(OUT.glob('part-*.jsonl.gz')):
        with gzip.open(part,'rt') as f:
            for line in f:
                r=json.loads(line); bypath[r['source_file']]=r
    sample=[]; sample_errors=[]
    for x in ranked:
        src=ROOT/x['path']; r=bypath.get(x['path'])
        if r is None: sample_errors.append({'path':x['path'],'error':'output_missing'}); continue
        try:
            h=file_sha(src); st=src.stat()
            good=(h==r.get('sha256') and h==r.get('sha256') and st.st_size==x['size'] and st.st_mtime_ns==x['mtime_ns'])
            sample.append({'path':x['path'],'sha256_matches_output':h==r.get('sha256'),'size_matches_inventory':st.st_size==x['size'],'mtime_matches_inventory':st.st_mtime_ns==x['mtime_ns'],'pass':good})
            if not good: sample_errors.append({'path':x['path'],'error':'raw_hash_or_metadata_mismatch'})
        except Exception as e: sample_errors.append({'path':x['path'],'error':type(e).__name__+': '+str(e)[:250]})
    stemmap={}
    for x in inv.values():
        stemmap.setdefault(x['stem'],set()).add(x['extension'])
    paired=sum(1 for v in stemmap.values() if v=={'.cif','.pdb'})
    incomplete=sum(1 for v in stemmap.values() if v!={'.cif','.pdb'})
    report={'schema':'afdb47-full-finalizer-v1','started_unix':started,'finished_unix':time.time(),'inventory_path':str(INV),'inventory_sha256':inv_sha,'source_root':str(ROOT),'output_dir':str(OUT),'expected_files':EXPECTED,'inventory_rows':len(inv),'output_rows':record_count,'output_unique_paths':len(seen),'missing_paths':len(missing),'extra_paths':len(extra),'status_counts':status,'empty_output_hashes':empty_sha,'malformed_output_hashes':bad_hash,'metadata_mismatches':meta_mismatch,'inventory_bytes':total_bytes,'extension_counts':ext_counts,'proteome_dir_count':len(proteomes),'model_stem_count':len(stemmap),'complete_cif_pdb_pairs':paired,'incomplete_model_stems':incomplete,'source_independent_sample_n':len(sample),'source_independent_sample_pass':sum(x['pass'] for x in sample),'source_independent_sample_errors':sample_errors,'sample_manifest':sample,'result_part_count':len(list(OUT.glob('part-*.jsonl.gz'))),'elapsed_seconds':round(time.time()-started,3)}
    report['coverage_pass']=bool(len(inv)==EXPECTED and record_count==EXPECTED and not missing and not extra and len(seen)==EXPECTED and status=={'complete':EXPECTED} and not empty_sha and not bad_hash and not meta_mismatch and ext_counts=={'.cif':553612,'.pdb':553612} and len(proteomes)==47 and paired==553612 and incomplete==0)
    report['independent_sample_pass']=bool(len(sample)==128 and len(sample_errors)==0 and all(x['pass'] for x in sample))
    DEST.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    Path('/nas/nas7/AI4AI/experiments/20261023_afdb_47proteomes_v1/independent-finalizer-v2.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:report[k] for k in ['expected_files','inventory_rows','output_rows','missing_paths','extra_paths','status_counts','metadata_mismatches','result_part_count','proteome_dir_count','complete_cif_pdb_pairs','source_independent_sample_n','source_independent_sample_pass','coverage_pass','independent_sample_pass','elapsed_seconds']},ensure_ascii=False))
    if not report['coverage_pass'] or not report['independent_sample_pass']: sys.exit(2)
if __name__=='__main__': main()
