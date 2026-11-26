"""A2b: compare pubchem-cid SMILES/IUPAC/Title/Synonym with the 2D-SDF fields on the sampled units (n = sampled CIDs)."""
import os, sys, json, time, duckdb, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
con = duckdb.connect(); con.execute(f"set threads={int(float(os.environ.get('RESOURCE_CPU_CORES', 16)))}; set memory_limit='{os.environ.get('MEM','40GB')}'")
con.execute(f"create table s as select * from read_parquet('{OUT}/profile/sdf_sample/u*.parquet')")
q = lambda x: con.execute(x).fetchall()
R = {"sample_cids": q("select count(*), count(distinct cid) from s")[0]}
def tab(kind): return f"select try_cast(payload.fields.cid as bigint) cid, payload.fields.value v from read_parquet('{pc_glob(kind)}') where try_cast(payload.fields.cid as bigint) in (select cid from s)"
con.execute(f"create table ts as {tab('smiles')}"); con.execute(f"create table ti as {tab('iupac')}"); con.execute(f"create table tt as {tab('title')}"); con.execute(f"create table ty as {tab('synonym')}")
R["smiles"] = dict(zip(["rows", "equal_to_sdf_PUBCHEM_SMILES", "sdf_smiles_null"], q("select count(*), sum((ts.v=s.PUBCHEM_SMILES)::int), sum((s.PUBCHEM_SMILES is null)::int) from ts join s using (cid)")[0]))
R["iupac"] = dict(zip(["rows", "equal_IUPAC_NAME", "equal_any_name", "sdf_name_null"], q("""select count(*), sum((ti.v=s.PUBCHEM_IUPAC_NAME)::int),
   sum((ti.v in (s.PUBCHEM_IUPAC_NAME,s.PUBCHEM_IUPAC_SYSTEMATIC_NAME,s.PUBCHEM_IUPAC_OPENEYE_NAME,s.PUBCHEM_IUPAC_CAS_NAME,s.PUBCHEM_IUPAC_TRADITIONAL_NAME))::int), sum((s.PUBCHEM_IUPAC_NAME is null)::int) from ti join s using (cid)""")[0]))
R["title"] = dict(zip(["rows", "equal_any_sdf_name", "title_empty"], q("""select count(*), sum((tt.v in (s.PUBCHEM_IUPAC_NAME,s.PUBCHEM_IUPAC_SYSTEMATIC_NAME,s.PUBCHEM_IUPAC_OPENEYE_NAME,s.PUBCHEM_IUPAC_CAS_NAME,s.PUBCHEM_IUPAC_TRADITIONAL_NAME))::int), sum((tt.v is null or tt.v='')::int) from tt join s using (cid)""")[0]))
R["synonym"] = dict(zip(["rows", "equal_any_sdf_name", "cids_with_synonym", "title_among_synonyms_cids"], q("""select count(*), sum((ty.v in (s.PUBCHEM_IUPAC_NAME,s.PUBCHEM_IUPAC_SYSTEMATIC_NAME,s.PUBCHEM_IUPAC_OPENEYE_NAME,s.PUBCHEM_IUPAC_CAS_NAME,s.PUBCHEM_IUPAC_TRADITIONAL_NAME))::int), count(distinct ty.cid), 0 from ty join s using (cid)""")[0]))
R["title_in_synonyms"] = q("select count(*), sum((exists(select 1 from ty where ty.cid=tt.cid and ty.v=tt.v))::int) from tt")[0]
R["title_is_first_synonym_proxy"] = "see profile of synonym ordering in A1 (ordinal)"
# RDKit: do differing SMILES denote the same molecule?
rows = q("select ts.cid, ts.v, s.PUBCHEM_SMILES from ts join s using (cid) where ts.v <> s.PUBCHEM_SMILES")
R["smiles_differing_rows_in_sample"] = len(rows)
random.seed(20261112); random.shuffle(rows); rows = rows[:100000]
from rdkit import Chem, RDLogger
RDLogger.DisableLog("rdApp.*")
same = bad = diff = 0
for c, a, b in rows:
    ma, mb = Chem.MolFromSmiles(a), Chem.MolFromSmiles(b)
    if ma is None or mb is None: bad += 1; continue
    if Chem.MolToSmiles(ma) == Chem.MolToSmiles(mb): same += 1
    else: diff += 1
R["smiles_differing_rdkit_check"] = dict(n=len(rows), seed=20261112, same_canonical=same, unparsable=bad, different=diff)
json.dump(R, open(OUT + "/profile/a2b_compare.json", "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
