#!/usr/bin/env python3
"""T9-10 J1a: per UniProt L1 part -> accession codes. Output OUT/accmap/p{part_id:05d}.npz (keys, ords, sec_keys, sec_owner).
part_id = index in list_parts() (same order as T9-04). Re-run safe (skips finished parts). usage: j1_accmap.py PROCS"""
import json, multiprocessing as mp, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
import common as C
pa.set_cpu_count(1)


def work(a):
    pid, ds, unit, part = a
    fin = "%s/accmap/p%05d.npz" % (C.OUT, pid)
    if os.path.exists(fin):
        return pid, -1
    t = pq.read_table(unit + "/records/" + part, columns=["accession", "src_secondary_accessions", "ordinal"])
    acc = t["accession"].to_pylist()
    keep = [i for i, x in enumerate(acc) if x]
    ords = np.array(t["ordinal"].to_pylist(), dtype=np.int64)
    sec = t["src_secondary_accessions"].to_pylist()
    keys = C.enc_array([acc[i] for i in keep])
    sk, so = [], []
    for i in keep:
        for s in sec[i] or []:
            sk.append(s); so.append(acc[i])
    ok = [j for j, s in enumerate(sk) if C.ACC_RE.match(s)]
    skc = C.enc_array([sk[j] for j in ok]) if ok else np.zeros(0, np.int64)
    soc = C.enc_array([so[j] for j in ok]) if ok else np.zeros(0, np.int64)
    os.makedirs(os.path.dirname(fin), exist_ok=True)
    tmp = fin + ".tmp%d.npz" % os.getpid()
    np.savez(tmp, keys=keys, ords=ords[keep], sec_keys=skc, sec_owner=soc,
             n_records=np.array([t.num_rows]), n_noacc=np.array([t.num_rows - len(keep)]), n_sec_bad=np.array([len(sk) - len(ok)]))
    os.replace(tmp, fin)
    return pid, t.num_rows


if __name__ == "__main__":
    procs = int(sys.argv[1])
    parts = C.list_parts()
    si, sc = C.shard()
    jobs = [(i,) + p for i, p in enumerate(parts) if i % sc == si]
    print("shard %d/%d parts=%d of %d" % (si, sc, len(jobs), len(parts)), flush=True)
    if si == 0:
        os.makedirs(C.OUT + "/accmap", exist_ok=True)
        pq.write_table(pa.table({"part_id": list(range(len(parts))), "dataset": [p[0] for p in parts], "unit": [p[1] for p in parts], "part": [p[2] for p in parts]}),
                       C.OUT + "/parts.parquet.tmp"); os.replace(C.OUT + "/parts.parquet.tmp", C.OUT + "/parts.parquet")
    t0 = time.time(); n = 0
    with mp.get_context("fork").Pool(procs) as pool:
        for pid, r in pool.imap_unordered(work, jobs):
            n += 1
    print("done", n, "parts", round(time.time() - t0, 1), "s", flush=True)
