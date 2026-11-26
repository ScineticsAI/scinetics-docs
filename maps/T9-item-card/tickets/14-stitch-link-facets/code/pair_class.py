"""T9-14 addition (no change to bodies, items, hashes): side/pair_class.parquet and side/item_class.parquet so a consumer can filter the pack to the
pre-registered strict subset (chemical E1 = explicit stereo id; protein tier strict). Same maps and joins as prep_stitch.py / variants.py.
pair_class columns: cid, uniprot, chem_class (E1 if any contributing row has an E1 chemical id else E2), protein_tier (strict if any contributing row is strict else extended),
  in_primary (exists a row with E1 chemical AND strict protein), score_primary / n_rows_primary / rank_primary (ranking among in_primary pairs of the compound, score desc, reviewed first, accession), shown_primary (rank_primary <= 32),
  plus the pack's own score, n_rows, rank, shown (rank <= 32).
item_class: cid, item_id, in_primary_subset (>=1 in_primary pair), n_pairs_primary, n_shown_primary, shown_in_pack."""
import json, os, sys, time
import duckdb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
EV = C.BR + "/chemical/stitch-paths-factorized/stitch-source-association-evidence.parquet"
PE = C.BR + "/chemical/stitch-paths-factorized/protein-candidate-endpoints.parquet"
IDM = C.BOUT + "/string-uniprot-idmap/pairs.parquet"; CHM = C.BOUT + "/chemical-map/chem-map.parquet"
AI = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111/anchor_index"
SP = "/nas/nas5/users/wzc/datasets/uniprot-swiss-prot/l1/20261101-v3/input-6e3bca6ea9b6f35d/records/part-*.parquet"
O = C.OUT; t0 = time.time()
c = duckdb.connect(); c.execute("SET threads=%d" % C.cores()); c.execute("SET memory_limit='%dGB'" % int(os.environ.get("T914_MEM", 100))); c.execute("SET temp_directory='%s/tmp'" % O)
c.execute("CREATE TABLE ev AS SELECT source_chemical_id ch, source_string_id st, try_cast(source_raw_score AS INT) sc FROM read_parquet('%s')" % EV)
c.execute("CREATE TABLE item_cid AS SELECT DISTINCT cid::BIGINT cid FROM read_parquet('%s/u*.parquet') WHERE cid IS NOT NULL AND inchikey IS NOT NULL" % AI)
c.execute("CREATE TABLE sp AS SELECT DISTINCT accession acc FROM read_parquet('%s')" % SP)
c.execute("CREATE TABLE cm AS SELECT DISTINCT 'stitch:' || entity_id ch, cid::BIGINT cid, (via LIKE 'E1%%') is_e1 FROM read_parquet('%s')" % CHM)
c.execute("CREATE TABLE cdeg AS SELECT ch, count(DISTINCT cid) n FROM cm GROUP BY 1")
c.execute("CREATE TABLE pm0 AS SELECT st, acc FROM (SELECT string_id st, replace(uniprot_id,'uniprot:','') acc FROM read_parquet('%s') UNION SELECT string_id, uniprot FROM read_parquet('%s') WHERE taxid_agree)" % (PE, IDM))
c.execute("CREATE TABLE pd AS SELECT st, count(*) n, sum((acc IN (SELECT acc FROM sp))::INT) nrev FROM pm0 GROUP BY 1")
c.execute("""CREATE TABLE pm AS SELECT pm0.st, pm0.acc, (pd.n = 1) is_strict FROM pm0 JOIN pd USING(st) WHERE pd.n = 1 OR (pd.nrev = 1 AND pm0.acc IN (SELECT acc FROM sp))""")
c.execute("""CREATE TABLE g AS SELECT cm.cid, pm.acc, max(ev.sc) score, count(*) n_rows, bool_or(cm.is_e1) any_e1, bool_or(pm.is_strict) any_strict,
   bool_or(cm.is_e1 AND pm.is_strict) in_primary, max(ev.sc) FILTER (WHERE cm.is_e1 AND pm.is_strict) score_primary, count(*) FILTER (WHERE cm.is_e1 AND pm.is_strict) n_rows_primary
   FROM ev JOIN cdeg ON cdeg.ch = ev.ch AND cdeg.n = 1 JOIN cm ON cm.ch = ev.ch JOIN pm ON pm.st = ev.st JOIN item_cid ic ON ic.cid = cm.cid GROUP BY 1,2""")
c.execute("""CREATE TABLE pc AS SELECT cid, acc uniprot, CASE WHEN any_e1 THEN 'E1' ELSE 'E2' END chem_class, CASE WHEN any_strict THEN 'strict' ELSE 'extended' END protein_tier, in_primary,
   score, n_rows, row_number() OVER (PARTITION BY cid ORDER BY score DESC, (acc NOT IN (SELECT acc FROM sp)), acc) rank,
   score_primary, n_rows_primary,
   CASE WHEN in_primary THEN row_number() OVER (PARTITION BY cid, in_primary ORDER BY score_primary DESC, (acc NOT IN (SELECT acc FROM sp)), acc) END rank_primary FROM g""")
c.execute("COPY (SELECT *, rank <= 32 shown, coalesce(rank_primary <= 32, false) shown_primary FROM pc ORDER BY cid, rank) TO '%s/side/pair_class.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)" % O)
c.execute("""COPY (SELECT cid, 'B:pubchem_cid:' || cid item_id, bool_or(in_primary) in_primary_subset, count(*) FILTER (WHERE in_primary) n_pairs_primary, count(*) FILTER (WHERE rank_primary <= 32) n_shown_primary, count(*) FILTER (WHERE rank <= 32) n_shown_in_pack
   FROM pc GROUP BY 1 ORDER BY 1) TO '%s/side/item_class.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)""" % O)
# reconcile with the pack and the variants table
pack = c.execute("SELECT count(*) FROM read_parquet('%s/pairs/pairs.parquet')" % O).fetchone()[0]
mism = c.execute("SELECT count(*) FROM pc JOIN read_parquet('%s/pairs/pairs.parquet') p ON p.cid = pc.cid AND p.acc = pc.uniprot WHERE p.score <> pc.score OR p.rank <> pc.rank OR p.n_rows <> pc.n_rows" % O).fetchone()[0]
R = dict(pairs=c.execute("SELECT count(*) FROM pc").fetchone()[0], pack_pairs=pack, pairs_disagreeing_with_pack_pairs_table=mism,
         chem_class=c.execute("SELECT chem_class, protein_tier, count(*) FROM pc GROUP BY 1,2 ORDER BY 1,2").fetchall(),
         primary=dict(zip(["pairs", "compounds", "shown_lines", "rows_behind_shown_pairs", "rows_behind_all_pairs"],
                          c.execute("SELECT count(*) FILTER (WHERE in_primary), count(DISTINCT cid) FILTER (WHERE in_primary), count(*) FILTER (WHERE shown_primary), sum(n_rows_primary) FILTER (WHERE shown_primary), sum(n_rows_primary) FILTER (WHERE in_primary) FROM (SELECT *, coalesce(rank_primary <= 32, false) shown_primary FROM pc)").fetchone())),
         seconds=round(time.time() - t0))
json.dump(R, open(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/results/pair_class.json", "w"), indent=1, default=str); print(R)
