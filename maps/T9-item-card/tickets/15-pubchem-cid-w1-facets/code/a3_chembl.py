"""A3: ChEMBL 37 (w1-nonprotein L1 flat tables) -> side tables keyed by PubChem CID, matched by FULL InChIKey only.
Writes OUT/side/chembl_drug.parquet, OUT/side/chembl_activity.parquet, OUT/cand/chembl_molecule_nomatch.parquet (ambiguous / unmatched molregno), OUT/side/chembl_stats.json.
Match rule: compound_structures.standard_inchi_key (27 chars) equals the InChIKey of exactly one item CID (ik_cid.n_cid = 1). n_cid > 1 or none: not merged (candidate table).
Activity rows kept: standard_value not null, standard_units = 'nM', potential_duplicate = 0, data_validity_comment null, assay.relationship_type = 'D', confidence_score >= 8,
target SINGLE PROTEIN with exactly one component that has a UniProt accession. Everything else is counted per reason (not rendered)."""
import os, sys, json, time, duckdb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
U = json.load(open(os.environ.get("CHEMBL_UNITS", os.path.dirname(os.path.abspath(__file__)) + "/chembl_units.json")))
con = duckdb.connect(); con.execute(f"set threads={int(float(os.environ.get('RESOURCE_CPU_CORES', 16)))}; set memory_limit='{os.environ.get('MEM','80GB')}'; set temp_directory='{OUT}/lookup/_tmp'")
for d in ("side", "cand"): os.makedirs(f"{OUT}/{d}", exist_ok=True)
t0 = time.time(); q = lambda s: con.execute(s).fetchall()
def view(t): return f"read_parquet('{U[t][0]}/records/part-*.parquet')"
def w(sql, dst):
    con.execute(f"copy ({sql}) to '{dst}.tmp' (format parquet, compression zstd)"); os.replace(dst + ".tmp", dst)
ST = {"seconds": {}}
con.execute(f"create table ikc as select inchikey, n_cid, cid_min from read_parquet('{OUT}/lookup/ik_cid.parquet')")
con.execute(f"""create table mol as select m.payload.molregno molregno, m.payload.chembl_id chembl_id, m.payload.pref_name pref_name, m.payload.max_phase max_phase, m.payload.molecule_type molecule_type,
   m.payload.first_approval first_approval, m.payload.oral oral, m.payload.black_box_warning bbw, m.payload.natural_product np, m.payload.prodrug prodrug, m.payload.withdrawn_flag withdrawn, m.record_id rid, s.payload.standard_inchi_key ik
   from {view('molecule_dictionary')} m left join {view('compound_structures')} s on s.payload.molregno = m.payload.molregno""")
ST["molregno_total"], ST["molregno_with_key"] = q("select count(*), count(ik) from mol")[0]
con.execute("create table molm as select m.*, k.n_cid, k.cid_min from mol m left join ikc k on k.inchikey = m.ik")
ST["molregno_no_key"] = ST["molregno_total"] - ST["molregno_with_key"]
ST["molregno_unique_cid"], ST["molregno_ambiguous_cid"], ST["molregno_no_item"] = q("select sum((n_cid=1)::int), sum((n_cid>1)::int), sum((n_cid is null and ik is not null)::int) from molm")[0]
ST["distinct_cids_matched"] = q("select count(distinct cid_min) from molm where n_cid=1")[0][0]
w("select molregno, chembl_id, ik, n_cid, cid_min, case when ik is null then 'no_key' when n_cid is null then 'no_item_with_this_key' when n_cid>1 then 'key_shared_by_several_cids' end reason from molm where n_cid is null or n_cid<>1", OUT + "/cand/chembl_molecule_nomatch.parquet")
con.execute("create table mm as select * from molm where n_cid=1")
# ---- drug / compound annotations
con.execute(f"""create table mech as select payload.molregno molregno, payload.mechanism_of_action moa, payload.action_type act, payload.tid tid, record_id rid from {view('drug_mechanism')}""")
con.execute(f"""create table tdict as select payload.tid tid, payload.pref_name tname, payload.organism org, payload.target_type ttype, payload.chembl_id tchembl from {view('target_dictionary')}""")
con.execute(f"""create table ind as select payload.molregno molregno, payload.mesh_heading mesh, coalesce(payload.max_phase_for_ind.integer, cast(payload.max_phase_for_ind.real as bigint)) ph, record_id rid from {view('drug_indication')}""")
con.execute(f"""create table atc as select a.payload.molregno molregno, b.payload.level5 level5, b.payload.who_name who, b.payload.level4_description l4, a.record_id rid
   from {view('molecule_atc_classification')} a left join {view('atc_classification')} b on b.payload.level5 = a.payload.level5""")
con.execute(f"""create table syn as select payload.molregno molregno, payload.syn_type styp, payload.synonyms syn from {view('molecule_synonyms')}""")
sql = """select mm.cid_min cid, 'chembl_drug' kind, mm.chembl_id facet_key, 2 evidence_level, 'w1-nonprotein' l1_dataset, mm.rid l1_record_id, 'chembl-37' license_src,
  to_json({chembl_id: mm.chembl_id, pref_name: mm.pref_name, molecule_type: mm.molecule_type, max_phase: mm.max_phase, first_approval: mm.first_approval, oral: mm.oral, black_box_warning: mm.bbw,
   natural_product: mm.np, prodrug: mm.prodrug, withdrawn: mm.withdrawn,
   mechanisms: (select list(distinct (coalesce(me.act,'') || '|' || coalesce(me.moa,'') || '|' || coalesce(t.tname,''))) from mech me left join tdict t on t.tid=me.tid where me.molregno=mm.molregno),
   indications: (select list(distinct (coalesce(i.mesh,'') || '|' || coalesce(cast(i.ph as varchar),''))) from ind i where i.molregno=mm.molregno),
   atc: (select list(distinct (a.level5 || '|' || coalesce(a.who,'') )) from atc a where a.molregno=mm.molregno),
   synonyms: (select list(distinct (s.styp || '|' || s.syn)) from syn s where s.molregno=mm.molregno)}) payload
  from mm order by mm.cid_min, mm.chembl_id"""
w(sql, OUT + "/side/chembl_drug.parquet")
ST["drug_facets"] = q(f"select count(*), count(distinct cid) from read_parquet('{OUT}/side/chembl_drug.parquet')")[0]
ST["drug_with_mechanism_or_indication_or_atc"] = q(f"select count(*) from read_parquet('{OUT}/side/chembl_drug.parquet') where json_array_length(payload->'mechanisms')>0 or json_array_length(payload->'indications')>0 or json_array_length(payload->'atc')>0")[0][0]
ST["seconds"]["drug"] = time.time() - t0; print(ST, flush=True)
# ---- activities
con.execute(f"""create table asy as select payload.assay_id assay_id, payload.tid tid, payload.relationship_type rel, payload.confidence_score conf, payload.chembl_id achembl from {view('assays')}""")
con.execute(f"""create table tc as select payload.tid tid, payload.component_id cid_ from {view('target_components')}""")
con.execute(f"""create table cs as select payload.component_id cid_, payload.accession acc from {view('component_sequences')}""")
con.execute("create table tcn as select tid, count(*) ncomp, min(cid_) comp from tc group by tid")
con.execute("create table tgt as select t.tid, t.tname, t.org, t.ttype, n.ncomp, c.acc from tdict t left join tcn n using (tid) left join cs c on c.cid_ = n.comp")
con.execute(f"""create table docs as select payload.doc_id doc_id, payload.pubmed_id pmid from {view('docs')}""")
con.execute(f"""create table act as select payload.activity_id aid, payload.assay_id assay_id, payload.doc_id doc_id, payload.molregno molregno, payload.standard_type stype, payload.standard_relation srel,
   coalesce(payload.standard_value.real, cast(payload.standard_value.integer as double)) sval, payload.standard_units sunit, payload.potential_duplicate dup, payload.data_validity_comment dvc,
   payload.pchembl_value pch, record_id rid from {view('activities')}""")
ST["activity_rows"] = q("select count(*) from act")[0][0]
con.execute("""create table a2 as select a.*, mm.cid_min cid, y.rel, y.conf, g.ttype, g.ncomp, g.acc, g.tname, g.org, d.pmid,
   case when mm.molregno is null then '1_molregno_not_merged'
        when a.sval is null then '2_no_standard_value' when a.sunit is distinct from 'nM' then '3_units_not_nM'
        when coalesce(a.dup,0)<>0 or a.dvc is not null then '4_flagged_duplicate_or_invalid'
        when y.assay_id is null then '5_assay_missing'
        when y.rel is distinct from 'D' or coalesce(y.conf,0)<8 then '6_not_direct_or_low_confidence'
        when g.ttype is distinct from 'SINGLE PROTEIN' or coalesce(g.ncomp,0)<>1 or g.acc is null then '7_target_not_single_protein_with_accession'
        else '0_kept' end why
   from act a left join mm on mm.molregno = a.molregno left join asy y on y.assay_id = a.assay_id left join tgt g on g.tid = y.tid left join docs d on d.doc_id = a.doc_id""")
ST["activity_rows_by_reason"] = dict(q("select why, count(*) from a2 group by why order by why"))
# BindingDB overlap on exact (cid, uniprot, type, value)
con.execute(f"""create table bdb as select cid::bigint cid, payload from read_parquet('{P05}/side/activity.parquet')""")
ST["bindingdb_side_rows"] = q("select count(*) from bdb")[0][0]
sql = """select cid, 'chembl_activity' kind, (acc || '|' || stype || '|' || coalesce(srel,'') || '|' || cast(sval as varchar) || '|' || coalesce(cast(pmid as varchar),'')) facet_key, 1 evidence_level,
  'w1-nonprotein' l1_dataset, rid l1_record_id, 'chembl-37' license_src,
  to_json({uniprot: acc, target: tname, organism: org, type: stype, relation: srel, value: sval, pchembl: pch, pmid: pmid, activity_id: aid}) payload
  from a2 where why='0_kept' qualify row_number() over (partition by cid, acc, stype, srel, sval, pmid order by aid) = 1 order by cid, facet_key"""
w(sql, OUT + "/side/chembl_activity.parquet")
ST["activity_facets_after_exact_dedup"] = q(f"select count(*), count(distinct cid), count(distinct json_extract_string(payload,'$.uniprot')) from read_parquet('{OUT}/side/chembl_activity.parquet')")[0]
ST["seconds"]["total"] = time.time() - t0
json.dump(ST, open(OUT + "/side/chembl_stats.json", "w"), indent=1, default=str); print(json.dumps(ST, indent=1, default=str))
