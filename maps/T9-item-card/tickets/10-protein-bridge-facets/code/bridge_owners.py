#!/usr/bin/env python3
"""T9-10: additive table of the owner entries of the multi-owner secondary accessions -> BR/secondary-accessions/multi_owner_secondaries.parquet (secondary_accession, owner_accessions list)."""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pyarrow as pa
import common as C
sk = np.load(C.OUT + "/maps/sec_key.npy"); sn = np.load(C.OUT + "/maps/sec_n.npy")
multi = sk[sn > 1]
K, O = [], []
for f in sorted(glob.glob(C.OUT + "/accmap/p*.npz")):
    z = np.load(f); m = np.isin(z["sec_keys"], multi)
    K.append(z["sec_keys"][m]); O.append(z["sec_owner"][m])
K = np.concatenate(K); O = np.concatenate(O)
o = np.lexsort((O, K)); K = K[o]; O = O[o]
keep = np.ones(len(K), bool); keep[1:] = (K[1:] != K[:-1]) | (O[1:] != O[:-1]); K = K[keep]; O = O[keep]
own = {}
for k, ow in zip(K.tolist(), O.tolist()): own.setdefault(k, []).append(C.dec(ow))
assert len(own) == len(multi) and all(len(v) == int(sn[sk == k][0]) for k, v in list(own.items())[:50])
t = pa.table({"secondary_accession": [C.dec(k) for k in own], "owner_accessions": list(own.values()), "n_owner_entries": [len(v) for v in own.values()]})
C.atomic_write(t, C.BRIDGE_OUT + "/secondary-accessions/multi_owner_secondaries.parquet")
print(len(own), "multi-owner secondaries; max owners", max(len(v) for v in own.values()))
