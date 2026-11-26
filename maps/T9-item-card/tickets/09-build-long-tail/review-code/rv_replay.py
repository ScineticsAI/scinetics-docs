"""Replay review: ZINC 300 + pmc-oa 300 items, own composer, own seed, through ops/l1_v3/reader.py (node-3, light)."""
import glob, hashlib, json, random, re, sys, time
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3"); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import pyarrow.parquet as pq, pyarrow as pa
import reader
RV = "/nas/nas6/users/wzc/datasets/training-items-v1/_review-t9-09"; Z = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-09-zinc20-20261111"; PM = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-09-pmc-oa-20261111"
rnd = random.Random(31337); out = {}
# ---- own ZINC composer (written from the recipe description in the code: header lines, optional properties line, features, SMILES block)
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
cat = {r["key"][:16]: r for r in pq.read_table("/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/zinc20-2d.parquet", columns=["key", "source_uri", "output"]).to_pylist() if r["source_uri"].endswith(".txt")}
cnt = [json.load(open(f"{Z}/stats_c/t{t:04d}.json"))["items"] for t in range(4275)]; tot = sum(cnt)
picks = sorted(rnd.sample(range(tot), 300)); acc = 0; j = 0; sel = []
for tid, c in enumerate(cnt):
    while j < len(picks) and picks[j] < acc + c: sel.append((tid, picks[j] - acc)); j += 1
    acc += c
ok = bad = 0; byt = 0; bodies = []; ex = []; split_bad = 0
def split_of(k):
    b = int(hashlib.sha256(("item-split|inchikey:%s" % k).encode()).hexdigest()[:8], 16) % 10000
    return "test" if b < 50 else "dev" if b < 100 else "train"
t0 = time.time(); cache = {}
for tid, jj in sel:
    # item row jj of tranche tid: files p000.. in order, 1M rows per part
    fs = sorted(glob.glob(f"{Z}/items/t{tid:04d}/p*.parquet")); k = jj
    for f in fs:
        n = pq.ParquetFile(f).metadata.num_rows
        if k < n: break
        k -= n
    row = pq.read_table(f).slice(k, 1).to_pylist()[0]
    rid = f"{row['l1_unit_id']}"; unit = [r for kk, r in cat.items() if kk == row["l1_unit_id"]][0]
    rec = reader.read_record(f"{unit['key']}:v2:{row['l1_unit_row']:012d}", dataset="zinc20-2d", columns=["payload"])
    p = rec["payload"]; p = p if isinstance(p, dict) else json.loads(p); fl = p["fields"]
    b = zbody(fl).encode(); good = hashlib.sha256(b).digest() == row["content_sha256"] and len(b) == row["n_bytes"] and fl["inchikey"] == row["anchor_value"] and int(fl["zinc_id"]) == row["zinc_id"] and split_of(row["anchor_value"]) == row["split"] and len(zbody(fl)) == row["n_chars"]
    ok += good; bad += (not good); byt += len(b); bodies.append(zbody(fl))
    if not good: ex.append((tid, jj))
out["zinc"] = dict(n=300, seed=31337, population=tot, ok=ok, mismatches=bad, bytes=byt, mean_bytes=byt / 300, global_mean_bytes=553979781668 / tot, secs=time.time() - t0, bad=ex[:5])
json.dump(bodies, open(RV + "/zinc_replay_bodies.json", "w"))
# ---- own pmc-oa composer: text = record text, CRLF->LF; chunking per spec 'A 类切块'
def spans(t):
    n = len(t)
    if n <= 16384: return [(0, n)]
    out_, pos = [], 0
    while n - pos > 16384:
        lim = pos + 16384; cut = None
        j = t.rfind("\n\n", pos, lim)
        if j >= 0 and (j + 2 - pos) > 8192: cut = j + 2
        if cut is None:
            j = t.rfind("\n", pos, lim)
            if j >= 0 and j + 1 > pos: cut = j + 1
        if cut is None:
            ws = [m.end() for m in re.finditer(r"\s", t[pos:lim])]
            if ws: cut = pos + ws[-1]
        if cut is None: cut = lim
        out_.append((pos, cut)); pos = cut
    if n - pos < 2048 and out_: out_[-1] = (out_[-1][0], n)
    else: out_.append((pos, n))
    return out_
items = [pq.read_table(f) for f in sorted(glob.glob(f"{PM}/items/*.parquet"))]
T = pa.concat_tables(items); N = T.num_rows
idx = sorted(rnd.sample(range(N), 300)); ok = bad = 0; ex = []; multi = 0; t0 = time.time()
for i in idx:
    r = T.slice(i, 1).to_pylist()[0]
    rec = reader.read_record(r["l1_record_id"], dataset="pmc-oa-xml-txt-partial")
    p = rec["payload"]; p = p if isinstance(p, dict) else json.loads(p)
    text = (p["text"] or "").replace("\r\n", "\n")
    sp = spans(text); a, b = r["span_start"], r["span_end"]
    seg = text[a:b]; bs = seg.encode()
    good = (a, b) in sp and sp.index((a, b)) == r["chunk_idx"] and len(sp) == r["n_chunks"] and hashlib.sha256(bs).hexdigest() == r["content_sha256"] and len(bs) == r["n_bytes"] and len(seg) == r["n_chars"]
    if r["n_chunks"] > 1: multi += 1
    ok += good; bad += (not good)
    if not good: ex.append(r["item_id"])
out["pmcoa"] = dict(n=300, seed=31337, population=N, ok=ok, mismatches=bad, multi_chunk_items=multi, secs=time.time() - t0, bad=ex[:5])
json.dump(out, open(RV + "/replay_review.json", "w"), indent=1); print(json.dumps(out, indent=1))
