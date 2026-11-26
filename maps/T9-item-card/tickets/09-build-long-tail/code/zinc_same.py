"""Same-seed rebuild comparison: OUT (original) vs OUT2 (fresh A, B, pc and C-subset; nothing copied or skipped). Compares logical content, not file bytes."""
import glob, hashlib, json, os, sys
import numpy as np, pyarrow.parquet as pq
A = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-09-zinc20-20261111"; B = A + "-rebuild2"
def th(f):
    t = pq.read_table(f); h = hashlib.sha256()
    for c in t.column_names: h.update(np.ascontiguousarray(t[c].to_numpy()).tobytes())
    return h.hexdigest(), t.num_rows
res = dict(kb_files=0, kb_equal=0, status_files=0, status_equal=0, status_rows=0, stats_b_equal=0, stats_b=0, pc_files=0, pc_equal=0, c_subset=0, c_equal=0, c_items=0, mismatches=[])
for sub, key in (("kb", "kb_"), ("pc", "pc_")):
    for f in sorted(glob.glob(f"{A}/{sub}/b*/c*.parquet")):
        g = f.replace(A, B); res[key + "files"] += 1
        ok = os.path.exists(g) and th(f) == th(g)
        res[key + "equal"] += ok
        if not ok: res["mismatches"].append(f)
for f in sorted(glob.glob(f"{A}/status/g*/b*.parquet")):
    g = f.replace(A, B); res["status_files"] += 1; a = th(f); ok = os.path.exists(g) and a == th(g); res["status_equal"] += ok; res["status_rows"] += a[1]
    if not ok: res["mismatches"].append(f)
for f in sorted(glob.glob(f"{A}/stats_b/b*.json")):
    g = f.replace(A, B); a = json.load(open(f)); res["stats_b"] += 1
    ok = os.path.exists(g) and {k: v for k, v in a.items() if k != "seconds"} == {k: v for k, v in json.load(open(g)).items() if k != "seconds"}; res["stats_b_equal"] += ok
for g in sorted(glob.glob(f"{B}/stats_c/t*.json")):
    b = json.load(open(g)); a = json.load(open(g.replace(B, A))); res["c_subset"] += 1; res["c_items"] += b["items"]
    ok = a["table_hash"] == b["table_hash"] and a["items"] == b["items"] and a["reasons"] == b["reasons"]; res["c_equal"] += ok
    if not ok: res["mismatches"].append(g)
res["all_equal"] = res["kb_equal"] == res["kb_files"] and res["status_equal"] == res["status_files"] and res["stats_b_equal"] == res["stats_b"] and res["pc_equal"] == res["pc_files"] and res["c_equal"] == res["c_subset"] and res["c_subset"] > 0
json.dump(res, open(A + "/checks/same_seed.json", "w"), indent=1); print(json.dumps(res, indent=1)[:2000])
