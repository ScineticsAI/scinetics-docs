#!/usr/bin/env python3
"""T9-13 retag of the A pack (user decision 2026-11-12: NC/SA/ND/unverified terms are tagged INTERNAL_RESEARCH_USER_APPROVED, not held).
Writes only new paths under OUT:
 license_retag/by_dataset/part.parquet            one row per A dataset (default tag, licence string, basis, evidence, items)
 license_retag/by_item/<ds>/<unit16>.parquet      ALL items of pes2o-v3, biorxiv-abstracts-api-partial, pmc-common-pile: item_id, tag_class, license_string, license_basis
 coverage-final-r5/<ds>/<unit16>.parquet          = coverage-final-r4 with rows excluded as license_hold moved back to item (isolation_hold etc. untouched)
 license_retag/stats/<ds>/<unit16>.json
usage: a_retag.py OUT run|aggregate"""
import collections, glob, json, multiprocessing as mp, os, shutil, sys
sys.path.insert(0, "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/03-build-a-text")
import build_a as B
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
pa.set_cpu_count(1)
OUT = sys.argv[1]; MODE = sys.argv[2]
CLEAN, RES = "CLEAN_ALLOW", "INTERNAL_RESEARCH_USER_APPROVED"
def norm(s): return (s or "").upper().replace("-", "").replace("_", "").replace(" ", "")
OKP = {"CCBY", "CC0", "PD", "PUBLICDOMAIN", "MIT"}
# dataset default: (tag, licence string found, basis, evidence)
DEF = {
 "pubmed": (RES, "NLM Terms and Conditions: acknowledge NLM as the source (\"Courtesy of the U.S. National Library of Medicine\"); NLM does not claim the copyright on the abstracts, publishers or authors may; permission for the abstracts not cleared per record; T1-19 registry had PubMed as HOLD", "provider terms page (acknowledgement terms only)", "https://www.nlm.nih.gov/databases/download/terms_and_conditions.html"),
 "biorxiv-abstracts-api-partial": (RES, "per record `license` field (see by_item)", "record field", "L1 payload.license; bioRxiv FAQ https://www.biorxiv.org/about/FAQ"),
 "biorxiv-europe-pmc": (RES, "unverified (no licence field in L1 records)", "none found", "checks/license-scan.json"),
 "pes2o-v3": (RES, "dataset card: license: odc-by; per record metadata.oa_license where present (see by_item); records with no oa_license (2,695,167 null + S2AG records without the key) are unverified", "dataset card + record field", "https://hf-mirror.com/datasets/allenai/peS2o/raw/main/README.md"),
 "pmc-common-pile": (CLEAN, "per record metadata.license (see by_item)", "record field", "L1 extra_fields_json metadata.license; card in pmc-commonpile-v1/metadata/README.md"),
 "finefineweb": (CLEAN, "dataset card: license: apache-2.0", "dataset card", "https://hf-mirror.com/datasets/m-a-p/FineFineWeb/raw/main/README.md"),
 "fineweb-edu-sample-10bt": (CLEAN, "ODC-By v1.0 (card); also subject to CommonCrawl Terms of Use", "dataset card", "https://hf-mirror.com/datasets/HuggingFaceFW/fineweb-edu/raw/main/README.md"),
 "moltextnet": (CLEAN, "dataset card: license: mit", "dataset card", "https://hf-mirror.com/api/datasets/liuganghuggingface/moltextnet"),
 "uspto-rxn-interleaved": (CLEAN, "HF cardData license: mit", "dataset card (API record)", "https://hf-mirror.com/api/datasets/IDEA-AI4S/USPTO_RXN_Interleaved"),
 "source-ccf889fe6089": (RES, "cc-by-nc-sa-4.0 (card of another copy; L2 manifest CC-BY-NC-SA-4.0)", "dataset card (other copy) + L2 manifest", "https://hf-mirror.com/datasets/MegaScience/MegaScience/raw/main/README.md"),
 "pmc-oa-xml-txt-partial": (RES, "", "no items", ""),
}
RECDS = ("pes2o-v3", "biorxiv-abstracts-api-partial", "pmc-common-pile")
def rec_tag(ds, v):
    if ds == "pes2o-v3":
        if v is None: return RES, "unverified", "no oa_license in record (dataset card says odc-by)"
        return (CLEAN if norm(v) in OKP else RES), str(v), "record field oa_license"
    if ds == "pmc-common-pile":
        if not v: return RES, "unverified", "no value"
        return (RES if "/by-sa/" in v else CLEAN), str(v), "record field metadata.license"
    if v is None or v == "": return RES, "unverified", "no value"
    return (CLEAN if norm(v) in ("CCBY", "CC0") else RES), str(v), "record field license"
def job(u):
    ds, key = u["ds"], u["key"][:16]
    sp = f"{OUT}/license_retag/stats/{ds}/{key}.json"
    if os.path.exists(sp): return
    for d in ("license_retag/stats", "coverage-final-r5"): os.makedirs(f"{OUT}/{d}/{ds}", exist_ok=True)
    src = f"{OUT}/coverage-final-r4/{ds}/{key}.parquet"; dst = f"{OUT}/coverage-final-r5/{ds}/{key}.parquet"
    st = dict(dataset=ds, unit=key, items=0, chars=0, tag_items={}, tag_chars={}, restored_records=0, restored_items=0)
    if u["skip"]:
        shutil.copyfile(src, dst + ".t"); os.replace(dst + ".t", dst); json.dump(st, open(sp + ".t", "w")); os.replace(sp + ".t", sp); return
    it = pq.read_table(f"{OUT}/items/{ds}/{key}.parquet", columns=["item_id", "l1_part", "l1_row", "n_chars"])
    parts = it["l1_part"].to_numpy().astype(np.int64); rows = it["l1_row"].to_numpy().astype(np.int64); nch = it["n_chars"].to_numpy().astype(np.int64)
    st["items"] = len(it); st["chars"] = int(nch.sum())
    if ds in RECDS:
        vals = {}
        for part, f in enumerate(sorted(glob.glob(u["output"] + "/records/*.parquet"))):
            pf = pq.ParquetFile(f); pay = "payload" in pf.schema_arrow.names
            col = "license" if ds == "biorxiv-abstracts-api-partial" else "extra_fields_json"
            row0 = 0; lst = []
            for g in range(pf.metadata.num_row_groups):
                t = pf.read_row_group(g, columns=[("payload." if pay else "") + col], use_threads=False)
                vs = (t.column("payload").combine_chunks().field(col) if pay else t.column(col)).to_pylist()
                for x in vs:
                    if ds == "biorxiv-abstracts-api-partial": v = x
                    elif not x: v = None
                    else:
                        try: v = json.loads(x).get("metadata", {}).get("oa_license" if ds == "pes2o-v3" else "license")
                        except Exception: v = None
                    lst.append(v)
            vals[part] = lst
        tags, strs, bas = [], [], []
        for p, r in zip(parts.tolist(), rows.tolist()):
            v = vals[p][r] if r < len(vals[p]) else None
            a, b, c = rec_tag(ds, v); tags.append(a); strs.append(b); bas.append(c)
        os.makedirs(f"{OUT}/license_retag/by_item/{ds}", exist_ok=True)
        B.atomic_write(f"{OUT}/license_retag/by_item/{ds}/{key}.parquet", pa.table({"item_id": it["item_id"], "tag_class": pa.array(tags), "license_string": pa.array(strs), "license_basis": pa.array(bas)}))
        tg = np.array(tags)
    else:
        tg = np.array([DEF[ds][0]] * len(it))
    for t in (CLEAN, RES):
        m = tg == t; st["tag_items"][t] = int(m.sum()); st["tag_chars"][t] = int(nch[m].sum())
    cov = pq.read_table(src).to_pylist()
    ik = np.sort((parts << 32) | rows)
    new = []; nr = ni = 0
    for r in cov:
        if r["reason"] == "license_hold" and r["disposition"] == "excluded":
            lo = (r["l1_part"] << 32) | r["row_lo"]; hi = (r["l1_part"] << 32) | r["row_hi"]
            cnt = int(np.searchsorted(ik, hi) - np.searchsorted(ik, lo))
            new.append(dict(r, disposition="item", item_count=cnt, reason=None)); nr += r["row_hi"] - r["row_lo"]; ni += cnt
        else: new.append(r)
    st["restored_records"] = nr; st["restored_items"] = ni
    mg = []
    for r in new:
        if mg and r["disposition"] == "item" and mg[-1]["disposition"] == "item" and mg[-1]["l1_part"] == r["l1_part"] and mg[-1]["row_hi"] == r["row_lo"] and mg[-1]["reason"] == r["reason"]:
            mg[-1]["row_hi"] = r["row_hi"]; mg[-1]["item_count"] += r["item_count"]
        else: mg.append(dict(r))
    B.atomic_write(dst, pa.Table.from_pylist(mg, B.COV_SCHEMA))
    json.dump(st, open(sp + ".t", "w")); os.replace(sp + ".t", sp)
if MODE == "run":
    units = B.list_units(list(B.CFG) + list(B.WHOLE_SKIP))
    with mp.Pool(int(float(os.environ.get("RESOURCE_CPU_CORES", 16)))) as p:
        for i, _ in enumerate(p.imap_unordered(job, units, chunksize=4)):
            if i % 500 == 0: print(i, len(units), flush=True)
    print("DONE", flush=True)
else:
    units = B.list_units(list(B.CFG) + list(B.WHOLE_SKIP)); cat = sum(u["records"] for u in units)
    per = collections.defaultdict(collections.Counter)
    for f in glob.glob(OUT + "/license_retag/stats/*/*.json"):
        s = json.load(open(f)); c = per[s["dataset"]]
        for k in ("items", "chars", "restored_records", "restored_items"): c[k] += s[k]
        for t, v in s["tag_items"].items(): c["items_" + t] += v
        for t, v in s["tag_chars"].items(): c["chars_" + t] += v
    led = collections.Counter(); itemrec = 0; itemcnt = 0
    for f in glob.glob(OUT + "/coverage-final-r5/*/*.parquet"):
        t = pq.read_table(f); n = pc.subtract(t["row_hi"].cast(pa.int64()), t["row_lo"].cast(pa.int64())); isit = pc.equal(t["disposition"], "item")
        itemrec += pc.sum(pc.filter(n, isit)).as_py() or 0; itemcnt += pc.sum(pc.filter(t["item_count"], isit)).as_py() or 0
        for r in set(pc.filter(t["reason"], pc.invert(isit)).to_pylist()): led[r] += pc.sum(pc.filter(n, pc.equal(t["reason"], r))).as_py() or 0
    # dataset table
    rows = []
    for ds, (tag, s, b, e) in DEF.items():
        c = per.get(ds, collections.Counter())
        rows.append(dict(l1_dataset=ds, default_tag_class=tag, license_string=s, license_basis=b, evidence=e, items=c["items"], items_clean=c["items_" + CLEAN] if ds in RECDS else (c["items"] if tag == CLEAN else 0),
                         items_research=c["items_" + RES] if ds in RECDS else (c["items"] if tag == RES else 0), note="per-item tag in license_retag/by_item" if ds in RECDS else "dataset default applies to every item"))
    os.makedirs(OUT + "/license_retag/by_dataset", exist_ok=True)
    B.atomic_write(OUT + "/license_retag/by_dataset/part.parquet", pa.Table.from_pylist(rows))
    res = dict(catalog=cat, item_records=itemrec, items_in_item_runs=itemcnt, excluded=dict(led), difference=cat - itemrec - sum(led.values()), per_dataset={k: dict(v) for k, v in per.items()}, dataset_table=rows)
    os.makedirs(OUT + "/checks", exist_ok=True)
    json.dump(res, open(OUT + "/checks/license-retag-t913.json", "w"), indent=1); print(json.dumps({k: v for k, v in res.items() if k != "dataset_table"}, indent=1))
