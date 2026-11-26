#!/usr/bin/env python3
"""T9-12 stage 6: manifest.json (written last): inputs, code hashes, seed, file sizes and sha256 of items/, coverage/, checks/. usage: s6_manifest.py OUT [runs-json]"""
import os, sys, json, hashlib, glob, platform
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
def sh(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""): h.update(b)
    return h.hexdigest()
files = {}
for sub in ("items", "coverage", "checks"):
    for p in sorted(glob.glob(f"{OUT}/{sub}/**/*", recursive=True)):
        if os.path.isfile(p): files[os.path.relpath(p, OUT)] = dict(bytes=os.path.getsize(p), sha256=sh(p))
cnt = {}
for sub in ("s1/mtx", "s1/tab", "s1/fastq", "s2/mtx_unit", "s2/gene_stats"):
    n = 0; b = 0
    for dp, dn, fn in os.walk(f"{OUT}/{sub}"):
        for f in fn: n += 1; b += os.path.getsize(os.path.join(dp, f))
    cnt[sub] = dict(files=n, bytes=b)
code = {os.path.basename(p): sh(p) for p in sorted(glob.glob(HERE + "/*.py"))}
cat = "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/nas4-supplemental.parquet"
m = dict(build_id=os.path.basename(OUT), seed=20261112, recipes=dict(expr_pack=1, expr_gene=1, run_qc=1), pythonhashseed="0 (render and screen stages)", python=platform.python_version(),
         inputs=dict(catalog=cat, catalog_sha256=sh(cat), units_table_sha256=sh(HERE + "/../out/units.parquet")), stage_dirs=cnt, code_sha256=code, files=files,
         runs=json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None)
tmp = f"{OUT}/manifest.json.tmp"; json.dump(m, open(tmp, "w"), indent=1, sort_keys=True); os.replace(tmp, f"{OUT}/manifest.json"); print("manifest", len(files), "files")
