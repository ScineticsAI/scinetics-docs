#!/usr/bin/env python3
"""Read-only BioLiP3 archive/member inventory and exact raw-annotation member join."""
import concurrent.futures, gzip, hashlib, json, os, sqlite3, tarfile, time, traceback
from collections import Counter
from pathlib import Path

ROOT=Path('/nas/nas5/yjx/scinetics-unified-tokenizer/data/biolip3/raw-20261021/files')
ANNOT=ROOT/'BioLiP.txt.gz'
OUT=Path('/nas/nas8/users/wzc/experiments/20261023_biolip3_member_full_v1/full-v1')
RUN=Path(os.environ['RESOURCE_RUN_DIR'])
EXPECTED_ARCHIVES=1976
EXPECTED_ANNOTATIONS=989058
EXPECTED_BYTES=19069283691
EXPECTED_ORIGINAL_BYTES=19179762193
EXPECTED_DIRECTORY_BYTES=19180001676
EXPECTED_RAW_NAMES={'BioLiP.txt.gz','protein.fasta.gz','readme.txt','readme_ligand.txt'}
class HashingReader:
    def __init__(self,path): self.f=path.open('rb'); self.h=hashlib.sha256()
    def read(self,n=-1):
        b=self.f.read(n)
        if b:self.h.update(b)
        return b
    def close(self): self.f.close()
def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()
def scan_archive(p):
    st=p.stat(); cls=p.name.split('_',1)[0]; h=HashingReader(p); members=[]; counts=Counter(); t=time.time(); error=None
    try:
        with tarfile.open(fileobj=h,mode='r|bz2') as tar:
            for m in tar:
                counts['members']+=1
                typ='file' if m.isfile() else ('dir' if m.isdir() else 'other')
                counts[typ]+=1
                if m.isfile() and m.name.lower().endswith(('.pdb','.ent','.pdb.gz','.ent.gz')):counts['pdb']+=1
                members.append((cls,m.name,int(m.size),typ,int(m.chksum)))
        while h.read(8*1024*1024):pass
    except Exception as e:error=type(e).__name__+': '+str(e)[:300]
    finally:h.close()
    return {'archive':p.name,'class':cls,'size_bytes':st.st_size,'mtime_ns':st.st_mtime_ns,'sha256':h.h.hexdigest(),'members':members,'counts':dict(counts),'status':'error' if error else 'complete','error':error,'elapsed_seconds':time.time()-t}
def write_metrics(phase,completed,total,accepted,failed,start,unit='archives'):
    m={'at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'phase':phase,'completed':completed,'accepted':accepted,'rejected':0,'failed':failed,'throughput':completed/max(time.time()-start,1e-6),'unit':unit+'_per_second','queue_remaining':max(0,total-completed),'total':total,'quality_gate':'source-member-inventory-and-exact-annotation-key-join'}
    tmp=RUN/'metrics.json.tmp'; tmp.write_text(json.dumps(m)); tmp.replace(RUN/'metrics.json')
def main():
    OUT.mkdir(parents=True,exist_ok=False)
    start=time.time(); all_files=sorted(p for p in ROOT.iterdir() if p.is_file()); archives=sorted(p for p in all_files if p.name.endswith('.tar.bz2'))
    sidecars=[p for p in all_files if p.name.endswith('.part.meta.json')]; original_misc=[p for p in all_files if p.name in EXPECTED_RAW_NAMES]
    class_counts=Counter(p.name.split('_',1)[0] for p in archives); total_bytes=sum(p.stat().st_size for p in archives); original_bytes=total_bytes+sum(p.stat().st_size for p in original_misc); directory_bytes=sum(p.stat().st_size for p in all_files)
    if len(archives)!=EXPECTED_ARCHIVES or class_counts!={'receptor':988,'ligand':988} or total_bytes!=EXPECTED_BYTES or {p.name for p in original_misc}!=EXPECTED_RAW_NAMES or len(sidecars)!=1902 or original_bytes!=EXPECTED_ORIGINAL_BYTES or directory_bytes!=EXPECTED_DIRECTORY_BYTES:
        raise RuntimeError(f'input inventory mismatch: all={len(all_files)} archives={len(archives)} classes={dict(class_counts)} tar_bytes={total_bytes} originals={len(original_misc)} sidecars={len(sidecars)} original_bytes={original_bytes} directory_bytes={directory_bytes}')
    original_misc_manifest=[{'name':p.name,'size_bytes':p.stat().st_size,'mtime_ns':p.stat().st_mtime_ns,'sha256':sha(p)} for p in original_misc]
    workers=int(os.getenv('RESOURCE_CPU_CORES','8')); results=[]; errors=[]; members_n=0; done=0
    db=sqlite3.connect(OUT/'members.sqlite'); db.execute('PRAGMA journal_mode=WAL'); db.execute('PRAGMA synchronous=NORMAL'); db.execute('CREATE TABLE member (class TEXT, member_name TEXT, archive TEXT, size_bytes INTEGER, member_type TEXT, header_checksum INTEGER)')
    with gzip.open(OUT/'archives.jsonl.gz','wt',compresslevel=1) as af, gzip.open(OUT/'members.jsonl.gz','wt',compresslevel=1) as mf:
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
            future={ex.submit(scan_archive,p):p for p in archives}
            for f in concurrent.futures.as_completed(future):
                r=f.result(); done+=1; a={k:v for k,v in r.items() if k not in ('members',)}; af.write(json.dumps(a,separators=(',',':'))+'\n'); results.append(a)
                batch=[]
                for cls,name,size,typ,chksum in r['members']:
                    mf.write(json.dumps({'class':cls,'archive':r['archive'],'member_name':name,'size_bytes':size,'member_type':typ,'tar_header_checksum':chksum},separators=(',',':'))+'\n')
                    batch.append((cls,name,r['archive'],size,typ,chksum))
                db.executemany('INSERT INTO member VALUES (?,?,?,?,?,?)',batch); members_n+=len(batch)
                if r['status']!='complete':errors.append({'archive':r['archive'],'error':r['error']})
                if done%16==0 or done==len(archives):
                    db.commit(); write_metrics('archive_scan',done,len(archives),done-len(errors),len(errors),start)
    db.execute('CREATE INDEX member_lookup ON member(class,member_name)'); db.commit()
    # The annotation gzip is independently hashed before full streaming.
    annot_sha=sha(ANNOT); ann_start=time.time(); ann_n=0; fields_bad=0
    join_counts=Counter(); hit_counts=Counter(); joined_sha=hashlib.sha256()
    with gzip.open(ANNOT,'rt',encoding='utf-8',errors='strict',newline='') as src, gzip.open(OUT/'annotation-member-join.jsonl.gz','wt',compresslevel=1) as dst:
        for line_no,line in enumerate(src,1):
            raw=line.rstrip('\r\n'); f=raw.split('\t'); ann_n+=1
            if len(f)!=21:
                fields_bad+=1; rec={'annotation_line':line_no,'field_count':len(f),'status':'malformed'}
            else:
                pdb,rec_chain,lig,lig_chain,serial=f[0],f[1],f[4],f[5],f[6]
                expected={'receptor':f'receptor/{pdb}{rec_chain}.pdb','ligand':f'ligand/{pdb}_{lig}_{lig_chain}_{serial}.pdb'}
                hits={}
                for cls,name in expected.items():
                    q=db.execute('SELECT archive,size_bytes,header_checksum FROM member WHERE class=? AND member_name=? ORDER BY archive',(cls,name)).fetchall()
                    hits[cls]=q
                    hit_counts[(cls,'missing' if len(q)==0 else 'unique' if len(q)==1 else 'multiple')]+=1
                pair='both_unique' if len(hits['receptor'])==1 and len(hits['ligand'])==1 else ('both_missing' if not hits['receptor'] and not hits['ligand'] else 'one_or_ambiguous')
                join_counts[pair]+=1
                rec={'annotation_line':line_no,'pdb_id':pdb,'receptor_chain_source':rec_chain,'ligand_id_source':lig,'ligand_chain_source':lig_chain,'ligand_serial_source':serial,'expected_members':expected,'receptor_match_count':len(hits['receptor']),'ligand_match_count':len(hits['ligand']),'receptor_matches':[{'archive':x[0],'size_bytes':x[1],'tar_header_checksum':x[2]} for x in hits['receptor']],'ligand_matches':[{'archive':x[0],'size_bytes':x[1],'tar_header_checksum':x[2]} for x in hits['ligand']],'status':pair}
            encoded=json.dumps(rec,separators=(',',':'),ensure_ascii=False); dst.write(encoded+'\n'); joined_sha.update((encoded+'\n').encode())
            if ann_n%20000==0 or ann_n==EXPECTED_ANNOTATIONS:write_metrics('annotation_join',ann_n,EXPECTED_ANNOTATIONS,ann_n-fields_bad,fields_bad,ann_start,'annotations')
    db.close()
    report={'schema':'biolip3-member-full-v1','finished_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'raw_root':str(ROOT),'directory_file_count':len(all_files),'directory_file_bytes':directory_bytes,'transfer_sidecar_count':len(sidecars),'original_nonarchive_files':original_misc_manifest,'original_raw_file_count':len(archives)+len(original_misc),'original_raw_file_bytes':original_bytes,'annotation_path':str(ANNOT),'annotation_bytes':ANNOT.stat().st_size,'annotation_sha256':annot_sha,'archive_count_expected':EXPECTED_ARCHIVES,'archive_count_observed':len(archives),'archive_class_counts':dict(class_counts),'archive_compressed_bytes':total_bytes,'archive_manifest_rows':len(results),'member_manifest_rows':members_n,'pdb_candidate_members':sum(x['counts'].get('pdb',0) for x in results),'archive_status_counts':dict(Counter(x['status'] for x in results)),'archive_errors':errors,'raw_annotation_expected_rows':EXPECTED_ANNOTATIONS,'raw_annotation_rows':ann_n,'malformed_annotation_rows':fields_bad,'annotation_join_counts':{'pair_status':dict(join_counts),'receptor':{k[1]:v for k,v in hit_counts.items() if k[0]=='receptor'},'ligand':{k[1]:v for k,v in hit_counts.items() if k[0]=='ligand'}},'annotation_join_jsonl_sha256':joined_sha.hexdigest(),'workers':workers,'elapsed_seconds':round(time.time()-start,3),'scope':'archive and member enumeration; exact source annotation key to package-member join only; no coordinate/scientific identity acceptance'}
    report['coverage_pass']=bool(len(archives)==EXPECTED_ARCHIVES and total_bytes==EXPECTED_BYTES and not errors and ann_n==EXPECTED_ANNOTATIONS and fields_bad==0 and len(results)==EXPECTED_ARCHIVES)
    (OUT/'summary.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:report[k] for k in ['archive_count_observed','archive_class_counts','archive_compressed_bytes','archive_manifest_rows','member_manifest_rows','pdb_candidate_members','archive_status_counts','raw_annotation_rows','malformed_annotation_rows','annotation_join_counts','workers','elapsed_seconds','coverage_pass']},ensure_ascii=False))
    if not report['coverage_pass']:raise SystemExit(2)
if __name__=='__main__':main()
