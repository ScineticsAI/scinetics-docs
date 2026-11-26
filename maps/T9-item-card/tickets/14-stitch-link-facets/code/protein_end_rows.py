"""T9-14: protein-end outcome per hc700 row, independent of the chemical end: STRING id has (a) no taxid-agreeing UniProt candidate in DR STRING or idmapping, (b) exactly one, (c) several. Writes results/protein_end_rows.json."""
import duckdb, json, os
BR = "/nas/nas6/users/wzc/datasets/_l2_bridges/20261108-expansion/chemical"; B = "/nas/nas6/users/wzc/datasets/_l2_bridges/20261112-t914-stitch"
c = duckdb.connect(); c.execute("SET threads=32; SET memory_limit='80GB'")
c.execute(f"CREATE TABLE sid AS SELECT source_string_id st, count(*) n FROM read_parquet('{BR}/stitch-paths-factorized/stitch-source-association-evidence.parquet') GROUP BY 1")
c.execute(f"CREATE TABLE a AS SELECT DISTINCT string_id st, replace(uniprot_id,'uniprot:','') acc FROM read_parquet('{BR}/stitch-paths-factorized/protein-candidate-endpoints.parquet')")
c.execute(f"CREATE TABLE b AS SELECT DISTINCT string_id st, uniprot acc FROM read_parquet('{B}/string-uniprot-idmap/pairs.parquet') WHERE taxid_agree")
c.execute("CREATE TABLE u AS SELECT * FROM a UNION SELECT * FROM b")
R = {}
R["dr_string_only_ids"] = c.execute("SELECT count(DISTINCT st) FROM a").fetchone()[0]
R["idmapping_ids"] = c.execute("SELECT count(DISTINCT st) FROM b").fetchone()[0]
R["idmapping_ids_not_in_dr"] = c.execute("SELECT count(DISTINCT st) FROM b WHERE st NOT IN (SELECT st FROM a)").fetchone()[0]
c.execute("CREATE TABLE sp AS SELECT DISTINCT accession acc FROM read_parquet('/nas/nas5/users/wzc/datasets/uniprot-swiss-prot/l1/20261101-v3/input-6e3bca6ea9b6f35d/records/part-*.parquet')")
c.execute("CREATE TABLE d AS SELECT st, count(*) k, sum((acc IN (SELECT acc FROM sp))::INT) nrev FROM u GROUP BY 1")
R["protein_first_view_rows"] = c.execute("SELECT CASE WHEN d.k IS NULL THEN 'prot_unmapped' WHEN d.k=1 THEN 'strict_one' WHEN d.nrev=1 THEN 'extended_one_reviewed' ELSE 'prot_ambiguous' END cls, count(*), sum(sid.n) FROM sid LEFT JOIN d USING(st) GROUP BY 1 ORDER BY 1").fetchall()
R["by_class"] = c.execute("SELECT CASE WHEN d.k IS NULL THEN 'none' WHEN d.k=1 THEN 'one' ELSE 'several' END cls, count(*), sum(sid.n) FROM sid LEFT JOIN d USING(st) GROUP BY 1 ORDER BY 1").fetchall()
R["dr_only_by_class"] = c.execute("SELECT CASE WHEN d.k IS NULL THEN 'none' WHEN d.k=1 THEN 'one' ELSE 'several' END cls, count(*), sum(sid.n) FROM sid LEFT JOIN (SELECT st, count(*) k FROM a GROUP BY 1) d USING(st) GROUP BY 1 ORDER BY 1").fetchall()
json.dump(R, open("results/protein_end_rows.json", "w"), indent=1, default=str); print(R)
