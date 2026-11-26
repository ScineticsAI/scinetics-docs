"""T9-15 shared paths. Read-only inputs; outputs only under OUT (nas6)."""
import os
OUT = os.environ.get("T915_OUT", "/nas/nas6/users/wzc/datasets/training-items-v1/t9-15-cpd-facets-20261112")
P05 = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111"
PC = "/nas/nas5/users/wzc/datasets/pubchem-cid/l1/20261102-schema-v2-scale-slim-v1"
PCU = {"smiles": "6170e12bd64d1e5b7edd", "pmid": "686661a07b8e2063c73b", "date": "900d6c837b3bf18f5f81",
       "iupac": "9582e1a7566a17985a0a", "synonym": "972447f0de26425d1e12", "title": "e940962317e8c84caa51"}
PC_DUP = {"smiles": "eb376aba55adc4723", "date": "ad31d4d1673058a16", "iupac": "7ee69b6504075beed", "synonym": "e512685ca0846e3bd", "title": "c5106a22b4823476"}
W1L1 = "/nas/nas2/users/wzc/datasets/w1-nonprotein/l1"
L2W1 = "/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1"
PY = "/nas/nas8/users/wzc/envs/scinetics-data/bin/python"
def pc_glob(kind):
    return f"{PC}/input-{PCU[kind]}/records/part-*.parquet"
