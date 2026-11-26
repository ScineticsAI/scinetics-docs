import glob, json, collections
D = "/nas/nas6/users/wzc/datasets/training-items-v1/_review-t9-09/scan"
tot = collections.Counter(); sp = collections.Counter(); pk = set(); prot_rows = 0; pre = []; ipre = []; bad = []
for f in sorted(glob.glob(D + "/t*.json")):
    d = json.load(open(f)); tot["files"] += 1
    for k in ("rows", "catalog_rows", "empty_keys", "items", "n_bytes", "n_chars", "items_with_protected_key"): tot[k] += d[k]
    if d["rows"] != d["catalog_rows"]: bad.append(d["tid"])
    for s, c in d["splits"].items(): sp[s] += c
    prot_rows += len(d["prot_rows"]); pk |= {k for _, k in d["prot_rows"]}
    pre += [(d["tid"], o, k) for o, k in d["prefix_rows"]]; ipre += d["item_prefix"]
print(dict(tot), dict(sp), "protected rows", prot_rows, "distinct protected keys in ZINC", len(pk), "rows!=catalog", bad[:5], len(bad))
print("prefix rows", len(pre), "distinct keys", len({k for _, _, k in pre}), "prefix own items", len(ipre))
json.dump(dict(tot=dict(tot), splits=dict(sp), protected_rows=prot_rows, protected_distinct=len(pk), prefix_rows=pre, item_prefix=ipre), open("/nas/nas6/users/wzc/datasets/training-items-v1/_review-t9-09/reduce.json", "w"))
