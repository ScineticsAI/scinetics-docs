"""T9-11: independent PubChem-overlap check of the built items: every item anchor key against the RAW InChIKey strings of the T9-05 anchor index (not the hashed copy used by lookup.py).
Writes OUT/checks/pcraw.json. A hit means an own item duplicates a PubChem-pack entity (must be 0)."""
import glob, json, os, sys, time
from multiprocessing import Pool
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
AI = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111/anchor_index"
keys = pa.array(sorted(pq.read_table(f, columns=["anchor_value"])["anchor_value"].to_pylist()[i] for f in sorted(glob.glob(C.OUT + "/items/B/small-mol-v1/part-*.parquet")) for i in range(pq.ParquetFile(f).metadata.num_rows)), pa.string()) if False else None
ks = []
for f in sorted(glob.glob(C.OUT + "/items/B/small-mol-v1/part-*.parquet")): ks += pq.read_table(f, columns=["anchor_value"])["anchor_value"].to_pylist()
VS = pa.array(sorted(set(ks)), pa.string())
def do(f):
    t = pq.read_table(f, columns=["inchikey"])["inchikey"]
    m = pc.is_in(t, value_set=VS)
    return t.length(), pc.sum(m).as_py() or 0, sorted(set(t.filter(m).to_pylist()))[:5]
if __name__ == "__main__":
    fs = sorted(glob.glob(AI + "/u*.parquet")); t0 = time.time()
    with Pool(int(float(os.environ.get("RESOURCE_CPU_CORES", 4)))) as p: res = p.map(do, fs)
    out = dict(items=len(ks), distinct_keys=len(VS), anchor_index_files=len(fs), anchor_rows=sum(r[0] for r in res), rows_matching_item_keys=sum(r[1] for r in res), examples=[e for r in res for e in r[2]][:5], seconds=round(time.time() - t0, 1))
    C.write_json(out, C.OUT + "/checks/pcraw.json"); print(json.dumps(out))
