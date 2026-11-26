import os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable, "-s"] + sys.argv)
import glob, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import pyarrow.parquet as pq, structlib as S, build_struct as B
from ops.l1_v3 import reader
O = "/nas/nas6/users/wzc/datasets/training-items-v1/struct-pack-s20261111"
def get(dirx, sub, item_id):
    for f in sorted(glob.glob("%s/items/B/%s/*.parquet" % (dirx, sub))):
        t = pq.read_table(f, columns=["item_id", "l1_record_id", "build_seed", "recipe_version", "drop_line_sha256_json", "content_sha256", "facets_truncated"]).to_pylist()
        for r in t:
            if r["item_id"] == item_id: return r
for name, d, sub, iid in (("v1_3EFW", O, "struct-pack-v1", "B:pdb:3EFW"), ("v1_2JJ1_truncated", O, "struct-pack-v1", "B:pdb:2JJ1"), ("v2_protected", O + "/patch", "struct-pack-v2-protected", None)):
    if iid is None:
        f = sorted(glob.glob(d + "/items/B/%s/*.parquet" % sub))[0]; iid = pq.read_table(f, columns=["item_id"])["item_id"][0].as_py()
    r = get(d, sub, iid)
    m = reader.read_record(r["l1_record_id"]); a = reader.children(r["l1_record_id"], "atoms")
    b = B.build_item(m, m["src_rest_text"], B.atoms_dict([S.filter_atoms(a)]), r["build_seed"], r["recipe_version"], drop=frozenset(json.loads(r["drop_line_sha256_json"])))
    assert hashlib.sha256(b["body"].encode()).hexdigest() == r["content_sha256"]
    body = b["body"]; lines = body.split("\n")
    shown = "\n".join(lines[:60] + ["... [%d lines of the body not shown in this sample file]" % max(0, len(lines) - 80)] + lines[-20:]) if len(lines) > 90 else body
    open("samples/%s.txt" % name, "w").write("# item %s, recipe_version %d, content_sha256 %s, truncated=%s (sha256 of the full body verified against the item table)\n%s" % (iid, r["recipe_version"], r["content_sha256"], r["facets_truncated"], shown))
    print(name, iid, len(body))
