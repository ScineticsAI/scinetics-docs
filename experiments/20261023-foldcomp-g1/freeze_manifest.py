#!/usr/bin/env python3
"""Freeze FoldComp AFDB-v4 D21M inventory and native Parquet footer schema."""
import hashlib, json, os, stat, time
from pathlib import Path
import pyarrow.parquet as pq

ROOT = Path('/nas/nas7/lsz/external/foldcomp-afdb-v4-d21m-missing')
OUT = Path('/nas/nas1/shared/wzc-foldcomp-afdb-v4-g1-20261023')
KNOWN_SHA = {
    'afdb_uniprot_v4.index': '95c5faca748944fe9f6b64f6b548c672fa074d797eefe70c0f21ed86ac120796',
    'afdb_uniprot_v4.lookup': 'd7e561a946cfd840a28710fe18e851b493e48effb6941c16d6cca64835156e00',
}

def main():
    files=[]
    for p in sorted(x for x in ROOT.rglob('*') if x.is_file()):
        st=p.stat();rel=p.relative_to(ROOT).as_posix()
        entry={'path':rel,'size_bytes':st.st_size,'mtime_ns':st.st_mtime_ns,'mode':stat.S_IMODE(st.st_mode),'sha256':KNOWN_SHA.get(rel),'sha256_provenance':'prior audit' if rel in KNOWN_SHA else None}
        if p.suffix=='.parquet':
            pf=pq.ParquetFile(p);m=pf.metadata
            groups=[];cols=[]
            for gi in range(m.num_row_groups):
                g=m.row_group(gi);groups.append({'index':gi,'rows':g.num_rows,'compressed_bytes':sum(g.column(ci).total_compressed_size for ci in range(g.num_columns)),'uncompressed_bytes':g.total_byte_size})
                for ci in range(g.num_columns):
                    c=g.column(ci);cols.append({'row_group':gi,'column':c.path_in_schema,'compression':c.compression,'compressed_bytes':c.total_compressed_size,'uncompressed_bytes':c.total_uncompressed_size,'values':c.num_values})
            entry.update({'parquet_rows':m.num_rows,'row_groups':groups,'columns':cols,'schema':str(pf.schema_arrow)})
        files.append(entry)
    blobs=[x for x in files if x['path'].startswith('blobs/') and x['path'].endswith('.parquet')]
    if len(blobs)!=340 or sum(x['size_bytes'] for x in blobs)!=48146919489 or sum(x['parquet_rows'] for x in blobs)!=17016219:
        raise RuntimeError(f'blob inventory does not match frozen footer denominator: count={len(blobs)} bytes={sum(x["size_bytes"] for x in blobs)} rows={sum(x.get("parquet_rows",0) for x in blobs)}')
    schemas=sorted(set(x['schema'] for x in blobs))
    if len(schemas)!=1:raise RuntimeError(f'Parquet schema drift: {len(schemas)} schemas')
    doc={'schema':'foldcomp-afdb-v4-d21m-source-manifest-v1','captured_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'storage_domain':'h100-nas','source_root':str(ROOT),'file_count_total':len(files),'blob_shards':len(blobs),'blob_rows_footer_sum':sum(x['parquet_rows'] for x in blobs),'blob_bytes':sum(x['size_bytes'] for x in blobs),'schema_count':len(schemas),'blob_arrow_schema':schemas[0],'files':files}
    canonical=json.dumps(doc,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
    doc['manifest_sha256']=hashlib.sha256(canonical).hexdigest()
    OUT.mkdir(parents=True,exist_ok=True)
    target=OUT/'source-manifest-v1.json';target.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'manifest':str(target),'manifest_sha256':doc['manifest_sha256'],'file_count_total':len(files),'blob_shards':len(blobs),'blob_rows_footer_sum':doc['blob_rows_footer_sum'],'blob_bytes':doc['blob_bytes'],'schema':schemas[0]},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
