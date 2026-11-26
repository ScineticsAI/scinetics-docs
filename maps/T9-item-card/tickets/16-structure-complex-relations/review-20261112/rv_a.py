"""Reviewer's own check of the qc_b3lyp segment (independent of the worker's join code). Counts only; never prints texts or the evidence record."""
import duckdb, glob, json, os, re, sys, time
O = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-20261112"
C = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111"
ROOT = "/nas/nas6/users/wzc/datasets/pubchemqc-jcim2017-b3lyp/l1/20261103-pg12-logical"
OUT = sys.argv[1]
con = duckdb.connect(); con.execute("PRAGMA threads=16; PRAGMA memory_limit='48GB'; PRAGMA temp_directory='%s/_tmp'" % os.path.dirname(OUT))
R = {}; t0 = time.time()
files = sorted(glob.glob(ROOT + "/input-*/records/part-*.parquet"))
R["l1_units"] = len(glob.glob(ROOT + "/input-*")); R["l1_files"] = len(files)
# only the named scalar fields of the pg12-logical rows are read
con.execute("""CREATE TABLE l1 AS SELECT record_id, ordinal, payload.cid::BIGINT cid, regexp_replace(json_extract_string(payload.data, '$.inchikey'), '\s+$', '') ik,
  json_extract_string(payload.data, '$.optimization.done') done, strlen(payload.data) nbytes FROM read_parquet(%r)""" % files)
R["l1_rows"] = con.execute("SELECT count(*) FROM l1").fetchone()[0]
R["l1_distinct_record_id"] = con.execute("SELECT count(DISTINCT record_id) FROM l1").fetchone()[0]
R["l1_distinct_cid"] = con.execute("SELECT count(DISTINCT cid) FROM l1").fetchone()[0]
R["l1_null_ik"] = con.execute("SELECT count(*) FROM l1 WHERE ik IS NULL OR ik=''").fetchone()[0]
R["l1_null_done"] = con.execute("SELECT count(*) FROM l1 WHERE done IS NULL").fetchone()[0]
R["l1_payload_bytes"] = con.execute("SELECT sum(nbytes) FROM l1").fetchone()[0]
# ledger
con.execute("CREATE TABLE led AS SELECT record_id, state FROM read_parquet('%s/ledger/qc_b3lyp/*.parquet')" % O)
R["ledger_rows"] = con.execute("SELECT count(*) FROM led").fetchone()[0]
R["ledger_distinct"] = con.execute("SELECT count(DISTINCT record_id) FROM led").fetchone()[0]
R["ledger_states"] = dict(con.execute("SELECT state, count(*) FROM led GROUP BY 1 ORDER BY 1").fetchall())
R["l1_not_in_ledger"] = con.execute("SELECT count(*) FROM l1 WHERE record_id NOT IN (SELECT record_id FROM led)").fetchone()[0]
R["ledger_not_in_l1"] = con.execute("SELECT count(*) FROM led WHERE record_id NOT IN (SELECT record_id FROM l1)").fetchone()[0]
# pack side (own read of the pack tables)
con.execute("CREATE TABLE it AS SELECT anchor_value::BIGINT cid, item_id, content_sha256 h, split, recipe_version rv FROM read_parquet('%s/items/build3/*.parquet')" % C)
R["items"] = con.execute("SELECT count(*) FROM it").fetchone()[0]; R["items_distinct_cid"] = con.execute("SELECT count(DISTINCT cid) FROM it").fetchone()[0]
con.execute("CREATE TABLE held AS SELECT cid::BIGINT cid FROM read_parquet('%s/patch/isolation_hold/held_cids.parquet') UNION SELECT cid::BIGINT FROM read_parquet('%s/patch/isolation_hold/held_dev_test.parquet')" % (C, C))
R["held_cids"] = con.execute("SELECT count(*) FROM held").fetchone()[0]
con.execute("CREATE TABLE prot AS SELECT inchikey FROM read_parquet('%s/patch/isolation_hold/protected_keys.parquet')" % C)
R["protected_keys"] = con.execute("SELECT count(*) FROM prot").fetchone()[0]
con.execute("CREATE TABLE ai AS SELECT cid::BIGINT cid, inchikey FROM read_parquet('%s/anchor_index/*.parquet')" % C)
# own state assignment (priority as documented in the ticket group list: bad, no_item, held, dup, protected key)
con.execute("""CREATE TABLE own AS SELECT l.record_id, l.cid, l.ik, l.done, i.item_id, i.h, i.split, (h.cid IS NOT NULL) isheld, (p.inchikey IS NOT NULL) protik,
   row_number() OVER (PARTITION BY l.cid ORDER BY l.record_id) rk FROM l1 l LEFT JOIN it i ON i.cid = l.cid LEFT JOIN held h ON h.cid = l.cid LEFT JOIN prot p ON p.inchikey = l.ik""")
R["own_counts"] = dict(con.execute("""SELECT CASE WHEN done IS NULL OR ik IS NULL THEN 'bad' WHEN item_id IS NULL THEN 'no_item' WHEN isheld THEN 'held' WHEN rk>1 THEN 'dup' WHEN protik THEN 'protected_key' ELSE 'ok' END s, count(*) FROM own GROUP BY 1""").fetchall())
R["own_vs_ledger"] = [(a, b, n) for a, b, n in con.execute("""SELECT CASE WHEN done IS NULL OR ik IS NULL THEN 'bad' WHEN item_id IS NULL THEN 'no_item' WHEN isheld THEN 'held' WHEN rk>1 THEN 'dup' WHEN protik THEN 'protected_key' ELSE 'ok' END s, d.state, count(*) FROM own o JOIN led d USING (record_id) GROUP BY 1,2 ORDER BY 1,2""").fetchall()]
# all-rows controls: protected keys among ALL L1 rows by cid (any anchor key of the cid) and by the record key
R["ctl_rows_record_ik_protected"] = con.execute("SELECT count(*) FROM own WHERE protik").fetchone()[0]
R["ctl_rows_held_cid"] = con.execute("SELECT count(*) FROM own WHERE isheld").fetchone()[0]
R["ctl_rows_held_and_protik"] = con.execute("SELECT count(*) FROM own WHERE isheld AND protik").fetchone()[0]
R["ctl_rows_protik_not_held"] = con.execute("SELECT count(*) FROM own WHERE protik AND NOT isheld AND item_id IS NOT NULL").fetchone()[0]
R["ctl_rows_protik_no_item"] = con.execute("SELECT count(*) FROM own WHERE protik AND item_id IS NULL").fetchone()[0]
# segment
con.execute("CREATE TABLE seg AS SELECT * FROM read_parquet('%s/seg/qc_b3lyp/*.parquet')" % O)
R["seg_rows"] = con.execute("SELECT count(*) FROM seg").fetchone()[0]
R["seg_distinct_item"] = con.execute("SELECT count(DISTINCT item_id) FROM seg").fetchone()[0]
R["seg_distinct_src_record"] = con.execute("SELECT count(DISTINCT src_record_id) FROM seg").fetchone()[0]
R["seg_not_in_l1"] = con.execute("SELECT count(*) FROM seg WHERE src_record_id NOT IN (SELECT record_id FROM l1)").fetchone()[0]
R["seg_vs_ledger_state1"] = [con.execute("SELECT count(*) FROM led WHERE state=1").fetchone()[0], con.execute("SELECT count(*) FROM seg s JOIN led d ON d.record_id=s.src_record_id WHERE d.state=1").fetchone()[0]]
R["seg_item_matches_cid"] = con.execute("SELECT count(*) FROM seg s JOIN own o ON o.record_id=s.src_record_id JOIN it i ON i.cid=o.cid WHERE i.item_id=s.item_id AND s.anchor_value=o.cid::VARCHAR AND s.base_sha256=i.h AND s.split=i.split").fetchone()[0]
R["seg_sha_ok"] = con.execute("SELECT count(*) FROM seg WHERE sha256(append_text)=append_sha256 AND strlen(append_text)=n_bytes").fetchone()[0]
R["seg_held_cid"] = con.execute("SELECT count(*) FROM seg s JOIN held h ON h.cid=s.anchor_value::BIGINT").fetchone()[0]
R["seg_record_ik_protected"] = con.execute("SELECT count(*) FROM seg s JOIN own o ON o.record_id=s.src_record_id JOIN prot p ON p.inchikey=o.ik").fetchone()[0]
R["seg_any_anchor_ik_protected"] = con.execute("SELECT count(DISTINCT s.item_id) FROM seg s JOIN ai a ON a.cid=s.anchor_value::BIGINT JOIN prot p ON p.inchikey=a.inchikey").fetchone()[0]
R["seg_connectivity_block_protected_info"] = con.execute("SELECT count(DISTINCT s.item_id) FROM seg s JOIN ai a ON a.cid=s.anchor_value::BIGINT WHERE substr(a.inchikey,1,14) IN (SELECT substr(inchikey,1,14) FROM prot)").fetchone()[0]
# join-key check: record InChIKey (from JSON) vs pack anchor InChIKey(s) of the same CID
R["join_ik_equal_some_anchor"] = con.execute("SELECT count(DISTINCT s.item_id) FROM seg s JOIN own o ON o.record_id=s.src_record_id WHERE EXISTS (SELECT 1 FROM ai a WHERE a.cid=o.cid AND a.inchikey=o.ik)").fetchone()[0]
R["join_ik_equal_connectivity_some_anchor"] = con.execute("SELECT count(DISTINCT s.item_id) FROM seg s JOIN own o ON o.record_id=s.src_record_id WHERE EXISTS (SELECT 1 FROM ai a WHERE a.cid=o.cid AND substr(a.inchikey,1,14)=substr(o.ik,1,14))").fetchone()[0]
R["seg_license"] = dict(con.execute("SELECT license_id, count(*) FROM seg GROUP BY 1").fetchall())
R["seg_split"] = dict(con.execute("SELECT split, count(*) FROM seg GROUP BY 1").fetchall())
R["seg_evidence_level"] = dict(con.execute("SELECT evidence_level, count(*) FROM seg GROUP BY 1").fetchall())
R["seg_kind_values"] = dict(con.execute("SELECT kind, count(*) FROM seg GROUP BY 1").fetchall())
R["seg_buildid"] = dict(con.execute("SELECT build_id, count(*) FROM seg GROUP BY 1").fetchall())
# shares represented
R["share"] = dict(zip(["rows_in_bodies", "rows_total", "append_bytes", "payload_bytes_of_rendered_rows", "atoms", "heavy", "kept_heavy", "truncated_rows", "rows_gt64"],
    con.execute("SELECT count(*), (SELECT count(*) FROM l1), sum(n_bytes), (SELECT sum(nbytes) FROM l1 JOIN seg s ON s.src_record_id=l1.record_id), sum(n_atoms), sum(n_heavy), sum(n_kept), sum(truncated::INT), sum((n_heavy>64)::INT) FROM seg").fetchone()))
R["share"]["payload_bytes_total"] = R["l1_payload_bytes"]
# evidence-unit guard: the named record id and its prefix never occur
EV = "1c7e2bc3daa35707ea5dfbba568e8f764ba5c5716156369c47f0064cbf69ee2c"
R["evidence_id_in_ledger"] = con.execute("SELECT count(*) FROM led WHERE record_id LIKE ?", [EV + "%"]).fetchone()[0]
R["evidence_id_in_seg_src"] = con.execute("SELECT count(*) FROM seg WHERE src_record_id LIKE ?", [EV + "%"]).fetchone()[0]
R["evidence_id_in_l1_pg12"] = con.execute("SELECT count(*) FROM l1 WHERE record_id LIKE ?", [EV + "%"]).fetchone()[0]
R["evidence_prefix20_in_seg"] = con.execute("SELECT count(*) FROM seg WHERE src_record_id LIKE ?", [EV[:20] + "%"]).fetchone()[0]
# secret screen (own patterns), with positive controls
PAT = [r"(?i)BEGIN [A-Z ]*PRIVATE KEY", r"(?i)\b(password|passwd|pwd|secret|api[_-]?key|token)\s*[=:]\s*\S", r"\bAKIA[0-9A-Z]{16}\b", r"(?i)bearer\s+[A-Za-z0-9+/=_-]{40,}", r"(?i)postgres(ql)?://\S+:\S+@", r"(?i)\b(POSTGRES|PGRST|JWT)[A-Z_]*\s*[=:]"]
ctl = ["-----BEGIN RSA PRIVATE KEY-----", "x password=abc", "api_key: zz", "token = q", "AKIAABCDEFGHIJKLMNOP", "Authorization: Bearer " + "A" * 48, "postgres://u:p@h/db", "POSTGRES_PASSWORD=x"]
R["secret_pos_control"] = [sum(1 for c in ctl if re.search(p, c)) for p in PAT]
R["secret_hits_in_seg_by_pattern"] = [con.execute("SELECT count(*) FROM seg WHERE regexp_matches(append_text, ?)", [p]).fetchone()[0] for p in PAT]
R["seg_char_classes_nonprintable"] = con.execute(r"SELECT count(*) FROM seg WHERE regexp_matches(append_text, '[^\x20-\x7e\n]')").fetchone()[0]
R["seconds"] = round(time.time() - t0, 1)
json.dump(R, open(OUT, "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
