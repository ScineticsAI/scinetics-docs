#!/usr/bin/env python3
"""T9-09 pmc-oa txt articles -> A-doc v1 items (same recipe code as T9-03, imported read-only), with the T9-03 isolation screen run inline.
Records: 318,669. txt article-source-fragment with text -> items; xml fragments and json metadata -> out_of_recipe:<kind>. One unit (frozen batch dir) per task.
Output OUT/{items,coverage,patch/isolation_hold,patch/isolation_events,stats}/<unit16>.parquet|json.  usage: pmc_oa_build.py OUT"""
import os
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"; import sys; os.execv(sys.executable, [sys.executable, "-s"] + sys.argv)
import collections, glob, hashlib, json, multiprocessing as mp, re, sys, time
T3 = "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/03-build-a-text"
sys.path.insert(0, T3); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1)
import a_render as R
from ops.pool_mvp_v1 import screen_v1 as S
OUT = sys.argv[1]; SEED = 20261111; BUILD = "t9-09-pmc-oa-20261111"; DS = "pmc-oa-xml-txt-partial"
RC = hashlib.sha256(open(T3 + "/a_render.py", "rb").read()).hexdigest()
HASHES = "/nas/nas6/users/wzc/datasets/training-items-v1/_review-t9-03/protected_hashes.json"
CAT = "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/%s.parquet" % DS
SC = S.Screener(S.B + "/screen-v1")
def pref(hexes): return np.unique(np.fromiter((int(h[:16], 16) for h in hexes), dtype=np.uint64, count=len(hexes)))
ph = json.load(open(HASHES)); P_DS = pref(ph["deepstarr_valtest"]); P_PG = pref(ph["proteingym"]); P_BG = pref(list(SC.sha)); del ph
RUN = re.compile(r"[A-Za-z*]{30,}"); BLK = re.compile(r"(?:[A-Za-z*]{20,}[ \t]*\n){1,400}[A-Za-z*]{20,}")
norm = lambda s: re.sub(r"[\s*]+", "", s).upper().replace("U", "T")
GR = re.compile(r"grams=(\d+)/(\d+)")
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
def W(path, tbl):
    os.makedirs(os.path.dirname(path), exist_ok=True); tmp = path + ".tmp%d" % os.getpid(); pq.write_table(tbl, tmp, compression="zstd"); os.replace(tmp, path)
def job(u):
    key = u["key"][:16]; sp = f"{OUT}/stats/{key}.json"
    if os.path.exists(sp): return json.load(open(sp))
    t0 = time.time(); I = collections.defaultdict(list); cov = []; ev = []; st = collections.Counter(); members = collections.Counter()
    for part, f in enumerate(sorted(glob.glob(u["output"] + "/records/*.parquet"))):
        pf = pq.ParquetFile(f); row0 = 0
        for g in range(pf.metadata.num_row_groups):
            t = pf.read_row_group(g, columns=["record_id", "record_kind", "payload.source_member_id", "payload.representation", "payload.text"], use_threads=False)
            p = t.column("payload").combine_chunks()
            rid = t["record_id"].to_pylist(); kind = t["record_kind"].to_pylist(); mem = p.field("source_member_id").to_pylist(); rep = p.field("representation").to_pylist(); txt = p.field("text").to_pylist()
            for i, r in enumerate(rid):
                st["records"] += 1; row = row0 + i
                if kind[i] != "article-source-fragment": cov.append((part, row, "out_of_recipe:metadata_fragment")); continue
                if rep[i] != "txt": cov.append((part, row, "out_of_recipe:xml_node_fragment")); continue
                text = R.compose([txt[i]])
                if not text.strip(): cov.append((part, row, "empty_text")); continue
                if len(text) < R.MIN_CHARS: cov.append((part, row, "lt_64_chars")); continue
                cov.append((part, row, "item")); members[mem[i]] += 1
                hd = text[:3000]
                mp_ = re.search(r"^PMCID: (PMC\d+)", hd, re.M); mpm = re.search(r"^PMID: (\d+)", hd, re.M); mdo = re.search(r"^DOI: (\S+)", hd, re.M); mv = re.search(r"^Article version: (\d+)", hd, re.M)
                pmcid = mp_.group(1) if mp_ else ""; ver = mv.group(1) if mv else ""
                if mpm: ans, av = "pmid", mpm.group(1)
                elif mdo: ans, av = "doi", mdo.group(1)
                else: ans, av = "l1", r
                st["anchor_" + ans] += 1
                spl = R.split_of(ans, av); spans = R.chunk_spans(text)
                for ci, (a, b) in enumerate(spans):
                    seg = text[a:b]; bs = seg.encode("utf-8"); iid = f"A:{DS}:{r}#{ci}"
                    for k, v in (("item_id", iid), ("logical_id", iid), ("item_type", "A"), ("anchor_ns", ans), ("anchor_value", av), ("chunk_idx", ci), ("n_chunks", len(spans)), ("provenance", "verbatim_ref"),
                                 ("recipe_id", "A-doc"), ("recipe_version", 1), ("recipe_code_sha256", RC), ("content_sha256", hashlib.sha256(bs).hexdigest()), ("n_chars", len(seg)), ("n_bytes", len(bs)),
                                 ("evidence_best", 2), ("evidence_worst", 2), ("license_id", "PERMITTED_INTERNAL_NONCOMMERCIAL:pmc-oa"), ("split", spl), ("exposure_group", f"doc:{DS}:{r}"), ("parent_ids", "" if ans == "l1" else f"{ans}:{av}"),
                                 ("build_id", BUILD), ("build_seed", SEED), ("l1_dataset", DS), ("l1_record_id", r), ("l1_part", part), ("l1_row", row), ("span_start", a), ("span_end", b), ("member", mem[i]), ("pmcid", pmcid), ("article_version", ver)):
                        I[k].append(v)
                    st["chunks"] += 1; st["chars"] += len(seg)
                    base = (iid, r, part, row, spl)
                    for h, hx, ln in seqscan(seg): ev.append(base + ("seq:" + h, "HIT_EXACT", f"{h}:{hx}", 0, 0, ln))
                    rr = SC.text(seg)
                    if rr is None: st["text13_too_short"] += 1
                    else:
                        st["text13_" + rr[0]] += 1
                        if rr[0].startswith("HIT"):
                            m = GR.search(rr[1]); ev.append(base + ("text13", rr[0], rr[1][:200], int(m.group(1)), int(m.group(2)), 0))
                    for ch, fn in (("molecule", SC.molecule), ("nucleotide", SC.nucleotide), ("parent_pdb", SC.parent)):
                        if ch == "molecule" and "<|mol_smi_start|>" not in seg and not S.SMI_RE.search(seg): continue
                        if ch == "nucleotide" and not S.NUC_RE.search(seg): continue
                        rr = fn(seg)
                        if rr is not None and rr[0].startswith("HIT"): ev.append(base + (ch, rr[0], rr[1][:200], 0, 0, 0))
        # row0 advance per row group
            row0 += t.num_rows
    if I["item_id"]: W(f"{OUT}/items/{key}.parquet", pa.table(I))
    # coverage runs
    runs = []; i = 0
    while i < len(cov):
        j = i
        while j + 1 < len(cov) and cov[j + 1][0] == cov[i][0] and cov[j + 1][1] == cov[j][1] + 1 and cov[j + 1][2] == cov[i][2]: j += 1
        runs.append((key, cov[i][0], cov[i][1], cov[j][1] + 1, cov[i][2], j - i + 1)); i = j + 1
    W(f"{OUT}/coverage/{key}.parquet", pa.table({"unit": [r[0] for r in runs], "part": [r[1] for r in runs], "row_lo": [r[2] for r in runs], "row_hi": [r[3] for r in runs], "reason": [r[4] for r in runs], "n": [r[5] for r in runs]}))
    W(f"{OUT}/patch/isolation_events/{key}.parquet", pa.table({"item_id": [e[0] for e in ev], "l1_record_id": [e[1] for e in ev], "l1_part": [e[2] for e in ev], "l1_row": [e[3] for e in ev], "split": [e[4] for e in ev], "channel": [e[5] for e in ev], "result": [e[6] for e in ev], "evidence": [e[7] for e in ev], "grams_hit": [e[8] for e in ev], "grams_total": [e[9] for e in ev]}))
    hold = sorted({e[0] for e in ev if e[6] == "HIT_EXACT"})
    W(f"{OUT}/patch/isolation_hold/{key}.parquet", pa.table({"item_id": hold}))
    reasons = collections.Counter(c[2] for c in cov)
    res = dict(unit=key, records=st["records"], items=len(I["item_id"]), chars=st["chars"], reasons=dict(reasons), screen={k: v for k, v in st.items() if k.startswith("text13") or k.startswith("anchor_")}, events=len(ev), hold_items=len(hold), secs=round(time.time() - t0, 2), members_with_items=len(members), multi_fragment_members=sum(1 for v in members.values() if v > 1))
    os.makedirs(os.path.dirname(sp), exist_ok=True); json.dump(res, open(sp + ".t", "w")); os.replace(sp + ".t", sp); return res
if __name__ == "__main__":
    rows = pq.read_table(CAT, columns=["key", "output", "records"]).to_pylist()
    seen = {}; units = []
    for r in sorted(rows, key=lambda r: r["key"]):
        units.append(dict(key=r["key"], output=r["output"], records=int(r["records"])))
    sh = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)); ns = int(os.environ.get("RESOURCE_SHARD_COUNT", 1)); w = int(float(os.environ.get("RESOURCE_CPU_CORES", 4)))
    units = [u for i, u in enumerate(units) if i % ns == sh]
    with mp.Pool(min(w, len(units))) as p:
        for r in p.imap_unordered(job, units): print(json.dumps(r), flush=True)
