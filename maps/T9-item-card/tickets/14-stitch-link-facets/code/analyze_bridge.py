"""T9-14 phase 1: measure the endpoint bridges of the released STITCH hc700 associations (L2/bridge parquet only, no L1 read).
Writes results/analyze_bridge.json. Questions answered:
 Q1 per coverage class: rows, distinct chemical ids, distinct STRING ids
 Q2 chemical id convention (CIDs/CIDm number == explicit source_cid?) agreement on the rows where both exist
 Q3 unmapped chemical ids: form, resolution in the explicit ledger
 Q4 unmapped STRING ids: taxid and id shape (taxid.ENSP.. vs locus tag), share present in UniProt DR STRING mapping with other resolution
usage: analyze_bridge.py OUT_JSON"""
import json, os, sys, time
import duckdb
BR = "/nas/nas6/users/wzc/datasets/_l2_bridges/20261108-expansion"
EV = BR + "/chemical/stitch-paths-factorized/stitch-source-association-evidence.parquet"
EXP = BR + "/chemical/stitch/stitch-explicit-source-cid-references.parquet"
CON = BR + "/chemical/stitch/stitch-typed-cid-convention-references.parquet"
STR = BR + "/chemical/string/*-string-uniprot.parquet"
out = sys.argv[1]
c = duckdb.connect(); c.execute("SET threads=%s" % os.environ.get("RESOURCE_CPU_CORES", "8")); c.execute("SET memory_limit='%sGB'" % os.environ.get("T914_MEM", "40"))
c.execute("SET temp_directory='/nas/nas6/users/wzc/datasets/_l2_bridges/20261112-t914-stitch/tmp'")
R = {}; t0 = time.time()
def q(sql, k):
    R[k] = c.execute(sql).fetchall(); print(k, str(R[k])[:300], round(time.time() - t0), flush=True)
# distinct ids per class
c.execute("CREATE TABLE ev AS SELECT source_chemical_id ch, source_string_id st, chemical_degree cd, protein_degree pd, try_cast(source_raw_score AS INT) sc FROM read_parquet('%s')" % EV)
q("SELECT count(*), min(sc), max(sc), count(DISTINCT ch), count(DISTINCT st) FROM ev", "ev_totals")
q("SELECT CASE WHEN cd=0 AND pd=0 THEN 'none' WHEN cd=0 THEN 'chem_missing' WHEN pd=0 THEN 'prot_missing' ELSE 'both' END k, count(*), count(DISTINCT ch), count(DISTINCT st) FROM ev GROUP BY 1 ORDER BY 1", "classes")
q("SELECT count(DISTINCT ch) FROM ev WHERE cd>0", "chem_ids_mapped")
q("SELECT count(DISTINCT st) FROM ev WHERE pd>0", "string_ids_mapped")
# Q2 convention vs explicit
c.execute("CREATE TABLE expm AS SELECT entity_id, target_native_id t_exp, stitch_form f, resolution r FROM read_parquet('%s')" % EXP)
q("SELECT f, r, count(*), count(DISTINCT entity_id) FROM expm GROUP BY 1,2 ORDER BY 1,2", "explicit_classes")
c.execute("CREATE TABLE conm AS SELECT entity_id, target_native_id t_con, stitch_form f, resolution r FROM read_parquet('%s')" % CON)
q("SELECT f, r, count(*), count(DISTINCT entity_id) FROM conm GROUP BY 1,2 ORDER BY 1,2", "convention_classes")
q("SELECT e.f, count(*) n_both, sum((e.t_exp=k.t_con)::INT) n_same, sum((e.t_exp<>k.t_con)::INT) n_diff FROM expm e JOIN conm k USING(entity_id) GROUP BY 1", "explicit_vs_convention")
q("SELECT e.f, e.t_exp, k.t_con, e.entity_id FROM expm e JOIN conm k USING(entity_id) WHERE e.t_exp<>k.t_con LIMIT 8", "disagree_examples")
q("SELECT e.f, e.t_exp, k.t_con, e.entity_id FROM expm e JOIN conm k USING(entity_id) WHERE e.t_exp=k.t_con LIMIT 4", "agree_examples")
# Q3 chemical ids in hc rows without a mapping
c.execute("CREATE TABLE chm AS SELECT DISTINCT ch FROM ev WHERE cd=0")
q("SELECT count(*) FROM chm", "unmapped_chem_ids")
q("SELECT regexp_extract(ch,'stitch:(CID[ms])',1) f, count(*) FROM chm GROUP BY 1", "unmapped_chem_forms")
q("SELECT coalesce(e.r,'no_explicit_row') r, count(DISTINCT chm.ch) FROM chm LEFT JOIN (SELECT DISTINCT entity_id, r FROM expm) e ON e.entity_id=chm.ch GROUP BY 1", "unmapped_chem_vs_explicit")
q("SELECT coalesce(k.r,'no_convention_row') r, count(DISTINCT chm.ch) FROM chm LEFT JOIN (SELECT DISTINCT entity_id, r FROM conm) k ON k.entity_id=chm.ch GROUP BY 1", "unmapped_chem_vs_convention")
# Q4 unmapped STRING ids
c.execute("CREATE TABLE stm AS SELECT st, sum((pd=0)::INT) rows_unmapped, count(*) rows_all FROM ev GROUP BY 1 HAVING sum((pd>0)::INT)=0")
q("SELECT count(*), sum(rows_unmapped) FROM stm", "unmapped_string_ids")
q("SELECT regexp_extract(st,'string:(\\d+)\\.',1) tax, count(*), sum(rows_unmapped) r FROM stm GROUP BY 1 ORDER BY r DESC LIMIT 25", "unmapped_string_top_taxa")
q("SELECT CASE WHEN regexp_matches(st,'^string:\\d+\\.ENS[A-Z]*P\\d+') THEN 'ensembl_protein' WHEN regexp_matches(st,'^string:\\d+\\.[NXYW]P_\\d+') THEN 'refseq_protein' ELSE 'other_locus_tag' END shape, count(*), sum(rows_unmapped) FROM stm GROUP BY 1", "unmapped_string_shape")
c.execute("CREATE TABLE sm AS SELECT string_id, resolution, count(*) n FROM read_parquet('%s') GROUP BY 1,2" % STR)
q("SELECT coalesce(s.resolution,'not_in_DR_STRING_ledger'), count(*), sum(stm.rows_unmapped) FROM stm LEFT JOIN sm s ON s.string_id=stm.st GROUP BY 1", "unmapped_string_vs_DR_ledger")
R["seconds"] = time.time() - t0
os.makedirs(os.path.dirname(out), exist_ok=True); json.dump(R, open(out, "w"), indent=1, default=str)
