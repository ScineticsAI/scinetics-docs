"""T9-11: pcqm4mv2 (L1 v3, 3,378,606 SDF records, no CID/InChIKey): random sample (seed, n) -> exact source mol block via the L1 reader -> RDKit full InChIKey
-> hashed lookup against the PubChem pack keys (pc/), ZINC keys (kb/), protected register. Also 14-char connectivity-level match to PubChem keys is NOT computed here
(pc/ holds hashes of full keys only); the full-key rate is a lower bound of identity overlap (stereo layers differ between 3D OpenBabel SDF and PubChem 2D-SDF).
usage: pcq_sample.py N SEED [OUTFILE]"""
import glob, json, os, random, sys, time
import numpy as np
import pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3")
import common as C
import reader

N = int(sys.argv[1]); SEED = int(sys.argv[2]); OUTF = sys.argv[3] if len(sys.argv) > 3 else C.OUT + "/pcq_sample/summary.json"
KEY = "f9a5cda936297aad567b03853211f6696cf5fa7f5f8481fd31bc25fe7cd9c39f"
TOTAL = 3378606
rng = random.Random(SEED)
ords = sorted(rng.sample(range(TOTAL), N))
ids = ["%s:v2:%012d" % (KEY, o) for o in ords]
Chem, inchi = C.rd()
keys, bad, nraw_missing = [], 0, 0
t0 = time.time()
for rid, row, ch, raw in reader.read_batch(ids, columns="core", with_raw=True):
    if raw is None:
        raw = reader.raw(rid, dataset="pcqm4mv2")
    txt = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else raw
    try:
        m = Chem.MolFromMolBlock(txt, sanitize=True, removeHs=False)
        k = inchi.MolToInchiKey(m) if m is not None else ""
    except Exception:
        k = ""
    if not k: bad += 1
    keys.append((rid, k))
sec = time.time() - t0
hh = {k: C.h128(k) for _, k in keys if k}
pk = set(pq.read_table(C.PROT)["inchikey"].to_pylist())
want = {}
for k, h in hh.items(): want.setdefault(h[0] >> 58, []).append((h, k))
in_pc_keys = set(); in_z_only = 0
for bb, lst in want.items():
    q = pa.table({"h1": np.array([h[0] for h, _ in lst], np.uint64), "h2": np.array([h[1] for h, _ in lst], np.uint64), "pos": np.arange(len(lst), dtype=np.int64)})
    pcs = pa.concat_tables([pq.read_table(f, columns=["h1", "h2"]) for f in sorted(glob.glob(f"{C.PC}/b{bb:02d}/c*.parquet"))]).group_by(["h1", "h2"]).aggregate([])
    zs = pa.concat_tables([pq.read_table(f, columns=["h1", "h2"]) for f in sorted(glob.glob(f"{C.KB}/b{bb:02d}/c*.parquet"))]).group_by(["h1", "h2"]).aggregate([])
    ipc = set(q.join(pcs, keys=["h1", "h2"], join_type="inner")["pos"].to_pylist()); iz = set(q.join(zs, keys=["h1", "h2"], join_type="inner")["pos"].to_pylist())
    for i, (h, k) in enumerate(lst):
        if i in ipc: in_pc_keys.add(k)
        elif i in iz: in_z_only += 1
n_keyed = len(hh)
out = dict(n=N, seed=SEED, population=TOTAL, mol_parse_or_key_failed=bad, keyed=n_keyed, distinct_keys=len(set(hh)), in_pubchem_pack_distinct_keys=len(in_pc_keys),
           in_pubchem_pack_rows=sum(1 for _, k in keys if k in in_pc_keys), not_pubchem_but_zinc_distinct=in_z_only, protected_rows=sum(1 for _, k in keys if k in pk), read_seconds=round(sec, 1))
C.write_json(out, OUTF); print(json.dumps(out))
