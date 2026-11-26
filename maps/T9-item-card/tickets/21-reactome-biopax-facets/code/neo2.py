import pyarrow.parquet as pq, glob, collections, json, time, re
V2='/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/'
rows=pq.ParquetFile(V2+'source-d5915ab673d7.parquet').read(columns=['source_uri','output','records']).to_pylist()
parts=[r for r in rows if 'native-record-part' in r['source_uri']]
t0=time.time(); n=0; c=collections.Counter(); tot=sum(r['records'] for r in parts)
for r in parts:
    fs=sorted(glob.glob(r['output']+'/records/*.parquet'))
    pf=pq.ParquetFile(fs[0]); 
    for raw in pf.read_row_group(0,columns=['raw_record']).column(0).to_pylist():
        s=raw.decode() if isinstance(raw,bytes) else raw
        n+=1
        if '"kind":"relationship"' in s[:60] or '"kind": "relationship"' in s[:60]:
            m=re.search(r'"type":"(\w+)"',s); c['REL:'+(m.group(1) if m else '?')]+=1
        else:
            m=re.search(r'"labels":\[([^\]]*)\]',s); c['N:'+(m.group(1).split(',')[0] if m else '?')]+=1
print('parts',len(parts),'total',tot,'sampled n',n,'secs',round(time.time()-t0,1))
for k,v in c.most_common(40): print(k,v)
