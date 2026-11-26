"""Post-build checks for the ZINC20 pack -> OUT/checks/checks_zinc.json. Subcommands: ledger | replay N SEED | tokens N SEED | iso N SEED | same TIDLIST OUT2
Run through the executor; light enough for one core per subcommand except tokens/iso/replay (sampled)."""
import glob, hashlib, json, os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
import zinclib as Z
OUT = Z.OUT; CK = OUT + "/checks"; os.makedirs(CK, exist_ok=True)
NTR = 4275


def _items(tid, columns=None):
    fs = sorted(glob.glob(f"{OUT}/items/t{tid:04d}/p*.parquet"))
    if not fs: return pa.table({c: [] for c in (columns or ["anchor_value", "l1_unit_row", "content_sha256", "n_bytes", "zinc_id"])})
    return pa.concat_tables([pq.read_table(f, columns=columns) for f in fs])


def save(name, d):
    json.dump(d, open(f"{CK}/{name}.json.tmp", "w"), indent=1); os.replace(f"{CK}/{name}.json.tmp", f"{CK}/{name}.json"); print(json.dumps(d, indent=1)[:3000])


def ledger():
    T = Z.tranches(); den_txt = sum(t["txt_n"] for t in T); den_smi = sum(t["smi_n"] for t in T)
    cat = pq.read_table(Z.C, columns=["records"])["records"].to_pylist(); den = sum(int(x) for x in cat)
    reasons = {}; items = 0; body = 0; rows = 0
    for t in T:
        s = json.load(open(f"{OUT}/stats_c/t{t['tid']:04d}.json"))
        rows += s["rows"]; items += s["items"]; body += s["body_bytes"]
        for k, v in s["reasons"].items(): reasons[k] = reasons.get(k, 0) + v
    # smi copy
    sa = {}
    for f in sorted(glob.glob(OUT + "/stats_a/c*.json")):
        for x in json.load(open(f))["tranches"]: sa[x["tid"]] = x
    smi_equal = sum(x["smi_rows"] for x in sa.values() if x["multiset_equal"] and x["smi_rows"] == x["txt_rows"])
    smi_other = sum(x["smi_rows"] for x in sa.values()) - smi_equal
    ledger = dict(catalog_total=den, catalog_txt=den_txt, catalog_smi=den_smi, txt_rows_in_stats_c=rows, txt_reasons=reasons, smi_rows_alias_of_txt_copy_checked_equal=smi_equal, smi_rows_not_proven_equal=smi_other,
                  accounted=sum(reasons.values()) + smi_equal + smi_other)
    ledger["difference"] = den - ledger["accounted"]
    ledger["items"] = items; ledger["body_bytes"] = body
    ledger["pair_check"] = dict(tranches=len(sa), multiset_equal=sum(x["multiset_equal"] for x in sa.values()), positional_equal=sum(x["same_pos"] == x["txt_rows"] for x in sa.values()),
                                row_counts_equal_catalog=sum(x["txt_rows"] == x["smi_rows"] == x["catalog_txt"] == x["catalog_smi"] for x in sa.values()), no_inchikey_rows=sum(x["no_inchikey"] for x in sa.values()), zinc_id_nonnumeric=sum(x["zinc_id_nonnumeric"] for x in sa.values()), ordinal_sorted_all=all(x["ord_sorted"] for x in sa.values()))
    sb = [json.load(open(f)) for f in sorted(glob.glob(OUT + "/stats_b/b*.json"))]
    stc = np.sum([x["status_counts"] for x in sb], axis=0).tolist()
    ledger["stage_b_status_counts"] = dict(zip(["own_item", "alias_zinc", "alias_pubchem", "protected_hold", "no_inchikey"], stc))
    ledger["stage_b_distinct_keys"] = sum(x["distinct_keys"] for x in sb)
    ledger["stage_b_protected_first_rows_total"] = sum(x["protected_keys_first_rows"] for x in sb); ledger["stage_b_protected_also_in_pubchem"] = sum(x["protected_also_in_pubchem"] for x in sb)
    ledger["b_vs_c_agree"] = (stc[0] == reasons.get("item", 0) and stc[1] == reasons.get("alias_of_canonical:zinc_same_inchikey", 0) and stc[2] == reasons.get("alias_of_canonical:pubchem_item_same_inchikey", 0)
                              and stc[3] == reasons.get("core_withheld:isolation_hold", 0) and stc[4] == reasons.get("missing_core:no_inchikey", 0))
    pcs = [json.load(open(f)) for f in glob.glob(OUT + "/stats_pc/c*.json")]
    ledger["pubchem_anchor_rows"] = sum(x["rows"] for x in pcs); ledger["pubchem_rows_no_inchikey"] = sum(x["no_inchikey"] for x in pcs)
    sizes = dict(items_bytes=sum(os.path.getsize(f) for f in glob.glob(OUT + "/items/t*/p*.parquet")), coverage_bytes=sum(os.path.getsize(f) for f in glob.glob(OUT + "/coverage/*.parquet")),
                 crossref_bytes=sum(os.path.getsize(f) for f in glob.glob(OUT + "/crossref/*.parquet")))
    ledger["sizes"] = sizes
    save("ledger", ledger)


def pick_items(n, seed):
    rnd = random.Random(seed); T = Z.tranches()
    st = {t["tid"]: json.load(open(f"{OUT}/stats_c/t{t['tid']:04d}.json"))["items"] for t in T}
    tot = sum(st.values()); idx = sorted(rnd.sample(range(tot), n)); out = []; acc = 0; j = 0
    for t in T:
        m = st[t["tid"]]
        while j < len(idx) and idx[j] < acc + m: out.append((t["tid"], idx[j] - acc)); j += 1
        acc += m
    return T, out, tot


def replay(n, seed):
    sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3"); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
    import reader
    T, picks, tot = pick_items(n, seed); bad = 0; byt = 0; t0 = time.time(); shown = []
    from collections import defaultdict
    by = defaultdict(list)
    for tid, j in picks: by[tid].append(j)
    for tid, js in by.items():
        tb = _items(tid)
        for j in js:
            key = tb["anchor_value"][j].as_py(); row = tb["l1_unit_row"][j].as_py(); want = tb["content_sha256"][j].as_py(); nb = tb["n_bytes"][j].as_py(); zid = tb["zinc_id"][j].as_py()
            for rep in range(2):
                r = reader.read_record(f"{T[tid]['txt_key']}:v2:{row:012d}", dataset="zinc20-2d", columns=["payload"])
                f = r["payload"]["fields"] if isinstance(r["payload"], dict) else json.loads(r["payload"])["fields"]
                body = Z.render(f["zinc_id"], f["inchikey"], f["smiles"], f["mwt"], f["logp"], f["reactive"], f["purchasable"], f["tranche_name"], f["features"])
                b = body.encode(); ok = hashlib.sha256(b).digest() == want and len(b) == nb and f["inchikey"] == key and int(f["zinc_id"]) == zid
                if rep == 0: first = b
                else: ok = ok and b == first
                if not ok: bad += 1; shown.append((tid, j)); break
            byt += nb
    save(f"replay_{seed}", dict(n=n, seed=seed, population=tot, mismatches=bad, bytes=byt, seconds=time.time() - t0, via="ops/l1_v3/reader.py read_record, two replays each", bad_examples=shown[:5]))


def tokens(n, seed):
    from tokenizers import Tokenizer
    tk = Tokenizer.from_file("/nas/nas8/users/wzc/models/Qwen3.5-27B-h100-replica-20261023/tokenizer.json")
    rnd = random.Random(seed); T = Z.tranches(); picks = rnd.sample(range(len(T)), 40); per = max(1, n // 40); tok = by = items = 0; bodies = []
    for tid in picks:
        tb = _items(tid, columns=["l1_unit_row", "n_bytes"]); m = tb.num_rows
        if not m: continue
        rows = sorted(rnd.sample(range(m), min(per, m)))
        tx = Z.read_txt(T[tid]["txt_out"]); pos = {o: i for i, o in enumerate(tx["ordinal"])}
        for j in rows:
            i = pos[tb["l1_unit_row"][j].as_py()]
            bodies.append(Z.render(tx["zinc_id"][i], tx["inchikey"][i], tx["smiles"][i], tx["mwt"][i], tx["logp"][i], tx["reactive"][i], tx["purchasable"][i], tx["tranche_name"][i], tx["features"][i]))
    t0 = time.time(); enc = tk.encode_batch(bodies, add_special_tokens=False)
    tok = sum(len(e.ids) for e in enc); by = sum(len(b.encode()) for b in bodies)
    save(f"tokens_{seed}", dict(sample_items=len(bodies), sample_tranches=len(picks), seed=seed, tokens=tok, bytes=by, tokens_per_byte=tok / by, tokens_per_item=tok / len(bodies), tokenizer="Qwen3.5-27B-h100-replica tokenizer.json, add_special_tokens=False (not the L4-bound tokenizer)", note="sample estimate; total tokens = tokens_per_byte x counted body bytes is an estimate", seconds=time.time() - t0))


def iso(n, seed):
    """extra isolation channels on a sample of bodies: screen-v1 molecule channel (marker spans) + connectivity-level (14-char) match to the protected InChIKeys over ALL keys of sampled tranches."""
    sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
    from ops.pool_mvp_v1 import screen_v1 as S
    SC = S.Screener(S.B + "/screen-v1")
    pk = pq.read_table("/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111/patch/isolation_hold/protected_keys.parquet")["inchikey"].to_pylist(); p14 = {k[:14] for k in pk}
    rnd = random.Random(seed); T = Z.tranches(); picks = rnd.sample(range(len(T)), 40); mol = hits = conn = full = rows = 0; ex = []; cls = {}; exact_rows = []
    for tid in picks:
        tx = Z.read_txt(T[tid]["txt_out"]); itm = set(_items(tid, columns=["l1_unit_row"])["l1_unit_row"].to_pylist())
        sel = [i for i, o in enumerate(tx["ordinal"]) if o in itm]; rows += len(sel)       # ITEM rows only
        for i in sel:
            k = tx["inchikey"][i]
            if k and k[:14] in p14: conn += 1
        step = max(1, len(sel) // (n // 40))
        for i in sel[::step]:
            body = Z.render(tx["zinc_id"][i], tx["inchikey"][i], tx["smiles"][i], tx["mwt"][i], tx["logp"][i], tx["reactive"][i], tx["purchasable"][i], tx["tranche_name"][i], tx["features"][i])
            r = SC.molecule(body); mol += 1
            if r is not None and r[0].startswith("HIT"):
                hits += 1; cls[r[0]] = cls.get(r[0], 0) + 1; ex.append((tid, tx["inchikey"][i], r[0], r[1][:100]))
                if r[0] == "HIT_EXACT": exact_rows.append((tid, int(tx["ordinal"][i]), tx["inchikey"][i], r[1][:100]))
    save(f"isolation_extra_items_{seed}", dict(sample_tranches=len(picks), rows_in_sample_tranches=rows, connectivity_level_14char_matches_in_sample_tranches_report_only=conn, molecule_channel_bodies_screened=mol, molecule_channel_hits=hits, by_class=cls, exact_rows=exact_rows[:50], examples=ex[:10], seed=seed))


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "ledger": ledger()
    elif c == "replay": replay(int(sys.argv[2]), int(sys.argv[3]))
    elif c == "tokens": tokens(int(sys.argv[2]), int(sys.argv[3]))
    elif c == "iso": iso(int(sys.argv[2]), int(sys.argv[3]))
