"""J1: per unit (cid, inchikey) from keys.parquet. Shard via RESOURCE_SHARD_INDEX/COUNT; Pool over RESOURCE_CPU_CORES.
Output: OUT/anchor_index/u<unit_id>.parquet (written to tmp then renamed; existing outputs are skipped)."""
import os, sys, time, json
from multiprocessing import Pool
import pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import units

OUT = os.environ.get("T905_OUT", "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111")


def do(u):
    uid, path, n, _ = u
    dst = f"{OUT}/anchor_index/u{uid}.parquet"
    if os.path.exists(dst):
        return uid, n, 0.0, "skip"
    t0 = time.time()
    k = pq.read_table(path + "/keys.parquet", columns=["ordinal", "namespace", "value", "role"])
    ns = k["namespace"].to_pylist() if False else None
    nsv = k["namespace"].cast(pa.string())
    cid = k.filter(pc.and_(pc.equal(nsv, "pubchem_cid"), pc.equal(k["role"].cast(pa.string()), "primary")))
    ik = k.filter(pc.equal(nsv, "inchikey"))
    a = pa.table({"unit_row": cid["ordinal"], "cid": cid["value"]})
    b = pa.table({"unit_row": ik["ordinal"], "inchikey": ik["value"]})
    # unit_row == ordinal for s5 (catalog keys_ordinal = unit_row)
    j = a.join(b, keys="unit_row", join_type="left outer").sort_by("unit_row")
    j = j.append_column("unit_id", pa.array([uid] * j.num_rows, pa.string()))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = dst + f".tmp{os.getpid()}"
    pq.write_table(j, tmp, compression="zstd")
    os.replace(tmp, dst)
    return uid, j.num_rows, time.time() - t0, "ok"


if __name__ == "__main__":
    si, sc = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
    cores = int(float(os.environ.get("RESOURCE_CPU_CORES", 4)))
    us = [u for i, u in enumerate(units.list_units()) if i % sc == si]
    if len(sys.argv) > 1: us = us[: int(sys.argv[1])]
    t0 = time.time(); done = 0; rows = 0
    rd = os.environ.get("RESOURCE_RUN_DIR", ".")
    with Pool(cores) as p:
        for uid, n, dt, st in p.imap_unordered(do, us):
            done += 1; rows += n
            json.dump({"at": time.time(), "completed": done, "of": len(us), "rows": rows, "elapsed": time.time() - t0, "unit": "units"},
                      open(rd + "/metrics.json.tmp", "w")); os.replace(rd + "/metrics.json.tmp", rd + "/metrics.json")
    print("done", done, rows, time.time() - t0)
