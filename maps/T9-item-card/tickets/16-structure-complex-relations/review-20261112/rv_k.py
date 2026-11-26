import duckdb, pyarrow.parquet as pq, glob, json, sys
cat = pq.read_table("/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet", columns=["dataset", "v3_unit"]).to_pylist()
files = [f for u in sorted(r["v3_unit"] for r in cat if r["dataset"] == "ppiref") for f in sorted(glob.glob(u + "/records/part-*.parquet"))]
con = duckdb.connect(); con.execute("PRAGMA threads=8; PRAGMA memory_limit='24GB'")
con.execute(r"""CREATE TABLE t AS SELECT source_uri su, source_record_id sr, pdb_id, n_atoms, chains, regexp_extract(source_uri,'/ppiref/([^/]*)',1) var FROM read_parquet(%r) WHERE record_kind='structure' AND regexp_matches(source_uri,'/ppiref/[^/]+/') AND source_uri NOT LIKE '%%.zip!%%' AND regexp_extract(source_uri,'/ppiref/([^/]*)',1) NOT LIKE '%%.zip%%'""" % files)
R = {"tree_structure_rows": con.execute("SELECT count(*) FROM t").fetchone()[0]}
con.execute(r"""CREATE TABLE u AS SELECT *, regexp_extract(sr,'_([^_]+)_([^_]+)$',1) c1, regexp_extract(sr,'_([^_]+)_([^_]+)$',2) c2, chains[1].auth_asym_id a1, chains[2].auth_asym_id a2, len(chains) nch, chains[1].n_residues r1, chains[2].n_residues r2 FROM t""")
R["chain_count_ne_2"] = con.execute("SELECT count(*) FROM u WHERE nch<>2").fetchone()[0]
R["chain_order_differs_from_filename_order"] = con.execute("SELECT count(*) FROM u WHERE nch=2 AND NOT (a1=c1 AND a2=c2)").fetchone()[0]
R["order_swapped_exactly(a1=c2,a2=c1)"] = con.execute("SELECT count(*) FROM u WHERE nch=2 AND a1=c2 AND a2=c1").fetchone()[0]
R["order_differs_and_residue_counts_unequal(label would misattribute counts)"] = con.execute("SELECT count(*) FROM u WHERE nch=2 AND a1=c2 AND a2=c1 AND r1<>r2").fetchone()[0]
R["neither_matches"] = con.execute("SELECT count(*) FROM u WHERE nch=2 AND NOT (a1=c1 AND a2=c2) AND NOT (a1=c2 AND a2=c1)").fetchone()[0]
R["examples_neither_or_swapped"] = con.execute("SELECT sr, a1, a2, r1, r2 FROM u WHERE nch=2 AND NOT (a1=c1 AND a2=c2) LIMIT 5").fetchall()
R["pdb_id_field_vs_filename_prefix_mismatch"] = con.execute(r"SELECT count(*) FROM u WHERE pdb_id<>'' AND lower(pdb_id)<>lower(regexp_extract(regexp_extract(su,'[^/]*$'),'^([0-9a-zA-Z]{4})',1))").fetchone()[0]
R["empty_pdb_id_field"] = con.execute("SELECT count(*) FROM u WHERE pdb_id IS NULL OR pdb_id=''").fetchone()[0]
json.dump(R, open(sys.argv[1], "w"), indent=1, default=str); print(R)
