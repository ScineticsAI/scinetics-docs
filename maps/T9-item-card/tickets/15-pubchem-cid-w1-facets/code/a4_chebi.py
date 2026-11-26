"""A4: ChEBI (L2 chem_chebi_pg, which is read-only) -> OUT/side/chebi.parquet keyed by PubChem CID through the T9-05 bridge
chebi-pubchem-cid-full-inchikey (rows FULL_KEY_UNIQUE_BOTH_SIDES only; the CID must have an item). Others -> cand/chebi_nomatch.parquet.
Per CID one facet kind 'chebi' (payload json): chebi id, name, stars, definition, synonyms, parents (is_a / has_role / has_functional_parent names), organisms, selected xrefs."""
import os, sys, json, time, duckdb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
SEG = L2W1 + "/chem_chebi_pg/segments/"
BR = "/nas/nas6/users/wzc/datasets/_l2_bridges/20261111-t905-chebi-pubchem/chebi-pubchem-cid-full-inchikey.parquet"
con = duckdb.connect(); con.execute(f"set threads={int(float(os.environ.get('RESOURCE_CPU_CORES', 8)))}; set memory_limit='{os.environ.get('MEM','40GB')}'")
for d in ("side", "cand"): os.makedirs(f"{OUT}/{d}", exist_ok=True)
t0 = time.time(); q = lambda s: con.execute(s).fetchall()
def w(sql, dst):
    con.execute(f"copy ({sql}) to '{dst}.tmp' (format parquet, compression zstd)"); os.replace(dst + ".tmp", dst)
ST = {}
con.execute(f"create table ent as select * from read_parquet('{SEG}*.entities.parquet') where namespace='chebi'")
con.execute(f"create table rep as select entity_id, repr_kind, value, l1_record_id from read_parquet('{SEG}*.representations.parquet')")
con.execute(f"create table rel as select relation_type, subject_id, object_id, l1_record_id from read_parquet('{SEG}*.relations.parquet') where relation_type in ('is_a','has_role','has_functional_parent','found_in_organism')")
con.execute(f"create table xr as select entity_id, target_namespace ns, target_native_id v from read_parquet('{SEG}*.xrefs.parquet') where target_namespace in ('CAS','chembl','comptox','bindingdb','surechembl','pdb')")
con.execute(f"create table orgname as select entity_id, label from read_parquet('{SEG}*.entities.parquet') where entity_type='organism'")
con.execute(f"create table br as select chebi_entity, inchikey, pubchem_cids, resolution from read_parquet('{BR}')")
ST["chebi_entities"] = q("select count(*) from ent")[0][0]
ST["bridge_rows_by_resolution"] = dict(q("select resolution, count(*) from br group by 1"))
con.execute(f"create table anc as select cid, bool_or(has_item) has_item, bool_or(held) held from read_parquet('{OUT}/lookup/anchor_all.parquet') group by cid")
con.execute("""create table bm as select b.chebi_entity ce, try_cast(b.pubchem_cids as bigint) cid, a.has_item, a.held from br b left join anc a on a.cid = try_cast(b.pubchem_cids as bigint) where b.resolution='FULL_KEY_UNIQUE_BOTH_SIDES'""")
ST["bridge_unique_rows"], ST["bridge_unique_with_item"], ST["bridge_unique_held"] = q("select count(*), sum(coalesce(has_item,false)::int), sum(coalesce(held,false)::int) from bm")[0]
ST["cids_with_several_chebi"] = q("select count(*) from (select cid from bm where has_item group by cid having count(*)>1)")[0][0]
w("select b.chebi_entity, b.inchikey, b.resolution, b.pubchem_cids from br b where b.resolution<>'FULL_KEY_UNIQUE_BOTH_SIDES' or b.chebi_entity not in (select ce from bm where has_item)", OUT + "/cand/chebi_nomatch.parquet")
con.execute("create table nm as select entity_id, value nmv, l1_record_id from rep where repr_kind='name'")
sql = """select bm.cid, 'chebi' kind, bm.ce facet_key, 2 evidence_level, 'w1-nonprotein' l1_dataset,
 (select min(l1_record_id) from rep r where r.entity_id=bm.ce and r.repr_kind='chebi_accession') l1_record_id, 'chebi' license_src,
 to_json({chebi_id: upper(bm.ce),
  name: (select min(nmv) from nm where entity_id=bm.ce),
  stars: (select min(value) from rep where entity_id=bm.ce and repr_kind='chebi_stars'),
  definition: (select min(value) from rep where entity_id=bm.ce and repr_kind='definition'),
  synonyms: (select list(distinct value order by value) from rep where entity_id=bm.ce and repr_kind in ('name:synonym','name:iupac name','name:inn','name:brand name')),
  parents: (select list(distinct (r.relation_type || '|' || coalesce(n.nmv, r.object_id)) order by (r.relation_type || '|' || coalesce(n.nmv, r.object_id))) from rel r left join nm n on n.entity_id=r.object_id where r.subject_id=bm.ce and r.relation_type in ('is_a','has_role','has_functional_parent')),
  organisms: (select list(distinct o.label order by o.label) from rel r join orgname o on o.entity_id=r.object_id where r.subject_id=bm.ce and r.relation_type='found_in_organism'),
  xrefs: (select list(distinct (x.ns || '|' || x.v) order by (x.ns || '|' || x.v)) from xr x where x.entity_id=bm.ce)}) payload
 from bm where bm.has_item and not coalesce(bm.held,false) order by bm.cid, bm.ce"""
w(sql, OUT + "/side/chebi.parquet")
ST["facets"], ST["cids"] = q(f"select count(*), count(distinct cid) from read_parquet('{OUT}/side/chebi.parquet')")[0]
ST["with_definition"], ST["with_parents"], ST["with_organisms"], ST["with_xrefs"], ST["with_synonyms"] = q(f"""select sum((payload->>'$.definition' is not null)::int), sum((json_array_length(payload->'parents')>0)::int),
   sum((json_array_length(payload->'organisms')>0)::int), sum((json_array_length(payload->'xrefs')>0)::int), sum((json_array_length(payload->'synonyms')>0)::int) from read_parquet('{OUT}/side/chebi.parquet')""")[0]
ST["held_protected_skipped"] = q("select count(*) from bm where has_item and coalesce(held,false)")[0][0]
ST["seconds"] = time.time() - t0
json.dump(ST, open(OUT + "/side/chebi_stats.json", "w"), indent=1, default=str); print(json.dumps(ST, indent=1, default=str))
