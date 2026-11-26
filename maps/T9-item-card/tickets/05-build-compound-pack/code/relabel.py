"""Labels-only relabel table: items/<tag> + facets/<tag> -> OUT/relabel/<tag>/u*.parquet keyed by item_id
(license_id, license_ids, license_verdict, license_mode) from item-license-registry.json. No body is touched.
Shard: RESOURCE_SHARD_INDEX/COUNT over units; Pool over RESOURCE_CPU_CORES. Rerun-safe."""
import glob, json, os, sys, time
from multiprocessing import Pool
import pyarrow as pa, pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("T905_OUT", "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111")
TAG = os.environ.get("T905_TAG", "build3")
sys.path.insert(0, HERE)
import licreg
REG = licreg.load(os.path.dirname(HERE) + "/item-license-registry.json")
IDS = REG["item_license_ids"]
VER = REG["license_table"]
KIND_SRC = {"activity": "bindingdb", "protein_link": "stitch", "reaction": "rhea", "literature": "pubchem"}


def do(f):
    u = os.path.basename(f)
    dst = f"{OUT}/relabel/{TAG}/{u}"
    if os.path.exists(dst): return u, -1
    it = pq.read_table(f, columns=["item_id", "license_id", "license_verdict"])
    if it.num_rows == 0: return u, 0
    ids = it["item_id"].to_pylist()
    extra = {}
    ff = f"{OUT}/facets/{TAG}/{u}"
    if os.path.exists(ff):
        ft = pq.read_table(ff, columns=["item_id", "facet_kind", "facet_key"])
        for i, k, key in zip(ft["item_id"].to_pylist(), ft["facet_kind"].to_pylist(), ft["facet_key"].to_pylist()):
            src = ("spice" if key.startswith("spice|") else "pubchemqc") if k == "crossref" else KIND_SRC[k]
            extra.setdefault(i, set()).add(src)
    lid, lids = [], []
    for i in ids:
        s = {IDS["pubchem"]} | {IDS[x] for x in extra.get(i, ())}
        lids.append(json.dumps(sorted(s))); lid.append(max(s))
    t = pa.table({"item_id": ids, "license_id": lid, "license_ids": lids, "license_verdict": [VER[x][0] for x in lid],
                  "license_mode": [REG["license_mode_label"]] * len(ids), "prior_license_id": it["license_id"], "prior_verdict": it["license_verdict"]})
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = dst + f".tmp{os.getpid()}"; pq.write_table(t, tmp, compression="zstd"); os.replace(tmp, dst)
    return u, len(ids)


if __name__ == "__main__":
    si, sc = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
    cores = int(float(os.environ.get("RESOURCE_CPU_CORES", 4)))
    fs = [f for i, f in enumerate(sorted(glob.glob(f"{OUT}/items/{TAG}/u*.parquet"))) if i % sc == si]
    t0 = time.time(); n = 0
    with Pool(cores) as p:
        for u, k in p.imap_unordered(do, fs): n += max(k, 0)
    print("done", len(fs), "units", n, "items", time.time() - t0)
