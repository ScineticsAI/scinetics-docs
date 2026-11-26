import pyarrow.parquet as pq, glob, time, re, collections, json, sys
d=sys.argv[1]
t0=time.time()
els={}  # id -> (tag, text)
for f in sorted(glob.glob(d+'*.parquet')):
    pf=pq.ParquetFile(f)
    for g in range(pf.num_row_groups):
        for raw in pf.read_row_group(g,columns=['raw_record']).column(0).to_pylist():
            s=raw or b''
            if isinstance(s,bytes): s=s.decode('utf8','replace')
            if s[:2] in ("b'",'b"'): s=s[2:-1].encode().decode('unicode_escape')
            m=re.match(r'\s*<(\w+:\w+)\s+rdf:ID="([^"]+)"',s)
            if m: els[m.group(2)]=(m.group(1),s)
t1=time.time()
res=lambda s,p:re.findall(r'<bp:%s rdf:resource="#([^"]+)"'%p,s)
val=lambda s,p:re.findall(r'<bp:%s [^>]*>([^<]*)<'%p,s)
def uni(prid):
    t,s=els[prid]; out=set()
    for x in res(s,'xref'):
        if x in els:
            xs=els[x][1]
            db=(val(xs,'db') or [''])[0]; i=(val(xs,'id') or [''])[0]
            if db.lower().startswith('uniprot'): out.add(i)
    return out
prot={}
for k,(t,s) in els.items():
    if t=='bp:Protein':
        er=res(s,'entityReference'); a=set()
        for e in er:
            if e in els and els[e][0]=='bp:ProteinReference': a|=uni(e)
        prot[k]=a
def members(c,seen=None):
    seen=seen or set()
    if c in seen: return set()
    seen.add(c); out=set()
    t,s=els[c]
    for x in res(s,'component'):
        if x in els:
            if els[x][0]=='bp:Complex': out|=members(x,seen)
            elif x in prot: out|=prot[x]
    return out
cx=[k for k,(t,s) in els.items() if t=='bp:Complex']
cm={c:members(c) for c in cx}
withp=[c for c in cx if cm[c]]
allacc=set().union(*cm.values()) if cm else set()
# reactions & pathways
rxn=0; rx_acc=set(); 
for k,(t,s) in els.items():
    if t in('bp:BiochemicalReaction',):
        a=set()
        for p in ('left','right'):
            for x in res(s,p):
                if x in prot: a|=prot[x]
                elif x in cm: a|=cm[x]
        if a: rxn+=1; rx_acc|=a
pw=[k for k,(t,s) in els.items() if t=='bp:Pathway']
print(json.dumps(dict(dir=d,records=len(els),read_s=round(t1-t0,1),trav_s=round(time.time()-t1,1),complexes=len(cx),complexes_with_uniprot=len(withp),
 prot_elems=len(prot),prot_with_uniprot=sum(1 for v in prot.values() if v),uniprot_in_complex=len(allacc),rxn_with_uniprot=rxn,uniprot_in_rxn=len(rx_acc),pathways=len(pw),
 sum_members=sum(len(v) for v in cm.values()))))
