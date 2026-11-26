"""T9-14: evidence for the small STITCH tables (groups 3-8). Sample, seed 20261112, n stated in the output.
 aliases: share of 'source' labels that are bare numeric codes (no legend in L1); chemicals: for n stereo ids mapped by E1, RDKit full InChIKey of the STITCH SMILES vs the stated/pack key."""
import duckdb, json, random, sys
from rdkit import Chem, RDLogger
from rdkit.Chem import inchi
RDLogger.DisableLog("rdApp.*")
B = "/nas/nas6/users/wzc/datasets/_l2_bridges/20261112-t914-stitch"
c = duckdb.connect(); c.execute("SET threads=16")
R = {}
al = "/nas/nas5/users/wzc/datasets/stitch/l1/20261102-schema-v2-scale-slim-v1/input-0f3d7a7ed71ee0bd2eff/records/part-000[0-4]*.parquet"
c.execute(f"CREATE TABLE a AS SELECT payload.fields.alias al, payload.fields.source src FROM read_parquet('{al}')")
R["aliases_sample_rows"], R["aliases_numeric_source_rows"], R["aliases_distinct_sources"] = c.execute("select count(*), count(*) filter (where regexp_matches(src,'^[0-9]+$')), count(distinct src) from a").fetchone()
ch = "/nas/nas5/users/wzc/datasets/stitch/l1/20261101-slim-v1/input-62cea161651d6ca2/records/part-000[0-2]*.parquet"
c.execute(f"CREATE TABLE ch AS SELECT payload.chemical chem, payload.SMILES_string smi FROM read_parquet('{ch}')")
c.execute(f"CREATE TABLE m AS SELECT entity_id chem, any_value(inchikey) ik FROM read_parquet('{B}/chemical-map/chem-map.parquet') WHERE via LIKE 'E1%' GROUP BY 1")
rows = c.execute("select ch.chem, ch.smi, m.ik from ch join m using(chem)").fetchall()
random.Random(20261112).shuffle(rows); rows = rows[:50000]
same = full = bad = 0
for _, smi, ik in rows:
    mol = Chem.MolFromSmiles(smi)
    if mol is None: bad += 1; continue
    k = inchi.MolToInchiKey(mol)
    full += (k == ik); same += (k[:14] == ik[:14])
R["chemicals_sample_n"] = len(rows); R["chemicals_smiles_unparsable"] = bad; R["chemicals_rdkit_key_equals_stated_full"] = full; R["chemicals_rdkit_connectivity_equals"] = same
json.dump(R, open("results/sample_tables.json", "w"), indent=1); print(R)
