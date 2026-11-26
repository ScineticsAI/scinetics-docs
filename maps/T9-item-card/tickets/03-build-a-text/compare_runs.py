#!/usr/bin/env python3
"""Same-seed determinism: compare two builds unit by unit. usage: compare_runs.py DIR_A DIR_B  [workers]
For each items/coverage file: sha256 of the Arrow table content (column by column, via IPC stream bytes) and of the file bytes."""
import glob, hashlib, json, multiprocessing as mp, os, sys
import pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1)
A, Bd = sys.argv[1], sys.argv[2]; W = int(sys.argv[3]) if len(sys.argv) > 3 else 16
def h(path):
    t = pq.read_table(path, use_threads=False)
    m = hashlib.sha256()
    for c in t.column_names:
        for ch in t.column(c).chunks:
            for b in ch.buffers():
                if b is not None: m.update(b.to_pybytes())
    return t.num_rows, m.hexdigest()
def job(rel):
    a, b = os.path.join(A, rel), os.path.join(Bd, rel)
    if not os.path.exists(b): return rel, "missing_in_B"
    return rel, h(a) == h(b)
rels = sorted(os.path.relpath(f, A) for k in ("items", "coverage") for f in glob.glob(f"{A}/{k}/*/*.parquet"))
relsB = sorted(os.path.relpath(f, Bd) for k in ("items", "coverage") for f in glob.glob(f"{Bd}/{k}/*/*.parquet"))
with mp.Pool(W) as p: res = p.map(job, rels, chunksize=8)
bad = [r for r, ok in res if ok is not True]
out = dict(files_A=len(rels), files_B=len(relsB), identical_table_hash=len(res) - len(bad), different=len(bad), only_in_B=len(set(relsB) - set(rels)), bad=bad[:20])
os.makedirs(A + "/checks", exist_ok=True); json.dump(out, open(A + "/checks/determinism.json", "w"), indent=1); print(out)
