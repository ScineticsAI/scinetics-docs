#!/usr/bin/env python3
"""Read-only: licence-like labels in dataset names, catalog rows, every unit manifest.json, and README/LICENSE-type files next to the source paths, for the 11 A groups.
usage: license_labels.py OUT.json"""
import collections, glob, json, multiprocessing as mp, os, re, sys
import pyarrow.parquet as pq
CAT = "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/"
A = ["pubmed", "biorxiv-abstracts-api-partial", "biorxiv-europe-pmc", "pes2o-v3", "pmc-common-pile", "finefineweb", "fineweb-edu-sample-10bt", "moltextnet", "uspto-rxn-interleaved", "pmc-oa-xml-txt-partial", "source-ccf889fe6089"]
PAT = re.compile(r"(licen[sc]e|cc[-_ ]by|creative commons|\bby-nc|\bnc-sa|non-?commercial|noncommercial|share-?alike|no-?deriv|copyright)", re.I)
NCSAND = re.compile(r"(cc[-_ ]?by[-_ ]?(nc|sa|nd)|\bby-(nc|sa|nd)|\bnc-(sa|nd)|non-?commercial|noncommercial|share-?alike|no-?deriv)", re.I)
def scan_manifest(a):
    ds, p = a
    try: s = open(p, errors="ignore").read()
    except Exception: return ds, None
    out = []
    for m in PAT.finditer(s): out.append((m.group(0).lower(), s[max(0, m.start() - 50):m.end() + 70].replace("\n", " ")))
    return ds, out
def docs_near(a):
    ds, d = a; res = []
    for pdir in (d, os.path.dirname(d)):
        try: fs = os.listdir(pdir)
        except Exception: continue
        for f in fs:
            if re.search(r"readme|licen[cs]e|card|notice|terms", f, re.I) and os.path.isfile(os.path.join(pdir, f)):
                try: t = open(os.path.join(pdir, f), errors="ignore").read(6000)
                except Exception: continue
                res.append((os.path.join(pdir, f), [m.group(0) for m in NCSAND.finditer(t)][:5], re.findall(r"^license:.*$", t, re.M)[:2]))
    return ds, res
if __name__ == "__main__":
    jobs = []; docs = []; res = {}
    for ds in A:
        rows = pq.read_table(CAT + ds + ".parquet").to_pylist(); r = res.setdefault(ds, dict(units=len(rows), catalog_hits=[], manifest_units_read=0, manifest_hit_counts=collections.Counter(), manifest_examples={}, manifest_ncsand=0, docs=[]))
        for row in rows:
            for k, v in row.items():
                if isinstance(v, str) and PAT.search(v) and len(r["catalog_hits"]) < 5: r["catalog_hits"].append((k, v[:150]))
            jobs.append((ds, row["output"] + "/manifest.json"))
        for d in sorted({os.path.dirname(x["source_uri"]) for x in rows if x["source_uri"].startswith("/")})[:6]: docs.append((ds, d))
        r["name_hit"] = bool(NCSAND.search(ds))
    with mp.Pool(32) as p:
        for ds, out in p.imap_unordered(scan_manifest, jobs, chunksize=8):
            if out is None: continue
            r = res[ds]; r["manifest_units_read"] += 1
            if any(NCSAND.search(c) for _, c in out): r["manifest_ncsand"] += 1
            for k, c in out:
                r["manifest_hit_counts"][k] += 1; r["manifest_examples"].setdefault(k, c)
        for ds, d in p.imap_unordered(docs_near, docs): res[ds]["docs"] += d
    for r in res.values(): r["manifest_hit_counts"] = dict(r["manifest_hit_counts"])
    json.dump(res, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    for ds, r in res.items(): print(ds, r["units"], r["manifest_units_read"], r["manifest_hit_counts"], "ncsand_in_manifest", r["manifest_ncsand"], "docs", [(d[0], d[1], d[2]) for d in r["docs"]][:3])
