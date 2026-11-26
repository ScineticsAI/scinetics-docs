"""T9-12: scan the text-bearing small units of the scope (idf, methods, software, config, sdrf headers) for recorded licence / terms wording. -> out/lic_scan.json"""
import sys, os, re, glob, json, collections
import pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__))
U = pq.read_table(HERE + "/../out/units.parquet").to_pylist()
RX = re.compile(r"licen[sc]e|creative\s*commons|\bCC[- ]BY|non[- ]?commercial|share[- ]?alike|no[- ]?deriv|terms of use|copyright", re.I)
res = collections.Counter(); ex = []
for u in U:
    if u["kind"] not in ("idf", "methods", "config", "other") and not (u["kind"] == "sdrf" and u["records"] < 5000): continue
    if u["read_output"] is None: continue
    res["units_" + u["kind"]] += 1
    for f in sorted(glob.glob(u["read_output"] + "/records/part-*.parquet")):
        t = pq.read_table(f, columns=["raw_record"]).column("raw_record").to_pylist()
        for b in t:
            if b is None: continue
            s = b.decode("utf-8", "replace"); res["records_" + u["kind"]] += 1
            m = RX.search(s)
            if m:
                res["hit_" + u["kind"]] += 1
                if len(ex) < 40: ex.append((u["kind"], u["exp"], m.group(0), s[max(0, m.start() - 100):m.end() + 100].strip()))
json.dump(dict(counts=res, examples=ex), open("out/lic_scan.json", "w"), indent=1)
print(res); [print(e) for e in ex[:12]]
