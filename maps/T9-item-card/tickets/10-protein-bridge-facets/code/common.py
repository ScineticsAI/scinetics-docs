"""T9-10 shared helpers: output paths, UniProt accession encoding, executor-shard helpers. Pure functions, no clock/randomness."""
import glob, os, re, sys
import numpy as np, pyarrow as pa, pyarrow.parquet as pq

OUT = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-10-prot-facets-20261111"
BRIDGE_OUT = "/nas/nas6/users/wzc/datasets/_l2_bridges/20261111-protein-bridge-facets"
UNITS = "/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet"  # pinned to the draft catalog; it equals the default on every dataset T9-10 reads (checked 2026-11-12: the two differ only on 23 other datasets)
V2CAT = "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101"
PACK = "/nas/nas3/users/wzc/datasets/training-items-v1/prot-pack-s20261111"
SEED = 20261111
UNIPROT_DS = ("uniprot-swiss-prot", "uniprot-trembl")

_LUT = np.zeros(256, dtype=np.int64)          # 0 = invalid/pad; A-Z -> 1..26, 0-9 -> 27..36
for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"):
    _LUT[ord(c)] = i + 1
ACC_RE = re.compile(r"^(?:[OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9](?:[A-Z][A-Z0-9]{2}[0-9]){1,2})$")


def shard():
    return int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1))


def enc_array(strs):
    """list/array of accession strings (<=10 chars, A-Z0-9) -> int64 base-37 codes (unique per string); invalid chars raise."""
    a = np.array(strs, dtype="S10")
    m = np.frombuffer(a.tobytes(), dtype=np.uint8).reshape(len(a), 10)
    v = _LUT[m]
    bad = (m != 0) & (v == 0)
    if bad.any():
        raise ValueError("invalid accession char")
    k = np.zeros(len(a), dtype=np.int64)
    for j in range(10):
        k = k * 37 + v[:, j]
    return k


def enc(s):
    return int(enc_array([s])[0])


def dec(k):
    out = []
    k = int(k)
    for _ in range(10):
        k, r = divmod(k, 37)
        out.append(r)
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    return "".join(chars[r - 1] for r in reversed(out) if r)


def list_parts(datasets=UNIPROT_DS):
    """Same order as T9-04 build_part.list_parts: sorted by (dataset, v3_unit, part file)."""
    u = pq.read_table(UNITS, columns=["dataset", "v3_unit", "records"])
    jobs = []
    for r in u.to_pylist():
        if r["dataset"] not in datasets:
            continue
        for p in sorted(glob.glob(r["v3_unit"] + "/records/part-*.parquet")):
            jobs.append((r["dataset"], r["v3_unit"], os.path.basename(p)))
    jobs.sort(key=lambda j: (j[0], j[1], j[2]))
    return jobs


def atomic_write(tbl, path, **kw):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp%d" % os.getpid()
    pq.write_table(tbl, tmp, compression="zstd", **kw)
    os.replace(tmp, path)
