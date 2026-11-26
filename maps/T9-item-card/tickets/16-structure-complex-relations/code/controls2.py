"""Positive controls for the item-level holds and the text screens, per split. usage: controls2.py OUT WORK TMP OUTJSON
(1) item-level holds of the compound pack: synthetic qc rows (planted records) run through the real builder `join_cpd.py` (bucket loop, real idx and protected register): a held train/dev/test CID must get state 4,
    a record carrying a protected InChIKey on an unheld item state 8, a connectivity conflict 9, a non-item CID 3, a clean record 1.
(2) holds that fired in the real builds: held-PDB-id entries with rows (ledger state 3) in ppi_interface and plinder_system; held CIDs with rows in qc / pubchem-3d (state 4); split counts of the hold lists.
(3) text13: up to 300 DISTINCT protected texts appended to real sections of each kind, sampled per split (train/dev/test, 100 each, hash order); real sections without the appended text must not hit; secret and PDB-id screens as before.
"""
import duckdb, glob, json, os, re, subprocess, sys
import pyarrow as pa, pyarrow.parquet as pq
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import t16lib as L
out, work, tmp, oj = sys.argv[1:5]
con = duckdb.connect(); con.execute("PRAGMA threads=8; PRAGMA memory_limit='30GB'"); R = {}
C = L.CPD
ht = con.execute("SELECT cid::BIGINT, inchikey FROM read_parquet('%s/patch/isolation_hold/held_cids.parquet') LIMIT 1" % C).fetchone()
hdt = con.execute("SELECT cid::BIGINT, inchikey, split FROM read_parquet('%s/patch/isolation_hold/held_dev_test.parquet') ORDER BY split LIMIT 2000" % C).fetchall()
dev = next(x for x in hdt if x[2] == "dev"); test = next(x for x in hdt if x[2] == "test")
clean = con.execute("SELECT cid, inchikey FROM read_parquet('%s/idx/cpd_items.parquet') WHERE NOT held ORDER BY cid LIMIT 3 OFFSET 1000" % work).fetchall()
prot_key = con.execute("SELECT inchikey FROM read_parquet('%s/patch/isolation_hold/protected_keys.parquet') LIMIT 1" % C).fetchone()[0]
rows = [("held-train", ht[0], ht[1]), ("held-dev", dev[0], dev[1]), ("held-test", test[0], test[1]), ("clean", clean[0][0], clean[0][1]),
        ("nonitem", 999999999999, "AAAAAAAAAAAAAA-UHFFFAOYSA-N"), ("conflict", clean[1][0], "ZZZZZZZZZZZZZZ-UHFFFAOYSA-N"), ("protected-key-unheld-item", clean[2][0], prot_key)]
exp = {"held-train": 4, "held-dev": 4, "held-test": 4, "clean": 1, "nonitem": 3, "conflict": 9, "protected-key-unheld-item": 8}
os.makedirs(tmp + "/raw/qc", exist_ok=True)
txt = "Quantum chemistry (control row)\nAtoms: 3 (1 heavy)\nC 0.000 0.000 0.000\n"
pq.write_table(pa.table({"record_id": ["ctl:%s" % r[0] for r in rows], "ordinal": list(range(len(rows))), "cid": [r[1] for r in rows], "inchikey": [r[2] for r in rows], "text": [txt] * len(rows),
                         "n_atoms": [3] * len(rows), "n_heavy": [1] * len(rows), "n_kept": [1] * len(rows), "state": ["ok"] * len(rows), "reason": [""] * len(rows)}), tmp + "/raw/qc/ctl.parquet")
subprocess.check_call([sys.executable, here + "/join_cpd.py", "qc_b3lyp", work, tmp, "0", "1"], stdout=subprocess.DEVNULL)
led = {r[0]: r[1] for r in con.execute("SELECT record_id, state FROM read_parquet('%s/ledger/qc_b3lyp/*.parquet', union_by_name=true)" % tmp).fetchall()}
R["item_holds_planted"] = {r[0]: dict(state=led.get("ctl:%s" % r[0]), expected=exp[r[0]], ok=led.get("ctl:%s" % r[0]) == exp[r[0]]) for r in rows}
R["hold_lists_by_split"] = dict(compound_pack_train=con.execute("SELECT count(*) FROM read_parquet('%s/patch/isolation_hold/held_cids.parquet')" % C).fetchone()[0],
    compound_pack_dev_test=dict(con.execute("SELECT split, count(*) FROM read_parquet('%s/patch/isolation_hold/held_dev_test.parquet') GROUP BY 1" % C).fetchall()),
    struct_pack_pdb=dict(con.execute("SELECT split, count(*) FROM read_parquet('%s/patch/hold/isolation_hold.parquet') GROUP BY 1" % L.STRUCT).fetchall()))
R["holds_fired_in_real_builds"] = {k: dict(con.execute("SELECT state, count(*) FROM read_parquet('%s/ledger/%s/*.parquet') WHERE state IN (3, 4) GROUP BY 1" % (out, k)).fetchall()) for k in ("qc_b3lyp", "ppi_interface", "plinder_system", "conformer3d-pubchem-3d", "conformer3d-zinc20-3d")}
R["held_cids_with_rows_in_segments"] = {k: con.execute("SELECT count(*) FROM read_parquet('%s/seg/%s/*.parquet', union_by_name=true) s JOIN (SELECT cid::VARCHAR c FROM read_parquet('%s/patch/isolation_hold/held_cids.parquet') UNION SELECT cid::VARCHAR FROM read_parquet('%s/patch/isolation_hold/held_dev_test.parquet')) h ON h.c = s.anchor_value WHERE s.anchor_ns = 'pubchem_cid'" % (out, k, C, C)).fetchone()[0] for k in ("qc_b3lyp", "conformer3d-pubchem-3d", "conformer3d-zinc20-3d")}
R["held_pdb_with_rows_in_segments"] = {k: con.execute("SELECT count(*) FROM read_parquet('%s/seg/%s/*.parquet', union_by_name=true) s JOIN read_parquet('%s/patch/hold/isolation_hold.parquet') h ON h.item_id = s.item_id" % (out, k, L.STRUCT)).fetchone()[0] for k in ("ppi_interface", "plinder_system")}
from ops.pool_mvp_v1 import screen_v1 as S
SC = S.Screener(S.B + "/screen-v1")
prot_texts = []
for lab, s in S.text_items():
    if len(S.words(s)) < 13: continue
    r = SC.text(s)
    if r is not None and r[0] == "HIT_EXACT": prot_texts.append(s)
    if len(prot_texts) >= 300: break
R["text13_distinct_protected_texts_used"] = len(set(prot_texts))
R["text13_per_split"] = {}
kinds = ["qc_b3lyp", "ppi_interface", "plinder_system", "afdb_train", "conformer3d-pubchem-3d", "conformer3d-zinc20-3d"]
for k in kinds:
    d = "%s/seg/%s/*.parquet" % (out, k); R["text13_per_split"][k] = {}
    for sp in ("train", "dev", "test"):
        base = [r[0] for r in con.execute("SELECT append_text FROM read_parquet('%s', union_by_name=true) WHERE split = '%s' AND append_text IS NOT NULL ORDER BY sha256('ctl2|' || item_id) LIMIT 100" % (d, sp)).fetchall()]
        neg = sum(1 for t in base if (SC.text(t) or ("",))[0] == "HIT_EXACT")
        pos = sum(1 for i, t in enumerate(base) if (SC.text(t + prot_texts[i % len(prot_texts)]) or ("",))[0] == "HIT_EXACT")
        R["text13_per_split"][k][sp] = dict(sections=len(base), real_hits=neg, with_distinct_protected_text_appended_hit_exact=pos)
json.dump(R, open(oj, "w"), indent=1); print(json.dumps(R, indent=1)[:3500])
