import re,sys,glob,time,json,collections,html
import pyarrow.parquet as pq
exec(open('trav.py').read().split("t0=time.time()")[0].replace("d=sys.argv[1]",""))
def load(d):
    els={}
    for f in sorted(glob.glob(d+'*.parquet')):
        pf=pq.ParquetFile(f)
        for g in range(pf.num_row_groups):
            for raw in pf.read_row_group(g,columns=['raw_record']).column(0).to_pylist():
                s=raw or b''
                if isinstance(s,bytes): s=s.decode('utf8','replace')
                if s[:2] in ("b'",'b"'): s=s[2:-1].encode().decode('unicode_escape')
                m=re.match(r'\s*<(\w+:\w+)\s+rdf:ID="([^"]+)"',s)
                if m: els[m.group(2)]=(m.group(1),s)
    return els
res=lambda s,p:re.findall(r'<bp:%s rdf:resource="#([^"]+)"'%p,s)
val=lambda s,p:re.findall(r'<bp:%s [^>]*>([^<]*)<'%p,s)
allp=collections.defaultdict(list); t0=time.time(); nrec=0
for l in open('owl_units.txt'):
    d,n=l.split()
    els=load(d); nrec+=len(els)
    def uni(prid):
        out=set()
        for x in res(els[prid][1],'xref'):
            if x in els:
                xs=els[x][1]; db=(val(xs,'db') or [''])[0]
                if db.lower().startswith('uniprot'): out.add((val(xs,'id') or [''])[0])
        return out
    prot={k:set().union(*[uni(e) for e in res(s,'entityReference') if e in els and els[e][0]=='bp:ProteinReference'] or [set()]) for k,(t,s) in els.items() if t=='bp:Protein'}
    def mem(c,seen):
        if c in seen: return set()
        seen.add(c); o=set()
        for x in res(els[c][1],'component'):
            if x in els:
                if els[x][0]=='bp:Complex': o|=mem(x,seen)
                elif x in prot: o|=prot[x]
        return o
    for k,(t,s) in els.items():
        if t=='bp:Complex':
            m=mem(k,set())
            if m:
                name=html.unescape((val(s,'displayName') or [''])[0])
                for a in m: allp[a].append((n.split('.')[0],k,name,len(m)))
print('records',nrec,'secs',round(time.time()-t0,1))
accs=set(allp); print('distinct uniprot in complexes',len(accs),'pairs',sum(len(v) for v in allp.values()))
b=0;ln=0
for a,v in allp.items():
    for sp,k,name,nm in sorted(v)[:16]:
        line='- %s [%s]: complex of %d components'%(name[:200],sp,nm); b+=len(line)+1; ln+=1
print('draft lines (cap16)',ln,'bytes',b)
json.dump(sorted(accs),open('accs.json','w'))
