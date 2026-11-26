"""T9-11: are the two L1 copies (HF snapshot vs RSI-BioMatrix raw) of jglaser-binding-affinity and open-alphaseq identical? Full payload hash per row (blake2b-8 of the JSON of the payload
dict), compared by ordinal within a file pair. open-alphaseq: files pair by the YM_xxxx directory name. Writes OUT/profile/copycheck.json.
usage: copycheck.py [jglaser|aseq]"""
import collections, hashlib, json, os, sys
import numpy as np
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

def rowhashes(out):
    hs = {}
    for f in C.part_files(out):
        t = pq.read_table(f, columns=["ordinal", "payload"])
        for o, p in zip(t["ordinal"].to_pylist(), t["payload"].to_pylist()):
            hs[int(o)] = hashlib.blake2b(json.dumps(p, sort_keys=True, default=str).encode(), digest_size=8).digest()
    return hs

which = sys.argv[1]
ds = "jglaser-binding-affinity" if which == "jglaser" else "open-alphaseq"
groups = collections.defaultdict(dict)
for r in C.catalog(ds):
    cp = "A" if "wzc-missing-hf-raw" in r["source_uri"] else "B"
    groups[r["source_uri"].split("/data/")[-1] if which == "aseq" else "all"][cp] = r
res = {}
for name, d in sorted(groups.items()):
    if "A" not in d or "B" not in d:
        res[name] = dict(copies=list(d), note="no pair"); continue
    a, b = rowhashes(d["A"]["output"]), rowhashes(d["B"]["output"])
    res[name] = dict(rows_A=len(a), rows_B=len(b), catalog_A=int(d["A"]["records"]), catalog_B=int(d["B"]["records"]), identical_by_ordinal=sum(1 for o, h in a.items() if b.get(o) == h))
tot = dict(files=len(res), rows_A=sum(v.get("rows_A", 0) for v in res.values()), rows_B=sum(v.get("rows_B", 0) for v in res.values()), identical_by_ordinal=sum(v.get("identical_by_ordinal", 0) for v in res.values()))
C.write_json(dict(total=tot, files=res), f"{C.OUT}/profile/copycheck-{which}.json"); print(json.dumps(tot))
