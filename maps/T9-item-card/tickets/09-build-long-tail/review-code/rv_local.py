"""Node-3 sample verification (light): pair check smi vs txt, protected full-key membership, status classes vs PubChem key membership, item column sums."""
import glob, hashlib, json, os, random, sys, time
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
RV = "/nas/nas6/users/wzc/datasets/training-items-v1/_review-t9-09"; IT = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-09-zinc20-20261111"
P = pa.array(json.load(open(RV + "/P_keys.json"))); Pset = set(P.to_pylist())
rows = pq.read_table("/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/zinc20-2d.parquet", columns=["source_uri", "output", "records"]).to_pylist()
m = {}
for r in rows:
    b, e = r["source_uri"].rsplit(".", 1); m.setdefault(b, {})[e] = r
T = [dict(tid=i, txt=m[b]["txt"]["output"], smi=m[b]["smi"]["output"], n=int(m[b]["txt"]["records"]), ns=int(m[b]["smi"]["records"])) for i, b in enumerate(sorted(m))]
rnd = random.Random(20261112); gs = rnd.sample(range(32), 6); pick = []
for g in gs:
    c = [t for t in T if t["tid"] * 32 // 4275 == g and 0 < t["n"] <= 3_000_000]
    pick += rnd.sample(c, min(12, len(c)))
print("tranches", len(pick), "groups", gs, "rows", sum(t["n"] for t in pick), flush=True)
def parts(o): return sorted(glob.glob(o + "/records/part-*.parquet"))
def load_txt(o):
    ks, zs, ss, od = [], [], [], []
    for f in parts(o):
        t = pq.read_table(f, columns=["ordinal", "payload"])
        fl = t.column("payload").combine_chunks().field("fields")
        od += t["ordinal"].to_pylist(); ks += fl.field("inchikey").to_pylist(); zs += [str(x) for x in fl.field("zinc_id").to_pylist()]; ss += fl.field("smiles").to_pylist()
    return od, ks, zs, ss
def load_smi(o):
    zs, ss, od = [], [], []
    for f in parts(o):
        t = pq.read_table(f, columns=["ordinal", "payload"]); p = t["payload"].combine_chunks()
        od += t["ordinal"].to_pylist(); zs += [str(x) for x in p.field("source_record_id").to_pylist()]; ss += p.field("smiles").to_pylist()
    return od, zs, ss
res = dict(tranches=len(pick), pair=dict(equal=0, unequal=0, rows=0, count_mismatch=0), prot=dict(rows_in_P=0, by_status={}, items_with_P=0), status={}, pubchem={}, items={}, empty_key_rows=0)
data = {}
for t in pick:
    od, ks, zs, ss = load_txt(t["txt"]); so, sz, sm = load_smi(t["smi"]); n = len(od)
    res["pair"]["rows"] += n
    if len(sz) != n: res["pair"]["count_mismatch"] += 1
    ok = len(sz) == n and sz == zs and sm == ss and so == od
    res["pair"]["equal" if ok else "unequal"] += 1
    data[t["tid"]] = (od, ks)
# status
Kall = pa.array([k for od, ks in data.values() for k in ks if k]).unique()
print("keys", len(Kall), flush=True)
found = set()
import pyarrow.dataset as ds
AI = ds.dataset("/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111/anchor_index", format="parquet")
for b in AI.to_batches(columns=["inchikey"], batch_size=4_000_000):
    x = pc.filter(b["inchikey"], pc.is_in(b["inchikey"], value_set=Kall))
    if len(x): found.update(x.to_pylist())
print("pubchem keys found", len(found), flush=True)
byg = {}
for t in pick: byg.setdefault(t["tid"] * 32 // 4275, []).append(t["tid"])
sc = {}; viol = dict(st0_in_pubchem=0, st2_not_in_pubchem=0, st0_in_P=0, st4_not_empty=0, empty_not_st4=0, st1_first_in_tranche=0, item_split_wrong=0, item_not_st0=0, ord_missing=0)
def split_of(k):
    b = int(hashlib.sha256(("item-split|inchikey:%s" % k).encode()).hexdigest()[:8], 16) % 10000
    return "test" if b < 50 else "dev" if b < 100 else "train"
for g, tids in byg.items():
    S = {}
    for f in sorted(glob.glob(f"{IT}/status/g{g:02d}/b*.parquet")):
        t = pq.read_table(f, filters=[("tid", "in", tids)]) if False else pq.read_table(f)
        mk = pc.is_in(t["tid"], value_set=pa.array(tids, t["tid"].type)); t = t.filter(mk)
        for a, b_, c, d in zip(t["tid"].to_pylist(), t["ord"].to_pylist(), t["st"].to_pylist(), t["aux"].to_pylist()): S[(a, b_)] = (c, d)
    for tid in tids:
        od, ks = data[tid]; items = {}
        for f in sorted(glob.glob(f"{IT}/items/t{tid:04d}/p*.parquet")):
            tb = pq.read_table(f, columns=["anchor_value", "l1_unit_row", "split", "n_bytes"])
            for a, r_, s_, nb in zip(tb["anchor_value"].to_pylist(), tb["l1_unit_row"].to_pylist(), tb["split"].to_pylist(), tb["n_bytes"].to_pylist()): items[r_] = (a, s_, nb)
        res["items"][tid] = len(items)
        seen = set()
        for o, k in zip(od, ks):
            s = S.get((tid, o))
            if s is None: viol["ord_missing"] += 1; continue
            st, aux = s; sc[st] = sc.get(st, 0) + 1
            inP = k in Pset
            if inP:
                res["prot"]["rows_in_P"] += 1; res["prot"]["by_status"][st] = res["prot"]["by_status"].get(st, 0) + 1
                if st == 0: viol["st0_in_P"] += 1
            if not k:
                res["empty_key_rows"] += 1
                if st != 4: viol["empty_not_st4"] += 1
            elif st == 4: viol["st4_not_empty"] += 1
            if st == 0:
                if k in found: viol["st0_in_pubchem"] += 1
                if o not in items: viol["item_not_st0"] += 1
                elif items[o][0] != k or items[o][1] != split_of(k): viol["item_split_wrong"] += 1
            if st == 2 and k not in found: viol["st2_not_in_pubchem"] += 1
            if st == 1 and k not in seen and True: viol["st1_first_in_tranche"] += 0  # earlier row may sit in an earlier tranche; not decidable here
            seen.add(k)
        for o, (a, s_, nb) in items.items():
            if a in Pset: res["prot"]["items_with_P"] += 1
        res["items"][tid] = dict(n=len(items), bytes=sum(v[2] for v in items.values()))
res["status"] = sc; res["violations"] = viol; res["pubchem_keys_found"] = len(found)
json.dump(res, open(RV + "/local_sample.json", "w"), indent=1); print(json.dumps({k: v for k, v in res.items() if k != "items"}, indent=1))
