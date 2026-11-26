#!/usr/bin/env python3
"""Size/format pilot and h5ad↔MatrixMarket view check; emits only compact facts."""
import gzip, hashlib, json, os, shutil, sqlite3, time, xml.etree.ElementTree as ET
from pathlib import Path
import h5py
import numpy as np

ROOT=Path('/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1')
HASHDB=Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nas4-content-hash-v2/file-hashes.sqlite')
FILEPLAN=Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/expression-atlas-fileplan.json')
PREFIX='raw/human-rna/expression-atlas-human/'
RUN=Path(os.environ['RESOURCE_RUN_DIR'])
EXPECTED_N=18354
EXPECTED_B=461222218544
HASHDB_SHA='6ba2801471f9f07aa4e9ac7bbe771b6fb67a8e667b24bf6bf7d4556b168d239e'

def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''): h.update(b)
    return h.hexdigest()

def dbrows():
    local=Path('/tmp/expression-atlas-file-hashes-pilot.sqlite')
    shutil.copyfile(HASHDB,local)
    if sha(local)!=HASHDB_SHA: raise RuntimeError('local G0 sqlite copy SHA mismatch')
    c=sqlite3.connect(str(local))
    rows=c.execute('SELECT path,size,mtime_ns,sha256 FROM files WHERE path LIKE ? ORDER BY path',(PREFIX+'%',)).fetchall(); c.close()
    if len(rows)!=EXPECTED_N or sum(r[1] for r in rows)!=EXPECTED_B or any(not r[3] for r in rows):
        raise RuntimeError('frozen G0 rows/bytes/hash state mismatch')
    plan=json.loads(FILEPLAN.read_text())
    if plan.get('files')!=EXPECTED_N or plan.get('bytes')!=EXPECTED_B or plan.get('experiments')!=1810:
        raise RuntimeError('frozen fileplan denominator mismatch')
    counts={'tabular':0,'xml':0,'other':0,'matrix':0,'h5ad':0}
    for p,_,_,_ in rows:
        n=Path(p).name.lower()
        if n.endswith('.h5ad'): k='h5ad'
        elif n.endswith('.mtx.gz') or n.endswith('.mtx_rows.gz') or n.endswith('.mtx_cols.gz') or n.endswith('.mtx_rows') or n.endswith('.mtx_cols'): k='matrix'
        elif n.endswith('.xml'): k='xml'
        elif n.endswith(('.tsv','.txt','.csv','.tab')) or any(n.endswith(x) for x in ('.tsv.gz','.txt.gz','.csv.gz','.tab.gz')): k='tabular'
        else: k='other'
        counts[k]+=1
    if counts!=plan.get('file_types'): raise RuntimeError(f'format class counts disagree with frozen plan: {counts} != {plan.get("file_types")}')
    return {r[0]:{'path':r[0],'size':r[1],'mtime_ns':r[2],'sha256':r[3]} for r in rows}

def fullpath(rel): return ROOT/rel
def op(path): return gzip.open(path,'rb') if str(path).endswith('.gz') else open(path,'rb')
def multiset_add(state, payload):
    d=hashlib.blake2b(payload,digest_size=16).digest(); n=int.from_bytes(d,'big')
    state['sum']=(state['sum']+n)%(1<<128); state['xor']^=n; state['count']+=1
def new_fp(): return {'sum':0,'xor':0,'count':0}
def finish_fp(s): return {'count':s['count'],'sum128':f"{s['sum']:032x}",'xor128':f"{s['xor']:032x}"}
def value_bytes(gene,cell,value):
    return f'{gene}\0{cell}\0{float(value).hex()}'.encode('ascii')

def axis_text(ds):
    out=[]
    for v in ds[:]:
        if isinstance(v,bytes): out.append(v.decode('utf-8','replace'))
        elif isinstance(v,np.bytes_): out.append(bytes(v).decode('utf-8','replace'))
        else: out.append(str(v))
    return out
def text_fp(values):
    s=new_fp()
    for v in values: multiset_add(s,str(v).encode('utf-8'))
    return finish_fp(s)

def parse_h5(path, fingerprint=False):
    with h5py.File(path,'r') as f:
        x=f['X']; obs=axis_text(f['obs']['_index']); var=axis_text(f['var']['_index'])
        shape=list(map(int,x.attrs['shape'])) if isinstance(x,h5py.Group) else list(map(int,x.shape))
        facts={'format':'h5ad','root_keys':sorted(f.keys()),'x_shape':shape,'obs_rows':len(obs),'var_rows':len(var),
               'shape_matches_obs_var':shape==[len(obs),len(var)],'obs_index_fp':text_fp(obs),'var_index_fp':text_fp(var),
               'x_encoding':str(x.attrs.get('encoding-type','dense')) if isinstance(x,h5py.Group) else 'dense'}
        layer_keys=sorted(f['layers'].keys()) if 'layers' in f else []
        facts['layers']=layer_keys
        data_fp=None
        if isinstance(x,h5py.Group) and 'data' in x and 'indices' in x and 'indptr' in x:
            nnz=int(x['data'].shape[0]); facts['x_nnz']=nnz
            if fingerprint:
                indptr=x['indptr'][:]; indices=x['indices'][:]; data=x['data'][:]; fp=new_fp()
                if len(indptr)!=shape[0]+1 or len(indices)!=nnz or len(data)!=nnz: raise RuntimeError('h5ad sparse array lengths mismatch')
                for cell in range(shape[0]):
                    for k in range(int(indptr[cell]),int(indptr[cell+1])):
                        multiset_add(fp,value_bytes(int(indices[k]),cell,data[k]))
                data_fp=finish_fp(fp)
        elif isinstance(x,h5py.Dataset):
            if fingerprint:
                fp=new_fp(); nnz=0
                for cell in range(shape[0]):
                    row=np.asarray(x[cell,:]); genes=np.flatnonzero(row)
                    nnz+=int(len(genes))
                    for gene in genes: multiset_add(fp,value_bytes(int(gene),cell,row[gene]))
                facts['x_nnz']=nnz; data_fp=finish_fp(fp)
            else: facts['x_nnz']=None
        else: raise RuntimeError(f'unsupported h5ad X layout {list(x.keys()) if isinstance(x,h5py.Group) else type(x)}')
        facts['x_value_fp']=data_fp
        return facts

def parse_matrix(path, full, fingerprint=False, max_entries=10000):
    with gzip.open(path,'rb') as f:
        banner=f.readline().rstrip(b'\r\n'); line=f.readline()
        while line.startswith(b'%'): line=f.readline()
        dims=[int(v) for v in line.split()]
        count=bad=0; fp=new_fp() if fingerprint else None
        sample_limit=None if full else max_entries
        for raw in f:
            if not raw.strip(): continue
            fields=raw.split(); count+=1
            if len(fields)!=3: bad+=1
            elif fingerprint:
                try:
                    gene=int(fields[0])-1; cell=int(fields[1])-1; val=float(fields[2])
                    multiset_add(fp,value_bytes(gene,cell,val))
                except Exception: bad+=1
            if sample_limit is not None and count>=sample_limit: break
        return {'format':'matrix_market','banner':banner.decode('ascii','replace'),'dimensions':dims,'entries_seen':count,
                'declared_nnz':dims[2] if len(dims)==3 else None,'bad_rows':bad,'complete_eof':full,
                'nnz_match':full and len(dims)==3 and count==dims[2],'value_fp':finish_fp(fp) if fp else None}

def read_label(path):
    vals=[]
    with op(path) as f:
        for raw in f: vals.append(raw.rstrip(b'\r\n').decode('utf-8','replace'))
    return {'lines':len(vals),'line_fp':text_fp(vals)}
def parse_table(path, full=True, max_bytes=32*1024*1024):
    size=path.stat().st_size; limit=None if full else max_bytes
    lines=bad_utf8=0; first=[]; widths={}; idfp=new_fp(); opened=0
    with op(path) as f:
        while True:
            raw=f.readline()
            if not raw: break
            opened+=len(raw); line=raw.rstrip(b'\r\n'); fields=line.split(b'\t')
            lines+=1; widths[len(fields)]=widths.get(len(fields),0)+1
            if len(first)<2: first.append(line[:200].decode('utf-8','replace'))
            if lines>1 and fields: multiset_add(idfp,fields[0])
            try: line.decode('utf-8')
            except UnicodeDecodeError: bad_utf8+=1
            if limit is not None and opened>=limit: break
    return {'format':'table','lines_seen':lines,'bytes_read':opened,'complete_eof':full,
            'tab_width_counts':widths,'first_lines':first,'bad_utf8_lines':bad_utf8,'first_column_fp':finish_fp(idfp)}
def parse_xml(path):
    root=ET.parse(path).getroot()
    return {'format':'xml','root_tag':root.tag,'elements':sum(1 for _ in root.iter()),'direct_children':len(root)}

def parse_one(rel, row, full=True, fp=False):
    p=fullpath(rel); before=p.stat()
    if before.st_size!=row['size'] or before.st_mtime_ns!=row['mtime_ns']: raise RuntimeError('G0 stat changed')
    n=p.name.lower()
    if n.endswith('.h5ad'): fact=parse_h5(p,fp)
    elif n.endswith('.mtx.gz'): fact=parse_matrix(p,full,fp)
    elif n.endswith('.mtx_rows.gz') or n.endswith('.mtx_cols.gz') or n.endswith('.mtx_rows'):
        fact=read_label(p); fact['format']='matrix_label'
    elif n.endswith('.xml'): fact=parse_xml(p)
    else: fact=parse_table(p,full)
    after=p.stat()
    if (before.st_size,before.st_mtime_ns,before.st_ino)!=(after.st_size,after.st_mtime_ns,after.st_ino): raise RuntimeError('source changed while parsing')
    return {'source_path':rel,'source_sha256':row['sha256'],'source_size':row['size'],'source_mtime_ns':row['mtime_ns'],
            'experiment':Path(rel).parent.name,'view':Path(rel).parts[-3],'state':'COMPLETE',**fact}

def main():
    started=time.time(); rows=dbrows(); selected={}
    # Existing fixed pilot cohort, now used as regression/input-format control.
    for exp in ['E-GEOD-26887','E-MTAB-2983']:
        prefix=PREFIX+('bulk/' if exp=='E-GEOD-26887' else 'single_cell/')+exp+'/'
        selected.update({p:r for p,r in rows.items() if p.startswith(prefix)})
    # Median-size single-cell experiment: full matrix scan and h5ad value fingerprint.
    exp='E-MTAB-6524'; prefix=PREFIX+'single_cell/'+exp+'/'
    selected.update({p:r for p,r in rows.items() if p.startswith(prefix)})
    # Largest project: HDF5 metadata and matrix/label format sample without large matrix decompression.
    exp='E-ANND-5'; prefix=PREFIX+'single_cell/'+exp+'/'
    selected.update({p:r for p,r in rows.items() if p.startswith(prefix) and (p.endswith('.h5ad') or '.mtx' in p or p.endswith('.idf.txt') or p.endswith('.sdrf.txt'))})
    # The largest bulk expression table is bounded to a 32 MiB prefix in pilot.
    largest='raw/human-rna/expression-atlas-human/bulk/E-GTEX-8/E-GTEX-8-transcripts-tpms.tsv'
    selected[largest]=rows[largest]
    results=[]
    for rel,row in sorted(selected.items()):
        full=not (rel==largest or (rel.startswith(PREFIX+'single_cell/E-ANND-5/') and rel.endswith('.mtx.gz')))
        fp=full and (rel.endswith('.mtx.gz') or (rel.endswith('.h5ad') and '/E-ANND-5/' not in rel))
        try: results.append(parse_one(rel,row,full,fp))
        except Exception as e: results.append({'source_path':rel,'source_sha256':row['sha256'],'source_size':row['size'],'state':'ERROR','error':f'{type(e).__name__}: {e}'})
    # Pair h5ad X with matrix views in the same experiment; exact value fingerprint only when both full.
    pairs=[]
    bydir={Path(x['source_path']).parent.name:[] for x in results}
    for x in results: bydir.setdefault(x.get('experiment'),[]).append(x)
    for eid,group in bydir.items():
        hs=[x for x in group if x.get('format')=='h5ad']; ms=[x for x in group if x.get('format')=='matrix_market']
        for h in hs:
            for m in ms:
                dims=m.get('dimensions',[]); hshape=h.get('x_shape',[])
                base=m['source_path'][:-len('.mtx.gz')]
                row=next((x for x in group if x['source_path'] in (base+'.mtx_rows.gz',base+'.mtx_rows')),None)
                col=next((x for x in group if x['source_path'] in (base+'.mtx_cols.gz',base+'.mtx_cols')),None)
                pairs.append({'experiment':eid,'h5ad':h['source_path'],'matrix':m['source_path'],
                    'transposed_shape_match':len(dims)==3 and hshape==[dims[1],dims[0]],
                    'nnz_match':h.get('x_nnz')==m.get('declared_nnz') if h.get('x_nnz') is not None else None,
                    'row_labels_match_h5ad_var':bool(row and row.get('line_fp')==h.get('var_index_fp')),
                    'col_labels_match_h5ad_obs':bool(col and col.get('line_fp')==h.get('obs_index_fp')),
                    'matrix_row_label_lines':row.get('lines') if row else None,
                    'matrix_col_label_lines':col.get('lines') if col else None,
                    'x_values_strong_multiset_fp_match':bool(h.get('x_value_fp') and m.get('value_fp') and h['x_value_fp']==m['value_fp']),
                    'value_comparison_complete':bool(h.get('x_value_fp') and m.get('value_fp') and m.get('complete_eof')),
                    'h5ad_var_fp':h.get('var_index_fp'),'h5ad_obs_fp':h.get('obs_index_fp')})
    receipt={'schema':'expression-atlas-size-format-pilot-v2','started_unix':started,'finished_unix':time.time(),
             'frozen_source_files':len(rows),'frozen_source_bytes':sum(x['size'] for x in rows.values()),
             'sample_files':len(selected),'sample_complete_files':sum(x['state']=='COMPLETE' and x.get('complete_eof',True) for x in results),
             'sample_errors':sum(x['state']!='COMPLETE' for x in results),'results':results,'h5ad_matrix_pairs':pairs,
             'boundary':'Pilot only. Same dimensions/nnz are structural candidates; only matching 128-bit-per-entry multiset fingerprints plus axes provide strong sample-level value comparison. No gene/cell scientific identity or global duplication claim.'}
    out=RUN/'pilot-v2.json'; out.write_text(json.dumps(receipt,ensure_ascii=False,separators=(',',':'))+'\n')
    print(json.dumps({'sample_files':len(selected),'sample_errors':receipt['sample_errors'],'pairs':pairs,'receipt':str(out)},ensure_ascii=False))
if __name__=='__main__': main()
