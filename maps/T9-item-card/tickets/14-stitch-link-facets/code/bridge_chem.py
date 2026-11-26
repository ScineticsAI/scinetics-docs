"""T9-14 bridge B: STITCH chemical id -> PubChem CID, explicit rows only (no id-number convention).
Source: the canonical L1 unit of chemicals.inchikeys.v5.0.tsv.gz (columns flat_chemical_id, stereo_chemical_id, source_cid, inchikey).
 stereo id  -> source_cid   iff the stated full InChIKey equals the PubChem InChIKey of that CID (the released T9 ledger rule, re-derived here; class E1)
 flat id    -> source_cid   iff, in addition, the stated key has no stereo/isotope layer (second block 'UHFFFAOYSA', protonation N), i.e. the stated structure
                            IS the flat structure, and every row of that flat id names the same single source_cid (class E2, new). A flat id whose stated key
                            carries a stereo layer stands for the stereo-merged set of compounds, not for the stated one: kept as candidate, not merged.
 Anchor side: the T9-05 anchor index (one row per PubChem CID with its InChIKey; the pack's item universe).
Writes BOUT/chemical-map/{chem-map.parquet, chem-candidates.parquet, manifest.json}. usage: bridge_chem.py"""
import glob, hashlib, json, os, sys, time
import duckdb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
UNIT = "/nas/nas5/users/wzc/datasets/stitch/l1/20261101-slim-v1/input-8954b3de285d090f"
AI = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111/anchor_index"
out = C.BOUT + "/chemical-map"; os.makedirs(out, exist_ok=True)
if os.path.exists(out + "/manifest.json"):
    print("exists"); sys.exit(0)
t0 = time.time()
c = duckdb.connect(); c.execute("SET threads=%d" % C.cores()); c.execute("SET memory_limit='%dGB'" % int(os.environ.get("T914_MEM", 48)))
c.execute("SET temp_directory='%s/tmp'" % out); c.execute("SET preserve_insertion_order=false")
c.execute("CREATE TABLE s AS SELECT payload.flat_chemical_id flat, payload.stereo_chemical_id stereo, payload.source_cid source_cid, payload.inchikey inchikey FROM read_parquet('%s/records/part-*.parquet')" % UNIT)
n_s = c.execute("SELECT count(*) FROM s").fetchone()[0]
c.execute("CREATE TABLE a AS SELECT cid::VARCHAR cid, inchikey FROM read_parquet('%s/u*.parquet') WHERE cid IS NOT NULL AND inchikey IS NOT NULL" % AI)
# one anchor row per CID is assumed by the pack (duplicate CID rows were set aside in T9-05); verify instead of assuming
dup = c.execute("SELECT count(*) FROM (SELECT cid FROM a GROUP BY 1 HAVING count(DISTINCT inchikey) > 1)").fetchone()[0]
c.execute("CREATE TABLE a1 AS SELECT cid, min(inchikey) inchikey FROM a GROUP BY 1")
c.execute("CREATE TABLE j AS SELECT s.*, a1.inchikey anchor_key, (a1.cid IS NOT NULL) cid_in_pack, (a1.inchikey = s.inchikey) key_agree, regexp_matches(s.inchikey, '^[A-Z]{14}-UHFFFAOYSA-N$') stereo_free FROM s LEFT JOIN a1 ON a1.cid = s.source_cid")
res = c.execute("SELECT cid_in_pack, key_agree, stereo_free, count(*) FROM j GROUP BY ALL ORDER BY ALL").fetchall()
# E1: stereo ids
c.execute("CREATE TABLE e1 AS SELECT stereo entity_id, 'stitch_stereo_id' form, source_cid cid, inchikey, 'E1_stereo_id_cid_and_full_key_agree' via FROM j WHERE cid_in_pack AND key_agree")
# E2: flat ids: all rows of the flat id agree, one distinct source_cid
c.execute("""CREATE TABLE e2 AS SELECT flat entity_id, 'stitch_flat_id' form, any_value(source_cid) cid, any_value(inchikey) inchikey, 'E2_flat_id_stereo_free_key_cid_and_key_agree' via
  FROM j GROUP BY flat HAVING count(*) = sum((cid_in_pack AND key_agree AND stereo_free)::INT) AND count(DISTINCT source_cid) = 1""")
c.execute("COPY (SELECT * FROM e1 UNION ALL SELECT * FROM e2 ORDER BY entity_id) TO '%s/chem-map.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)" % out)
# candidates (never merged): why
c.execute("""COPY (SELECT stereo entity_id, 'stitch_stereo_id' form, source_cid, inchikey, CASE WHEN NOT cid_in_pack THEN 'cid_not_in_pack' ELSE 'cid_key_not_equal' END reason FROM j WHERE NOT (cid_in_pack AND key_agree)
   UNION ALL
   SELECT flat, 'stitch_flat_id', string_agg(DISTINCT source_cid, ',' ORDER BY source_cid), min(inchikey),
     CASE WHEN count(*) FILTER (WHERE NOT cid_in_pack) > 0 THEN 'cid_not_in_pack' WHEN count(*) FILTER (WHERE NOT key_agree) > 0 THEN 'cid_key_not_equal'
          WHEN count(DISTINCT source_cid) > 1 THEN 'flat_id_several_cids' ELSE 'flat_id_stated_key_has_stereo_layer' END
   FROM j GROUP BY flat HAVING NOT (count(*) = sum((cid_in_pack AND key_agree AND stereo_free)::INT) AND count(DISTINCT source_cid) = 1)) TO '%s/chem-candidates.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)""" % out)
m = dict(rows_in_inchikeys_unit=n_s, anchor_cids=c.execute("SELECT count(*) FROM a1").fetchone()[0], anchor_cids_with_conflicting_keys=dup,
         resolution_cid_in_pack_key_agree_stereo_free=[list(r) for r in res], e1_stereo_ids=c.execute("SELECT count(*) FROM e1").fetchone()[0], e2_flat_ids=c.execute("SELECT count(*) FROM e2").fetchone()[0],
         candidates=c.execute("SELECT reason, form, count(*) FROM read_parquet('%s/chem-candidates.parquet') GROUP BY ALL ORDER BY ALL" % out).fetchall(), seconds=time.time() - t0,
         code_sha256=hashlib.sha256(open(__file__, "rb").read()).hexdigest(), unit=UNIT)
json.dump(m, open(out + "/manifest.json", "w"), indent=1, default=str); print(json.dumps(m, default=str)[:3000])
