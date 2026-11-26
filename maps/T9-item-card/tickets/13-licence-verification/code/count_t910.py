import sys,glob,json,collections,pyarrow.parquet as pq
R='/nas/nas6/users/wzc/datasets/training-items-v1/t9-10-prot-facets-20261111/build'
c=collections.Counter(); n=0; nb=0; tot_bytes=collections.Counter()
for f in sorted(glob.glob(R+'/items/b*.parquet')):
    t=pq.read_table(f,columns=['license_ids','n_bytes','ext_n_bytes'])
    for ids,b,e in zip(t['license_ids'].to_pylist(),t['n_bytes'].to_pylist(),t['ext_n_bytes'].to_pylist()):
        n+=1; nb+=b or 0
        for k in set(ids or []): c[k]+=1; tot_bytes[k]+=b or 0
        c['__combo__'+'|'.join(sorted(set(ids or [])))]+=1
json.dump({'items':n,'bytes':nb,'by_license_id':dict(c),'bytes_by_license_id':dict(tot_bytes)},open(sys.argv[1],'w'),indent=1)
