"""T9-19 open-item counts (review fixes): (a) full breakdown of the epistasis `no_domain_key` bucket by source file extension; (b) rendered jglaser and BindingDB records whose ligand key shares the
connectivity layer (first 14 characters) with a protected molecule (counted, not held). Output results/open_items.json."""
import collections, glob, json, os, sys
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t919 as T
O = T.OUT; R = {}
led = pq.read_table(f"{O}/ledger/final/protein-epistasis.parquet"); ids = {r for r, s in zip(led["record_id"].to_pylist(), led["state"].to_pylist()) if s == "no_domain_key"}
c = collections.Counter(); ex = collections.Counter()
for f in glob.glob(f"{O}/rec/epi/*.parquet"):
    t = pq.read_table(f, columns=["record_id", "src", "kind"])
    for r, s, k in zip(t["record_id"].to_pylist(), t["src"].to_pylist(), t["kind"].to_pylist()):
        if r in ids: e = s.rsplit(".", 1)[-1] if "." in os.path.basename(s) else "(none)"; c[e] += 1
R["no_domain_key_total"] = len(ids); R["by_extension"] = dict(c.most_common())
R["csv_tsv_rows"] = c["csv"] + c["tsv"]; R["csv_tsv_share"] = R["csv_tsv_rows"] / len(ids); R["non_csv_tsv"] = len(ids) - R["csv_tsv_rows"]
prot = {k[:14] for k in pq.read_table(f"{O}/idx/protected_keys.parquet")["inchikey"].to_pylist()}
for g, sub, col in (("jglaser-binding-affinity", "jglaser", "inchikey"), ("bindingdb", "bdb", "c:Ligand InChI Key")):
    l = pq.read_table(f"{O}/ledger/final/{g}.parquet"); ren = {r for r, s in zip(l["record_id"].to_pylist(), l["state"].to_pylist()) if s == "rendered"}; n = 0
    for f in glob.glob(f"{O}/rec/{sub}/*.parquet"):
        t = pq.read_table(f, columns=["record_id", col])
        n += sum(1 for r, k in zip(t["record_id"].to_pylist(), t[col].to_pylist()) if r in ren and k and k[:14] in prot)
    R["rendered_connectivity_shared_with_protected_" + sub] = n; R["rendered_" + sub] = len(ren)
T.write_json(R, os.path.dirname(os.path.abspath(__file__)) + "/../results/open_items.json"); print(json.dumps(R, indent=1))
