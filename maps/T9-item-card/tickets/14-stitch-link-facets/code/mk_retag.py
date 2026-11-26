"""T9-14: licence registry (item layer, this ticket's own) and retag table next to the pack. Strings and evidence pointers are READ from the T9-05 registry
t913 (which copies T9-13's licence table); nothing is typed here. Every v4 item has a PubChem base, so the item class is the strictest of its sources:
INTERNAL_RESEARCH_USER_APPROVED (PubChem C01, STITCH C03, BindingDB C02 are research-only class; Rhea/PubChemQC/SPICE CLEAN_ALLOW).
Writes TICKET/item-license-registry.json and OUT/patch/license_retag_t914/retag.parquet (item_id, tag_class, source_ids).  usage: mk_retag.py"""
import glob, json, os, sys
import pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = json.load(open(T + "/../05-build-compound-pack/item-license-registry.t913.json"))
CODE = {"pubchem": "C01", "bindingdb": "C02", "stitch": "C03", "rhea": "C04", "pubchemqc": "C05", "spice": "C06"}
reg = dict(pack=os.path.basename(C.OUT), licence_use=src["licence_use"], basis=src["basis"], derived_from=T + "/../05-build-compound-pack/item-license-registry.t913.json",
           sources={k: src["sources"][k] for k in sorted(set(CODE.values()))}, rule="item class = strictest tag of the sources whose facets are in the item; every item has a PubChem base (C01), so every item is INTERNAL_RESEARCH_USER_APPROVED")
json.dump(reg, open(T + "/item-license-registry.json", "w"), indent=1)
rank = {"CLEAN_ALLOW": 0, "INTERNAL_RESEARCH_USER_APPROVED": 1}
tab = []
for f in sorted(glob.glob(C.OUT + "/items/v4/u*.parquet")):
    t = pq.read_table(f, columns=["item_id", "license_ids"])
    for i, l in zip(t["item_id"].to_pylist(), t["license_ids"].to_pylist()):
        ids = sorted(CODE[x] for x in json.loads(l))
        cls = max((reg["sources"][c]["tag_class"] for c in ids), key=lambda x: rank[x])
        tab.append((i, cls, ",".join(ids)))
d = C.OUT + "/patch/license_retag_t914"; os.makedirs(d, exist_ok=True)
pq.write_table(pa.table({"item_id": [r[0] for r in tab], "tag_class": [r[1] for r in tab], "source_ids": [r[2] for r in tab]}), d + "/retag.parquet", compression="zstd")
import collections
print(len(tab), collections.Counter(r[1] for r in tab))
