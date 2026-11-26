import os,sys
C1='/nas/nas3/users/wzc/datasets/_catalog-v3-candidate-20261112'; os.environ['L1_V3_CATALOG']=C1
sys.path.insert(0,'/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3'); sys.path.insert(0,'/nas/nas8/users/wzc/code/scinetics-data')
import duckdb, reader
assert reader.CATALOG==C1
U=reader.units_by_id()
R='/nas/nas6/users/wzc/datasets/training-items-v1/t9-23-repoint-rev1/'
c=duckdb.connect(); c.execute('set threads=1')
P=R+'t9-22-defn-text-20261112/pc/ledger/pcdesc.parquet'
print(c.execute(f"select count(distinct catalog_unit_id), min(ordinal), max(ordinal), sum((ordinal=catalog_ordinal_lo)::int), count(*), count(distinct split_part(record_id,':',1)) from read_parquet('{P}')").fetchall())
rows=c.execute(f"select record_id,ordinal,catalog_unit_id,catalog_ordinal_lo,catalog_n_units from read_parquet('{P}') using sample reservoir(8 rows) repeatable (1)").fetchall()
for rid,o,uid,lo,n in rows:
    u=U[uid]; print(rid,o,uid,lo,'unit_records',u['records'],'unit_v2',u['v2_unit'][-40:], 'rid@lo', reader._record_ids_at(u['v3_unit'],[lo])[lo])
print(U[rows[0][2]]['records'], U[rows[0][2]]['dataset'])
