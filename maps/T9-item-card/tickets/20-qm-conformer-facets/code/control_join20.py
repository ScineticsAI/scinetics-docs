"""Positive controls for the join stage: planted records (real keys taken from the build's ledger/raw, one per expected state) run through the REAL qm_join.py.
usage: control_join20.py OUT WORK CTLWORK CTLOUT OUTJSON   -> step 1 writes CTLWORK/raw/ct/ctl.parquet; step 2 (this script, 'check') compares the control ledger.
       control_join20.py plant OUT WORK CTLWORK ;  control_join20.py check CTLOUT OUTJSON"""
import duckdb, json, os, sys
import pyarrow as pa, pyarrow.parquet as pq
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import qmlib as Q
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
from ops.pool_mvp_v1 import screen_v1 as S
EXP = {"ctl:clean": 1, "ctl:dup_pcq": 1, "ctl:dup_lbdd": 6, "ctl:protected_key": 9, "ctl:has_geometry": 5, "ctl:conn_only": 3, "ctl:no_item": 2, "ctl:bad": 11, "ctl:multi": 12, "ctl:text13": 7, "ctl:secret": 8}
if sys.argv[1] == "plant":
    out, work, cw = sys.argv[2:5]
    con = duckdb.connect()
    def pick(state, src="pcqm4mv2", off=0):
        return con.execute("SELECT r.key FROM read_parquet('%s/raw/%s/*.parquet') r JOIN read_parquet('%s/ledger/%s/*.parquet') l USING (record_id) WHERE l.state = %d ORDER BY sha256('ctl|' || r.record_id) LIMIT 1 OFFSET %d" % (work, src, out, src, state, off)).fetchone()[0]
    k1, k2, k3 = pick(1, off=0), pick(1, off=1), pick(1, off=2); kg = pick(5); kp = pick(9)
    kc = k1[:15] + "ZZZZZZZZZZ" + k1[25:]
    prot = None
    SC = S.Screener(S.B + "/screen-v1")
    for lab, s in S.text_items():
        if len(S.words(s)) >= 13 and (SC.text(s) or ("",))[0] == "HIT_EXACT": prot = s; break
    ok_t = "3D conformer (control; computed, not measured):\nAtoms: 3 (1 heavy)\nC 0.000 0.000 0.000\n"
    rows = [("ctl:clean", "pcqm4mv2", k2, "ok", ok_t), ("ctl:dup_pcq", "pcqm4mv2", k3, "ok", ok_t), ("ctl:dup_lbdd", "lbdd", k3, "ok", ok_t),
            ("ctl:protected_key", "pcqm4mv2", kp, "ok", ok_t), ("ctl:has_geometry", "pcqm4mv2", kg, "ok", ok_t), ("ctl:conn_only", "pcqm4mv2", kc, "ok", ok_t),
            ("ctl:no_item", "pcqm4mv2", "AAAAAAAAAAAAAA-UHFFFAOYSA-N", "ok", ok_t), ("ctl:bad", "pcqm4mv2", "", "bad", ""), ("ctl:multi", "spice", "", "multi", ""),
            ("ctl:text13", "pcqm4mv2", k1, "ok", ok_t + prot), ("ctl:secret", "lbdd", k1 if False else pick(1, src="lbdd", off=0), "ok", ok_t + "password = hunter2abc\n")]
    os.makedirs(cw + "/raw/ct", exist_ok=True)
    cols = ["src", "record_id", "ordinal", "key", "state", "reason", "n_atoms", "n_heavy", "n_kept", "n_bonds", "n_conf", "text"]
    t = {"src": [r[1] for r in rows], "record_id": [r[0] for r in rows], "ordinal": pa.array(range(len(rows)), pa.int64()), "key": [r[2] for r in rows], "state": [r[3] for r in rows], "reason": [""] * len(rows)}
    for c in ("n_atoms", "n_heavy", "n_kept", "n_bonds", "n_conf"): t[c] = pa.array([3 if c == "n_atoms" else 1 if c in ("n_heavy", "n_kept") else 0] * len(rows), pa.int32())
    t["text"] = [r[4] for r in rows]
    pq.write_table(pa.table(t), cw + "/raw/ct/ctl.parquet"); print("planted", len(rows), "protected text used:", prot[:60] if prot else None)
else:
    cout, oj = sys.argv[2:4]
    con = duckdb.connect()
    led = {}
    for s in Q.SRCRANK:
        for rid, st in con.execute("SELECT record_id, state FROM read_parquet('%s/ledger/%s/*.parquet')" % (cout, s)).fetchall(): led[rid] = st
    R = {k: dict(expected=v, got=led.get(k), ok=led.get(k) == v) for k, v in EXP.items()}
    R["all_ok"] = all(v["ok"] for v in R.values()); json.dump(R, open(oj, "w"), indent=1); print(json.dumps(R, indent=1))
