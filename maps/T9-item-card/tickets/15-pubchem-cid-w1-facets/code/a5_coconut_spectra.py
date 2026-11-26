"""A5: COCONUT csv (natural-product annotations) and spectra (GNPS ALL_GNPS.msp, GNPS-LIBRARY.msp, MassBank RIKEN msp, MassBank NIST msp) -> side tables keyed by CID through FULL InChIKey only
(ik_cid.n_cid = 1 and the CID has an item and is not a protected hold). Others -> cand tables with the reason. Also profiles the COCONUT sql dump by table name (no key -> excluded evidence)."""
import os, sys, json, time, duckdb, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
B = W1L1 + "/20261103-night/"; SP = W1L1 + "/20261102-spectrum-targeted/"
con = duckdb.connect(); con.execute(f"set threads={int(float(os.environ.get('RESOURCE_CPU_CORES', 16)))}; set memory_limit='{os.environ.get('MEM','60GB')}'; set temp_directory='{OUT}/lookup/_tmp'")
for d in ("side", "cand"): os.makedirs(f"{OUT}/{d}", exist_ok=True)
t0 = time.time(); q = lambda s: con.execute(s).fetchall()
def w(sql, dst):
    con.execute(f"copy ({sql}) to '{dst}.tmp' (format parquet, compression zstd)"); os.replace(dst + ".tmp", dst)
ST = {}
con.execute(f"create table ikc as select inchikey, n_cid, cid_min from read_parquet('{OUT}/lookup/ik_cid.parquet')")
con.execute(f"create table held as select distinct inchikey from read_parquet('{OUT}/lookup/anchor_all.parquet') where held")
# ---------------- COCONUT csv
g = B + "input-061c6211c4f907af0463/records/part-*.parquet"
con.execute(f"create table co as select record_id rid, payload.fields f from read_parquet('{g}')")
ST["coconut_csv_rows"] = q("select count(*) from co")[0][0]
con.execute("create table com as select c.rid, c.f, c.f.standard_inchi_key ik, k.n_cid, k.cid_min, (c.f.standard_inchi_key in (select inchikey from held)) is_held from co c left join ikc k on k.inchikey = c.f.standard_inchi_key")
ST["coconut_no_key"], ST["coconut_unique_cid"], ST["coconut_ambiguous"], ST["coconut_no_item"], ST["coconut_held"] = q("select sum((ik is null or ik='')::int), sum((n_cid=1)::int), sum((n_cid>1)::int), sum((n_cid is null and ik is not null and ik<>'')::int), sum(coalesce(is_held,false)::int) from com")[0]
ST["coconut_distinct_ik_matched"] = q("select count(distinct ik) from com where n_cid=1")[0][0]
w("select rid, ik, n_cid, cid_min, case when ik is null or ik='' then 'no_key' when n_cid is null then 'no_item_with_this_key' else 'key_shared_by_several_cids' end reason from com where ik is null or ik='' or n_cid is null or n_cid<>1", OUT + "/cand/coconut_nomatch.parquet")
sql = """select cid_min cid, 'np' kind, f.identifier facet_key, 3 evidence_level, 'w1-nonprotein' l1_dataset, rid l1_record_id, 'coconut' license_src,
  to_json({identifier: f.identifier, name: f.name, annotation_level: f.annotation_level, organisms: f.organisms, collections: f.collections, dois: f.dois, cas: f.cas,
   chemical_super_class: f.chemical_super_class, chemical_class: f.chemical_class, chemical_sub_class: f.chemical_sub_class, direct_parent: f.direct_parent_classification,
   np_pathway: f.np_classifier_pathway, np_superclass: f.np_classifier_superclass, np_class: f.np_classifier_class, np_likeness: f.np_likeness, contains_sugar: f.contains_sugar}) payload
  from com where n_cid=1 and not coalesce(is_held,false) qualify row_number() over (partition by ik order by f.identifier)=1 order by cid_min, f.identifier"""
w(sql, OUT + "/side/coconut.parquet")
ST["coconut_facets"], ST["coconut_cids"] = q(f"select count(*), count(distinct cid) from read_parquet('{OUT}/side/coconut.parquet')")[0]
ST["coconut_with_organisms"] = q(f"select sum((coalesce(json_extract_string(payload,'$.organisms'),'')<>'')::int) from read_parquet('{OUT}/side/coconut.parquet')")[0][0]
# sql dump profile
ST["coconut_sql_by_table"] = q(f"select coalesce(payload.table_name,'(statement)') t, payload.record_type, count(*) from read_parquet('{B}input-92406fb4f3101f033d46/records/part-*.parquet') group by all order by 3 desc limit 25")
ST["seconds_coconut"] = time.time() - t0; print(json.dumps(ST, default=str), flush=True)
# ---------------- spectra
SRC = {"gnps_all": SP + "input-e692c0202ecb165bb818", "gnps_lib": SP + "input-5803cf0b03f99d9ff6d5", "massbank_riken": SP + "input-390a4924556d413aa737"}
nist = glob.glob(W1L1 + "/20261101/input-b227985db6cf1e4a")  # MassBank NIST (v1 layout, duplicate format; profiled by count only)
for name, d in SRC.items():
    con.execute(f"""create or replace table sp_{name} as select record_id rid, ordinal, payload.name nm,
       list_filter(payload.properties, x -> x.key in ('INCHIKEY','PRECURSORMZ','PRECURSORTYPE','IONMODE','INSTRUMENTTYPE','INSTRUMENT','COLLISIONENERGY','SPECTRUMTYPE','MSLEVEL','Num Peaks','FORMULA','Ontology')) props
       from read_parquet('{d}/records/part-*.parquet')""")
    con.execute(f"""create or replace table sk_{name} as select rid, ordinal, nm,
       (list_filter(props, x -> x.key='INCHIKEY')[1]).value ik, (list_filter(props, x -> x.key='PRECURSORMZ')[1]).value pmz, (list_filter(props, x -> x.key='PRECURSORTYPE')[1]).value ptype,
       (list_filter(props, x -> x.key='IONMODE')[1]).value ionmode, (list_filter(props, x -> x.key='INSTRUMENTTYPE')[1]).value itype, (list_filter(props, x -> x.key='COLLISIONENERGY')[1]).value ce,
       (list_filter(props, x -> x.key='Num Peaks')[1]).value npk from sp_{name}""")
    ST[f"{name}_rows"], ST[f"{name}_ik_null_or_na"], ST[f"{name}_ik_len27"] = q(f"select count(*), sum((ik is null or ik in ('','N/A','NA','null'))::int), sum((length(ik)=27)::int) from sk_{name}")[0]
    ST[f"{name}_matched_unique_cid_rows"], ST[f"{name}_ambig_rows"], ST[f"{name}_noitem_rows"], ST[f"{name}_held_rows"] = q(f"""select sum((k.n_cid=1)::int), sum((k.n_cid>1)::int), sum((k.n_cid is null and length(s.ik)=27)::int), sum((s.ik in (select inchikey from held))::int) from sk_{name} s left join ikc k on k.inchikey = s.ik""")[0]
# GNPS library vs ALL: duplicates?
ST["gnps_lib_in_all_by_ik_pmz_ptype"] = q("select count(*), sum((exists(select 1 from sk_gnps_all a where a.ik=l.ik and a.pmz=l.pmz and a.ptype=l.ptype))::int) from sk_gnps_lib l")[0]
con.execute("create table spall as select 'gnps' src, * from sk_gnps_all union all select 'massbank', * from sk_massbank_riken")
con.execute("create table spm as select s.*, k.n_cid, k.cid_min, (s.ik in (select inchikey from held)) is_held from spall s join ikc k on k.inchikey = s.ik where length(s.ik)=27")
w("""select s.src, s.rid, s.ik, k.n_cid, case when k.n_cid is null then 'no_item_with_this_key' else 'key_shared_by_several_cids' end reason from spall s left join ikc k on k.inchikey=s.ik where length(s.ik)=27 and (k.n_cid is null or k.n_cid>1)
   union all select s.src, s.rid, s.ik, null, 'no_full_key' from spall s where s.ik is null or length(s.ik)<>27""", OUT + "/cand/spectra_nomatch.parquet")
sql = """select cid_min cid, 'spectra' kind, src facet_key, 1 evidence_level, 'w1-nonprotein' l1_dataset, min(rid) l1_record_id, src license_src,
  to_json({source: src, n_spectra: count(*), ionmodes: list(distinct ionmode) filter (where ionmode is not null and ionmode<>''), precursor_types: list(distinct ptype order by ptype) filter (where ptype is not null and ptype<>''),
   instrument_types: list(distinct itype order by itype) filter (where itype is not null and itype<>''), n_peaks_min: min(try_cast(npk as bigint)), n_peaks_max: max(try_cast(npk as bigint)),
   precursor_mz_min: min(try_cast(pmz as double)), precursor_mz_max: max(try_cast(pmz as double)), names: list(distinct nm order by nm)[:4]}) payload
  from spm where n_cid=1 and not coalesce(is_held,false) group by cid_min, src order by cid_min, src"""
w(sql, OUT + "/side/spectra.parquet")
ST["spectra_facets"], ST["spectra_cids"], ST["spectra_spectra_represented"] = q(f"select count(*), count(distinct cid), sum(cast(json_extract_string(payload,'$.n_spectra') as bigint)) from read_parquet('{OUT}/side/spectra.parquet')")[0]
ST["seconds"] = time.time() - t0
json.dump(ST, open(OUT + "/side/a5_stats.json", "w"), indent=1, default=str); print(json.dumps(ST, indent=1, default=str))
