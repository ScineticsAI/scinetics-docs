"""Reviewer: ledger counts from the status tables + prefix-slice classification check (own code)."""
import glob, json, os, time
from multiprocessing import Pool
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq, pyarrow.dataset as ds
RV = "/nas/nas6/users/wzc/datasets/training-items-v1/_review-t9-09"; Z = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-09-zinc20-20261111"
red = json.load(open(RV + "/reduce.json")); pre = red["prefix_rows"]          # (tid, ord, key)
code = np.array(sorted({t * (1 << 32) + o for t, o, _ in pre}), dtype=np.int64)
def one(f):
    t = pq.read_table(f); tid = t["tid"].to_numpy().astype(np.int64); od = t["ord"].to_numpy().astype(np.int64); st = t["st"].to_numpy(); aux = t["aux"].to_numpy()
    cnt = np.bincount(st, minlength=5); c = tid * (1 << 32) + od
    m = np.isin(c, code); hit = list(zip(c[m].tolist(), st[m].tolist(), aux[m].tolist()))
    return cnt.tolist(), hit, len(st)
if __name__ == "__main__":
    cores = int(float(os.environ.get("RESOURCE_CPU_CORES", 8))); fs = sorted(glob.glob(Z + "/status/g*/b*.parquet")); t0 = time.time()
    tot = np.zeros(5, np.int64); hits = {}; n = 0
    with Pool(cores) as p:
        for cnt, hit, m in p.imap_unordered(one, fs, chunksize=4):
            tot += np.array(cnt); n += m
            for c, s, a in hit: hits[c] = (s, a)
    # PubChem keys with the prefix
    AI = ds.dataset("/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111/anchor_index", format="parquet"); pk = {}
    for b in AI.to_batches(columns=["cid", "inchikey"], batch_size=4_000_000):
        m = pc.starts_with(b["inchikey"], "QWX")
        if pc.any(m).as_py():
            for c_, k in zip(b["cid"].filter(m).to_pylist(), b["inchikey"].filter(m).to_pylist()): pk.setdefault(k, []).append(int(c_))
    byk = {}
    for t, o, k in pre: byk.setdefault(k, []).append((t, o))
    viol = dict(missing=0, n_first_ne_1=0, first_st_wrong=0, later_not_st1=0, st0_in_pubchem=0, st2_not_in_pubchem=0, st2_aux_not_min_cid=0, st2_cid_not_a_pubchem_row=0)
    cls = {}
    for k, locs in byk.items():
        locs.sort(); sts = []
        for t, o in locs:
            r = hits.get(t * (1 << 32) + o)
            if r is None: viol["missing"] += 1; sts.append(None); continue
            sts.append(r)
        if None in sts: continue
        first = sts[0]; inpc = k in pk
        cls[first[0]] = cls.get(first[0], 0) + 1
        if first[0] not in (0, 2, 3): viol["first_st_wrong"] += 1
        if any(s[0] != 1 for s in sts[1:]): viol["later_not_st1"] += 1
        if first[0] == 0 and inpc: viol["st0_in_pubchem"] += 1
        if first[0] == 2:
            if not inpc: viol["st2_not_in_pubchem"] += 1
            elif first[1] != min(pk[k]): viol["st2_aux_not_min_cid"] += 1
        if first[0] == 0 and first[1] != len(locs): viol["n_first_ne_1"] += 1       # aux = number of ZINC rows with this key
        if inpc and first[0] == 0: pass
    # keys in slice that are in PubChem but classified 0 handled above; also PubChem keys present in slice with st!=2
    json.dump(dict(status_counts=tot.tolist(), status_rows=int(n), files=len(fs), slice_keys=len(byk), slice_first_status=cls, violations=viol, pubchem_slice_keys=len(pk), secs=time.time() - t0), open(RV + "/status_check.json", "w"), indent=1)
