import os, sys, json, random, collections, glob
os.environ["L1_V3_CATALOG"] = "/nas/nas3/users/wzc/datasets/_catalog-v3-draft"
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import pyarrow.parquet as pq
from ops.l1_v3 import reader as RD
cat = pq.read_table("/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet", columns=["dataset", "v3_unit"]).to_pylist()
us = sorted(r["v3_unit"] for r in cat if r["dataset"] == "ppiref"); random.seed(4); R = {}
ids = []
for u in random.sample(us, 20):
    f = sorted(glob.glob(u + "/records/part-*.parquet"))[0]
    t = pq.read_table(f, columns=["record_id", "record_kind"]).slice(0, 200).to_pylist()
    ids += [r["record_id"] for r in t if r["record_kind"] == "structure"][:5]
ids = ids[:80]; tested = ok = okall = 0; types = collections.Counter(); ex = []
for rid in ids:
    rec = RD.read_record(rid); at = RD.children(rid, "atoms").to_pydict(); types.update(set(at["record_type"]))
    S = collections.defaultdict(set); S2 = collections.defaultdict(set)
    for ch_, sq, ic, rt in zip(at["auth_asym_id"], at["auth_seq_id"], at["ins_code"], at["record_type"]):
        S[ch_].add((sq, ic)); 
        if rt != "HETATM": S2[ch_].add((sq, ic))
    tested += 1
    ok += int(all(len(S.get(c["auth_asym_id"], ())) == c["n_residues"] for c in rec["chains"]))
    okall += int(all(len(S2.get(c["auth_asym_id"], ())) == c["n_residues"] for c in rec["chains"]))
    if not all(len(S.get(c["auth_asym_id"], ())) == c["n_residues"] for c in rec["chains"]) and len(ex) < 3: ex.append([rec["source_record_id"], [(c["auth_asym_id"], c["n_residues"], len(S.get(c["auth_asym_id"], ()))) for c in rec["chains"]]])
R = dict(tested=tested, equal_all_records=ok, equal_non_hetatm=okall, record_types=dict(types), mismatch_examples=ex)
json.dump(R, open(sys.argv[1], "w"), indent=1); print(R)
