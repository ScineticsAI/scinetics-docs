"""T9-19 stage R2: protected-sequence flags for every distinct protein-sequence line hash seen in the four groups.
Registry = T9-04 ProteinGym-derived register of rendered sequence lines (prot-pack-s20261111/protected/): seqB_prefix.npy (64-bit big-endian prefix of sha256 of the
line '<|prot_aa_start|>SEQ<|prot_aa_end|>') and seqB_full.json (full sha256 hex, 26,813,772 entries). A sequence is protected when its FULL sha256 is in the register
(prefix match alone is only a candidate). Output OUT/resolve/seq_flags.parquet (sha, in_prefix, in_full) and seq_flags.json (counts).
Positive control: the first 2000 registry entries (read from the register itself) are pushed through the same function and must all flag; negative control: 2000 sha256 of
random strings must not."""
import glob, json, os, sys, time, hashlib
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t919 as T
P = T.PROT_PACK + "/protected"
t0 = time.time(); ST = {}
digs = set()
def add(col, f):
    for x in pq.read_table(f, columns=[col])[col].to_pylist():
        if x: digs.add(x)
for f in sorted(glob.glob(T.OUT + "/rec/jglaser/*.parquet")): add("seq_sha", f)
for f in sorted(glob.glob(T.OUT + "/rec/aseq/*.parquet")): add("mata_sha", f); add("matalpha_sha", f)
for f in sorted(glob.glob(T.OUT + "/rec/epi/*.parquet")):
    for x in pq.read_table(f, columns=["seq_sha_json"])["seq_sha_json"].to_pylist():
        for d in json.loads(x): digs.add(d)
ST["distinct_digests"] = len(digs)
pref = np.load(P + "/seqB_prefix.npy"); ST["registry_prefix_n"] = int(len(pref))
reg_full = json.load(open(P + "/seqB_full.json")); ST["registry_full_n"] = len(reg_full)
regset = set(reg_full)
def flag(dl):
    h = np.array([int(d[:16], 16) for d in dl], dtype=np.uint64)
    ip = np.isin(h, pref)
    return [(d, bool(a), d in regset) for d, a in zip(dl, ip)]
dl = sorted(digs); res = flag(dl)
ST["in_prefix"] = sum(1 for _, a, _ in res if a); ST["in_full"] = sum(1 for _, _, b in res if b)
pos = flag(reg_full[:2000]); neg = flag([hashlib.sha256(("negative-control-%d" % i).encode()).hexdigest() for i in range(2000)])
ST["control_positive_flagged"] = [sum(1 for _, a, b in pos if a and b), len(pos)]; ST["control_negative_flagged"] = [sum(1 for _, a, b in neg if a or b), len(neg)]
assert ST["control_positive_flagged"][0] == 2000 and ST["control_negative_flagged"][0] == 0
T.write_atomic(pa.table({"sha": [r[0] for r in res], "in_prefix": [r[1] for r in res], "in_full": [r[2] for r in res]}), T.OUT + "/resolve/seq_flags.parquet")
ST["seconds"] = round(time.time() - t0, 1); T.write_json(ST, T.OUT + "/resolve/seq_flags.json"); print(ST)
