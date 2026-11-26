"""T9-14 shared paths and executor shard helper. No clock, no randomness."""
import os
BR = "/nas/nas6/users/wzc/datasets/_l2_bridges/20261108-expansion"
BOUT = "/nas/nas6/users/wzc/datasets/_l2_bridges/20261112-t914-stitch"
OUT = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-14-stitch-facets-20261112"
V2CAT = "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/stitch.parquet"
PY = "/nas/nas8/users/wzc/envs/scinetics-data/bin/python"
SEED = 20261111          # same seed as T9-05 (it only enters sha-based sampling in checks; the selection rule below has no randomness)


def shard():
    return int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1))


def cores():
    return int(float(os.environ.get("RESOURCE_CPU_CORES", 4)))


def link_units():
    """The 123 L1 units of protein_chemical.links (v2 catalog, same records as the L2 hc700 rule read), sorted by key."""
    import pyarrow.parquet as pq
    t = pq.read_table(V2CAT, columns=["key", "source_uri", "output", "records"]).to_pylist()
    u = sorted([r for r in t if r["source_uri"].endswith("protein_chemical.links.v5.0.tsv")], key=lambda r: r["key"])
    return u
