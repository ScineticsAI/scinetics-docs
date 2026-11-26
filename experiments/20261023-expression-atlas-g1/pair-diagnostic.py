#!/usr/bin/env python3
"""Bounded row-sample check of one medium h5ad and its sibling MatrixMarket view."""
import gzip,hashlib,json,os,sqlite3,time
from pathlib import Path
import h5py,numpy as np
ROOT=Path('/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1')
DB=Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nas4-content-hash-v2/file-hashes.sqlite')
BASE=Path('/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/raw/human-rna/expression-atlas-human/single_cell/E-MTAB-6524')
H5=BASE/'E-MTAB-6524.project.h5ad'
MTX=BASE/'E-MTAB-6524.aggregated_counts.mtx.gz'
ROWS=BASE/'E-MTAB-6524.aggregated_counts.mtx_rows.gz'
COLS=BASE/'E-MTAB-6524.aggregated_counts.mtx_cols.gz'
RUN=Path(os.environ['RESOURCE_RUN_DIR'])
DBSHA='6ba2801471f9f07aa4e9ac7bbe771b6fb67a8e667b24bf6bf7d4556b168d239e'
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()
def read_labels(p):
 with gzip.open(p,'rb') as f:return [x.rstrip(b'\r\n').decode('utf8','replace') for x in f]
def main():
 start=time.time(); local=Path('/tmp/expression-atlas-g0-diagnostic.sqlite');local.write_bytes(DB.read_bytes())
 if sha(local)!=DBSHA:raise RuntimeError('G0 DB copy SHA mismatch')
 c=sqlite3.connect(local); expected={r[0]:{'size':r[1],'mtime_ns':r[2],'sha256':r[3]} for r in c.execute('select path,size,mtime_ns,sha256 from files where path in (?,?,?,?)',tuple(str(p).replace(str(ROOT)+'/','') for p in (H5,MTX,ROWS,COLS)))};c.close()
 if len(expected)!=4:raise RuntimeError('missing source hash row')
 for p in (H5,MTX,ROWS,COLS):
  q=expected[str(p).replace(str(ROOT)+'/','')];st=p.stat()
  if st.st_size!=q['size'] or st.st_mtime_ns!=q['mtime_ns']:raise RuntimeError('source stat differs from frozen G0')
 h5facts={}
 with h5py.File(H5,'r') as f:
  x=f['X'];obs=[v.decode('utf8','replace') if isinstance(v,bytes) else str(v) for v in f['obs']['_index'][:]];var=[v.decode('utf8','replace') if isinstance(v,bytes) else str(v) for v in f['var']['_index'][:]]
  shape=list(x.attrs['shape']) if isinstance(x,h5py.Group) else list(x.shape)
  cells=[0,1,2,3,4]
  h5rows={}
  if isinstance(x,h5py.Dataset):
   for i in cells:
    row=np.asarray(x[i,:]);ix=np.flatnonzero(row);h5rows[i]={int(j):float(row[j]) for j in ix}
   layout='dense'
  else:
   ptr=x['indptr'][:];idx=x['indices'];data=x['data'];layout=str(x.attrs.get('encoding-type','sparse'))
   for i in cells:
    a,b=int(ptr[i]),int(ptr[i+1]);ii=idx[a:b];dd=data[a:b];h5rows[i]={int(j):float(v) for j,v in zip(ii,dd)}
  h5facts={'shape':[int(v) for v in shape],'obs_count':len(obs),'var_count':len(var),'layout':layout,
           'sample_rows':{str(i):len(h5rows[i]) for i in cells},'root_keys':sorted(f.keys())}
 mtxrows=read_labels(ROWS);mtxcols=read_labels(COLS);cells=set(range(5));matrixrows={i:{} for i in cells}
 with gzip.open(MTX,'rb') as f:
  banner=f.readline().rstrip(b'\r\n');line=f.readline()
  while line.startswith(b'%'):line=f.readline()
  dims=[int(x) for x in line.split()];seen=0
  for raw in f:
   if not raw.strip():continue
   a=raw.split();seen+=1
   if len(a)==3 and int(a[1])-1 in cells:matrixrows[int(a[1])-1][int(a[0])-1]=float(a[2])
 shape_match=h5facts['shape']==[dims[1],dims[0]]
 cells_result={}
 for i in sorted(cells):
  m=matrixrows[i];h=h5rows[i];common=set(m)&set(h)
  cells_result[str(i)]={'matrix_nonzero':len(m),'h5ad_nonzero':len(h),'common_position_count':len(common),
      'exact_value_equal_count':sum(float(m[k]).hex()==float(h[k]).hex() for k in common),
      'only_matrix_positions':len(set(m)-set(h)),'only_h5ad_positions':len(set(h)-set(m))}
 report={'schema':'expression-atlas-h5ad-mtx-row-diagnostic-v1','finished_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
  'experiment':'E-MTAB-6524','h5ad_sha256':expected[str(H5).replace(str(ROOT)+'/','')]['sha256'],'matrix_sha256':expected[str(MTX).replace(str(ROOT)+'/','')]['sha256'],
  'matrix_banner':banner.decode('ascii','replace'),'matrix_shape_gene_cell':dims[:2],'matrix_nnz_declared':dims[2],'matrix_nnz_read':seen,
  'h5ad':h5facts,'transpose_shape_match':shape_match,'matrix_row_labels_count':len(mtxrows),'matrix_col_labels_count':len(mtxcols),
  'row_labels_exact_h5ad_var':mtxrows==var,'col_labels_exact_h5ad_obs':mtxcols==obs,'sample_cells':cells_result,
  'interpretation':'Five-cell positional value check only. Matching values plus dimensions/axis labels are required before calling same-view; positional agreement without exact axis IDs is not identity evidence.',
  'elapsed_seconds':round(time.time()-start,3)}
 (RUN/'pair-diagnostic.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__':main()
