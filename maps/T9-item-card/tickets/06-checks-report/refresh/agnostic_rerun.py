#!/usr/bin/env python3
"""rerun of the T9 verification scripts edited to be catalog-agnostic (default-row payload -> columns=['payload'] / reader.payload), on the DRAFT catalog set explicitly, and compare with their stored results.
usage: agnostic_rerun.py  (executor job; each script in its own single-threaded process through run_builder.py, which redirects writes into the checks dir)"""
import json, os, subprocess, sys, time
H = os.path.dirname(os.path.abspath(__file__)); TK = "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/"; CHK = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-06-checks-20261111/refresh/builder-out/agnostic/"   # under builder-out so run_builder does not redirect these paths again
DR = "/nas/nas3/users/wzc/datasets/_catalog-v3-draft"; PY = "/nas/nas8/users/wzc/envs/scinetics-data/bin/python"; R6 = "/nas/nas6/users/wzc/datasets/training-items-v1/"
os.makedirs(CHK, exist_ok=True); os.makedirs(CHK + "stats", exist_ok=True)
def J(p): return json.load(open(p))
def sub(d, keys): return {k: d[k] for k in keys}
def run(name, cwd, script, args, out, stored, cmp):
    t = time.time(); env = dict(os.environ, L1_V3_CATALOG=DR, PYTHONHASHSEED="0", PYTHONPATH="", OMP_NUM_THREADS="1")
    p = subprocess.run([PY, "-s", H + "/run_builder.py", script] + args, cwd=cwd, capture_output=True, text=True, env=env, timeout=3600)
    r = dict(name=name, script=script.replace(TK, ""), L1_V3_CATALOG=DR, rc=p.returncode, seconds=round(time.time() - t, 1), stderr_tail=p.stderr[-300:], stdout_tail=p.stdout[-200:])
    try:
        new = J(out); old = J(stored); a, b = cmp(new), cmp(old); r.update(rerun=a, stored=b, equal=(a == b), stored_file=stored.replace(TK, ""))
    except Exception as e: r.update(equal=False, error="%s %s" % (type(e).__name__, str(e)[:200]))
    RES.append(r); print(json.dumps(r, default=str)[:600], flush=True)
RES = []
ONLY = os.environ.get("T906_AGN_ONLY")
_run = run
def run(name, *a):
    if not ONLY or any(k in name for k in ONLY.split(";")): _run(name, *a)
C10 = TK + "10-protein-bridge-facets/code"
# replay_ext.py: the two stored runs (build/facets layout) cannot be rerun as they are: the pack was consolidated to facets/B/prot-pack-v3 and `build/` no longer exists (sampled 0 in the first attempt of this job).
# What the edit changes is srcrow(): compare the edited srcrow() payload with a direct read_record(...)["payload"] on 150 sampled source records (draft catalog)
P16 = R6 + "t9-16-facets-20261112"
run("replay_append qc_b3lyp (500)", TK + "16-structure-complex-relations/code", TK + "16-structure-complex-relations/code/replay_append.py", ["qc_b3lyp", P16, "500", "20261112"], "/nas/nas3/users/wzc/datasets/training-items-v1/t9-06-checks-20261111/refresh/builder-out/16-structure-complex-relations__replay-qc_b3lyp.json", P16 + "/stats/replay-qc_b3lyp.json", lambda d: sub(d, ["n", "identical", "mismatches"]))
RV = TK + "16-structure-complex-relations/review-20261112/"
run("rv_c.py (qc reviewer replay, 400)", RV, RV + "rv_c.py", [CHK + "rv_c.json"], CHK + "rv_c.json", RV + "rv_c.json", lambda d: d["replay"])
run("rv_h.py (ppi + plinder reviewer replay, 300 each)", RV, RV + "rv_h.py", [CHK + "rv_h.json"], CHK + "rv_h.json", RV + "rv_h.json", lambda d: {"ppi": sub(d["ppi_reader_replay"], ["entries", "identical", "differ"]), "plinder": {k: d["plinder_reader_replay"].get(k) for k in ("n", "identical", "differ")}})
run("rv_h.py ORIGINAL (.pre-agnostic) same run", RV, RV + "rv_h.py.pre-agnostic", [CHK + "rv_h_orig.json"], CHK + "rv_h_orig.json", RV + "rv_h.json", lambda d: {"ppi": sub(d["ppi_reader_replay"], ["entries", "identical", "differ"]), "plinder": {k: d["plinder_reader_replay"].get(k) for k in ("n", "identical", "differ")}})
run("rv_replay.py (zinc 300 + pmc-oa 300)", TK + "09-build-long-tail/review-code", TK + "09-build-long-tail/review-code/rv_replay.py", [], "/nas/nas3/users/wzc/datasets/training-items-v1/t9-06-checks-20261111/refresh/builder-out/09-build-long-tail__replay_review.json", R6 + "_review-t9-09/replay_review.json", lambda d: {k: sub(v, ["n", "ok", "mismatches"]) for k, v in d.items()})
run("zinc_check.replay via zinc_replay_wrapper (n=300, seed 31338)", TK + "06-checks-report/code", TK + "06-checks-report/code/zinc_replay_wrapper.py", ["300", "31338", CHK + "zinc_check_replay_300.json"], CHK + "zinc_check_replay_300.json", "/nas/nas3/users/wzc/datasets/training-items-v1/t9-06-checks-20261111/replay-zinc-zinc.sub.json", lambda d: {"mismatches": d.get("mismatches", d.get("bad"))})

sys.path.insert(0, C10); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data/ops")
try:
    import random, pyarrow.parquet as pq2
    import replay_ext as RE
    su = pq2.read_table("/nas/nas6/users/wzc/datasets/training-items-v1/t9-10-prot-facets-20261111/src_units.parquet").to_pylist(); rng = random.Random(20261112); eq = n = 0; per = {}
    for _ in range(150):
        sid = rng.randrange(len(su)); u = su[sid]; o = rng.randrange(max(1, u["records"])) if "records" in u else 0
        try:
            _, rec = RE.srcrow(su, sid, o); pre, w = RE.X.rid_fmt(u["output"], u["layout"]); rid = pre + (str(o).zfill(w) if w else str(o))
            d = RE.reader.read_record(rid, dataset=u["dataset"]); same = json.dumps(rec, sort_keys=True, default=str) == json.dumps(d, sort_keys=True, default=str) or (rec.get("payload") is not None and json.dumps(rec.get("payload"), sort_keys=True, default=str) == json.dumps(d.get("payload"), sort_keys=True, default=str))   # whole row equal, or (v3 typed row completed by srcrow) the payload equal to the direct read of the same record
            n += 1; eq += same; per.setdefault(u["dataset"], [0, 0]); per[u["dataset"]][0] += 1; per[u["dataset"]][1] += same
        except Exception as e: per.setdefault("ERR " + type(e).__name__ + " " + str(e)[:80], [0, 0])[0] += 1
    RES.append(dict(name="replay_ext.srcrow (edited) vs direct read_record payload, 150 source records", L1_V3_CATALOG=DR, n=n, equal_payload=eq, by_dataset=per, equal=(n > 0 and eq == n)))
except Exception as e: RES.append(dict(name="replay_ext.srcrow equivalence", equal=False, error="%s %s" % (type(e).__name__, str(e)[:300])))
# final_screen.py:67: the screen itself scans every RNA unit (not cheap); the edited line is a 25-id positive control: equivalence of the old and the new read on the same ids
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data/ops"); os.environ["L1_V3_CATALOG"] = DR
import pyarrow.parquet as pq, glob
from l1_v3 import reader
cat = pq.read_table("/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/nas4-supplemental.parquet", columns=["key", "source_uri", "output"]).to_pylist()
u0 = [c for c in cat if c["source_uri"].endswith("Sequences_Test.fa")][0]; f0 = sorted(glob.glob(u0["output"] + "/records/part-*.parquet"))[0]
ids = [x for x in pq.read_table(f0, columns=["record_id"]).column(0).to_pylist() if x.startswith(u0["key"])][:25]
eq = sum(reader.read_record(i, dataset="nas4-supplemental", columns=None)["payload"]["sequence"] == reader.read_record(i, dataset="nas4-supplemental", columns=["payload"])["payload"]["sequence"] for i in ids)
RES.append(dict(name="final_screen.py:67 read (old columns=None vs new columns=['payload'], 25 positive-control ids)", L1_V3_CATALOG=DR, n=len(ids), equal_sequences=eq, equal=(eq == len(ids) and len(ids) > 0), reader_sha256=__import__("hashlib").sha256(open(reader.__file__, "rb").read()).hexdigest()))
json.dump(RES, open(CHK + "agnostic-rerun.json", "w"), indent=1, default=str); print("done", sum(1 for r in RES if r.get("equal")), "equal of", len(RES), flush=True); os._exit(0)
