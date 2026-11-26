import pyarrow.parquet as pq, subprocess
V2='/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/'
rows=pq.ParquetFile(V2+'source-d5915ab673d7.parquet').read(columns=['source_uri','output','records']).to_pylist()
for r in rows:
    if '.owl' in r['source_uri']: print(r['output']+'/records/', r['source_uri'].split('#')[1])
