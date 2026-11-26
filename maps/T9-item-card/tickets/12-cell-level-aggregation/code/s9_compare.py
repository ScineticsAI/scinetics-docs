#!/usr/bin/env python3
"""T9-12: same-seed rebuild comparison. usage: s9_compare.py A B  (A = first build, B = fresh rebuild in another directory). Compares every stage output by content."""
import os, sys, json, glob, hashlib, multiprocessing as mp
import numpy as np, pyarrow.parquet as pq
A, B = sys.argv[1], sys.argv[2]
def jeq(p):
    a = json.load(open(A + p)); b = json.load(open(B + p))
    for d in (a, b): d.pop("secs", None)
    return a == b
def npz_eq(p):
    a = np.load(A + p); b = np.load(B + p)
    return sorted(a.files) == sorted(b.files) and all(np.array_equal(a[k], b[k]) for k in a.files)
def pq_eq(p):
    return pq.read_table(A + p).equals(pq.read_table(B + p))
def rel(root, sub, ext):
    return sorted(os.path.relpath(f, root) for f in glob.glob(f"{root}/{sub}/**/*{ext}", recursive=True) if "/_superseded" not in f)
def chk(args):
    kind, p = args
    try: return kind, p, {"json": jeq, "npz": npz_eq, "pq": pq_eq}[kind]("/" + p)
    except Exception as e: return kind, p, f"ERR {e}"
if __name__ == "__main__":
    tasks = []
    for sub, ext, kind in (("s1/mtx", ".npz", "npz"), ("s1/tab", ".json", "json"), ("s1/tab/gene_de", ".parquet", "pq"), ("s1/fastq", ".json", "json"), ("s2/mtx_unit", ".json", "json"), ("s2/gene_stats", ".parquet", "pq")):
        fa = rel(A, sub, ext); fb = rel(B, sub, ext)
        if sub == "s1/tab":
            fa = [f for f in fa if "/gene_de/" not in f]; fb = [f for f in fb if "/gene_de/" not in f]
        tasks += [(kind, f) for f in fa]
        if fa != fb: print("FILE SET DIFFERS", sub, len(fa), len(fb), flush=True)
    tasks += [("pq", "s2/symbols.parquet")] + [("pq", f"items/{x}/items.parquet") for x in ("exp", "gene", "run")] + [("pq", f"items/{x}/facets.parquet") for x in ("exp", "gene", "run")]
    P = int(float(os.environ.get("RESOURCE_CPU_CORES", 8)))
    ok = {}; bad = []
    with mp.Pool(P) as pool:
        for kind, p, r in pool.imap_unordered(chk, [(k, os.path.join(A, f) if False else f) for k, f in tasks], chunksize=8):
            top = p.split("/")[0] + "/" + (p.split("/")[1] if p.startswith("s") else "")
            ok.setdefault(top, [0, 0]); ok[top][0] += 1
            if r is True: ok[top][1] += 1
            else: bad.append((p, r))
    fa = {x: json.load(open(f"{A}/items/{x}.stats.json")) for x in ("exp", "gene", "run")}; fb = {x: json.load(open(f"{B}/items/{x}.stats.json")) for x in ("exp", "gene", "run")}
    stat = {x: dict(body_sha256_all=fa[x]["body_sha256_all"] == fb[x]["body_sha256_all"], facets_sha256_all=fa[x]["facets_sha256_all"] == fb[x]["facets_sha256_all"], items_parquet_bytes_sha256=fa[x]["items_sha256"] == fb[x]["items_sha256"], recipe_code_sha256=fa[x]["recipe_code_sha256"] == fb[x]["recipe_code_sha256"]) for x in fa}
    res = dict(A=A, B=B, files_compared={k: v[0] for k, v in ok.items()}, files_equal={k: v[1] for k, v in ok.items()}, unequal=bad[:20], n_unequal=len(bad), item_stats_equal=stat)
    json.dump(res, open(f"{A}/checks/rebuild_compare.json", "w"), indent=1, sort_keys=True); print(json.dumps(res, indent=1))
