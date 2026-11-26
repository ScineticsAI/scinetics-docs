#!/usr/bin/env python3
"""Isolation-floor screen of the A item bodies (every chunk, all splits) against the protected sets.
Channels: screen-v1 text13 (benchmark text 13-grams, that module's thresholds), screen-v1 molecule/nucleotide/parent_pdb (marker spans; A text has few),
exact sequence hashes (DeepSTARR val/test, ProteinGym sequence strings, BEACON/GUE seq_sha256) via the review's protected_hashes.json (copied to patch/ input).
usage: isolation_screen.py OUT run [--sample K --tag T]   -> OUT/patch/isolation_events[_T]/<ds>/<unit16>.parquet, OUT/patch/isolation_hold[_T]/...(train, exact), stats
       isolation_screen.py OUT aggregate [--tag T]
Items are read from OUT/items (aligned by l1_part/l1_row/span), texts recomputed from L1 with the A-doc recipe (a_render.compose)."""
import os
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"; import sys; os.execv(sys.executable, [sys.executable, "-s"] + sys.argv)
import argparse, collections, glob, hashlib, json, multiprocessing as mp, re, shutil, sys, time, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1)
import build_a as B, a_render as R
from ops.pool_mvp_v1 import screen_v1 as S
ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("mode"); ap.add_argument("--sample", type=int, default=0); ap.add_argument("--tag", default="")
ap.add_argument("--datasets", default="")
A = ap.parse_args(); OUT = A.out; T = ("_" + A.tag) if A.tag else ""
HASHES = "/nas/nas6/users/wzc/datasets/training-items-v1/_review-t9-03/protected_hashes.json"   # built by the reviewer from nas4-supplemental + source-541cbb704438
SH = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)); NS = int(os.environ.get("RESOURCE_SHARD_COUNT", 1)); W = int(float(os.environ.get("RESOURCE_CPU_CORES", 8)))
EV_SCHEMA = pa.schema([("item_id", pa.string()), ("l1_record_id", pa.string()), ("l1_part", pa.int16()), ("l1_row", pa.int32()), ("split", pa.string()),
                       ("channel", pa.string()), ("result", pa.string()), ("evidence", pa.string()), ("grams_hit", pa.int32()), ("grams_total", pa.int32()), ("matched_len", pa.int32())])
HOLD_SCHEMA = pa.schema([("item_id", pa.string()), ("l1_record_id", pa.string()), ("l1_part", pa.int16()), ("l1_row", pa.int32()), ("split", pa.string()),
                         ("hold_reason", pa.string()), ("protected_id", pa.string()), ("channel", pa.string())])
if A.mode == "run":
    SC = S.Screener(S.B + "/screen-v1")
    def pref(hexes): return np.unique(np.fromiter((int(h[:16], 16) for h in hexes), dtype=np.uint64, count=len(hexes)))
    ph = json.load(open(HASHES))
    P_DS = pref(ph["deepstarr_valtest"]); P_PG = pref(ph["proteingym"]); P_BG = pref(list(SC.sha)); SHA_LABEL = SC.sha; del ph
RUN = re.compile(r"[A-Za-z*]{30,}"); BLK = re.compile(r"(?:[A-Za-z*]{20,}[ \t]*\n){1,400}[A-Za-z*]{20,}")
norm = lambda s: re.sub(r"[\s*]+", "", s).upper().replace("U", "T")
def look(h8):
    x = np.uint64(int.from_bytes(h8, "big"))
    for name, arr in (("deepstarr_valtest", P_DS), ("proteingym", P_PG), ("beacon_gue", P_BG)):
        i = np.searchsorted(arr, x)
        if i < len(arr) and arr[i] == x: return name
def seqscan(text):
    hits = []
    for m in RUN.finditer(text):
        h = hashlib.sha256(norm(m.group()).encode()).digest()[:8]; l = look(h)
        if l: hits.append((l, h.hex(), len(m.group())))
    for m in BLK.finditer(text):
        g = m.group()
        if g.count("\n") < 1: continue
        h = hashlib.sha256(norm(g).encode()).digest()[:8]; l = look(h)
        if l: hits.append((l, h.hex(), len(norm(g))))
    return hits
GR = re.compile(r"grams=(\d+)/(\d+)")
def unit_job(u):
    ds, key = u["ds"], u["key"][:16]
    sp = f"{OUT}/patch/isolation_stats{T}/{ds}/{key}.json"
    if os.path.exists(sp): return json.load(open(sp))
    t0 = time.time(); st = collections.Counter(); ev = []; hold = []
    ip = f"{OUT}/items/{ds}/{key}.parquet"
    if u["skip"] or not os.path.exists(ip): res = dict(dataset=ds, unit=key, chunks=0)
    else:
        it = pq.read_table(ip, columns=["item_id", "l1_record_id", "l1_part", "l1_row", "span_start", "span_end", "split"]).to_pydict()
        d = collections.defaultdict(list)
        for j in range(len(it["item_id"])): d[(it["l1_part"][j] << 32) | it["l1_row"][j]].append(j)
        fields = B.CFG[ds][0]
        for part, f in enumerate(sorted(glob.glob(u["output"] + "/records/*.parquet"))):
            pf = pq.ParquetFile(f); pay = "payload" in pf.schema_arrow.names; row0 = 0
            have = {x.name for x in pf.schema_arrow.field("payload").type} if pay else set(pf.schema_arrow.names)
            if any(c not in have for c in fields): continue      # record kind without the text field: no items there
            for g in range(pf.metadata.num_row_groups):
                n = pf.metadata.row_group(g).num_rows
                if A.sample and zlib.crc32(f"{key}|{part}|{g}".encode()) % A.sample != 0: row0 += n; continue
                t = pf.read_row_group(g, columns=[("payload." + c if pay else c) for c in fields], use_threads=False)
                if pay: p = t.column("payload").combine_chunks(); cv = [p.field(c).to_pylist() for c in fields]
                else: cv = [t.column(c).to_pylist() for c in fields]
                for i in range(n):
                    js = d.get((part << 32) | (row0 + i))
                    if not js: continue
                    text = R.compose([v[i] for v in cv]); st["docs"] += 1
                    for j in js:
                        body = text[it["span_start"][j]:it["span_end"][j]]; st["chunks"] += 1; st["chars"] += len(body)
                        base = (it["item_id"][j], it["l1_record_id"][j], part, row0 + i, it["split"][j])
                        for h, hx, ln in seqscan(body):
                            ev.append(base + ("seq:" + h, "HIT_EXACT", f"{h}:{hx}", 0, 0, ln)); st[f"seq_{h}_{it['split'][j]}"] += 1
                        r = SC.text(body)
                        if r is None: st["text13_too_short"] += 1
                        else:
                            st["text13_" + r[0]] += 1
                            if r[0].startswith("HIT"):
                                m = GR.search(r[1]); ev.append(base + ("text13", r[0], r[1][:200], int(m.group(1)), int(m.group(2)), 0))
                        for ch, fn in (("molecule", SC.molecule), ("nucleotide", SC.nucleotide), ("parent_pdb", SC.parent)):
                            if ch == "molecule" and "<|mol_smi_start|>" not in body and not S.SMI_RE.search(body): continue
                            if ch == "nucleotide" and not S.NUC_RE.search(body): continue
                            r = fn(body)
                            if r is not None:
                                st[f"{ch}_{r[0]}"] += 1
                                if r[0].startswith("HIT"): ev.append(base + (ch, r[0], r[1][:200], 0, 0, 0))
                row0 += n
        for e in ev:
            if e[4] == "train" and e[6] == "HIT_EXACT": hold.append((e[0], e[1], e[2], e[3], e[4], "isolation_hold", e[7], e[5]))
        for d_ in ("isolation_events", "isolation_hold"): os.makedirs(f"{OUT}/patch/{d_}{T}/{ds}", exist_ok=True)
        B.atomic_write(f"{OUT}/patch/isolation_events{T}/{ds}/{key}.parquet", pa.Table.from_pylist([dict(zip(EV_SCHEMA.names, e)) for e in ev], EV_SCHEMA))
        if hold: B.atomic_write(f"{OUT}/patch/isolation_hold{T}/{ds}/{key}.parquet", pa.Table.from_pylist([dict(zip(HOLD_SCHEMA.names, h)) for h in hold], HOLD_SCHEMA))
        res = dict(st, dataset=ds, unit=key, events=len(ev), holds=len(hold))
    res["secs"] = round(time.time() - t0, 3)
    os.makedirs(os.path.dirname(sp), exist_ok=True); json.dump(res, open(sp + ".t", "w")); os.replace(sp + ".t", sp); return res
if A.mode == "run":
    units = [u for u in B.list_units(A.datasets.split(",") if A.datasets else list(B.CFG)) if not u["skip"]]
    units = [u for i, u in enumerate(sorted(units, key=lambda u: (-u["records"], u["ds"], u["key"]))) if i % NS == SH]
    t0 = time.time(); tot = collections.Counter()
    with mp.Pool(W) as p:
        for n, s in enumerate(p.imap_unordered(unit_job, units, chunksize=1)):
            for k, v in s.items():
                if isinstance(v, int): tot[k] += v
            if n % 100 == 0: print(n, len(units), round(time.time() - t0), dict(tot.most_common(6)), flush=True)
            rd = os.environ.get("RESOURCE_RUN_DIR")
            if rd and n % 20 == 0: json.dump(dict(at=time.time(), completed=n, queue_remaining=len(units) - n, throughput=tot["chars"] / (time.time() - t0), unit="chars_per_second"), open(rd + "/metrics.json", "w"))
    print("DONE", SH, round(time.time() - t0), dict(tot), flush=True)

def agg_unit(u, rev="r2"):
    ds, key = u["ds"], u["key"][:16]
    src = f"{OUT}/coverage-final/{ds}/{key}.parquet"; dst = f"{OUT}/coverage-final-{rev}/{ds}/{key}.parquet"
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    hp = f"{OUT}/patch/isolation_hold/{ds}/{key}.parquet"
    if not os.path.exists(hp):
        shutil.copyfile(src, dst + ".t"); os.replace(dst + ".t", dst); return ds, 0, 0, 0
    h = pq.read_table(hp, columns=["l1_part", "l1_row", "item_id"])
    it = pq.read_table(f"{OUT}/items/{ds}/{key}.parquet", columns=["l1_part", "l1_row"])
    per = collections.Counter(zip(it["l1_part"].to_pylist(), it["l1_row"].to_pylist()))
    hc = collections.Counter(zip(h["l1_part"].to_pylist(), h["l1_row"].to_pylist()))
    lic = f"{OUT}/patch/license_hold/{ds}/{key}.parquet"
    licset = set(zip(*[pq.read_table(lic, columns=["l1_part", "l1_row"])[c].to_pylist() for c in ("l1_part", "l1_row")])) if os.path.exists(lic) else set()
    full = {k for k, v in hc.items() if v == per[k] and k not in licset}
    partial = sum(1 for k, v in hc.items() if v < per[k] and k not in licset)
    new = []
    for r in pq.read_table(src).to_pylist():
        if r["disposition"] != "item": new.append(r); continue
        rows = sorted(rw for (p, rw) in full if p == r["l1_part"] and r["row_lo"] <= rw < r["row_hi"]); cur = r["row_lo"]
        for x in rows + [None]:
            end = x if x is not None else r["row_hi"]
            if end > cur: new.append(dict(r, row_lo=cur, row_hi=end, item_count=end - cur))
            if x is not None: new.append(dict(r, row_lo=x, row_hi=x + 1, disposition="excluded", item_count=0, reason="isolation_hold")); cur = x + 1
    mg = []
    for r in new:
        if mg and r["reason"] == "isolation_hold" and mg[-1]["reason"] == "isolation_hold" and mg[-1]["l1_part"] == r["l1_part"] and mg[-1]["row_hi"] == r["row_lo"]: mg[-1]["row_hi"] = r["row_hi"]
        else: mg.append(r)
    B.atomic_write(dst, pa.Table.from_pylist(mg, B.COV_SCHEMA))
    return ds, len(full), partial, h.num_rows
if A.mode == "aggregate":
    import pyarrow.compute as pc
    units = B.list_units(list(B.CFG) + list(B.WHOLE_SKIP))
    with mp.Pool(W) as p: rs = p.map(agg_unit, units, chunksize=8)
    full_ds = collections.Counter(); part_ds = collections.Counter(); items_ds = collections.Counter()
    for ds, f, pa_, n in rs: full_ds[ds] += f; part_ds[ds] += pa_; items_ds[ds] += n
    ev = collections.Counter(); t13 = collections.Counter(); seqc = collections.Counter(); top = collections.Counter(); chunks = 0; chars = 0
    for f in glob.glob(f"{OUT}/patch/isolation_events/*/*.parquet"):
        ds = f.split("/")[-2]; t = pq.read_table(f).to_pylist()
        for r in t:
            ch = "seq" if r["channel"].startswith("seq:") else r["channel"]
            ev[(ds, r["split"], ch, r["result"])] += 1
            if ch == "text13":
                gt = r["grams_total"]; cls = "tpl_le4grams" if gt <= 4 else ("mid_5_12grams" if gt <= 12 else "long_ge13grams")
                t13[(r["result"], r["split"], cls)] += 1
                if r["result"] == "HIT_EXACT" and r["split"] == "train": top[r["evidence"].split(" grams")[0][:80]] += 1
            elif ch == "seq":
                ln = r["matched_len"]; seqc[(r["channel"], r["split"], "len<50" if ln < 50 else ("50-199" if ln < 200 else ">=200"))] += 1
    stats = collections.Counter()
    for f in glob.glob(f"{OUT}/patch/isolation_stats/*/*.json"):
        s = json.load(open(f))
        for k, v in s.items():
            if isinstance(v, int): stats[k] += v
    cov = collections.Counter(); itemrec = 0
    for f in glob.glob(f"{OUT}/coverage-final-r2/*/*.parquet"):
        t = pq.read_table(f); n = pc.subtract(t["row_hi"].cast(pa.int64()), t["row_lo"].cast(pa.int64())); isit = pc.equal(t["disposition"], "item")
        itemrec += pc.sum(pc.filter(n, isit)).as_py() or 0
        for r in set(pc.filter(t["reason"], pc.invert(isit)).to_pylist()): cov[r] += pc.sum(pc.filter(n, pc.equal(t["reason"], r))).as_py() or 0
    catn = sum(u["records"] for u in units)
    res = dict(screened=dict(stats), events_by_dataset_split_channel_result={"|".join(k): v for k, v in sorted(ev.items())}, text13_classes={"|".join(k): v for k, v in sorted(t13.items())},
               seq_classes={"|".join(k): v for k, v in sorted(seqc.items())}, top_train_exact_text13_protected_items=top.most_common(25),
               holds_items_by_dataset=dict(items_ds), records_fully_held_by_dataset=dict(full_ds), records_partially_held_by_dataset=dict(part_ds),
               ledger_r2=dict(catalog=catn, item_records=itemrec, excluded=dict(cov), difference=catn - itemrec - sum(cov.values()), referenced_share=itemrec / catn))
    json.dump(res, open(OUT + "/checks/isolation.json", "w"), indent=1); print(json.dumps(res, indent=1)[:6000])


def r3_unit(u):
    """All-split exact holds: rewrite patch/isolation_hold/<ds>/<unit16>.parquet from the events (one row per item, protected id and channel of its first exact event),
    then coverage-final-r3 (licence ledger + isolation_hold for records whose chunks are all held, any split)."""
    ds, key = u["ds"], u["key"][:16]; ep = f"{OUT}/patch/isolation_events/{ds}/{key}.parquet"; hp = f"{OUT}/patch/isolation_hold/{ds}/{key}.parquet"
    cnt = collections.Counter()
    if os.path.exists(ep):
        ev = [e for e in pq.read_table(ep).to_pylist() if e["result"] == "HIT_EXACT"]
        seen = {}
        for e in sorted(ev, key=lambda e: (e["item_id"], e["channel"], e["evidence"])):
            if e["item_id"] not in seen: seen[e["item_id"]] = e
        rows = [dict(item_id=e["item_id"], l1_record_id=e["l1_record_id"], l1_part=e["l1_part"], l1_row=e["l1_row"], split=e["split"], hold_reason="isolation_hold",
                     protected_id=e["evidence"], channel=e["channel"]) for e in seen.values()]
        for r in rows: cnt[r["split"]] += 1
        if rows:
            os.makedirs(os.path.dirname(hp), exist_ok=True); B.atomic_write(hp, pa.Table.from_pylist(sorted(rows, key=lambda r: r["item_id"]), HOLD_SCHEMA))
    r = agg_unit(u, "r3")
    return ds, dict(cnt), r[1], r[2]
if A.mode == "r3":
    import pyarrow.compute as pc
    units = B.list_units(list(B.CFG) + list(B.WHOLE_SKIP))
    with mp.Pool(W) as p: rs = p.map(r3_unit, units, chunksize=8)
    held = collections.defaultdict(collections.Counter); full = collections.Counter(); part = collections.Counter()
    for ds, c, f, pa_ in rs:
        held[ds].update(c); full[ds] += f; part[ds] += pa_
    top = collections.Counter(); topsplit = collections.Counter(); chan = collections.Counter(); distinct = collections.Counter()
    for f in glob.glob(f"{OUT}/patch/isolation_hold/*/*.parquet"):
        for r in pq.read_table(f, columns=["split", "protected_id", "channel"]).to_pylist():
            pid = r["protected_id"].split(" grams")[0][:90]; top[(pid, r["split"])] += 1; chan[(r["channel"].split(":")[0], r["split"])] += 1; distinct[r["split"]] += 1
    cov = collections.Counter(); itemrec = 0
    for f in glob.glob(f"{OUT}/coverage-final-r3/*/*.parquet"):
        t = pq.read_table(f); n = pc.subtract(t["row_hi"].cast(pa.int64()), t["row_lo"].cast(pa.int64())); isit = pc.equal(t["disposition"], "item")
        itemrec += pc.sum(pc.filter(n, isit)).as_py() or 0
        for r in set(pc.filter(t["reason"], pc.invert(isit)).to_pylist()): cov[r] += pc.sum(pc.filter(n, pc.equal(t["reason"], r))).as_py() or 0
    catn = sum(u["records"] for u in units)
    toptotal = collections.Counter()
    for (pid, sp), v in top.items(): toptotal[pid] += v
    d = json.load(open(OUT + "/checks/isolation.json"))
    d["r3_all_split_holds"] = dict(held_items_by_split=dict(distinct), held_items_by_dataset_split={k: dict(v) for k, v in held.items()},
        held_items_by_channel_split={"|".join(k): v for k, v in sorted(chan.items())}, records_fully_held_by_dataset=dict(full), records_partially_held_by_dataset=dict(part),
        top_protected_items_all_splits=toptotal.most_common(10), top_protected_items_by_split=[("|".join(k), v) for k, v in top.most_common(12)],
        ledger_r3=dict(catalog=catn, item_records=itemrec, excluded=dict(cov), difference=catn - itemrec - sum(cov.values()), referenced_share=itemrec / catn))
    json.dump(d, open(OUT + "/checks/isolation.json", "w"), indent=1); print(json.dumps(d["r3_all_split_holds"], indent=1)[:5000])
