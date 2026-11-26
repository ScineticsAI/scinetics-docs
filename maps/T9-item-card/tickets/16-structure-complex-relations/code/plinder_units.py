"""Map PLINDER L1 v2 units (source-3361f6950cf1, l1/20261101) to their source file (first record's source_uri) and record counts. Output arg1 (parquet)."""
import glob, os, sys, re
import pyarrow as pa, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
R = "/nas/nas2/users/wzc/datasets/source-3361f6950cf1/l1/20261101"
def one(u):
    fs = sorted(glob.glob(u + "/records/part-*.parquet"))
    n = sum(pq.ParquetFile(f).metadata.num_rows for f in fs)
    t = pq.ParquetFile(fs[0]).read_row_group(0, columns=["source_uri", "record_kind"]).slice(0, 1).to_pylist()[0]
    return os.path.basename(u), t["source_uri"], t["record_kind"], n, len(fs)
us = sorted(glob.glob(R + "/input-*"))
with ThreadPoolExecutor(16) as ex: rows = list(ex.map(one, us))
pq.write_table(pa.table({"unit": [r[0] for r in rows], "source_uri": [r[1] for r in rows], "record_kind": [r[2] for r in rows], "records": [r[3] for r in rows], "parts": [r[4] for r in rows]}), sys.argv[1])
print(len(rows), sum(r[3] for r in rows))
