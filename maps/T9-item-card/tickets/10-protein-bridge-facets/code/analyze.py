#!/usr/bin/env python3
"""T9-10 analysis from tables (duckdb): hit counts and shares (denominator stated), deductions, sizes. usage: analyze.py SUB OUT_JSON THREADS MEM_GB"""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duckdb
import common as C
sub, outp, thr, mem = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); part = sys.argv[5] if len(sys.argv) > 5 else "all"
con = duckdb.connect(); con.execute("PRAGMA threads=%d; PRAGMA memory_limit='%dGB'; PRAGMA temp_directory='%s/.duck-tmp'" % (thr, mem, C.OUT))
R = {}
con.execute("CREATE VIEW parts AS SELECT part_id, dataset FROM read_parquet('%s/parts.parquet')" % C.OUT)
con.execute("CREATE VIEW su AS SELECT src_id, \"group\" AS grp, rule, records FROM read_parquet('%s/src_units.parquet')" % C.OUT)
# denominators from the accession map summary and parts table
R["items_total"] = {"all": 150006383, "note": "T9-04 coverage-final: every L1 record of Swiss-Prot and TrEMBL has a recipe-1 or recipe-2 item"}
# candidate anchors per kind and dataset
cand = {}
for kind in ("go", "ipr", "pfam", "ixn", "pw", "lig"):
    fs = glob.glob("%s/cand/%s/b*/g*.parquet" % (C.OUT, kind))
    if not fs: continue
    con.execute("CREATE OR REPLACE VIEW c_%s AS SELECT akey, part, mrule FROM read_parquet('%s/cand/%s/b*/g*.parquet')" % (kind, C.OUT, kind))
    q = con.execute("SELECT p.dataset, count(*) AS rows, count(DISTINCT c.akey) AS anchors, count(*) FILTER (WHERE c.mrule=1) AS secondary_rows FROM c_%s c JOIN parts p ON p.part_id=c.part GROUP BY 1 ORDER BY 1" % kind).fetchall()
    cand[kind] = {r[0]: dict(rows=r[1], anchors=r[2], secondary_rows=r[3]) for r in q}
# interaction rows split by source database (0 IntAct, 1 BioGRID)
con.execute("CREATE OR REPLACE VIEW c_ixn2 AS SELECT akey, part, mrule, db FROM read_parquet('%s/cand/ixn/b*/g*.parquet')" % C.OUT)
cand["ixn_by_db"] = {}
for r in con.execute("SELECT p.dataset, c.db, count(*), count(DISTINCT c.akey) FROM c_ixn2 c JOIN parts p ON p.part_id=c.part GROUP BY 1,2 ORDER BY 1,2").fetchall():
    cand["ixn_by_db"]["%s/%s" % (r[0], "intact" if r[1] == 0 else "biogrid")] = dict(rows=r[2], anchors=r[3])
R["candidates"] = cand
if part == "cand":
    json.dump(R, open(outp, "w"), indent=1, default=str); print(json.dumps(R, default=str)[:3000]); sys.exit(0)
# items of the v3 segment
fs = "%s/%s/items/b*.parquet" % (C.OUT, sub)
con.execute("CREATE VIEW it AS SELECT * FROM read_parquet('%s')" % fs)
R["segment"] = {r[0]: dict(items=r[1], base_bytes=r[2], ext_bytes=r[3], v3_bytes=r[4], truncated=r[5], base_mismatch=r[6], seq_withheld=r[7], with_protected_hold=r[8])
                for r in con.execute("SELECT l1_dataset, count(*), sum(base_n_bytes), sum(ext_n_bytes), sum(n_bytes), count(*) FILTER (WHERE ext_dropped_by_reason LIKE '%truncated%'), count(*) FILTER (WHERE NOT base_matches_released), count(*) FILTER (WHERE seq_withheld), count(*) FILTER (WHERE ext_withheld_protected>0) FROM it GROUP BY 1").fetchall()}
R["segment_split"] = {f"{r[0]}/{r[1]}": r[2] for r in con.execute("SELECT l1_dataset, split, count(*) FROM it GROUP BY 1,2 ORDER BY 1,2").fetchall()}
kinds = ["go_goa", "domain_match", "pfam_region", "interaction", "pathway", "ligand"]
R["kept_items_by_kind"] = {}
for k in kinds:
    R["kept_items_by_kind"][k] = {r[0]: r[1] for r in con.execute("SELECT l1_dataset, count(*) FILTER (WHERE ext_kept_by_kind LIKE '%%\"%s\"%%') FROM it GROUP BY 1" % k).fetchall()}
R["tokens_sample"] = {r[0]: dict(n=r[1], v3_mean=r[2], base_mean=r[3]) for r in con.execute("SELECT l1_dataset, count(n_tokens_text), avg(n_tokens_text), avg(n_tokens_base) FROM it WHERE n_tokens_text IS NOT NULL GROUP BY 1").fetchall()}
R["license_id"] = {r[0]: r[1] for r in con.execute("SELECT license_id, count(*) FROM it GROUP BY 1 ORDER BY 2 DESC").fetchall()}
# outcomes by source rule and state
con.execute("CREATE VIEW oc AS SELECT src, state FROM read_parquet('%s/%s/outcome/b*.parquet')" % (C.OUT, sub))
R["outcome_rows_by_rule_state"] = {f"{r[0]}/{r[1]}": r[2] for r in con.execute("SELECT s.rule, o.state, count(*) FROM oc o JOIN su s ON s.src_id=o.src GROUP BY 1,2 ORDER BY 1,2").fetchall()}
hs = glob.glob("%s/%s/hits/b*.parquet" % (C.OUT, sub))
R["isolation_events"] = {f"{r[0]}": r[1] for r in con.execute("SELECT channel, count(*) FROM read_parquet('%s/%s/hits/b*.parquet') GROUP BY 1" % (C.OUT, sub)).fetchall()}
json.dump(R, open(outp, "w"), indent=1, default=str)
print(json.dumps(R, default=str)[:3000])
