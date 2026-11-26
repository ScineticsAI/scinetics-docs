"""Reviewer check of afdb_train: own ids from the L1 members, own anchoring to prot-pack, seg reproduction, ledger counts, reasons for the unanchored ids (sampled lookups of the L1 uniprot keys). Counts only."""
import os, sys, json, glob, re, random, time
os.environ["L1_V3_CATALOG"] = "/nas/nas3/users/wzc/datasets/_catalog-v3-draft"
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import duckdb
O = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-20261112"; P = "/nas/nas3/users/wzc/datasets/training-items-v1/prot-pack-s20261111"; T10 = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-10-prot-facets-20261111"
SEC = "/nas/nas6/users/wzc/datasets/_l2_bridges/20261111-protein-bridge-facets/secondary-accessions/secondary_to_primary.parquet"
M = glob.glob("/nas/nas5/users/wzc/datasets/proteina-training-index/l1/20261102-schema-v2-scale/input-eed*/members")[0]
OUT = sys.argv[1]; R = {}; t0 = time.time()
con = duckdb.connect(); con.execute("PRAGMA threads=8; PRAGMA memory_limit='40GB'; PRAGMA temp_directory='/nas/nas5/users/wzc/datasets/_t9-16-review-tmp/q'")
R["members_dirs"] = sorted(os.listdir(M))
def ids(h): return "SELECT record_id, regexp_replace(regexp_replace(payload.source_record_id, '^AF-', ''), '-F[0-9]+-model_v4.*$', '') acc, payload.source_record_id afid FROM read_parquet('%s/%s/records/part-*.parquet')" % (M, h)
con.execute("CREATE TABLE d21 AS " + ids("b73b8ea8334826ef4518")); con.execute("CREATE TABLE fs AS " + ids("3c8147d143b7dbd9b928"))
R["d21_rows"] = con.execute("SELECT count(*), count(DISTINCT acc), count(DISTINCT record_id) FROM d21").fetchone(); R["fs_rows"] = con.execute("SELECT count(*), count(DISTINCT acc), count(DISTINCT record_id) FROM fs").fetchone()
R["af_id_shapes"] = con.execute("SELECT regexp_matches(afid, '^AF-[A-Z0-9]+-F1-model_v4$'), count(*) FROM d21 GROUP BY 1").fetchall()
R["distinct_ids_union"] = con.execute("SELECT count(*) FROM (SELECT acc FROM d21 UNION SELECT acc FROM fs)").fetchone()[0]
con.execute("""CREATE TABLE items AS SELECT anchor_value acc, item_id, content_sha256 h, split, 3 prio FROM read_parquet('%s/items/B/prot-pack-v3/*.parquet') UNION ALL SELECT anchor_value, item_id, content_sha256, split, 2 FROM read_parquet('%s/items/B/prot-pack-v2-nosec/*.parquet')
  UNION ALL SELECT anchor_value, item_id, content_sha256, split, 1 FROM read_parquet('%s/items/B/prot-pack-v1/*.parquet')""" % (T10, P, P))
con.execute("CREATE TABLE it AS SELECT acc, arg_max(item_id, prio) item_id, arg_max(h, prio) h, arg_max(split, prio) split, bool_or(prio = 2) nosec FROM items GROUP BY acc")
R["items"] = con.execute("SELECT count(*), count(DISTINCT acc) FROM it").fetchone()
con.execute("CREATE TABLE sec AS SELECT secondary_accession s, primary_accession p, n_owner_entries n FROM '%s'" % SEC)
con.execute("CREATE TABLE u AS SELECT acc, bool_or(d) in_d21, bool_or(f) in_fs FROM (SELECT acc, true d, false f FROM d21 UNION ALL SELECT acc, false, true FROM fs) GROUP BY acc")
con.execute("""CREATE TABLE res AS SELECT u.*, CASE WHEN i.acc IS NOT NULL THEN 'primary' WHEN s.n = 1 THEN 'secondary' WHEN s.n > 1 THEN 'ambiguous' ELSE 'not_item' END how, CASE WHEN i.acc IS NOT NULL THEN i.acc WHEN s.n = 1 THEN s.p END item_acc FROM u LEFT JOIN it i ON i.acc = u.acc LEFT JOIN sec s ON s.s = u.acc""")
R["how"] = dict(con.execute("SELECT how, count(*) FROM res GROUP BY 1").fetchall())
R["items_with_facet_before_hold"] = con.execute("SELECT count(DISTINCT item_acc) FROM res WHERE item_acc IS NOT NULL").fetchone()[0]
R["items_with_facet_not_nosec"] = con.execute("SELECT count(DISTINCT item_acc) FROM res JOIN it ON it.acc = res.item_acc WHERE NOT it.nosec").fetchone()[0]
R["items_with_more_than_one_af_id(folded, only min id printed)"] = con.execute("SELECT count(*) FROM (SELECT item_acc FROM res WHERE item_acc IS NOT NULL GROUP BY 1 HAVING count(*) > 1)").fetchone()[0]
# segment
con.execute("CREATE TABLE seg AS SELECT * FROM read_parquet('%s/seg/afdb_train/*.parquet')" % O)
R["seg_rows"] = con.execute("SELECT count(*), count(DISTINCT item_id), count(DISTINCT anchor_value) FROM seg").fetchone()
R["seg_base_split_ok"] = con.execute("SELECT count(*) FROM seg s JOIN it ON it.acc = s.anchor_value AND it.item_id = s.item_id AND it.h = s.base_sha256 AND it.split = s.split").fetchone()[0]
R["seg_sha_ok"] = con.execute("SELECT count(*) FROM seg WHERE sha256(append_text) = append_sha256").fetchone()[0]
R["seg_on_nosec_items"] = con.execute("SELECT count(*) FROM seg JOIN it ON it.acc = seg.anchor_value WHERE it.nosec").fetchone()[0]
R["seg_line1_matches_my_anchoring"] = con.execute("SELECT count(*) FROM seg s JOIN res r ON r.item_acc = s.anchor_value WHERE s.append_text LIKE 'AlphaFold DB structure source (predicted structure, not experimental): model AF-' || s.src_record_id || '-F1-model_v4.%' AND r.acc = s.src_record_id").fetchone()[0]
R["seg_flags_match(single-id items)"] = con.execute("""SELECT count(*) FROM seg s JOIN (SELECT item_acc, any_value(acc) acc, bool_or(in_d21) d, bool_or(in_fs) f, count(*) n FROM res WHERE item_acc IS NOT NULL GROUP BY 1 HAVING count(*) = 1) r ON r.item_acc = s.anchor_value
   WHERE s.append_text LIKE '%d_21M set: ' || CASE WHEN r.d THEN 'yes' ELSE 'no' END || '; Foldseek-cluster index d_FS: ' || CASE WHEN r.f THEN 'yes' ELSE 'no' END || '.%'""").fetchone()[0]
R["seg_single_id_items"] = con.execute("SELECT count(*) FROM seg s JOIN (SELECT item_acc FROM res WHERE item_acc IS NOT NULL GROUP BY 1 HAVING count(*) = 1) r ON r.item_acc = s.anchor_value").fetchone()[0]
R["seg_split"] = dict(con.execute("SELECT split, count(*) FROM seg GROUP BY 1").fetchall())
R["seg_bytes"] = con.execute("SELECT sum(n_bytes), max(n_bytes) FROM seg").fetchone()
R["seg_license_ev"] = con.execute("SELECT license_id, evidence_level, count(*) FROM seg GROUP BY 1,2").fetchall()
PAT = [r"(?i)BEGIN [A-Z ]*PRIVATE KEY", r"(?i)\b(password|passwd|pwd|secret|api[_-]?key|token)\s*[=:]\s*\S", r"\bAKIA[0-9A-Z]{16}\b", r"(?i)bearer\s+[A-Za-z0-9+/=_-]{40,}"]
R["secret_hits"] = [con.execute("SELECT count(*) FROM seg WHERE regexp_matches(append_text, ?)", [p]).fetchone()[0] for p in PAT]
# why are 15.66M ids not pack items? sampled lookups in the L1 uniprot key namespace + shape of the accessions
R["not_item_shape"] = con.execute("SELECT CASE WHEN regexp_matches(acc, '^[OPQ][0-9][A-Z0-9]{3}[0-9]$') THEN 'swissprot-like OPQ' WHEN regexp_matches(acc, '^[A-NR-Z][0-9][A-Z][A-Z0-9]{2}[0-9]$') THEN '6-char' WHEN regexp_matches(acc, '^[A-NR-Z][0-9][A-Z][A-Z0-9]{2}[0-9][A-Z][A-Z0-9]{2}[0-9]$') THEN '10-char' ELSE 'other' END s, count(*) FROM res WHERE how='not_item' GROUP BY 1").fetchall()
R["item_shape_for_comparison_of_primary"] = con.execute("SELECT CASE WHEN length(acc)=6 THEN '6-char' WHEN length(acc)=10 THEN '10-char' ELSE 'other' END, count(*) FROM res WHERE how='primary' GROUP BY 1").fetchall()
random.seed(31)
samp = [r[0] for r in con.execute("SELECT acc FROM res WHERE how='not_item' USING SAMPLE reservoir(300 ROWS) REPEATABLE (31)").fetchall()]
try:
    from ops.l1_v3 import reader as RD
    hits = RD.keys_many([("uniprot", a) for a in samp])
    R["sample_not_item_found_in_L1_uniprot_keys"] = dict(n=len(samp), found=sum(1 for v in hits.values() if v), namespace="uniprot")
    ctl = [r[0] for r in con.execute("SELECT acc FROM res WHERE how='primary' USING SAMPLE reservoir(100 ROWS) REPEATABLE (32)").fetchall()]
    h2 = RD.keys_many([("uniprot", a) for a in ctl]); R["control_primary_found_in_L1_keys"] = dict(n=len(ctl), found=sum(1 for v in h2.values() if v))
    R["sample_not_item_found_as_uniparc_or_uniref"] = None
except Exception as e:
    R["key_lookup_error"] = repr(e)[:300]
R["seconds"] = round(time.time() - t0, 1)
json.dump(R, open(OUT, "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
