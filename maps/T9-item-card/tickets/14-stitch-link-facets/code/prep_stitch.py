"""T9-14 phase 4: classify every score>=700 L1 link row, aggregate to (CID, UniProt) pairs, rank per compound, write the side table and the ledger.
Inputs: released evidence (185,180,346 rows of rule ixn-stitch-links-hc700-v1, l1_record_id + both source ids + raw score), released protein edges
(DR STRING, taxid agree), new bridges (bridge_idmap.py pairs, bridge_chem.py chem-map), Swiss-Prot accession set (reviewed flag).
Row classes (ledger `state`):
  pair_shown        row's pair is among the compound's top CAP lines and the row carries the shown score
  pair_collapsed    row repeats a shown pair (same CID and UniProt) with a score <= the shown one (several STITCH ids / STRING ids / duplicate rows)
  pair_cut_by_cap   pair exists, ranked below CAP for its compound
  pair_cid_no_item  pair resolved, but the CID has no pack item with a body
  chem_ambiguous    source chemical id has more than one candidate CID
  chem_unmapped     no admitted CID (reason from the chemical candidates table)
  prot_ambiguous    STRING id has more than one UniProt accession (taxid-agreeing)
  prot_unmapped     no taxid-agreeing UniProt accession
(a row with both ends failing carries the chemical state; prot_* counts are therefore rows with an admitted CID and a failing protein end)
Writes OUT/side/protein_link.parquet, OUT/pairs/pairs.parquet, OUT/ledger/hc700-state.parquet, OUT/ledger-summary.json. usage: prep_stitch.py [CAP]"""
import glob, hashlib, json, os, sys, time
import duckdb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
CAP = int(sys.argv[1]) if len(sys.argv) > 1 else 32
EV = C.BR + "/chemical/stitch-paths-factorized/stitch-source-association-evidence.parquet"
PE = C.BR + "/chemical/stitch-paths-factorized/protein-candidate-endpoints.parquet"
IDM = C.BOUT + "/string-uniprot-idmap/pairs.parquet"
CHM = C.BOUT + "/chemical-map/chem-map.parquet"
CHC = C.BOUT + "/chemical-map/chem-candidates.parquet"
AI = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111/anchor_index"
SP = "/nas/nas5/users/wzc/datasets/uniprot-swiss-prot/l1/20261101-v3/input-6e3bca6ea9b6f35d/records/part-*.parquet"
for d in ("side", "pairs", "ledger", "tmp"): os.makedirs(f"{C.OUT}/{d}", exist_ok=True)
t0 = time.time()
c = duckdb.connect(); c.execute("SET threads=%d" % C.cores()); c.execute("SET memory_limit='%dGB'" % int(os.environ.get("T914_MEM", 100)))
c.execute("SET temp_directory='%s/tmp'" % C.OUT); c.execute("SET preserve_insertion_order=false")
def q(sql): return c.execute(sql).fetchall()
units = C.link_units(); ukey = {u["key"]: i for i, u in enumerate(units)}
c.execute("CREATE TABLE ukey AS SELECT * FROM (VALUES %s) t(k, ui)" % ",".join("('%s',%d)" % (k, i) for k, i in ukey.items()))
c.execute("CREATE TABLE ev AS SELECT ui, split_part(l1_record_id,':',3)::BIGINT ordinal, source_chemical_id ch, source_string_id st, try_cast(source_raw_score AS INT) sc FROM read_parquet('%s') e JOIN ukey ON ukey.k = split_part(e.l1_record_id,':',1)" % EV)
n_ev = q("SELECT count(*), min(sc), max(sc), count(*) FILTER (WHERE sc IS NULL) FROM ev")[0]; print("ev", n_ev, flush=True)
assert n_ev[3] == 0 and n_ev[1] >= 700
# chemical map (admitted): entity -> distinct CIDs
c.execute("CREATE TABLE cm AS SELECT DISTINCT 'stitch:' || entity_id ch, cid::BIGINT cid, via FROM read_parquet('%s')" % CHM)
c.execute("CREATE TABLE cdeg AS SELECT ch, count(DISTINCT cid) n FROM cm GROUP BY 1")
c.execute("CREATE TABLE item_cid AS SELECT DISTINCT cid::BIGINT cid FROM read_parquet('%s/u*.parquet') WHERE cid IS NOT NULL AND inchikey IS NOT NULL" % AI)
c.execute("CREATE TABLE chc AS SELECT 'stitch:' || entity_id ch, reason FROM read_parquet('%s')" % CHC)
# protein map: DR STRING rows (released, taxid agree) union idmapping pairs (taxid agree)
c.execute("CREATE TABLE sp AS SELECT DISTINCT accession acc FROM read_parquet('%s')" % SP)
c.execute("""CREATE TABLE pm AS SELECT string_id st, acc, min(via) via FROM (
   SELECT string_id, replace(uniprot_id,'uniprot:','') acc, 'DR_STRING' via FROM read_parquet('%s')
   UNION ALL SELECT string_id, uniprot, 'idmapping_' || via FROM read_parquet('%s') WHERE taxid_agree) GROUP BY 1,2""" % (PE, IDM))
c.execute("CREATE TABLE pdeg0 AS SELECT st, count(*) n, sum((acc IN (SELECT acc FROM sp))::INT) n_rev FROM pm GROUP BY 1")
# Amendment (driver decision, 2026-11-12 ~08:0xZ, dated amendment to the pre-registration): a STRING id with several taxid-agreeing UniProt accessions of which
# EXACTLY ONE is reviewed (Swiss-Prot) is resolved to that accession and flagged tier 'extended'; with more than one reviewed candidate it stays ambiguous.
# Strict tier (primary result): exactly one candidate in all.
c.execute("""CREATE TABLE pdeg AS SELECT st, CASE WHEN n = 1 THEN 1 WHEN n_rev = 1 THEN 1 ELSE n END n, CASE WHEN n = 1 THEN 'strict' WHEN n_rev = 1 THEN 'extended' ELSE 'ambiguous' END tier FROM pdeg0""")
c.execute("""CREATE TABLE pm2 AS SELECT pm.st, pm.acc, pm.via, pdeg.tier FROM pm JOIN pdeg USING(st) WHERE pdeg.tier = 'strict' OR (pdeg.tier = 'extended' AND pm.acc IN (SELECT acc FROM sp))""")
c.execute("DROP TABLE pm"); c.execute("ALTER TABLE pm2 RENAME TO pm")
# classify
c.execute("""CREATE TABLE cls AS SELECT ev.*, coalesce(cdeg.n,0) cn, coalesce(pdeg.n,0) pn FROM ev LEFT JOIN cdeg USING(ch) LEFT JOIN pdeg USING(st)""")
c.execute("""CREATE TABLE pr AS SELECT cm.cid, pm.acc, max(cls.sc) score, count(*) n_rows, count(DISTINCT cls.ch) n_chem_ids, count(DISTINCT cls.st) n_string_ids, min(pm.via) via, CASE WHEN bool_or(pm.tier = 'strict') THEN 'strict' ELSE 'extended' END bridge_tier
   FROM cls JOIN cm USING(ch) JOIN pm USING(st) WHERE cls.cn = 1 AND cls.pn = 1 GROUP BY 1,2""")
n_pairs = q("SELECT count(*) FROM pr")[0][0]; print("pairs", n_pairs, round(time.time()-t0), flush=True)
c.execute("""CREATE TABLE rk AS SELECT pr.cid, pr.acc, pr.score, pr.n_rows, pr.n_chem_ids, pr.n_string_ids, pr.via, pr.bridge_tier, (sp.acc IS NOT NULL) reviewed,
   (ic.cid IS NOT NULL) has_item,
   row_number() OVER (PARTITION BY pr.cid ORDER BY pr.score DESC, (sp.acc IS NULL), pr.acc) rank, count(*) OVER (PARTITION BY pr.cid) n_total
   FROM pr LEFT JOIN sp ON sp.acc = pr.acc LEFT JOIN item_cid ic ON ic.cid = pr.cid""")
c.execute("COPY (SELECT * FROM rk ORDER BY cid, rank) TO '%s/pairs/pairs.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)" % C.OUT)
# side table in the T9-05 schema (cid, facet_key, payload, n_total, evidence_level, license_src, l1_dataset) + rank
c.execute("""COPY (SELECT cid, acc || '|' || 'pair' facet_key,
      '{"score": "' || score || '", "tier": "' || bridge_tier || '", "status": "' || CASE WHEN reviewed THEN 'Reviewed' ELSE 'Unreviewed' END || '", "uniprot": "' || acc || '", "rank": ' || rank || '}' payload,
      n_total::INT n_total, bridge_tier, 5::TINYINT evidence_level, 'stitch' license_src, 'stitch' l1_dataset, rank::INT rank, lpad(rank::VARCHAR, 3, '0') render_key
      FROM rk WHERE has_item AND rank <= %d ORDER BY cid, rank) TO '%s/side/protein_link.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)""" % (CAP, C.OUT))
# ledger: per hc700 row
# (the ledger join needs the pair of each row: build it explicitly)
# equality-only joins on the unique maps (a left-only predicate inside ON turned the first version into a very slow plan)
c.execute("CREATE TABLE cm1 AS SELECT cm.ch, cm.cid FROM cm JOIN cdeg USING(ch) WHERE cdeg.n = 1")
c.execute("""CREATE TABLE rowpair AS SELECT cls.ui, cls.ordinal, cls.sc, cls.ch, cls.st, cls.cn, cls.pn, cm1.cid, pm.acc
   FROM cls LEFT JOIN cm1 ON cm1.ch = cls.ch LEFT JOIN pm ON pm.st = cls.st""")
print("rowpair", round(time.time()-t0), flush=True)
c.execute("""CREATE TABLE led AS SELECT rp.ui, rp.ordinal, rp.sc, rp.ch,
  CASE WHEN rp.cn > 1 THEN 'chem_ambiguous' WHEN rp.cn = 0 THEN 'chem_unmapped' WHEN rp.pn > 1 THEN 'prot_ambiguous' WHEN rp.pn = 0 THEN 'prot_unmapped'
       WHEN NOT r.has_item THEN 'pair_cid_no_item'
       WHEN r.rank > %d THEN 'pair_cut_by_cap'
       ELSE 'pair_in_top' END state0, r.rank, r.score pair_score
  FROM rowpair rp LEFT JOIN rk r ON r.cid = rp.cid AND r.acc = rp.acc""" % CAP)
# a row of a top pair is shown if its score equals the pair score at its first row (lowest unit/ordinal among rows with that score), else collapsed
c.execute("""CREATE TABLE led2 AS SELECT ui, ordinal, sc, ch, CASE WHEN state0 <> 'pair_in_top' THEN state0 WHEN sc = pair_score THEN 'pair_shown' ELSE 'pair_collapsed' END state FROM led""")
print("led2", round(time.time()-t0), flush=True)
c.execute("COPY (SELECT ui::SMALLINT ui, ordinal, sc::SMALLINT sc, state FROM led2 ) TO '%s/ledger/hc700-state.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)" % C.OUT)
summ = q("SELECT state, count(*) FROM led2 GROUP BY 1 ORDER BY 1")
cmp = q("SELECT l.ch IS NOT NULL, count(*) FROM led2 l GROUP BY 1")
chem_reason = q("SELECT coalesce(chc.reason,'no_row_in_inchikeys_unit_or_not_a_stitch_id'), count(*) FROM led2 l LEFT JOIN (SELECT DISTINCT ch, reason FROM chc) chc ON chc.ch = l.ch WHERE l.state='chem_unmapped' GROUP BY 1 ORDER BY 2 DESC")
strict = q("SELECT count(*), count(DISTINCT cid) FROM rk WHERE has_item AND bridge_tier='strict'")[0]; strict_shown = q("SELECT count(DISTINCT cid), count(*) FROM rk WHERE has_item AND bridge_tier='strict' AND rank <= %d" % CAP)[0]
items = q("SELECT count(DISTINCT cid), count(*) FROM rk WHERE has_item AND rank <= %d" % CAP)[0]
res = dict(cap=CAP, hc700_rows=n_ev[0], states=summ, pairs=n_pairs, compounds_with_pair=q("SELECT count(DISTINCT cid) FROM rk")[0][0], compounds_with_pair_and_item=q("SELECT count(DISTINCT cid) FROM rk WHERE has_item")[0][0],
           strict_pairs_with_item=strict[0], strict_compounds_with_item=strict[1], strict_compounds_shown=strict_shown[0], strict_lines_shown=strict_shown[1], pm_tiers=q("SELECT tier, count(*), count(DISTINCT st) FROM pm GROUP BY 1"), items_gaining_facets=items[0], shown_lines=items[1], chem_unmapped_reasons=chem_reason, seconds=time.time() - t0,
           code_sha256=hashlib.sha256(open(__file__, "rb").read()).hexdigest())
assert sum(n for _, n in summ) == n_ev[0], "ledger difference not 0"
json.dump(res, open(C.OUT + "/ledger-summary.json", "w"), indent=1, default=str); print(json.dumps(res, default=str)[:3000])
