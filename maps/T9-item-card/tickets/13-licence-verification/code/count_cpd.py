import sys,glob,json,collections,pyarrow.parquet as pq,pyarrow.compute as pc
R='/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111'
cnt=collections.Counter(); items=collections.defaultdict(int); fac=collections.Counter()
files=sorted(glob.glob(R+'/facets/build3/*.parquet'))
for i,f in enumerate(files):
    t=pq.read_table(f,columns=['item_id','l1_dataset','state'])
    ds=t['l1_dataset'].to_pylist(); it=t['item_id'].to_pylist(); st=t['state'].to_pylist()
    seen=collections.defaultdict(set)
    for d,x,s in zip(ds,it,st):
        fac[(d,s)]+=1; seen[d].add(x)
    for d,s in seen.items(): items[d]+=len(s)
json.dump({'files':len(files),'facet_rows_by_dataset_state':{f'{k[0]}|{k[1]}':v for k,v in fac.items()},'items_with_facet_by_dataset':items},open(sys.argv[1],'w'),indent=1)
