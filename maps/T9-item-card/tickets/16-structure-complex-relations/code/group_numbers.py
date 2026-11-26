"""Numbers for the T9-16 group list: v2 inventory records (T9-01 inventory.csv) and v3 catalog units.parquet (records, bytes, aliases).
Reads only units.parquet (10 MB) and inventory.csv. Output: group-numbers.csv"""
import csv, collections, pyarrow.parquet as pq, json, sys
INV = "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/01-coverage-inventory/inventory.csv"
CAT = "/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet"
G = ["zinc20-3d","pubchem-3d","crossdocked2020-v1-3","crossdocked2020-v1-3--ppiref","ppiref","proteina-training-index","pubchemqc-jcim2017-b3lyp","source-3361f6950cf1","source-d5915ab673d7","source-0975d15c28a0","pdbbind"]
inv = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
for r in csv.DictReader(open(INV)):
    if r["group"] in G:
        a = inv[r["group"]][(r["rule"], r["disposition"], r["type"])]; a[0] += int(r["records"]); a[1] += int(r["dedup_flag_records"] or 0)
cat = collections.defaultdict(lambda: [0, 0, 0])
for r in pq.read_table(CAT, columns=["dataset","records","bytes"]).to_pylist():
    if r["dataset"] in G:
        a = cat[r["dataset"]]; a[0] += 1; a[1] += r["records"]; a[2] += r["bytes"] or 0
w = csv.writer(open("group-numbers.csv", "w")); w.writerow(["group","source","rule","disposition","type","records","dedup_flag_records","units","bytes"])
for g in G:
    for (rule, disp, typ), (n, d) in sorted(inv[g].items()):
        w.writerow([g, "inventory-v2", rule, disp, typ, n, d, "", ""])
    if g in cat: w.writerow([g, "catalog-v3", "", "", "", cat[g][1], "", cat[g][0], cat[g][2]])
    w.writerow([g, "inventory-total", "", "", "", sum(v[0] for v in inv[g].values()), "", "", ""])
