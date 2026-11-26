"""Reviewer's own screen-v1 molecule-channel sample over ZINC item bodies (own composer, own seed 20261112, tranches <= 8M rows)."""
import glob, json, os, random, sys, time
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import pyarrow as pa, pyarrow.parquet as pq
from ops.pool_mvp_v1 import screen_v1 as S
RV = "/nas/nas6/users/wzc/datasets/training-items-v1/_review-t9-09"; Z = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-09-zinc20-20261111"
def num(x): return repr(x) if isinstance(x, float) else str(x)
def zbody(f):
    L = [f"Compound: ZINC{f['zinc_id']}", f"ZINC ID: {f['zinc_id']}", f"InChIKey: {f['inchikey']}"]
    if f.get("tranche_name"): L.append(f"ZINC tranche: {f['tranche_name']}")
    pr = []
    if f["mwt"] is not None: pr.append("molecular weight " + num(f["mwt"]))
    if f["logp"] is not None: pr.append("logP " + num(f["logp"]))
    if f["reactive"] not in (None, ""): pr.append("reactive code " + str(f["reactive"]))
    if f["purchasable"] not in (None, ""): pr.append("purchasable code " + str(f["purchasable"]))
    if pr: L.append("Library properties (ZINC20): " + "; ".join(pr) + ".")
    if f.get("features"): L.append("Features: " + " ".join(f["features"].split()))
    L += ["SMILES:", "<|mol_smi_start|>" + f["smiles"] + "<|mol_smi_end|>"]
    return "\n".join(L) + "\n"
SC = S.Screener(S.B + "/screen-v1")
rows = pq.read_table("/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/zinc20-2d.parquet", columns=["source_uri", "output", "records"]).to_pylist()
m = {}
for r in rows:
    b, e = r["source_uri"].rsplit(".", 1); m.setdefault(b, {})[e] = r
T = [(i, m[b]["txt"]["output"], int(m[b]["txt"]["records"])) for i, b in enumerate(sorted(m))]
rnd = random.Random(20261112); cand = [t for t in T if 0 < t[2] <= 8_000_000]; pick = rnd.sample(cand, 60)
si, sc = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
pick = [p for k, p in enumerate(pick) if k % sc == si]
n = hits = 0; cls = {}; exact = []; ex = []; t0 = time.time()
for tid, out, nr in pick:
    its = set()
    for f in sorted(glob.glob(f"{Z}/items/t{tid:04d}/p*.parquet")): its |= set(pq.read_table(f, columns=["l1_unit_row"])["l1_unit_row"].to_pylist())
    for fp in sorted(glob.glob(out + "/records/part-*.parquet")):
        t = pq.read_table(fp, columns=["ordinal", "payload"]); fl = t["payload"].combine_chunks().field("fields"); od = t["ordinal"].to_pylist()
        cols = {k: fl.field(k).to_pylist() for k in ["zinc_id", "smiles", "inchikey", "mwt", "logp", "reactive", "purchasable", "tranche_name", "features"]}
        for i, o in enumerate(od):
            if o not in its or (i % 3): continue          # items only; every 3rd item
            r = SC.molecule(zbody({k: v[i] for k, v in cols.items()})); n += 1
            if r is not None and r[0].startswith("HIT"):
                hits += 1; cls[r[0]] = cls.get(r[0], 0) + 1
                if r[0] == "HIT_EXACT": exact.append((tid, o, cols["inchikey"][i], r[1][:120]))
                elif len(ex) < 5: ex.append((tid, cols["inchikey"][i], r[1][:100]))
json.dump(dict(shard=si, tranches=[p[0] for p in pick], bodies=n, hits=hits, by_class=cls, exact=exact[:50], examples=ex, secs=time.time() - t0), open(f"{RV}/screen_{si}.json", "w"), indent=1)
