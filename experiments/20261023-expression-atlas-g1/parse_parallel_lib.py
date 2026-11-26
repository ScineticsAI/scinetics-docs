#!/usr/bin/env python3
"""Rule-only G1 parser for all frozen Expression Atlas human files."""
import gzip, hashlib, json, os, shutil, sqlite3, time, xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
import h5py
import numpy as np

ROOT=Path('/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1')
HASHDB=Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nas4-content-hash-v2/file-hashes.sqlite')
FILEPLAN=Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/expression-atlas-fileplan.json')
PREFIX='raw/human-rna/expression-atlas-human/'
RUN=Path(os.environ['RESOURCE_RUN_DIR'])
G1=Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/expression-atlas-human-g1-v1')
EXPECTED_N=18354; EXPECTED_B=461222218544
HASHDB_SHA='6ba2801471f9f07aa4e9ac7bbe771b6fb67a8e667b24bf6bf7d4556b168d239e'
PLAN_SHA='0205b7cf92d7281b5dc0f48aae8f8b333122e004eecf530c039f55a72e72552b'
RAWLIST_SHA='b43120bffb748f8481823804da9fecfed0c6a55dc91defc21601b3fc851abbfa'

def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
    return h.hexdigest()
def decode(v):
    if isinstance(v,(bytes,np.bytes_)): return bytes(v).decode('utf-8','replace')
    return str(v)
def classify(rel):
    n=Path(rel).name.lower()
    if n.endswith('.h5ad'): return 'h5ad'
    if n.endswith(('.mtx.gz','.mtx_rows.gz','.mtx_cols.gz','.mtx_rows','.mtx_cols')): return 'matrix'
    if n.endswith('.xml'): return 'xml'
    if n.endswith(('.tsv','.txt','.csv','.tab','.tsv.gz','.txt.gz','.csv.gz','.tab.gz')): return 'tabular'
    return 'other'
def native_format(rel):
    n=Path(rel).name.lower()
    if n.endswith('.h5ad'):return 'h5ad'
    if n.endswith('.mtx.gz'):return 'matrix_market'
    if n.endswith(('.mtx_rows.gz','.mtx_cols.gz','.mtx_rows','.mtx_cols')):return 'matrix_label'
    if n.endswith('.xml') or '.xml.' in n:return 'xml'
    if n.endswith(('.tsv','.txt','.csv','.tab','.tsv.gz','.txt.gz','.csv.gz','.tab.gz')) or '.tsv.' in n:return 'table'
    return 'opaque_text'
def load_g0():
    local=Path('/tmp/expression-atlas-file-hashes-g1.sqlite')
    shutil.copyfile(HASHDB,local)
    if sha(local)!=HASHDB_SHA:raise RuntimeError('local G0 hash-index copy SHA mismatch')
    if sha(FILEPLAN)!=PLAN_SHA:raise RuntimeError('fileplan SHA mismatch')
    c=sqlite3.connect(str(local))
    rows=c.execute('SELECT path,size,mtime_ns,sha256,state FROM files WHERE path LIKE ? ORDER BY path',(PREFIX+'%',)).fetchall();c.close()
    if len(rows)!=EXPECTED_N or sum(r[1] for r in rows)!=EXPECTED_B or any(r[4]!='ok' or not r[3] for r in rows):
        raise RuntimeError('G0 path/byte/hash denominator mismatch')
    plan=json.loads(FILEPLAN.read_text())
    if plan.get('files')!=EXPECTED_N or plan.get('bytes')!=EXPECTED_B or plan.get('experiments')!=1810:raise RuntimeError('frozen fileplan denominator mismatch')
    cats=Counter(classify(r[0]) for r in rows)
    if dict(cats)!=plan.get('file_types'):raise RuntimeError(f'format class counts disagree: {dict(cats)} != {plan.get("file_types")}')
    return rows,plan

def emit_id(w, stats, rel, digest, experiment, kind, idx, raw_id, locator, axis=None):
    if not raw_id:return
    rec={'source_path':rel,'source_sha256':digest,'experiment':experiment,'record_type':kind,
         'index':idx,'raw_id':raw_id,'locator':locator}
    if axis is not None:rec['axis']=axis
    w.write(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n')
    stats['native_id_rows']+=1
def idhash_add(h, raw):
    b=raw.encode('utf-8','replace');h.update(len(b).to_bytes(8,'big'));h.update(b)
def open_raw(path):return gzip.open(path,'rb') if str(path).endswith('.gz') else open(path,'rb')
def append_gzip_member(dst,tmp):
    with open(tmp,'rb') as src,open(dst,'ab') as out:shutil.copyfileobj(src,out,8*1024*1024)
def write_checkpoint(path, obj):
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n');os.replace(tmp,path)
ACTIVE={'file':None,'records':0,'bytes':0,'last':0,'base_files':0,'base_bytes':0,'started':0,'elapsed_before':0}
def progress(file,records,bytes_read):
    now=time.time();ACTIVE.update({'file':file,'records':records,'bytes':bytes_read})
    if now-ACTIVE['last']>=10:
        payload={'at':now,'completed_files_before_active':ACTIVE['base_files'],'completed_bytes_before_active':ACTIVE['base_bytes'],
            'active_file':file,'active_records_read':records,'active_uncompressed_bytes_read':bytes_read,
            'elapsed_seconds':round(ACTIVE['elapsed_before']+now-ACTIVE['started'],2)}
        (RUN/'active-progress.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n');ACTIVE['last']=now

def parse_table(path, rel, digest, experiment, idw):
    stats={'format':'table','native_lines':0,'header_fields':0,'width_counts':{},'bad_utf8_lines':0,
           'empty_first_field_rows':0,'native_id_rows':0,'first_column_sha256':None,'first_lines':[],'max_line_bytes':0}
    hasher=hashlib.sha256(); widths=Counter(); offset=0; line_no=0
    name=path.name.lower(); delim=b',' if name.endswith('.csv') or name.endswith('.csv.gz') else b'\t'
    with open_raw(path) as f:
        while True:
            pos=f.tell(); raw=f.readline()
            if not raw:break
            offset+=len(raw); line_no+=1; line=raw.rstrip(b'\r\n'); stats['max_line_bytes']=max(stats['max_line_bytes'],len(line))
            if line_no%100000==0:progress(rel,line_no,offset)
            if len(stats['first_lines'])<2:stats['first_lines'].append(line[:180].decode('utf-8','replace'))
            fields=line.split(delim); widths[len(fields)]+=1
            if line_no==1:stats['header_fields']=len(fields); continue
            stats['native_lines']+=1
            try:line.decode('utf-8')
            except UnicodeDecodeError:stats['bad_utf8_lines']+=1
            first=fields[0].decode('utf-8','replace') if fields else ''
            if not first:stats['empty_first_field_rows']+=1
            else:
                idhash_add(hasher,first)
                emit_id(idw,stats,rel,digest,experiment,'table_first_field',stats['native_lines']-1,first,
                        {'uncompressed_byte_offset':pos,'line_number_1based':line_no})
    stats['width_counts']={str(k):v for k,v in sorted(widths.items())};stats['first_column_sha256']=hasher.hexdigest()
    return stats

def parse_matrix_label(path, rel, digest, experiment, idw):
    name=path.name.lower(); axis='row' if '.mtx_rows' in name else 'column'
    h=hashlib.sha256();n=0;bad=0;first=[];offset=0;field_widths=Counter();stats={'format':'matrix_label','matrix_axis':axis,'native_id_rows':0}
    with open_raw(path) as f:
        while True:
            pos=f.tell();raw=f.readline()
            if not raw:break
            offset+=len(raw);line=raw.rstrip(b'\r\n');n+=1
            if n%100000==0:progress(rel,n,offset)
            try:s=line.decode('utf-8')
            except UnicodeDecodeError:s=line.decode('utf-8','replace');bad+=1
            h.update(len(line).to_bytes(8,'big'));h.update(line)
            fields=line.split(b'\t');field_widths[len(fields)]+=1
            if len(first)<3:first.append(s[:180])
            emit_id(idw,stats,rel,digest,experiment,'matrix_axis_label',n-1,s,
                    {'uncompressed_byte_offset':pos,'line_number_1based':n},axis)
    stats.update({'axis_labels':n,'axis_sha256':h.hexdigest(),'bad_utf8_lines':bad,'field_width_counts':{str(k):v for k,v in sorted(field_widths.items())},'first_labels':first})
    return stats

def parse_matrix_market(path):
    with gzip.open(path,'rb') as f:
        banner=f.readline().rstrip(b'\r\n').decode('ascii','replace')
        parts=banner.lower().split()
        if len(parts)!=5 or parts[:3]!=['%%matrixmarket','matrix','coordinate']:raise ValueError(f'unsupported MatrixMarket banner: {banner}')
        field=parts[3];symmetry=parts[4];line=f.readline()
        while line.startswith(b'%'):line=f.readline()
        dims=[int(x) for x in line.split()]
        if len(dims)!=3:raise ValueError(f'bad MatrixMarket dimensions line: {line!r}')
        nrows,ncols,declared=dims;seen=bad_width=bad_index=bad_value=0;minr=minc=None;maxr=maxc=0
        expected_width=2 if field=='pattern' else 3
        for raw in f:
            if not raw.strip():continue
            seen+=1;cols=raw.split()
            if seen%1000000==0:progress(str(path),seen,0)
            if len(cols)!=expected_width:bad_width+=1;continue
            try:r=int(cols[0]);c=int(cols[1])
            except Exception:bad_index+=1;continue
            if r<1 or r>nrows or c<1 or c>ncols:bad_index+=1
            minr=r if minr is None else min(minr,r);minc=c if minc is None else min(minc,c);maxr=max(maxr,r);maxc=max(maxc,c)
            if field!='pattern':
                try:float(cols[2])
                except Exception:bad_value+=1
        return {'format':'matrix_market','banner':banner,'field_type':field,'symmetry':symmetry,
            'rows':nrows,'columns':ncols,'declared_nnz':declared,'entries_read':seen,'nnz_match':seen==declared,
            'entry_width_expected':expected_width,'bad_width_rows':bad_width,'bad_coordinate_rows':bad_index,'bad_value_rows':bad_value,
            'row_index_min':minr,'row_index_max':maxr,'column_index_min':minc,'column_index_max':maxc,'complete_eof':True}

def dataset_ids(ds, rel, digest, experiment, axis, idw, hasher, stats):
    count=int(ds.shape[0]);batch=65536;bad=0
    for lo in range(0,count,batch):
        progress(rel,lo,0)
        vals=ds[lo:min(count,lo+batch)]
        for j,v in enumerate(vals):
            raw=decode(v);idhash_add(hasher,raw)
            emit_id(idw,stats,rel,digest,experiment,'h5ad_axis_id',lo+j,raw,
                    {'hdf5_dataset':f'/{axis}/_index','array_index':lo+j},axis)
    return count

def parse_h5ad(path, rel, digest, experiment, idw):
    stats={'format':'h5ad','native_id_rows':0}
    with h5py.File(path,'r') as f:
        x=f['X'];obs=f['obs']['_index'];var=f['var']['_index']
        shape=list(map(int,x.attrs['shape'])) if isinstance(x,h5py.Group) else list(map(int,x.shape))
        oh=hashlib.sha256();vh=hashlib.sha256()
        obs_n=dataset_ids(obs,rel,digest,experiment,'obs',idw,oh,stats)
        var_n=dataset_ids(var,rel,digest,experiment,'var',idw,vh,stats)
        if isinstance(x,h5py.Group):
            enc=decode(x.attrs.get('encoding-type','unknown'));nnz=int(x['data'].shape[0]) if 'data' in x else None
            indptr_n=int(x['indptr'].shape[0]) if 'indptr' in x else None;indices_n=int(x['indices'].shape[0]) if 'indices' in x else None
            layout='sparse_group'
        elif isinstance(x,h5py.Dataset):
            enc='dense_dataset';nnz=None;indptr_n=indices_n=None;layout='dense_dataset'
        else:raise ValueError(f'unsupported X object {type(x)}')
        layer_info={}
        if 'layers' in f:
            for k in f['layers'].keys():
                z=f['layers'][k];layer_shape=z.attrs['shape'] if 'shape' in z.attrs else z.shape; layer_info[k]=list(map(int,layer_shape))
        valid=(shape==[obs_n,var_n])
        stats.update({'root_keys':sorted(f.keys()),'x_shape':shape,'x_layout':layout,'x_encoding':enc,
            'x_nnz':nnz,'x_indptr_length':indptr_n,'x_indices_length':indices_n,'obs_index_rows':obs_n,'var_index_rows':var_n,
            'obs_index_sha256_ordered':oh.hexdigest(),'var_index_sha256_ordered':vh.hexdigest(),
            'shape_matches_indices':valid,'layers':layer_info})
    return stats

def parse_xml(path, rel, digest, experiment, idw):
    stats={'format':'xml','native_id_rows':0};root_tag=None;elements=0;direct=0;depth=0;attr_counts=Counter()
    id_keys={'id','accession','accession_id','sample','sample_id','experiment','experiment_id'}
    for event,el in ET.iterparse(path,events=('start','end')):
        if event=='start':
            if root_tag is None:root_tag=el.tag
            elif depth==1:direct+=1
            depth+=1
        else:
            if elements%10000==0:progress(rel,elements,0)
            for k,v in el.attrib.items():
                attr_counts[k]+=1
                if k.lower() in id_keys:
                    emit_id(idw,stats,rel,digest,experiment,'xml_attribute_id',elements,v,
                            {'xml_element_index':elements,'element_tag':el.tag,'attribute':k})
            elements+=1;depth-=1;el.clear()
    stats.update({'root_tag':root_tag,'element_count':elements,'root_direct_children':direct,'attribute_counts':dict(attr_counts)})
    return stats

def main():
    started=time.time();rows,plan=load_g0();RUN.mkdir(parents=True,exist_ok=True);G1.mkdir(parents=True,exist_ok=True)
    files_path=G1/'files.jsonl.gz';ids_path=G1/'native-ids.jsonl.gz';checkpoint_path=G1/'checkpoint.json'
    if checkpoint_path.exists():
        ck=json.loads(checkpoint_path.read_text())
        for p,k in ((files_path,'files_size'),(ids_path,'ids_size')):
            if not p.exists() or p.stat().st_size<int(ck[k]):raise RuntimeError(f'checkpoint output missing/truncated: {p}')
            with open(p,'r+b') as f:f.truncate(int(ck[k]))
        facts=[]
        with gzip.open(files_path,'rt') as f:
            for line in f:facts.append(json.loads(line))
        completed={x['source_path'] for x in facts}
        if len(completed)!=int(ck['completed_files']):raise RuntimeError('checkpoint file count mismatch')
    else:
        if files_path.exists() or ids_path.exists():raise RuntimeError('partial outputs exist without a checkpoint')
        files_path.touch();ids_path.touch();facts=[];completed=set()
        ck={'completed_files':0,'completed_bytes':0,'files_size':0,'ids_size':0,'ids_rows':0}
        write_checkpoint(checkpoint_path,ck)
    state_counts=Counter(x['parser_state'] for x in facts);fmt_counts=Counter(x['parser_format'] for x in facts);byte_duplicate=defaultdict(list)
    for x in facts:byte_duplicate[x['source_sha256']].append(x['source_path'])
    processed_bytes=sum(x['source_size'] for x in facts);ids_n=sum(x.get('native_id_rows',0) for x in facts);last_metrics=0
    start_n=len(facts);start_bytes=processed_bytes;elapsed_before=float(ck.get('elapsed_seconds',0));ACTIVE.update({'base_files':start_n,'base_bytes':start_bytes,'started':started,'elapsed_before':elapsed_before,'last':0})
    for idx,(rel,size,mtime,digest,g0state) in enumerate(rows,1):
        if rel in completed:continue
        p=ROOT/rel;view=Path(rel).parts[3];experiment=Path(rel).parts[4];cat=classify(rel);nf=native_format(rel);before=p.stat();status='COMPLETE';error=None
        base={'source_path':rel,'source_sha256':digest,'source_size':size,'source_mtime_ns':mtime,'view':view,'experiment':experiment,'format_group':cat,'parser_format':nf}
        temp_ids=G1/f'.ids-{idx:05d}.part.gz';temp_file=G1/f'.file-{idx:05d}.part.gz'
        with gzip.open(temp_ids,'wb'):pass
        if (before.st_size,before.st_mtime_ns)!=(size,mtime):status='SOURCE_STAT_CHANGED';error='G0 stat mismatch'
        else:
            idstats={'native_id_rows':0}
            try:
                with gzip.open(temp_ids,'wt',encoding='utf-8',compresslevel=1) as iw:
                    if nf=='h5ad':facts_one=parse_h5ad(p,rel,digest,experiment,iw)
                    elif nf=='matrix_market':facts_one=parse_matrix_market(p)
                    elif nf=='matrix_label':facts_one=parse_matrix_label(p,rel,digest,experiment,iw)
                    elif nf=='xml':facts_one=parse_xml(p,rel,digest,experiment,iw)
                    else:facts_one=parse_table(p,rel,digest,experiment,iw)
                idstats['native_id_rows']=facts_one.get('native_id_rows',0)
                if nf=='matrix_market' and (not facts_one['nnz_match'] or facts_one['bad_width_rows'] or facts_one['bad_coordinate_rows'] or facts_one['bad_value_rows']):status='NEEDS_REVIEW'
                if nf=='h5ad' and not facts_one['shape_matches_indices']:status='NEEDS_REVIEW'
                if nf=='table' and facts_one['bad_utf8_lines']:status='NEEDS_REVIEW'
            except Exception as e:
                status='ERROR';error=f'{type(e).__name__}: {e}';facts_one={}
                with gzip.open(temp_ids,'wb'):pass
            after=p.stat()
            if (after.st_size,after.st_mtime_ns,after.st_ino)!=(before.st_size,before.st_mtime_ns,before.st_ino):status='SOURCE_CHANGED_DURING_PARSE';error='input stat changed during parse'
            base.update(facts_one)
        base.update({'native_id_rows':idstats.get('native_id_rows',0),'parser_state':status,'error':error})
        with gzip.open(temp_file,'wt',encoding='utf-8',compresslevel=1) as fw:fw.write(json.dumps(base,ensure_ascii=False,separators=(',',':'))+'\n')
        append_gzip_member(ids_path,temp_ids);append_gzip_member(files_path,temp_file)
        temp_ids.unlink(missing_ok=True);temp_file.unlink(missing_ok=True)
        facts.append(base);completed.add(rel);state_counts[status]+=1;fmt_counts[nf]+=1;processed_bytes+=size;ids_n+=base['native_id_rows']
        byte_duplicate[digest].append(rel)
        now=time.time();ck={'completed_files':len(facts),'completed_bytes':processed_bytes,'files_size':files_path.stat().st_size,'ids_size':ids_path.stat().st_size,
            'ids_rows':ids_n,'last_source_path':rel,'elapsed_seconds':round(elapsed_before+now-started,3)}
        write_checkpoint(checkpoint_path,ck)
        now=time.time()
        if len(facts)%100==0 or now-last_metrics>=10 or len(facts)==len(rows):
            metrics={'at':time.time(),'completed_files':len(facts),'total_files':len(rows),'completed_bytes':processed_bytes,'expected_bytes':EXPECTED_B,
                'accepted':state_counts['COMPLETE'],'review':state_counts['NEEDS_REVIEW'],'failed':sum(v for k,v in state_counts.items() if k not in ('COMPLETE','NEEDS_REVIEW')),
                'native_id_rows':ids_n,'throughput_files_per_second':round((len(facts)-start_n)/max(now-started,0.001),3),
                'throughput_source_bytes_per_second':round((processed_bytes-start_bytes)/max(now-started,0.001),3),'queue_remaining':len(rows)-len(facts),'current_file':rel,'unit':'source_files_and_bytes'}
            (RUN/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n');last_metrics=now
    # Build compact relation edges from per-file facts, retaining each file as an independent raw view.
    rel_path=G1/'view-relations.jsonl.gz';relations=[];byexp=defaultdict(list)
    for f in facts:byexp[(f['view'],f['experiment'])].append(f)
    for (view,eid),group in byexp.items():
        for h in (x for x in group if x['parser_format']=='h5ad'):
            for m in (x for x in group if x['parser_format']=='matrix_market'):
                dims=m.get('rows'),m.get('columns');shape=h.get('x_shape',[])
                transpose=(len(shape)==2 and dims==(shape[1],shape[0]))
                basepath=m['source_path'][:-len('.mtx.gz')]
                row=next((x for x in group if x['source_path'] in (basepath+'.mtx_rows.gz',basepath+'.mtx_rows')),None)
                col=next((x for x in group if x['source_path'] in (basepath+'.mtx_cols.gz',basepath+'.mtx_cols')),None)
                rowmatch=bool(row and row.get('axis_sha256')==h.get('var_index_sha256_ordered'))
                colmatch=bool(col and col.get('axis_sha256')==h.get('obs_index_sha256_ordered'))
                nnzmatch=(h.get('x_nnz')==m.get('declared_nnz')) if h.get('x_nnz') is not None else None
                status='not_same_shape_or_axes'
                if transpose and nnzmatch and rowmatch and colmatch:status='structural_candidate_values_unverified'
                elif transpose and nnzmatch:status='shape_nnz_candidate_axis_or_value_unverified'
                elif transpose:status='transpose_shape_only_candidate'
                edge={'relation_type':'same_experiment_h5ad_matrix_view_candidate','view':view,'experiment':eid,
                    'h5ad_path':h['source_path'],'h5ad_sha256':h['source_sha256'],'matrix_path':m['source_path'],'matrix_sha256':m['source_sha256'],
                    'transpose_shape_match':transpose,'nnz_match':nnzmatch,'matrix_row_label_matches_h5ad_var':rowmatch,
                    'matrix_col_label_matches_h5ad_obs':colmatch,'value_comparison':'not_performed_for_full_source','status':status}
                relations.append(edge)
        # Same ordered first-column IDs are a candidate shared table row view, not equal values.
        tables=[x for x in group if x.get('first_column_sha256') and x.get('parser_state') in ('COMPLETE','NEEDS_REVIEW')]
        byfp=defaultdict(list)
        for t in tables:byfp[t['first_column_sha256']].append(t)
        for fp,items in byfp.items():
            if len(items)>1:
                relations.append({'relation_type':'same_experiment_table_first_column_order_candidate','view':view,'experiment':eid,
                    'source_paths':[x['source_path'] for x in items],'source_sha256':[x['source_sha256'] for x in items],
                    'same_ordered_first_column_sha256':fp,'interpretation':'row-key/order candidate only; expression values and row semantics not compared'})
    with gzip.open(rel_path,'wt',encoding='utf-8',compresslevel=1) as rf:
        for e in relations:rf.write(json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n')
    duplicate_groups=[v for v in byte_duplicate.values() if len(v)>1]
    summary={'schema':'expression-atlas-human-g1-v1','finished_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
        'input_g0_database_sha256':HASHDB_SHA,'fileplan_sha256':PLAN_SHA,'raw_inventory_sha256':RAWLIST_SHA,
        'source_root':str(ROOT),'source_file_count_expected':EXPECTED_N,'source_file_count_processed':len(facts),
        'source_bytes_expected':EXPECTED_B,'source_bytes_processed':processed_bytes,'source_states':dict(state_counts),
        'format_group_counts':dict(fmt_counts),'frozen_format_plan_counts':plan['file_types'],
        'experiment_view_counts':plan['views'],'experiment_count':plan['experiments'],'native_id_rows':ids_n,
        'exact_source_sha_duplicate_groups':duplicate_groups,'h5ad_matrix_and_table_view_relation_edges':len(relations),
        'checkpoint':{'completed_files':len(facts),'completed_bytes':processed_bytes,'files_size':files_path.stat().st_size,'ids_size':ids_path.stat().st_size,'ids_rows':ids_n},
        'outputs':{p.name:{'path':str(p),'size_bytes':p.stat().st_size,'sha256':sha(p)} for p in (files_path,ids_path,rel_path)},
        'elapsed_seconds':round(elapsed_before+time.time()-started,3),'coverage_pass':len(facts)==EXPECTED_N and processed_bytes==EXPECTED_B and len({x['source_path'] for x in facts})==EXPECTED_N,
        'scope':'G0-bound file/record/axis parsing and same-source view candidates only. No gene/cell/experiment scientific identity, biological quality, or training admission.'}
    (G1/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    (RUN/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False))
    if not summary['coverage_pass'] or any(k not in ('COMPLETE','NEEDS_REVIEW') for k in state_counts):raise SystemExit(2)
if __name__=='__main__':main()
