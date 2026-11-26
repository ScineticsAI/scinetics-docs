"""A2: take every STEP-th 2D-SDF unit (sorted by unit id), dump cid + SMILES + name tags (read-only via T9-05 units.py) to OUT/profile/sdf_sample.parquet.
shard-aware (RESOURCE_SHARD_*), writes one file per unit; then (--compare) compare with the pubchem-cid tables."""
import os, sys, json, time, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/05-build-compound-pack/code")
from common import *
import units, pyarrow as pa, pyarrow.parquet as pq
from multiprocessing import Pool
STEP = int(os.environ.get("STEP", 10))
os.makedirs(OUT + "/profile/sdf_sample", exist_ok=True)
TAGS = ["PUBCHEM_SMILES", "PUBCHEM_IUPAC_NAME", "PUBCHEM_IUPAC_SYSTEMATIC_NAME", "PUBCHEM_IUPAC_OPENEYE_NAME", "PUBCHEM_IUPAC_CAS_NAME", "PUBCHEM_IUPAC_TRADITIONAL_NAME", "PUBCHEM_IUPAC_INCHIKEY"]
def do(u):
    uid, path, n, _ = u
    dst = f"{OUT}/profile/sdf_sample/u{uid}.parquet"
    if os.path.exists(dst): return uid, 0
    rows = {"cid": [], "unit_row": []} | {t: [] for t in TAGS}
    for ur, rid, p in units.iter_unit(path):
        c = p.get("PUBCHEM_COMPOUND_CID")
        if not c: continue
        rows["cid"].append(int(c)); rows["unit_row"].append(ur)
        for t in TAGS: rows[t].append(p.get(t))
    tmp = dst + f".tmp{os.getpid()}"; pq.write_table(pa.table(rows), tmp, compression="zstd"); os.replace(tmp, dst)
    return uid, len(rows["cid"])
if __name__ == "__main__":
    si, sc = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
    us = units.list_units()[::STEP]
    us = [u for i, u in enumerate(us) if i % sc == si]
    with Pool(int(float(os.environ.get("RESOURCE_CPU_CORES", 4)))) as p:
        for uid, n in p.imap_unordered(do, us): print(uid, n, flush=True)
