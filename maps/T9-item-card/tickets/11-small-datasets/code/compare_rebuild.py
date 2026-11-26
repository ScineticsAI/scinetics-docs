"""T9-11 same-seed check: OUT vs OUT-rebuild (built from L1 again by the full chain extract->lookup->resolve->build). Compares per table a hash of all columns except build_id, row counts, and that the files are separate inodes and newer."""
import glob, hashlib, json, os, sys
import pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
A = C.OUT; B = A + "-rebuild"; res = {}
def tab(root, pat, drop=("build_id",)):
    t = pa.concat_tables([pq.read_table(f) for f in sorted(glob.glob(root + pat))], promote_options="default")
    return t.drop([c for c in drop if c in t.column_names])
def h(t):
    t = t.sort_by([(t.column_names[0], "ascending")] + ([(t.column_names[1], "ascending")] if len(t.column_names) > 1 and t.column_names[0] != "item_id" else []))
    d = hashlib.sha256()
    for c in t.column_names: d.update(c.encode()); d.update(json.dumps(t[c].to_pylist(), default=str).encode())
    return d.hexdigest()
SEG = os.environ.get("T911_SEGMENT") == "qm9"
TABLES = (("qm9_items", "/patch/small-mol-qm9/items/part-*.parquet", "item_id"), ("qm9_facets", "/patch/small-mol-qm9/facets/part-*.parquet", "l1_record_id"), ("qm9_candidates", "/patch/qm9_reference_candidates/candidates.parquet", "l1_record_id"),
          ("qm9_status_r2", "/patch/qm9_reference_candidates/status_r2.parquet", "record_id"), ("qm9_alias", "/crossref/alias_qm9.parquet", "record_id")) if SEG else (("items", "/items/B/small-mol-v1/part-*.parquet", "item_id"), ("facets", "/facets/part-*.parquet", "item_id"), ("rec_status", "/resolve/rec_status.parquet", "record_id"),
                       ("alias", "/crossref/alias.parquet", "record_id"), ("held_keys", "/patch/isolation_hold/held_keys.parquet", "anchor_value"))
for name, pat, key in TABLES:
    a, b = tab(A, pat), tab(B, pat)
    a = a.sort_by(key); b = b.sort_by(key)
    res[name] = dict(rows_a=a.num_rows, rows_b=b.num_rows, equal=a.equals(b))
fa = sorted(glob.glob(A + ("/patch/small-mol-qm9/items/part-*.parquet" if SEG else "/items/B/small-mol-v1/part-*.parquet")))[0]; fb = fa.replace(A, B)
res["separate_files"] = dict(inode_a=os.stat(fa).st_ino, inode_b=os.stat(fb).st_ino, mtime_a=os.stat(fa).st_mtime, mtime_b=os.stat(fb).st_mtime, b_newer=os.stat(fb).st_mtime > os.stat(fa).st_mtime)
ra = sorted(glob.glob(A + "/rec/lbdd/*.parquet"))[0]; res["rec_file_separate"] = os.stat(ra).st_ino != os.stat(ra.replace(A, B)).st_ino
C.write_json(res, A + ("/checks/same_seed_qm9_segment.json" if SEG else "/checks/same_seed.json")); print(json.dumps(res, indent=1))
