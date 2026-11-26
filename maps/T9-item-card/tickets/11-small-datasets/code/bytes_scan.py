"""T9-11: stored L1 bytes per group (sum of file sizes under each catalog 'output' dir that exists; counts of present/total dirs). pcqm4mv2: v3 catalog bytes."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import pyarrow.parquet as pq
G = ["lbdd", "jglaser-binding-affinity", "open-alphaseq", "protein-epistasis", "source-42887feb0c12"]
res = {}
for g in G:
    rows = C.catalog(g); tot = 0; present = 0; seen = set(); nfiles = 0
    for r in rows:
        o = r["output"].split("/members/")[0].split("/packed/")[0]
        if o in seen: continue
        seen.add(o)
        if not os.path.isdir(o): continue
        present += 1
        for dp, dn, fn in os.walk(o):
            for f in fn:
                try: tot += os.path.getsize(os.path.join(dp, f)); nfiles += 1
                except OSError: pass
    res[g] = dict(bytes=tot, dirs_present=present, dirs_total=len(seen), files=nfiles, catalog_rows=len(rows), records=sum(int(r["records"]) for r in rows))
t = pq.read_table("/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet", columns=["dataset", "records", "bytes"]).to_pylist()
res["pcqm4mv2"] = dict(bytes=sum(int(x["bytes"]) for x in t if x["dataset"] == "pcqm4mv2"), records=sum(int(x["records"]) for x in t if x["dataset"] == "pcqm4mv2"), basis="v3 catalog bytes")
C.write_json(res, C.OUT + "/profile/bytes.json"); print(json.dumps(res, indent=1))
