import json,glob,collections,sys
out,tag=sys.argv[1],sys.argv[2]
c=collections.Counter(); hist=collections.Counter()
for f in glob.glob('%s/stats-%s/b*.json'%(out,tag)):
    d=json.load(open(f))
    for k,v in d.items():
        if isinstance(v,(int,float)) and k not in('bucket','seconds','max_cluster','rep_cap'): c[k]+=v
    for k,v in d['cluster_size_hist'].items(): hist[int(k)]+=v
    c['max_cluster']=max(c['max_cluster'],d['max_cluster'])
c=dict(c); c['hist_head']=sorted(hist.items())[:6]; c['clusters_ge100']=sum(v for k,v in hist.items() if k>=100)
print(json.dumps(c,indent=0))
