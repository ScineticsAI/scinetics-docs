#!/usr/bin/env python3
"""T9-10 J1b: merge accmap/*.npz -> sorted arrays in OUT/maps: prim_key.npy (int64 sorted), prim_part.npy (int32), prim_ord.npy (int64);
sec_key.npy sorted, sec_target.npy (primary code, or -1 if the secondary has >1 distinct primaries), sec_n.npy (distinct primaries).
Also checks: duplicate primary keys, total records. usage: j1b_merge.py"""
import glob, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import common as C
t0 = time.time()
fs = sorted(glob.glob(C.OUT + "/accmap/p*.npz"))
K, P, O, SK, SO = [], [], [], [], []
nrec = nno = nbad = 0
for f in fs:
    pid = int(os.path.basename(f)[1:6]); z = np.load(f)
    K.append(z["keys"]); O.append(z["ords"]); P.append(np.full(len(z["keys"]), pid, np.int32))
    SK.append(z["sec_keys"]); SO.append(z["sec_owner"])
    nrec += int(z["n_records"][0]); nno += int(z["n_noacc"][0]); nbad += int(z["n_sec_bad"][0])
K = np.concatenate(K); O = np.concatenate(O); P = np.concatenate(P)
o = np.argsort(K, kind="stable"); K = K[o]; O = O[o]; P = P[o]; del o
dup = int((K[1:] == K[:-1]).sum())
os.makedirs(C.OUT + "/maps", exist_ok=True)
for n, a in (("prim_key", K), ("prim_ord", O), ("prim_part", P)):
    np.save(C.OUT + "/maps/%s.npy" % n, a)
SK = np.concatenate(SK); SO = np.concatenate(SO)
o = np.lexsort((SO, SK)); SK = SK[o]; SO = SO[o]
# distinct (sec, owner) pairs
keep = np.ones(len(SK), bool); keep[1:] = (SK[1:] != SK[:-1]) | (SO[1:] != SO[:-1]); SK = SK[keep]; SO = SO[keep]
first = np.ones(len(SK), bool); first[1:] = SK[1:] != SK[:-1]
idx = np.nonzero(first)[0]; cnt = np.diff(np.append(idx, len(SK)))
sk_u = SK[idx]; tgt = SO[idx].copy(); tgt[cnt > 1] = -1
np.save(C.OUT + "/maps/sec_key.npy", sk_u); np.save(C.OUT + "/maps/sec_target.npy", tgt); np.save(C.OUT + "/maps/sec_n.npy", cnt.astype(np.int32))
# a secondary that is also a primary key resolves as primary (rule PRIMARY first); count them
also_prim = int(np.isin(sk_u, K).sum())
res = dict(parts=len(fs), records=nrec, no_accession=nno, primaries=int(len(K)), duplicate_primary_keys=dup, secondary_tokens_bad=nbad,
           secondary_distinct_tokens=int(len(sk_u)), secondary_unique_owner=int((cnt == 1).sum()), secondary_multi_owner=int((cnt > 1).sum()),
           secondary_also_primary=also_prim, seconds=round(time.time() - t0, 1))
json.dump(res, open(C.OUT + "/maps/summary.json", "w"), indent=1)
print(json.dumps(res))
