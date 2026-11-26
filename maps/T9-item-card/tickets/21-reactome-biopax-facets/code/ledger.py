#!/data/chai_env/bin/python
"""T9-21 exclusion ledger at unit level: one row per L1 unit (source file / graph part) of the Reactome group minus the SBML file(s)."""
import pyarrow.parquet as pq, csv, sys
V2='/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/'
rows=pq.ParquetFile(V2+'source-d5915ab673d7.parquet').read(columns=['source_uri','records']).to_pylist()
w=csv.writer(open(sys.argv[1],'w')); w.writerow(['source_uri','records','state'])
tot=0; ref=0
for r in rows:
    u=r['source_uri']
    if 'sbml' in u: st='T9-10_scope_sbml(23323_cited_281_ledger_reason_per_T9-18;_split_not_per_unit)'; ref+=r['records']
    elif '.owl' in u: st='E1_excluded_low_yield_biopax_traversal_tested'; tot+=r['records']
    else: st='E2_excluded_low_yield_graphdb_same_content_sampled'; tot+=r['records']
    w.writerow([u,r['records'],st])
print('units',len(rows),'ticket records',tot,'sbml',ref,'sum',tot+ref)
