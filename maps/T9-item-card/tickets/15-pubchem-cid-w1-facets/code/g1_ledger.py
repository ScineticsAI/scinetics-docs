#!/usr/bin/env python3
"""G1: ledger L1 record -> referenced / reason for pubchem-cid (1,335,098,764) and w1-nonprotein (391,908,169); difference must be 0.
Catalog: /nas/nas8/users/wzc/datasets/_catalog/l1-20261101 (v2 catalog, explicit). pubchem-cid is read as released (v2 slim path). Writes results/ledger.json"""
import os, sys, json, re, time, duckdb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import *
TAG = os.environ.get("TAG", "final"); PART = os.environ.get("PART", "all"); CAT = "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/"
con = duckdb.connect(); con.execute(f"set threads={int(float(os.environ.get('RESOURCE_CPU_CORES', 48)))}; set memory_limit='{os.environ.get('MEM','120GB')}'; set temp_directory='{OUT}/lookup/_tmp'")
q = lambda s: con.execute(s).fetchall(); t0 = time.time()
L = {"catalog": CAT, "pubchem_cid_l1": PC, "tag": TAG, "pubchem-cid": {}, "w1-nonprotein": {}}
con.execute(f"create table anc as select cid, bool_or(has_item) has_item, bool_or(held) held from read_parquet('{OUT}/lookup/anchor_all.parquet') group by cid")
con.execute(f"create table fa as select item_id, facet_kind, facet_key, state from read_parquet('{OUT}/facets/{TAG}/u*.parquet')")
# ---- pubchem-cid catalog split
cat = con.execute(f"select source_uri, records::bigint n, dedup_class from read_parquet('{CAT}pubchem-cid.parquet')").fetchall()
tot = sum(c[1] for c in cat); ded = sum(c[1] for c in cat if c[2] == "a")
P = L["pubchem-cid"]; P["catalog_records"] = tot; P["retired_duplicate_tables_records"] = ded; P["retired_duplicate_tables"] = [(c[0].rsplit("/", 1)[-1], c[1]) for c in cat if c[2] == "a"]
P["canonical"] = {}
def tab(kind): return f"select try_cast(payload.fields.cid as bigint) cid, payload.fields.value v, ordinal from read_parquet('{pc_glob(kind)}')"
for kind in (("title", "date") if PART in ("all", "td") else ()):
    con.execute(f"create or replace table t as {tab(kind)}")
    r = q(f"""select case when not a.has_item then 'no_item_for_this_cid' when a.held then 'protected_molecule_hold' when f.state is null then 'item_keeps_v3_row' else f.state end s, count(*) from t join anc a using (cid)
       left join (select item_id, state from fa where facet_kind='pc_{kind}') f on f.item_id = 'B:pubchem_cid:' || cast(t.cid as varchar) group by 1 order by 1""")
    P["canonical"][kind] = dict(rows=sum(x[1] for x in r), states=dict(r))
if PART in ('all', 'syn'):
  con.execute(f"create or replace table t as {tab('synonym')}")
  con.execute(f"create or replace table ti as {tab('title')}")
  r = q(f"""with x as (select t.cid, t.v, row_number() over (partition by t.cid, t.v order by t.ordinal) rn, a.has_item, a.held, ti.v tv from t join anc a using (cid) left join ti on ti.cid = t.cid)
   select case when v is null or v='' or length(v)>200 then 'empty_or_over_200_chars' when not has_item or held then 'no_item_or_protected_hold' when v = tv then 'equals_title' when rn>1 then 'repeated_row' when f.state is null then 'cut_by_preselection_40_per_cid' else f.state end s, count(*)
   from x left join (select item_id, facet_key, state from fa where facet_kind='pc_synonym') f on f.item_id = 'B:pubchem_cid:' || cast(x.cid as varchar) and f.facet_key = x.v and x.rn = 1 group by 1 order by 1""")
  P["canonical"]["synonym"] = dict(rows=sum(x[1] for x in r), states=dict(r))
if PART in ('all', 'pm'):
  con.execute(f"create or replace table t as {tab('pmid')}")
  con.execute(f"create table lit as select item_id, facet_key from read_parquet('{P05}/facets/build3/u*.parquet') where facet_kind='literature' and state='rendered'")
  r = q(f"""with x as (select t.cid, t.v, row_number() over (partition by t.cid, t.v order by t.ordinal) rn, a.has_item, a.held from t left join anc a using (cid))
     select case when has_item is null then 'cid_not_in_2d_set' when not has_item then 'no_item_for_this_cid' when rn>1 then 'repeated_pair' when held then 'protected_molecule_v3_row' when l.item_id is not null then 'rendered_in_T9-05_literature' else 'cut_by_literature_cap_20_or_budget' end s, count(*)
     from x left join lit l on l.item_id = 'B:pubchem_cid:' || cast(x.cid as varchar) and l.facet_key = x.v and x.rn = 1 group by 1 order by 1""")
  P["canonical"]["pmid"] = dict(rows=sum(x[1] for x in r), states=dict(r))
  for kind, n in (("smiles", None), ("iupac", None)):
      P["canonical"][kind] = dict(rows=q(f"select count(*) from ({tab(kind)})")[0][0], states={"excluded_duplicate_of_2D_sdf_field": None})
if PART == "all": P["sum_canonical_rows"] = sum(v["rows"] for v in P["canonical"].values()); P["difference"] = tot - ded - P["sum_canonical_rows"]
print(json.dumps(P, default=str), flush=True)
if PART in ('all', 'w1'):
  # ---- w1-nonprotein catalog by family
  rows = con.execute(f"select source_uri, records::bigint n from read_parquet('{CAT}w1-nonprotein.parquet')").fetchall()
  def fam(u):
      if re.search(r"\d{7}_\d{7}/", u) or "pubchem_bioassay" in u: return "pubchem_bioassay"
      m = re.search(r"sqlite-table=(\w+)", u)
      if m: return "chembl:" + m.group(1)
      for k, v in (("pgsql_allstars", "chebi:pg_dump"), ("chebi", "chebi:sdf_or_owl") if "S12" in u else ("zzz", ""), ("coconut_csv", "coconut:csv"), ("coconut_sdf", "coconut:sdf"), ("coconut-dump", "coconut:sql_dump"), ("MassBank.json", "massbank:json"),
                   ("NISTformat", "massbank:nist_msp"), ("RIKENformat", "massbank:riken_msp"), ("ALL_GNPS", "gnps:all_msp"), ("GNPS-LIBRARY", "gnps:library_msp"), ("aqsoldb", "aqsoldb"), ("moleculenet", "moleculenet"),
                   ("S30_ord", "ord"), ("rhea", "rhea:other"), ("chebi.owl", "rhea:chebi_owl"), ("SPICE", "spice")):
          if k in u: return v
      return "other:" + u[-60:]
  F = {}
  for u, n in rows:
      f = fam(u); F.setdefault(f, [0, 0]); F[f][0] += 1; F[f][1] += n
  W = L["w1-nonprotein"]; W["catalog_records"] = sum(n for _, n in rows); W["families"] = {k: dict(entries=v[0], records=v[1]) for k, v in sorted(F.items())}
  # bioassay exact states from the extracted rows
  con.execute(f"create table r as select cid, aid, outcome from read_parquet('{OUT}/bioassay/rows/s*.parquet')")
  ba = q("""select case when a.cid is null and r.cid is null then 'cid_empty' when a.cid is null then 'cid_not_in_2d_set' when not a.has_item then 'no_item_for_this_cid' when a.held then 'protected_molecule_hold' else 'counted_in_cid_aggregate' end s, count(*)
     from r left join anc a using (cid) group by 1 order by 1""")
  W["bioassay_data_rows_by_state"] = dict(ba)
  W["bioassay_header_rows_not_data"] = F["pubchem_bioassay"][1] - sum(x[1] for x in ba)
  con.execute(f"create table bf as select cid, payload from read_parquet('{OUT}/side/bioassay.parquet')")
  con.execute(f"create table bfr as select b.cid, b.payload from bf b join fa f on f.item_id='B:pubchem_cid:' || cast(b.cid as varchar) and f.facet_kind='bioassay' and f.state='rendered'")
  W["bioassay_rendered_facets"], W["bioassay_result_rows_in_rendered_counts"], W["bioassay_pairs_active_named_in_text"] = q("select count(*), sum(cast(json_extract_string(payload,'$.result_rows') as bigint)), sum(json_array_length(json_extract(payload,'$.active_aids'))) from bfr")[0]
  W["bioassay_pairs_counted"] = q("select sum(cast(json_extract_string(payload,'$.tested') as bigint)) from bfr")[0][0]
  W["facet_states_in_v4"] = q("select facet_kind, state, count(*) from fa group by 1,2 order by 1,2")
L["seconds"] = time.time() - t0
json.dump(L, open(HERE + "/../results/ledger_raw_" + PART + ".json", "w"), indent=1, default=str); print(json.dumps(L["w1-nonprotein"], indent=1, default=str))
