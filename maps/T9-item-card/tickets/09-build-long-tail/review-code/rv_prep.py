import json, sys
from rdkit import Chem, RDLogger
RDLogger.DisableLog("rdApp.*")
from rdkit.Chem import inchi
import pyarrow.parquet as pq
d = json.load(open("/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1/protected/molecules.json"))
smis = list(d["canonical"].keys()); keys = set(); bad = 0
for s in smis:
    m = Chem.MolFromSmiles(s)
    k = inchi.MolToInchiKey(m) if m else None
    if k: keys.add(k)
    else: bad += 1
t5 = set(pq.read_table("/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111/patch/isolation_hold/protected_keys.parquet")["inchikey"].to_pylist())
out = dict(n_smiles=len(smis), n_flat=len(d["flat"]), n_keys=len(keys), unparsed=bad, t9_05_keys=len(t5), equal_to_t9_05=(keys == t5), only_mine=len(keys - t5), only_t905=len(t5 - keys))
json.dump(sorted(keys), open(sys.argv[1] + "/P_keys.json", "w")); json.dump(out, open(sys.argv[1] + "/P_check.json", "w")); print(out)
