import glob, json, os, sys, collections
import pyarrow.parquet as pq
a, b, out = sys.argv[1:4]
fa = {os.path.basename(f): f for f in glob.glob(a + "/items/B/struct-pack-v1/*.parquet")}
n = d = 0; cause = collections.Counter(); kinds = collections.Counter(); ex = []
for f in sorted(glob.glob(b + "/items/B/struct-pack-v1/*.parquet")):
    ta = pq.read_table(fa[os.path.basename(f)], columns=["item_id", "content_sha256", "facets_total_by_kind", "facets_kept_by_kind"]).to_pydict()
    tb = pq.read_table(f, columns=["item_id", "content_sha256", "facets_total_by_kind", "facets_kept_by_kind"]).to_pydict()
    assert ta["item_id"] == tb["item_id"]
    for i in range(len(ta["item_id"])):
        n += 1
        if ta["content_sha256"][i] != tb["content_sha256"][i]:
            d += 1
            t, k = json.loads(ta["facets_total_by_kind"][i]), json.loads(ta["facets_kept_by_kind"][i])
            capped = [x for x in ("entity", "ligand", "uniprot", "literature") if t.get(x, 0) > k.get(x, 0)]
            cause["entity/ligand/uniprot/literature cap applied (seed-dependent selection)" if capped else "NO cap applied, differs anyway"] += 1
            for x in capped: kinds[x] += 1
            if not capped and len(ex) < 5: ex.append(ta["item_id"][i])
json.dump(dict(items_compared=n, items_differing=d, cause=dict(cause), capped_kinds=dict(kinds), unexplained_examples=ex), open(out, "w"), indent=1)
print(open(out).read())
