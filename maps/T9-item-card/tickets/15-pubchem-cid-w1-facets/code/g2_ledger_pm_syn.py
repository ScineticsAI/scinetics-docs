#!/usr/bin/env python3
"""G2: window-free ledger for the pubchem-cid Synonym-filtered, CID-PMID, CID-SMILES and CID-IUPAC tables (precedence of reasons as in g1_ledger.py; each row exactly one state). PART=syn|pm. Writes results/ledger_raw_<PART>.json"""
import os, sys, json, time, duckdb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import *
PART = os.environ["PART"]; TAG = "final"
TMP = f"{OUT}/lookup/_tmp_{PART}"
os.makedirs(TMP, exist_ok=True)
con = duckdb.connect(); con.execute(f"set threads={int(float(os.environ.get('RESOURCE_CPU_CORES', 16)))}; set memory_limit='{os.environ.get('MEM','60GB')}'; set temp_directory='{TMP}'")
q = lambda s: con.execute(s).fetchall(); t0 = time.time(); R = {}
con.execute(f"create table anc as select cid, bool_or(has_item) has_item, bool_or(held) held from read_parquet('{OUT}/lookup/anchor_all.parquet') group by cid")
def tab(kind): return f"select try_cast(payload.fields.cid as bigint) cid, payload.fields.value v from read_parquet('{pc_glob(kind)}')"
if PART == "syn":
    con.execute(f"create table t as {tab('synonym')}"); con.execute(f"create table ti as {tab('title')}")
    con.execute("create table x as select t.cid, t.v, a.has_item, a.held, (ti.v = t.v) eqt from t left join anc a using (cid) left join ti on ti.cid=t.cid")
    R["rows"] = q("select count(*) from x")[0][0]
    R["empty_or_over_200_chars"] = q("select count(*) from x where v is null or v='' or length(v)>200")[0][0]
    R["no_item_or_protected_hold"] = q("select count(*) from x where not (v is null or v='' or length(v)>200) and (has_item is null or not has_item or held)")[0][0]
    R["equals_title"] = q("select count(*) from x where not (v is null or v='' or length(v)>200) and has_item and not held and eqt")[0][0]
    con.execute(f"create table fs as select item_id, facet_key, state from read_parquet('{OUT}/facets/{TAG}/u*.parquet') where facet_kind='pc_synonym'")
    con.execute("create table y as select cid, v from x where not (v is null or v='' or length(v)>200) and has_item and not held and not coalesce(eqt,false)")
    R["candidate_rows"] = q("select count(*) from y")[0][0]
    R["candidate_distinct_pairs"] = q("select count(distinct (cid, v)) from y")[0][0]
    R["repeated_rows_same_cid_text"] = R["candidate_rows"] - R["candidate_distinct_pairs"]
    R["facet_states"] = dict(q("select state, count(*) from fs group by 1"))
    R["facet_rows_matched_to_candidates"] = q("select count(*) from fs join (select distinct cid, v from y) y2 on fs.item_id = 'B:pubchem_cid:' || cast(y2.cid as varchar) and fs.facet_key = y2.v")[0][0]
else:
    con.execute(f"create table t as {tab('pmid')}")
    R["rows"] = q("select count(*) from t")[0][0]
    con.execute("create table x as select t.cid, t.v, a.has_item, a.held from t left join anc a using (cid)")
    R["cid_not_in_2d_set"] = q("select count(*) from x where has_item is null")[0][0]
    R["no_item_for_this_cid"] = q("select count(*) from x where has_item is not null and not has_item")[0][0]
    R["rows_with_item"] = q("select count(*) from x where has_item")[0][0]
    R["distinct_pairs_with_item"] = q("select count(distinct (cid, v)) from x where has_item")[0][0]
    R["repeated_pair_rows_with_item"] = R["rows_with_item"] - R["distinct_pairs_with_item"]
    R["held_item_distinct_pairs"] = q("select count(distinct (cid, v)) from x where has_item and held")[0][0]
    con.execute(f"create table lit as select item_id, facet_key from read_parquet('{P05}/facets/build3/u*.parquet') where facet_kind='literature' and state='rendered'")
    R["t905_rendered_literature_facets"] = q("select count(*) from lit")[0][0]
    R["rendered_pairs_matched_to_rows"] = q("select count(*) from lit join (select distinct cid, v from x where has_item and not held) p on lit.item_id = 'B:pubchem_cid:' || cast(p.cid as varchar) and lit.facet_key = p.v")[0][0]
    for k in ("smiles", "iupac"): R[k + "_rows"] = q(f"select count(*) from ({tab(k)})")[0][0]
R["seconds"] = time.time() - t0
json.dump(R, open(HERE + f"/../results/ledger2_{PART}.json", "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
