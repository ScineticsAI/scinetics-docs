"""Disposition of every PLINDER file (2891 L1 units, 1,238,576,187 records): state per table with rows and share. Output ../results/plinder_group_table.csv and .json
rendered tables: counts from ledger/plinder_system (annotation_table + bindingdb_measurements rows) and the affinity join; every other table gets a reason."""
import csv, json, sys, duckdb
O = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-20261112"; T = "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/16-structure-complex-relations"
con = duckdb.connect()
U = "/nas/nas2/users/wzc/datasets/source-3361f6950cf1/l1/20261101/"
bdb = "input-44d3c4bfa3036f80"
con.execute("CREATE TABLE b AS SELECT record_id FROM read_parquet('%s%s/records/part-*.parquet')" % (U, bdb))
st = {}
for name, cond in (("bindingdb_measurements", "record_id IN (SELECT record_id FROM b)"), ("annotation_table", "record_id NOT IN (SELECT record_id FROM b)")):
    st[name] = dict(con.execute("SELECT state, count(*) FROM read_parquet('%s/ledger/plinder_system/*.parquet') WHERE %s GROUP BY 1 ORDER BY 1" % (O, cond)).fetchall())
rows = {r["path"]: int(r["rows"]) for r in csv.DictReader(open(T + "/plinder-footer-counts.csv")) if r["path"] != "TOTAL"}
TOTAL = 1238576187
D = {  # table -> (disposition, reason / evidence)
 "index/annotation_table.parquet": ("rendered (plinder_system, systems part)", "states: %s (1 rendered, 2 no item, 3 held, 4 cut by the 32-line cap)" % st["annotation_table"]),
 "index/ligand_affinity.parquet": ("joined into the annotation lines (cited; affinity text appears only for rows with a value)", "joined by ligand_id; not a separate ledger state"),
 "index/bindingdb_measurements.parquet": ("rendered (plinder_system, measurements part)", "states: %s" % st["bindingdb_measurements"]),
 "index/entry_chains.parquet": ("excluded: duplicates struct-pack content", "chain sequences and UniProt ids are rendered by struct-pack from the wwPDB entry (seq and uniprot facets); PLINDER adds no new field except chain flags"),
 "index/entry_metadata.parquet": ("excluded: header fields duplicate struct-pack", "method, resolution and dates are in the struct-pack header; validation metrics columns not rendered (no line format)"),
 "index/entry_sources.parquet": ("excluded: mmCIF revision numbers only", "two integer columns per entry"),
 "index/alignment_chain_lookup.parquet": ("excluded: index of residue positions", "residue index lists used to align chains, no entity content"),
 "index/entry_biounit_chains.parquet": ("not built: no line format", "per-biounit chain contact counts, 6.1M rows; blocker: a per-entry summary format and cap"),
 "index/interface_annotation_table.parquet": ("not built: no line format", "protein-protein interface contacts and PRODIGY labels, 3.8M rows; blocker: a cap and a join to the ppi_interface lines"),
 "index/interface_apo_structures.parquet": ("not built: no line format", "apo structure links with alignment scores, 2.7M rows"),
 "index/linked_apo_structures.parquet": ("not built: no line format", "apo structure links per system, 1.0M rows"),
 "index/ligand_pocket_residues.parquet": ("not built: per-residue table", "16.5M rows of pocket residues; a summary would need a cap per system"),
 "index/ligand_mmp_pairs.parquet": ("not built: pair table", "12.1M matched molecular pairs of ligands (SMILES pairs); would attach to compounds, not entries"),
 "index/system_validation.parquet": ("not built: no line format", "ligand/pocket validation statistics, 0.6M rows"),
 "index/interface_clusters.parquet": ("excluded: split/cluster machinery", "cluster labels used to build PLINDER splits"),
 "index/interface_membership.parquet": ("excluded: split/cluster machinery", "system to representative mapping"),
 "index/interface_representatives.parquet": ("excluded: split/cluster machinery", "representatives of interface clusters"),
 "index/interface_half_representatives.parquet": ("excluded: split/cluster machinery", "half-interface representatives"),
 "index/ligand_clusters.parquet": ("excluded: split/cluster machinery", "ligand cluster labels"),
 "index/ligand_pocket_membership.parquet": ("excluded: split/cluster machinery", "pocket cluster membership"),
 "index/ligand_pocket_representatives.parquet": ("excluded: split/cluster machinery", "pocket cluster representatives"),
 "interface_sampling": ("excluded: similarity graph and split sampling", "(query_node, target_node) pair files and cluster labels (schemas read from the footers), 779,571,274 rows"),
 "ligand_sampling": ("excluded: similarity graph and split sampling", "same schemas as interface_sampling, 300,531,370 rows"),
 "ligand_scores": ("excluded: similarity graph", "(query_ligand_id, target_ligand_id, tanimoto) edges, 92,630,480 rows"),
 "protein_clusters": ("excluded: split/cluster machinery", "chain cluster tables"),
 "ligand_archives": ("excluded: duplicate of struct-pack ligand coordinates (provisional, sample check below)", "SDF of crystal ligands + pharmacophore features; 874,870 rows"),
}
out = []
for k, (disp, why) in D.items():
    key = k if k in rows else k
    n = rows.get(key if key in rows else "index/" + k.split("/")[-1], rows.get(k))
    out.append(dict(table=k, rows=n, share_of_group=round(n / TOTAL, 6), disposition=disp, reason=why))
miss = set(rows) - set(D) - {"index"}
json.dump(dict(total=TOTAL, rows=out, sum_rows=sum(r["rows"] for r in out), unlisted=sorted(miss)), open(T + "/results/plinder_group_table.json", "w"), indent=1)
with open(T + "/results/plinder_group_table.csv", "w") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print(sum(r["rows"] for r in out), TOTAL, sorted(miss))
