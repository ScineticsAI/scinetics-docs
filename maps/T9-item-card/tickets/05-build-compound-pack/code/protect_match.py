"""J7: protected molecules (T1-18 screen-v1 register) vs pack anchors by FULL InChIKey (RDKit keys of the register's canonical SMILES).
Writes OUT/patch/isolation_hold/{protected_keys,held_cids,matched_dev_test}.parquet, units.json, match_stats.json."""
import glob, json, os, sys, time
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cpdlib as L
from rdkit import Chem, RDLogger
from rdkit.Chem import inchi
RDLogger.DisableLog("rdApp.*")
OUT = os.environ.get("T905_OUT", "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111")
PROT = "/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1/protected/molecules.json"
P = OUT + "/patch/isolation_hold"; os.makedirs(P, exist_ok=True)
T0 = time.time(); R = {}
pm = json.load(open(PROT)); keys = {}; n_parse = 0
for smi, src in pm["canonical"].items():
    m = Chem.MolFromSmiles(smi)
    if m is None: continue
    n_parse += 1; k = inchi.MolToInchiKey(m)
    if k: keys.setdefault(k, []).append(src.split("#")[0])
R["register"] = dict(path=PROT, canonical_smiles=len(pm["canonical"]), parsed=n_parse, distinct_inchikeys=len(keys))
pq.write_table(pa.table({"inchikey": sorted(keys), "sources": [";".join(sorted(set(keys[k]))[:4]) for k in sorted(keys)]}), P + "/protected_keys.parquet")
k14 = {k[:14] for k in keys}
cl, il, ul, rl = [], [], [], []
fl = sorted(glob.glob(OUT + "/anchor_index/u*.parquet"))
for f in fl:
    t = pq.read_table(f, columns=["cid", "inchikey", "unit_id", "unit_row"])
    cl.append(t["cid"].to_pylist()); il.append(t["inchikey"].to_pylist()); ul.append(t["unit_id"].to_pylist()); rl.append(t["unit_row"].to_pylist())
best = {}                                   # canonical row per cid = lowest (unit file order, unit_row)
for fi, (c, i, u, r) in enumerate(zip(cl, il, ul, rl)):
    for cc, ii, uu, rr in zip(c, i, u, r):
        if ii and cc not in best: best[cc] = (ii, uu, rr)
R["anchors_with_key"] = len(best)
full = {c: v for c, v in best.items() if v[0] in keys}
conn = {c: v for c, v in best.items() if v[0][:14] in k14}
def by_split(d):
    o = {}
    for c in d: o[L.split_of("pubchem_cid", c)] = o.get(L.split_of("pubchem_cid", c), 0) + 1
    return o
R["full_key_items"] = len(full); R["full_key_by_split"] = by_split(full)
R["connectivity_level_items"] = len(conn); R["connectivity_by_split"] = by_split(conn)
held = sorted((c, v) for c, v in full.items() if L.split_of("pubchem_cid", c) == "train")
pq.write_table(pa.table({"cid": [c for c, _ in held], "inchikey": [v[0] for _, v in held], "unit_id": [v[1] for _, v in held], "unit_row": pa.array([v[2] for _, v in held], pa.int64())}), P + "/held_cids.parquet")
dt = sorted((c, v) for c, v in full.items() if L.split_of("pubchem_cid", c) != "train")
pq.write_table(pa.table({"cid": [c for c, _ in dt], "inchikey": [v[0] for _, v in dt], "split": [L.split_of("pubchem_cid", c) for c, _ in dt]}), P + "/matched_dev_test.parquet")
json.dump(sorted({v[1] for _, v in held}), open(P + "/units.json", "w"))
pq.write_table(pa.table({"cid": [c for c, _ in dt], "inchikey": [v[0] for _, v in dt], "unit_id": [v[1] for _, v in dt], "unit_row": pa.array([v[2] for _, v in dt], pa.int64()), "split": [L.split_of("pubchem_cid", c) for c, _ in dt]}), P + "/held_dev_test.parquet")
json.dump(sorted({v[1] for _, v in dt}), open(P + "/units_dev_test.json", "w"))
R["held_dev_test_items"] = len(dt)
R["held_train_items"] = len(held); R["units_with_held"] = len({v[1] for _, v in held}); R["seconds"] = time.time() - T0
json.dump(R, open(P + "/match_stats.json", "w"), indent=1); print(json.dumps(R, indent=1))
