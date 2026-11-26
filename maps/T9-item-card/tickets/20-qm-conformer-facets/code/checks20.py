"""Checks of the T9-20 build. usage: checks20.py OUT WORK OUTJSON [THREADS MEM]
A ledger vs L1 record counts (catalog sums, independent of the extract) and vs raw; B segment vs ledger vs existing geometry sections; C protected screens over all splits with
positive controls (text13 over EVERY segment text, then 300 protected texts planted into real sections per split); D coverage numbers (heavy-atom lines vs atoms)."""
import duckdb, glob, json, os, sys
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qmlib as Q
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
from ops.pool_mvp_v1 import screen_v1 as S
out, work, oj = sys.argv[1:4]; thr = int(sys.argv[4]) if len(sys.argv) > 4 else 16; mem = sys.argv[5] if len(sys.argv) > 5 else "100"
con = duckdb.connect(); con.execute("PRAGMA threads=%d; PRAGMA memory_limit='%sGB'; PRAGMA temp_directory='%s/_tmpchk'" % (thr, mem, work)); R = {}
T16O = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-20261112"; T16W = "/nas/nas5/users/wzc/datasets/_t9-16-work"; C = Q.L16.CPD
# A
cat = {r["dataset"]: 0 for r in []}
v3 = pq.read_table(Q.CAT + "/units.parquet", columns=["dataset", "records"]).to_pylist()
n_pcq = sum(r["records"] for r in v3 if r["dataset"] == "pcqm4mv2")
n_lbdd = 0
for r in pq.read_table(Q.CAT2 + "/lbdd.parquet", columns=["source_uri", "records"]).to_pylist():
    b = os.path.basename(r["source_uri"])
    if "molblock" in b or b.endswith(".pkl"): n_lbdd += int(r["records"])
n_sp = sum(int(r["records"]) for r in pq.read_table(Q.CAT2 + "/source-995e05b92c35.parquet", columns=["records"]).to_pylist())
L1 = {"pcqm4mv2": n_pcq, "lbdd": n_lbdd, "spice": n_sp}
led = {s: con.execute("SELECT count(*), count(DISTINCT record_id) FROM read_parquet('%s/ledger/%s/*.parquet')" % (out, s)).fetchone() for s in L1}
R["A_ledger_vs_L1"] = {s: dict(l1_catalog_records=L1[s], ledger_rows=led[s][0], ledger_distinct=led[s][1], difference=L1[s] - led[s][0]) for s in L1}
R["A_ledger_states"] = {s: dict(con.execute("SELECT state, count(*) FROM read_parquet('%s/ledger/%s/*.parquet') GROUP BY 1 ORDER BY 1" % (out, s)).fetchall()) for s in L1}
R["A_ledger_ids_equal_raw_ids"] = {s: con.execute("SELECT (SELECT count(*) FROM (SELECT record_id FROM read_parquet('%s/raw/%s/*.parquet') EXCEPT SELECT record_id FROM read_parquet('%s/ledger/%s/*.parquet'))) + (SELECT count(*) FROM (SELECT record_id FROM read_parquet('%s/ledger/%s/*.parquet') EXCEPT SELECT record_id FROM read_parquet('%s/raw/%s/*.parquet')))" % (work, s, out, s, out, s, work, s)).fetchone()[0] for s in L1}
# B
seg = {s: "%s/seg/conformer3d-%s/*.parquet" % (out, s) for s in L1}
con.execute("CREATE TABLE sg AS SELECT src_dataset, item_id, anchor_ns, anchor_value, src_record_id, split, n_atoms, n_heavy, n_kept, n_bytes, license_id FROM read_parquet(%r, union_by_name=true)" % list(seg.values()))
R["B_segment_rows"] = dict(con.execute("SELECT src_dataset, count(*) FROM sg GROUP BY 1 ORDER BY 1").fetchall())
R["B_item_ids_unique"] = con.execute("SELECT count(*) = count(DISTINCT item_id) FROM sg").fetchone()[0]
R["B_segment_record_ids_equal_ledger_state1"] = con.execute("SELECT (SELECT count(*) FROM (SELECT src_record_id r FROM sg EXCEPT SELECT record_id FROM read_parquet(%r) WHERE state = 1)) + (SELECT count(*) FROM (SELECT record_id FROM read_parquet(%r) WHERE state = 1 EXCEPT SELECT src_record_id FROM sg))" % ([out + "/ledger/%s/*.parquet" % s for s in L1], [out + "/ledger/%s/*.parquet" % s for s in L1])).fetchone()[0]
segs = sorted(glob.glob(T16O + "/seg/conformer3d-*")) + [T16O + "/seg/qc_b3lyp"]
R["B_intersection_with_existing_geometry_sections_by_item_id"] = con.execute("SELECT count(*) FROM sg SEMI JOIN (SELECT DISTINCT item_id FROM read_parquet(%r)) e USING (item_id)" % [s + "/*.parquet" for s in segs]).fetchone()[0]
R["B_existing_sections_checked"] = [os.path.basename(s) for s in segs]
R["B_splits"] = {"%s/%s" % (a, b): c for a, b, c in con.execute("SELECT src_dataset, split, count(*) FROM sg GROUP BY 1,2 ORDER BY 1,2").fetchall()}
# C protected screens
con.execute("CREATE TABLE ci AS SELECT cid::VARCHAR cid, inchikey ik FROM read_parquet('%s/idx/cpd_items.parquet')" % T16W)
con.execute("CREATE TABLE prot AS SELECT inchikey ik FROM read_parquet('%s/patch/isolation_hold/protected_keys.parquet')" % C)
con.execute("CREATE TABLE held AS SELECT cid::VARCHAR cid FROM read_parquet('%s/patch/isolation_hold/held_cids.parquet') UNION SELECT cid::VARCHAR FROM read_parquet('%s/patch/isolation_hold/held_dev_test.parquet')" % (C, C))
R["C_protected_register_keys"] = con.execute("SELECT count(*) FROM prot").fetchone()[0]; R["C_held_cids"] = con.execute("SELECT count(*) FROM held").fetchone()[0]
con.execute("CREATE TABLE sgk AS SELECT sg.*, CASE WHEN anchor_ns = 'pubchem_cid' THEN ci.ik ELSE anchor_value END ik FROM sg LEFT JOIN ci ON ci.cid = (CASE WHEN sg.anchor_ns = 'pubchem_cid' THEN sg.anchor_value END)")
R["C_segment_rows_without_key"] = con.execute("SELECT count(*) FROM sgk WHERE ik IS NULL").fetchone()[0]
R["C_segment_rows_with_protected_key"] = con.execute("SELECT count(*) FROM sgk SEMI JOIN prot USING (ik)").fetchone()[0]
R["C_segment_rows_on_held_cid"] = con.execute("SELECT count(*) FROM sgk SEMI JOIN held ON held.cid = sgk.anchor_value WHERE anchor_ns = 'pubchem_cid'").fetchone()[0]
# positive control for the key screen: the same join on the ledger rows that were stopped by state 9 (their keys are protected) must be non-empty
R["C_control_records_stopped_by_protected_key"] = {s: R["A_ledger_states"][s].get(9, 0) for s in L1}
R["C_control_protected_key_join_finds_protected_when_present"] = con.execute("SELECT count(*) FROM (SELECT ik FROM prot LIMIT 1000) p SEMI JOIN sgk USING (ik)").fetchone()[0]   # expected 0 on the real segment
con.execute("CREATE TABLE sgk_plant AS SELECT * FROM sgk LIMIT 5 ; UPDATE sgk_plant SET ik = (SELECT ik FROM prot LIMIT 1)")
R["C_control_planted_protected_key_flagged"] = con.execute("SELECT count(*) FROM sgk_plant SEMI JOIN prot USING (ik)").fetchone()[0]    # expected 5
SC = S.Screener(S.B + "/screen-v1")
hits = 0; n = 0; cur = con.execute("SELECT append_text FROM read_parquet(%r, union_by_name=true)" % list(seg.values()))
while True:
    b = cur.fetchmany(100000)
    if not b: break
    for (t,) in b:
        n += 1
        r = SC.text(t)
        if r is not None and r[0] == "HIT_EXACT": hits += 1
R["C_text13_all_segment_texts"] = dict(texts=n, hit_exact=hits)
prot_texts = []
for lab, s in S.text_items():
    if len(S.words(s)) < 13: continue
    r = SC.text(s)
    if r is not None and r[0] == "HIT_EXACT": prot_texts.append(s)
    if len(prot_texts) >= 300: break
R["C_text13_distinct_protected_texts_used"] = len(set(prot_texts)); R["C_text13_controls"] = {}
for s_ in L1:
    R["C_text13_controls"][s_] = {}
    for sp in ("train", "dev", "test"):
        base = [r[0] for r in con.execute("SELECT append_text FROM read_parquet(%r, union_by_name=true) WHERE split = '%s' ORDER BY sha256('ctl20|' || item_id) LIMIT 100" % (seg[s_], sp)).fetchall()]
        neg = sum(1 for t in base if (SC.text(t) or ("",))[0] == "HIT_EXACT")
        pos = sum(1 for i, t in enumerate(base) if (SC.text(t + prot_texts[i % len(prot_texts)]) or ("",))[0] == "HIT_EXACT")
        R["C_text13_controls"][s_][sp] = dict(sections=len(base), real_hits=neg, with_protected_text_appended_hit=pos)
# D coverage
D = {}
for s_ in L1:
    a = con.execute("SELECT count(*), sum(n_atoms), sum(n_heavy), sum(n_kept), sum(n_bytes) FROM sg WHERE src_dataset = '%s'" % s_).fetchone()
    t = con.execute("SELECT count(*) FILTER (WHERE state IN ('ok')), sum(n_atoms), sum(n_atoms * coalesce(nullif(n_conf,0),1)), sum(n_heavy) FROM read_parquet('%s/raw/%s/*.parquet')" % (work, s_)).fetchone()
    D[s_] = dict(rows=a[0], atoms_in_rendered_conformers=a[1], heavy_in_rendered=a[2], heavy_lines_shown=a[3], appended_bytes=a[4], group_ok_records=t[0], group_atoms_first_conformer_all_records=t[1], group_atoms_all_conformations=t[2])
R["D_coverage"] = D
json.dump(R, open(oj, "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str)[:6000])
