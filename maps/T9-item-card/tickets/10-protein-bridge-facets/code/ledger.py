#!/usr/bin/env python3
"""T9-10 ledger: per source unit, final record state = Phase A state, with candidate records resolved by the Phase B outcomes (best priority).
Writes OUT/ledger/<src_id>.parquet (columns: s int8 per record in ordinal order) and OUT/ledger-stats/<src_id>.json (counts per state, run count).
Units with rule 'out:*' get a constant state S_OUT and the rule text as reason; lookup units: referenced if the term id is the name source of a candidate facet.
usage: ledger.py PROCS"""
import glob, json, multiprocessing as mp, os, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pyarrow as pa, pyarrow.dataset as ds, pyarrow.parquet as pq
import common as C, extlib as X
PRIO = {10: 7, 11: 6, 12: 5, 13: 4, 18: 3, 14: 2, 17: 1}
G = {}


def used_sets():
    """ids used by candidate rows: read from OUT/lookups_used.json (written by used_sets.py)"""
    d = json.load(open(C.OUT + "/lookups_used.json"))
    return set(d["go"]), set(d["pf"])


def init():
    G["su"] = pq.read_table(C.OUT + "/src_units.parquet").to_pylist()
    G["out"] = ds.dataset(sorted(glob.glob(C.OUT + "/build/outcome/b*.parquet")), format="parquet")
    G["goterm"], G["go_src"] = X.obo_terms(); G["pfn"], G["pf_src"] = X.pfam_names()


def do_unit(sid):
    fin = "%s/ledger-stats/%05d.json" % (C.OUT, sid)
    if os.path.exists(fin):
        return sid, None
    u = G["su"][sid]; n = u["records"]; rule = u["rule"]
    if rule.startswith("out:"):
        st = np.full(n, X.S_OUT, np.int8); reason = rule
    elif rule.startswith("lookup"):
        st = np.full(n, X.S_LOOK_UNUSED, np.int8); reason = "lookup"
        if rule == "lookup_go_obo":
            used = {g for g in G["go_used"]}
            for gid, (nm, ns, ob, od) in G["goterm"].items():
                if gid in used and od >= 0: st[od] = X.S_LOOK_USED
        else:
            for pf, (sh, de, cn, od) in G["pfn"].items():
                if pf in G["pf_used"] and od >= 0: st[od] = X.S_LOOK_USED
    else:
        st = pq.read_table("%s/state/%05d.parquet" % (C.OUT, sid))["s"].to_numpy().copy(); reason = rule
        cand = np.nonzero(st == X.S_CAND)[0]
        miss = 0
        if len(cand):
            t = G["out"].to_table(filter=ds.field("src") == sid)
            o = t["ord"].to_numpy(); s_ = t["state"].to_numpy()
            best = np.zeros(n, np.int8); bp = np.zeros(n, np.int8)
            pr = np.array([PRIO.get(int(x), 0) for x in range(32)], np.int8)
            sp = pr[s_]
            idx = np.lexsort((sp, o))                      # last of each ord = best priority
            o2 = o[idx]; s2 = s_[idx]
            last = np.ones(len(o2), bool); last[:-1] = o2[1:] != o2[:-1]
            best[o2[last]] = s2[last]
            hit = best[cand] != 0
            st[cand[hit]] = best[cand[hit]]
            miss = int((~hit).sum())
            if miss: st[cand[~hit]] = 99
    cnt = {int(k): int(v) for k, v in zip(*np.unique(st, return_counts=True))}
    runs = int(1 + (st[1:] != st[:-1]).sum()) if n else 0
    C.atomic_write(pa.table({"s": st}), "%s/ledger/%05d.parquet" % (C.OUT, sid))
    r = dict(src_id=sid, dataset=u["dataset"], group=u["group"], rule=rule, records=n, counts=cnt, runs=runs)
    os.makedirs(os.path.dirname(fin), exist_ok=True)
    tmp = fin + ".tmp%d" % os.getpid(); json.dump(r, open(tmp, "w")); os.replace(tmp, fin)
    return sid, r


def safe(sid):
    try:
        return do_unit(sid)
    except Exception:
        return sid, {"error": traceback.format_exc()[-1200:]}


if __name__ == "__main__":
    procs = int(sys.argv[1]); su = pq.read_table(C.OUT + "/src_units.parquet").to_pylist()
    si, sc = C.shard()
    jobs = [r["src_id"] for r in su if r["src_id"] % sc == si]
    err = 0; t0 = time.time()
    G["go_used"], G["pf_used"] = used_sets()
    print("used sets", len(G["go_used"]), len(G["pf_used"]), round(time.time() - t0, 1), flush=True)
    with mp.get_context("fork").Pool(procs, initializer=init) as pool:
        for sid, r in pool.imap_unordered(safe, jobs, chunksize=4):
            if r and "error" in r: err += 1; print("ERROR", sid, r["error"], flush=True)
    print("done", len(jobs), "errors", err, round(time.time() - t0, 1)); sys.exit(1 if err else 0)
