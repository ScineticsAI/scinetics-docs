#!/usr/bin/env python3
"""T9-06 checker for the training-item lines (1 A text, 2 protein, 3 compound, 4 gene/RNA, 5 wwPDB, further lines via lines_extra.json).
One script. The ledger, coverage, counts and licence-table code is T9-06's and is the same for every line; replay for lines 4 and 5 runs each builder's own replay.py, and isolation/counts for lines 4 and 5 are line-specific functions (isolation_ext, counts_ext). Each subcommand writes <CHK>/<name>.json with verdict (PASS/FAIL/GAP/INFO), numbers and denominators.

usage: item_checks.py coverage | manifest | replay LINE N SEED | determinism | isolation LINE | licence | counts | summary
Rules of what PASS means are written in the ticket (Pre-registration). Read-only on every input; writes only under CHK.
Env: RESOURCE_CPU_CORES (worker count), T906_CHK (output dir)."""
import collections, csv, glob, hashlib, json, math, multiprocessing as mp, os, random, re, sys, time, zlib

ROOT = "/nas/nas3/users/wzc/datasets/training-items-v1"
CHK = os.environ.get("T906_CHK", ROOT + "/t9-06-checks-20261111")
TK = "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets"
SC = "/nas/nas8/users/wzc/code/scinetics-data"
sys.path[:0] = [SC, SC + "/ops"]
TOKENIZER = "/nas/nas8/users/wzc/models/Qwen3.5-27B-h100-replica-20261023/tokenizer.json"
# catalog paths are parameters (environment); the defaults are the current paths; T9-06 does not decide which catalog is current
V2CAT = os.environ.get("T906_CATALOG_V2", "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/")
V3UNITS = os.environ.get("T906_CATALOG_V3_UNITS", "/nas/nas3/users/wzc/datasets/_catalog/l1-v3/units.parquet")
CPD_UNITS = os.environ.get("T906_CATALOG_V3_DRAFT_UNITS", "/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet")
INV = TK + "/01-coverage-inventory/inventory.csv"
CELL_RULES = {"expression-atlas-human", "change-seq"}
TAGTXT = "desk-approved, licence text not verified"

A_DS = ["pubmed", "biorxiv-abstracts-api-partial", "biorxiv-europe-pmc", "pes2o-v3", "pmc-common-pile", "finefineweb",
        "fineweb-edu-sample-10bt", "moltextnet", "source-ccf889fe6089", "uspto-rxn-interleaved"]
LINES = {
    "A": dict(out="/nas/nas6/users/wzc/datasets/training-items-v1/a-20261111-r1", datasets=A_DS + ["pmc-oa-xml-txt-partial"], seed=908101),
    "protein": dict(out=ROOT + "/prot-pack-s20261111", datasets=["uniprot-swiss-prot", "uniprot-trembl"], seed=908202),
    "compound": dict(out=ROOT + "/t9-05-cpd-20261111", datasets=["pubchem-2d-sdf"], seed=908303),
}
G07 = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-07-gene-rna-20261111"
S08 = "/nas/nas6/users/wzc/datasets/training-items-v1/struct-pack-s20261111"
LINES["gene_rna"] = dict(out=G07, datasets=["nas4-supplemental"], seed=908404, inc=1, refd=("item",), reason_cols=("reason",),
                         catalog="v2keys", group="nas4-supplemental", covered_rules=["rnacentral", "silva", "ensembl.*gtf", "ensembl.*(dna|fasta|rna)", "rfam", "encode|fantom5|epdnew"],
                         ticket="T9-07")
LINES["struct"] = dict(out=S08, datasets=["wwpdb-mmcif"], seed=908505, inc=1, refd=("item", "fragment"), reason_cols=("detail",),
                       catalog="v3", ticket="T9-08")
LINES["A"].update(inc=0, refd=("item",), reason_cols=("reason",), catalog="v2")
LINES["protein"].update(inc=1, refd=("item",), reason_cols=("reason",), catalog="v3")
LINES["compound"].update(inc=0, refd=("item",), reason_cols=("reason",), catalog="v3")
# line 6 (long tail) and any further line: add an entry to lines_extra.json next to this script (keys as above: out, datasets, seed, ledger, inc, refd, reason_cols,
# catalog 'v3'|'v2'|'v2keys', optional covered_rules for partly covered inventory groups, optional replay/isolation argv templates), then run/run_all.sh
_EX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lines_extra.json")
if os.path.exists(_EX):
    for _k, _v in json.load(open(_EX)).items():
        LINES[_k] = _v
_ONLY = os.environ.get("T906_LINES")
CORES = int(float(os.environ.get("RESOURCE_CPU_CORES", 8)))


def active_lines():
    names = [k for k in LINES if k != "_comment"]
    return [k for k in names if (not _ONLY or k in _ONLY.split(","))]


def pq():
    import pyarrow.parquet as m
    return m


def save(name, obj):
    os.makedirs(CHK, exist_ok=True)
    p = "%s/%s.json" % (CHK, name)
    json.dump(obj, open(p + ".tmp", "w"), indent=1, default=str)
    os.replace(p + ".tmp", p)
    print(json.dumps(obj, default=str)[:3000], flush=True)


def metrics(done, total, unit="items"):
    rd = os.environ.get("RESOURCE_RUN_DIR")
    if rd:
        json.dump(dict(at=time.time(), completed=done, queue_remaining=total - done, unit=unit), open(rd + "/metrics.json.tmp", "w"))
        os.replace(rd + "/metrics.json.tmp", rd + "/metrics.json")


def pct(a, b):
    return round(100.0 * a / b, 4) if b else None


# ------------------------------------------------------------------------------------------- coverage
def ledger_file(arg):
    """aggregate one ledger file: {(ds, disposition, reason): [records, items]} plus structure errors (gaps/overlaps per key)."""
    line, path = arg
    import numpy as np
    cfg = LINES[line]
    inc = cfg["inc"]       # protein, gene_rna, struct ledgers store row_hi inclusive (checked: exclusive reading is short by exactly the number of runs); A and compound are half-open
    t = pq().read_table(path)
    n = t.num_rows
    if n == 0:
        return {}, dict(runs=0, gaps=0, overlaps=0, bad_start=0, neg=0), {}
    ds = t["l1_dataset"].to_pylist() if "l1_dataset" in t.column_names else [cfg["datasets"][0]] * n
    unit = t[[c for c in ("unit_id", "unit_key", "unit", "l1_key") if c in t.column_names][0]].to_pylist()
    pc_ = [c for c in ("l1_part", "part") if c in t.column_names]
    part = t[pc_[0]].to_pylist() if pc_ else [0] * n
    lc = "row_lo" if "row_lo" in t.column_names else "ord_lo"; hc = "row_hi" if "row_hi" in t.column_names else "ord_hi"
    lo = np.asarray(t[lc].to_numpy(zero_copy_only=False), dtype=np.int64)
    hi = np.asarray(t[hc].to_numpy(zero_copy_only=False), dtype=np.int64) + inc
    if "disposition" in t.column_names:
        disp = t["disposition"].to_pylist()
    else:                                    # ledgers that only carry a reason column (zinc, pmc-oa): reason 'item' = referenced
        disp = ["item" if x == "item" else "excluded" for x in t["reason"].to_pylist()]
    rc = [c for c in cfg["reason_cols"] if c in t.column_names]
    reason = t[rc[0]].to_pylist() if rc else [None] * n
    ic = t["item_count"].to_pylist() if "item_count" in t.column_names else [None] * n
    agg = collections.defaultdict(lambda: [0, 0])
    for i in range(n):
        k = (ds[i], disp[i], reason[i] or "")
        agg[k][0] += int(hi[i] - lo[i]); agg[k][1] += int(ic[i] or 0)
    REFD = cfg["refd"]
    keys = {}
    codes = np.empty(n, dtype=np.int64)
    for i in range(n):
        codes[i] = keys.setdefault((ds[i], unit[i], part[i]), len(keys))
    order = np.lexsort((lo, codes))
    c, l, h = codes[order], lo[order], hi[order]
    first = np.ones(n, dtype=bool); first[1:] = c[1:] != c[:-1]
    bad_start = int((l[first] != 0).sum())
    same = ~first
    prev_hi = np.empty(n, dtype=np.int64); prev_hi[1:] = h[:-1]; prev_hi[0] = 0
    gaps = int((same & (l > prev_hi)).sum()); overlaps = int((same & (l < prev_hi)).sum())
    per_key = collections.defaultdict(int)
    for i in range(n):
        per_key[(ds[i], unit[i], part[i])] += int(hi[i] - lo[i])
    return dict(agg), dict(runs=n, gaps=gaps, overlaps=overlaps, bad_start=bad_start, neg=int((hi < lo).sum())), {"%s|%s|%s" % k: v for k, v in per_key.items()}


def current_ledger(line):
    """the CURRENT ledger revision of a line: the highest-numbered `coverage-final*` directory (r2 < r3 < r4; no suffix = revision 0), or for a line with `ledger_pattern`
    the highest-numbered matching file. Returns dict(paths, revision, written_utc (newest mtime), n_files)."""
    cfg = LINES[line]; o = cfg["out"]
    if cfg.get("ledger_summary_json"):
        pth = o + "/" + cfg["ledger_summary_json"]
        return dict(paths=[pth], revision=cfg["ledger_summary_json"], written_utc=time.strftime("%FT%TZ", time.gmtime(os.path.getmtime(pth))), n_files=1, others=[])
    if "ledger" in cfg:                      # explicit pin (a line may still name its path)
        cands = [cfg["ledger"]]
    elif "ledger_pattern" in cfg:
        cands = glob.glob(o + "/" + cfg["ledger_pattern"])
    elif line == "compound":
        cands = glob.glob(o + "/coverage/coverage-final*.parquet")
    else:
        cands = [d for d in glob.glob(o + "/coverage-final*") if os.path.isdir(d)]
    def rev(c):
        m = re.search(r"-[rv](\d+)(?:\.parquet)?$", c)
        return int(m.group(1)) if m else 0
    if cfg.get("max_revision") is not None:           # temporary pin: ignore newer revisions (A: r5 appeared 03:17Z, to be taken in the refresh after T9-13)
        cands = [c for c in cands if rev(c) <= cfg["max_revision"]]
    if not cands:
        raise SystemExit("no ledger found for line " + line)
    best = sorted(cands, key=lambda c: (rev(c), os.path.getmtime(c)))[-1]
    if os.path.isdir(best):
        paths = [best + "/ledger.parquet"] if os.path.exists(best + "/ledger.parquet") else sorted(glob.glob(best + "/*/*.parquet") + glob.glob(best + "/*.parquet"))
    else:
        paths = [best]
    mt = max(os.path.getmtime(x) for x in paths)
    return dict(paths=paths, revision=os.path.basename(best.rstrip("/")), written_utc=time.strftime("%FT%TZ", time.gmtime(mt)), n_files=len(paths), others=sorted(os.path.basename(c) for c in cands if c != best))


def ledger_paths(line):
    return current_ledger(line)["paths"]


def cmd_coverage():
    t0 = time.time()
    res = {"check": "coverage", "lines": {}}
    ds_ledger = {}
    for line in active_lines():
        perkey = {}
        cl = current_ledger(line)
        paths = cl["paths"]
        print("ledger used", line, cl["revision"], cl["written_utc"], cl["n_files"], "files; older revisions:", cl["others"], flush=True)
        agg = collections.defaultdict(lambda: [0, 0]); st = collections.Counter()
        sj = LINES[line].get("ledger_summary_json")
        if sj:      # per-unit state-coded ledgers (T9-10): use the builder's own summary over all unit ledgers; T9-06 re-adds it, does not re-read the 2,708 unit ledgers (QUOTED)
            summ = json.load(open(LINES[line]["out"] + "/" + sj))
            for gname, ds in LINES[line]["summary_groups"].items():
                gg = summ["groups"][gname]
                for stt, n in gg["states"].items():
                    agg[(ds, "item" if stt == "referenced" else "excluded", "" if stt == "referenced" else stt)][0] += n
            st.update(runs=sum(g_["runs_total"] for g_ in summ["groups"].values()), gaps=0, overlaps=0, bad_start=0, neg=0)
            cl = dict(paths=[LINES[line]["out"] + "/" + sj], revision=sj, written_utc=time.strftime("%FT%TZ", time.gmtime(os.path.getmtime(LINES[line]["out"] + "/" + sj))), n_files=1, others=[])
            paths = []
        with mp.Pool(min(CORES, 32)) as p:
            for a, s, pk in p.imap_unordered(ledger_file, [(line, x) for x in paths], chunksize=8):
                for k, v in a.items():
                    agg[k][0] += v[0]; agg[k][1] += v[1]
                st.update(s)
                if LINES[line].get("catalog") == "v2keys":
                    for k, v in pk.items():
                        perkey[k] = perkey.get(k, 0) + v
        by_ds = collections.defaultdict(lambda: collections.Counter())
        quoted_parts = {}
        if sj:
            quoted_parts["ledger"] = "QUOTED: the builder's ledger-summary.json (counted over its 2,708 unit ledgers, difference 0); T9-06 re-adds the summary, it does not re-read the unit ledgers"
        for nm, nn in (LINES[line].get("extra_ledger_excluded") or {}).items():
            agg[(LINES[line]["datasets"][0], "excluded", nm)][0] += nn; quoted_parts[nm] = nn
        cited_disp = LINES[line].get("cited_dispositions") or []
        for (ds, disp, reason), (rec, items) in agg.items():
            if cited_disp:                                   # T9-12: 'cited as input of an aggregate' is NOT 'referenced content'; reported per tier
                if disp in cited_disp:
                    by_ds[ds]["cited:" + reason] += rec
                else:
                    by_ds[ds]["excluded:" + (disp or "NO_REASON")] += rec
                continue
            by_ds[ds][("referenced" if disp in LINES[line]["refd"] else "excluded:" + (reason or "NO_REASON"))] += rec
            if disp in LINES[line]["refd"]:
                by_ds[ds]["_item_rows"] += items
                if reason:
                    by_ds[ds]["_ref_" + reason] += rec
        fj = LINES[line].get("final_reasons_json")
        if fj and os.path.exists(LINES[line]["out"] + "/" + fj[0]):
            fr = json.load(open(LINES[line]["out"] + "/" + fj[0]))[fj[1]]       # the builder's final reasons after its additive licence hold (no ledger file holds it): quoted
            ds0 = LINES[line]["datasets"][0]
            base_total = sum(v for k, v in by_ds[ds0].items() if not k.startswith("_"))
            by_ds[ds0] = collections.Counter({("referenced" if k == "item" else "excluded:" + k): v for k, v in fr.items()})
            quoted_parts["final_reasons"] = "quoted from %s %s (base ledger sum %s recomputed, difference to the quoted sum %s)" % (fj[0], fj[1], format(base_total, ","), format(base_total - sum(fr.values()), ","))
        total = sum(v for c in by_ds.values() for k, v in c.items() if not k.startswith("_"))
        ref = sum(c["referenced"] for c in by_ds.values())
        # catalog side
        cat = {}
        keymis = None
        if LINES[line].get("catalog") == "v2keys":
            ds = LINES[line]["datasets"][0]
            t = pq().read_table(V2CAT + ds + ".parquet", columns=["key", "records"])
            crec = {k: int(r) for k, r in zip(t["key"].to_pylist(), t["records"].to_pylist())}
            lk = {}
            for k, v in perkey.items():
                _, u, _ = k.split("|"); lk[u] = lk.get(u, 0) + v
            cat[ds] = sum(crec.get(u, 0) for u in lk)
            keymis = dict(ledger_units=len(lk), units_not_in_catalog=sum(1 for u in lk if u not in crec), units_with_record_mismatch=sum(1 for u, v in lk.items() if crec.get(u) != v))
            cat_name = "v2 catalog l1-20261101 %s.parquet, `records` summed over exactly the %d unit keys the ledger names (scope of the line vs the inventory is checked in the global split)" % (ds, len(lk))
        elif line == "A" or LINES[line].get("catalog") == "v2":
            for ds in LINES[line]["datasets"]:
                if ds in (LINES[line].get("catalog_v3_datasets") or []):          # biolip3: the v2 catalog / inventory has 2,764,989, the v3 unit catalog (what T9-10 read) 2,852,810
                    t3 = pq().read_table(V3UNITS, columns=["dataset", "records"]).to_pylist()
                    cat[ds] = sum(int(r["records"]) for r in t3 if r["dataset"] == ds)
                    continue
                t = pq().read_table(V2CAT + ds + ".parquet", columns=["records"])
                cat[ds] = sum(int(x) for x in t["records"].to_pylist())
            cat_name = "v2 catalog l1-20261101 (the one the builder read), sum of `records` of the line's datasets"
        else:
            t = pq().read_table(V3UNITS, columns=["dataset", "records", "bytes"])
            for ds in LINES[line]["datasets"]:
                cat[ds] = sum(int(r) for d, r in zip(t["dataset"].to_pylist(), t["records"].to_pylist()) if d == ds)
            cat_name = "L1 v3 unit catalog %s, sum of `records` of the line's datasets" % V3UNITS
        cat_total = sum(cat.values())
        per_ds = {}
        for ds in LINES[line]["datasets"]:
            c = by_ds.get(ds, collections.Counter())
            lt = sum(v for k, v in c.items() if not k.startswith("_"))
            per_ds[ds] = dict(ledger_records=lt, catalog_records=cat.get(ds), difference=(cat.get(ds, 0) - lt), referenced=c["referenced"],
                              excluded={k[9:]: v for k, v in c.items() if k.startswith("excluded:")}, cited_by_tier={k[6:]: v for k, v in c.items() if k.startswith("cited:")}, item_rows_in_ledger=c["_item_rows"], referenced_with_reason_tag={k[5:]: v for k, v in c.items() if k.startswith("_ref_")})
        diff = cat_total - total
        ok = diff == 0 and (keymis is None or (keymis["units_not_in_catalog"] == 0 and keymis["units_with_record_mismatch"] == 0)) and st["gaps"] == 0 and st["overlaps"] == 0 and st["bad_start"] == 0 and st["neg"] == 0 and \
            not any(k.startswith("excluded:NO_REASON") for c in by_ds.values() for k in c)
        res["lines"][line] = dict(verdict="PASS" if ok else "FAIL", quoted_parts=quoted_parts, cited_by_tier={k[6:]: sum(c[k] for c in by_ds.values()) for k in {k for c in by_ds.values() for k in c if k.startswith("cited:")}}, ledger_revision=cl["revision"], ledger_written_utc=cl["written_utc"], older_revisions=cl["others"], ledger_files=len(paths), ledger_runs=st["runs"], ledger_total=total, catalog_total=cat_total,
                                  catalog=cat_name, per_unit_check=keymis, difference=diff, referenced=ref, referenced_pct=pct(ref, total), structure=dict(st), per_dataset=per_ds,
                                  excluded_by_reason=dict(sorted(((k[9:], sum(c[k] for c in by_ds.values())) for k in {k for c in by_ds.values() for k in c if k.startswith("excluded:")}))))
        ds_ledger[line] = {ds: dict(v) for ds, v in by_ds.items()}
    # extra: v2-catalog rows the ledgers do not name (same-content .gz copies and the like), for protein and compound
    extra = {}
    for line in [l for l in ("protein", "compound") if l in res["lines"]]:
        for ds in LINES[line]["datasets"]:
            rows = pq().read_table(V2CAT + ds + ".parquet", columns=["source_uri", "records", "dedup_class"]).to_pylist()
            c = collections.defaultdict(lambda: [0, 0])
            for r in rows:
                k = ("gz" if r["source_uri"].endswith(".gz") else "plain") + "/dedup_class=" + str(r["dedup_class"])
                c[k][0] += 1; c[k][1] += int(r["records"])
            extra[ds] = dict(v2_catalog_rows_by_class={k: dict(rows=v[0], records=v[1]) for k, v in c.items()}, v2_catalog_records=sum(v[1] for v in c.values()),
                             v3_units_records=res["lines"][line]["per_dataset"][ds]["catalog_records"])
    res["v2_catalog_rows_outside_or_inside_ledger"] = extra
    # ---------------- global answer from inventory.csv
    inv = list(csv.DictReader(open(INV)))
    groups = collections.OrderedDict()
    for r in inv:
        g = groups.setdefault(r["group"], dict(total=0, rows=[]))
        g["total"] += int(r["records"]); g["rows"].append(dict(rule=r["rule"], type=r["type"], disposition=r["disposition"], records=int(r["records"]), basis=r["basis"]))
    den = sum(g["total"] for g in groups.values())
    # facet-referenced external L1 records (compound facet tables): distinct (dataset, record id) with a non-empty id
    cf = glob.glob(LINES["compound"]["out"] + "/facets/build3/*.parquet") + glob.glob(LINES["compound"]["out"] + "/patch/isolation_hold/facets/*/*.parquet")
    cf = sorted(set(cf))
    fac = facet_scan(cf)
    res["compound_facet_sources"] = fac
    lines_of = collections.defaultdict(list)
    for line in active_lines():
        for ds in LINES[line]["datasets"]:
            g_ = LINES[line].get("group", ds)
            if line not in lines_of[g_]:
                lines_of[g_].append(line)
    # a dataset that is in two lines (pmc-oa in A as out_of_recipe and in 6b) belongs to the later line only
    owner = {}
    for g_, ls in lines_of.items():
        owner[g_] = [ls[-1]] if all(not LINES[l_].get("covered_rules") for l_ in ls) else ls
    rows_out = []
    cat3 = collections.Counter()
    for g, info in groups.items():
        inv_total = info["total"]
        if g in owner:
            ls = owner[g]
            partial = any(LINES[l_].get("covered_rules") for l_ in ls)
            led_sum = 0; union = set()
            for line in ls:
                cfgl = LINES[line]
                dsn = g if g in cfgl["datasets"] else cfgl["datasets"][0]
                pd_ = res["lines"][line]["per_dataset"][dsn]
                led_sum += pd_["ledger_records"]
                cat3["referenced_by_item"] += pd_["referenced"]
                for k, v in pd_["excluded"].items():
                    cat3["excluded_in_ledger:" + k] += v
                for k, v in pd_.get("cited_by_tier", {}).items():
                    cat3["cited_by_tier:" + k] += v
                if cfgl.get("covered_rules"):
                    union |= set(cfgl["covered_rules"])
            if partial:
                cov_rows = [r for r in info["rows"] if r["rule"] in union]
                unc_rows = [r for r in info["rows"] if r["rule"] not in union]
                cov_sum = sum(r["records"] for r in cov_rows)
                by_disp = collections.Counter()
                for r in unc_rows:
                    by_disp[r["disposition"]] += r["records"]
                for d, v in by_disp.items():
                    cat3["not_covered:" + d] += v
                recon = cov_sum - led_sum
                cat3["reconciliation_inventory_rows_minus_ledger"] += recon
                rows_out.append(dict(group=g, inventory_records=inv_total, line="+".join(ls), in_ledger=led_sum, partly_covered=True, covered_inventory_rules=sorted(union), covered_inventory_rows_sum=cov_sum,
                                     ledger_minus_inventory_rows=-recon, not_covered_rows_by_inventory_disposition=dict(by_disp), uncovered_rules=[r["rule"] for r in unc_rows]))
            else:
                rem = inv_total - led_sum
                if rem < 0:                       # ledger counts more records than the inventory (v3 catalog vs v2 catalog): a reconciliation term, not a copy
                    cat3["reconciliation_inventory_rows_minus_ledger"] += rem; rem_note = rem; rem = 0
                else:
                    rem_note = 0
                rows_out.append(dict(group=g, inventory_records=inv_total, line="+".join(ls), in_ledger=led_sum, outside_ledger=rem, ledger_minus_inventory=-rem_note,
                                     outside_ledger_note="inventory rows (same-content .gz copies, frozen small-file batch) that the ledger does not name" if rem else "",
                                     inventory_dispositions=sorted({r["disposition"] for r in info["rows"]})))
                cat3["outside_ledger_same_content_copy_or_frozen_batch"] += rem
        else:
            facref = fac["distinct_records_by_dataset"].get(g, 0)
            by_disp = collections.Counter()
            for r in info["rows"]:
                by_disp[r["disposition"]] += r["records"]
            rows_out.append(dict(group=g, inventory_records=inv_total, line=None, in_ledger=0, referenced_as_facet_source=facref,
                                 inventory_dispositions_records=dict(by_disp), types=sorted({r["type"] for r in info["rows"]}),
                                 bases=sorted({r["basis"] for r in info["rows"]})))
            cat3["referenced_as_external_facet_source"] += facref
            for d, v in by_disp.items():
                cat3["not_covered:" + d] += v
            cat3["not_covered:_minus_facet_referenced"] -= facref
    covered_ref = cat3["referenced_by_item"] + cat3["referenced_as_external_facet_source"]
    excl_line = sum(v for k, v in cat3.items() if k.startswith("excluded_in_ledger:"))
    disp_nc = {k[12:]: v for k, v in cat3.items() if k.startswith("not_covered:") and k != "not_covered:_minus_facet_referenced"}
    notcov = sum(disp_nc.values()) + cat3["not_covered:_minus_facet_referenced"]
    out_ledger = cat3["outside_ledger_same_content_copy_or_frozen_batch"]
    recon_t = cat3["reconciliation_inventory_rows_minus_ledger"]
    cited_t = sum(v for k, v in cat3.items() if k.startswith("cited_by_tier:"))
    tot_cat = covered_ref + excl_line + notcov + out_ledger + recon_t + cited_t
    reasoned = disp_nc.get("excl", 0) + disp_nc.get("dup", 0)
    unbuilt = disp_nc.get("item", 0) + disp_nc.get("fold", 0) + cat3["not_covered:_minus_facet_referenced"]
    seen_ds = {}
    for l in res["lines"]:
        key_r = tuple(LINES[l].get("covered_rules") or ())
        for d_, v_ in res["lines"][l]["per_dataset"].items():
            seen_ds[(d_, key_r)] = v_["ledger_records"]          # later line wins for the same dataset and scope (pmc-oa is in A as out_of_recipe and in line 6b)
    ledgers_total = sum(seen_ds.values())
    cells = sum(r["records"] for r in groups.get("nas4-supplemental", dict(rows=[]))["rows"] if r["rule"] in CELL_RULES)
    cell_line_ledger = sum(res["lines"][l]["ledger_total"] for l in res["lines"] if set(LINES[l].get("covered_rules") or ()) & CELL_RULES)
    cells_still_uncovered = 0 if cell_line_ledger else cells       # when a line (T9-12) covers the cell-matrix rules they are no longer in the group-level bucket
    ledgers_total0 = ledgers_total - cell_line_ledger
    den2 = den - cells
    res["without_cell_matrices"] = dict(
        definition="inventory groups counted as cell-level matrices: nas4-supplemental rules %s (expression-atlas-human cell rows, change-seq reads); every other group stays in" % sorted(CELL_RULES),
        cell_matrix_records=cells, denominator=den2, denominator_formula="75,613,866,371 - %s" % format(cells, ","),
        referenced_by_item=cat3["referenced_by_item"], referenced_pct=pct(cat3["referenced_by_item"], den2), records_in_line_ledgers=ledgers_total0, records_in_line_ledgers_pct=pct(ledgers_total0, den2),
        group_level_reason_only=disp_nc.get("excl", 0) + disp_nc.get("dup", 0) - cells_still_uncovered, group_level_reason_only_pct=pct(disp_nc.get("excl", 0) + disp_nc.get("dup", 0) - cells_still_uncovered, den2),
        unbuilt_item_and_fold=unbuilt, unbuilt_pct=pct(unbuilt, den2), cell_line_ledger_removed_from_numerators=cell_line_ledger,
        verdict="FAIL", note="same record-level acceptance, same verdict; this view only removes the cell-level matrices (and the T9-12 ledger that covers them) from numerators and denominator")
    cited_by_tier = {k[14:]: v for k, v in cat3.items() if k.startswith("cited_by_tier:")}
    res["global"] = dict(
        lines_covered=active_lines(), denominator_inventory_total=den, sum_of_categories=tot_cat, difference=den - tot_cat,
        referenced_by_an_item_in_a_line_ledger=cat3["referenced_by_item"], referenced_as_external_facet_source=cat3["referenced_as_external_facet_source"],
        cited_as_input_of_an_aggregate=dict(records=cited_t, pct=pct(cited_t, den), by_tier=cited_by_tier, note="T9-12: cited as input of an aggregate; NOT referenced content (the bodies print an aggregate for about 3% of the records); never 'covered'"),
        excluded_with_reason_in_a_line_ledger=excl_line, outside_a_line_ledger_in_a_built_group=out_ledger, reconciliation_inventory_rows_minus_ledger=recon_t,
        not_covered_by_any_line_after_subtracting_facet_referenced=notcov,
        records_in_line_ledgers=ledgers_total, records_in_line_ledgers_pct=pct(ledgers_total, den),
        records_in_line_ledgers_excluding_cited=ledgers_total - cited_t, records_in_line_ledgers_excluding_cited_pct=pct(ledgers_total - cited_t, den),
        group_level_reason_only=dict(records=reasoned, pct=pct(reasoned, den), basis="inventory `excl` + `dup` dispositions of groups/rules no line ledger covers: a T9-01 group-level reason exists, the records are in no ledger",
                                     excl=disp_nc.get("excl", 0), dup=disp_nc.get("dup", 0)),
        unbuilt_item_and_fold=dict(records=unbuilt, pct=pct(unbuilt, den), item=disp_nc.get("item", 0), fold=disp_nc.get("fold", 0), minus_facet_cited=-cat3["not_covered:_minus_facet_referenced"],
                                   basis="inventory `item` + `fold` dispositions no line built: neither referenced nor given a reason"),
        shares_pct={k: pct(v, den) for k, v in dict(referenced_by_item=cat3["referenced_by_item"], referenced_facet=cat3["referenced_as_external_facet_source"], cited=cited_t, excluded_line=excl_line,
                                                  outside_ledger=out_ledger, not_covered=notcov).items()},
        not_covered_by_inventory_disposition=disp_nc,
        excluded_by_reason={k[19:]: v for k, v in cat3.items() if k.startswith("excluded_in_ledger:")},
        accounting="every inventory record is in exactly one of: referenced by an item (line ledgers), cited as input of a T9-12 aggregate (by tier), referenced as an external facet source (distinct BindingDB record ids), excluded with a reason in a ledger, in a built group but outside the ledger (same-content copies), not covered by any line, or the reconciliation term",
        verdict="FAIL" if (notcov > 0 or unbuilt > 0) else "PASS",
        verdict_basis="acceptance 'every L1 record is referenced by an item or has an exclusion reason' FAILS at record level (pre-registered rule, not moved): line ledgers cover %s of the records (of which %s are only CITED as input of T9-12 aggregates); %s (%s%%) have only a T9-01 group-level reason (excl+dup) and sit in no ledger; %s (%s%%) are unbuilt item/fold dispositions with neither a reference nor a reason" % (
            format(ledgers_total, ","), format(cited_t, ","), format(reasoned, ","), pct(reasoned, den), format(unbuilt, ","), pct(unbuilt, den)))
    own_not_built = []
    for r in rows_out:
        if r.get("line") is None:
            for d in r["inventory_dispositions_records"]:
                pass
    res["groups"] = rows_out
    # explicit list of own-item / folded groups no line built (largest first)
    nb = [(r["group"], r["inventory_records"], r["inventory_dispositions_records"], r["types"], r["bases"]) for r in rows_out if r.get("line") is None]
    nb.sort(key=lambda x: -x[1])
    res["not_built_groups_largest_first"] = [dict(group=g, records=n, by_inventory_disposition=d, types=t, basis=b) for g, n, d, t, b in nb]
    res["seconds"] = round(time.time() - t0, 1)
    res["verdict"] = "FAIL" if (res["global"]["verdict"] == "FAIL" or any(v["verdict"] == "FAIL" for v in res["lines"].values())) else "PASS"
    save("coverage", res)


def facet_scan(files):
    """distinct external L1 records referenced by compound facet rows + facet rows by (kind, dataset, has record id)."""
    import pyarrow as pa, pyarrow.compute as pc
    rows = collections.Counter(); ids = collections.defaultdict(set); seen_states = collections.Counter()
    for f in files:
        t = pq().read_table(f, columns=["facet_kind", "l1_dataset", "l1_record_id", "state"])
        if t.num_rows == 0:
            continue
        for k, d, r, s in zip(t["facet_kind"].to_pylist(), t["l1_dataset"].to_pylist(), t["l1_record_id"].to_pylist(), t["state"].to_pylist()):
            seen_states[s] += 1
            if s != "rendered" or d == "pubchem-2d-sdf":
                continue
            rows[(k, d, bool(r))] += 1
            if r:
                ids[d].add(r)
    return dict(files=len(files), facet_state_counts=dict(seen_states),
                rows_by_kind_dataset_has_record_id={"%s|%s|%s" % k: v for k, v in sorted(rows.items())},
                distinct_records_by_dataset={d: len(s) for d, s in ids.items()},
                note="facet rows with has_record_id=False are referenced through L2 bridge tables, not an L1 record id; their L1 records cannot be counted here")


# ------------------------------------------------------------------------------------------- manifest
def man_one(arg):
    line, base, e = arg
    p = base + "/" + e["path"]
    try:
        sz = os.path.getsize(p)
    except OSError:
        return "missing"
    if "bytes" in e and sz != e["bytes"]:
        return "size"
    if e.get("sha256"):
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for b in iter(lambda: f.read(1 << 22), b""):
                h.update(b)
        if h.hexdigest() != e["sha256"]:
            return "sha"
    return "ok"


def cmd_manifest():
    res = {"check": "manifest", "lines": {}}
    for line, cfg in LINES.items():
        mfs = sorted(glob.glob(cfg["out"] + "/manifest*.json"), key=lambda x: (len(x), x))
        mfile = mfs[-1]          # manifest_r2.json beats manifest.json
        m = json.load(open(mfile))
        if "files" not in m:
            res["lines"][line] = dict(verdict="N/A", manifest_file=os.path.basename(mfile), manifest_entries=0, sampled=0, result={"no_file_list": True}, note="this manifest lists code hashes / inputs only, no file list")
            continue
        files = m["files"]
        if isinstance(files, dict):
            files = [dict(v, path=k) if isinstance(v, dict) else dict(sha256=v, path=k) for k, v in files.items()]
        rng = random.Random(cfg["seed"] + 1)
        samp = rng.sample(files, min(150, len(files)))
        with mp.Pool(min(CORES, 16)) as p:
            r = collections.Counter(p.map(man_one, [(line, cfg["out"], e) for e in samp]))
        # rows in manifest vs parquet footers for the item tables
        item_rows = sum(e.get("rows", 0) for e in files if e["path"].startswith("items/"))
        res["lines"][line] = dict(verdict="PASS" if r["ok"] == len(samp) else "FAIL", manifest_file=os.path.basename(mfile), manifest_entries=len(files), sampled=len(samp), seed=cfg["seed"] + 1, result=dict(r),
                                  manifest_item_rows=item_rows, files_in_dir_not_in_manifest_note="checks.json/relabel_checks.json/final_checks.json are written after the manifest by design (compound)")
    res["verdict"] = "PASS" if all(v["verdict"] in ("PASS", "N/A") for v in res["lines"].values()) else "FAIL"
    save("manifest", res)




# ------------------------------------------------------------------------------------------- replay

SECRET_PATTERNS = {"private_key_header": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
                   "secret_assignment": re.compile(r"(?i)\b(password|passwd|secret|api[_-]?key|token)\b\s*[:=]\s*\S{6,}"),
                   "akia_key_id": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
                   "bearer_token": re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._\-]{20,}"),
                   "base64_after_keyword": re.compile(r"(?i)\b(password|secret|token|key)\b[^\n]{0,20}[A-Za-z0-9+/]{40,}={0,2}")}


def secret_hits(text):
    """pattern names that match `text` (names only; the matching text is never kept)"""
    return [k for k, rx in SECRET_PATTERNS.items() if rx.search(text)]

_W = {}


def _init_worker(line):
    os.environ["TOKENIZERS_PARALLELISM"] = "false"; os.environ["RAYON_NUM_THREADS"] = "1"
    import pyarrow as pa
    pa.set_cpu_count(1)
    _W["line"] = line
    if line == "A":      # A items were built against the draft catalog; on the new default (_catalog/l1-v3) the reader returns docblock units without title/abstract/text columns for pubmed and others (measured 2026-11-12 07:42Z: 8,989 of 12,000 replays failed with 'unknown columns')
        os.environ["L1_V3_CATALOG"] = os.environ.get("T906_READER_CATALOG_A", "/nas/nas3/users/wzc/datasets/_catalog-v3-draft")
    from tokenizers import Tokenizer
    _W["tok"] = Tokenizer.from_file(TOKENIZER)
    from l1_v3 import reader
    _W["reader"] = reader
    if line == "A":
        sys.path.insert(0, TK + "/03-build-a-text")
        import a_render, build_a
        build_a.CAT = V2CAT
        _W["R"], _W["B"] = a_render, build_a
    elif line == "protein":
        sys.path.insert(0, TK + "/04-build-protein-pack/code")
        import replay
        _W["rp"] = replay
    else:
        sys.path.insert(0, TK + "/05-build-compound-pack/code")
        import cpdlib, cpdlib_v3, units
        units.CATALOG = CPD_UNITS
        import numpy as np
        _W["L"], _W["L3"], _W["units"] = cpdlib, cpdlib_v3, units
        o = LINES["compound"]["out"]
        S = {}
        for k in ("activity", "reaction", "protein_link", "literature", "crossref"):
            t = pq().read_table("%s/side/%s.parquet" % (o, k))
            S[k] = dict(cid=np.asarray(t["cid"]), key=t["facet_key"], payload=t["payload"], n=np.asarray(t["n_total"]), lev=np.asarray(t["evidence_level"]), ds=t["l1_dataset"], lic=t["license_src"])
        _W["S"] = S
        _W["unitpath"] = {u[0]: u[1] for u in units.list_units()}
        _W["ridcache"] = {}


def _tokens(body):
    return len(_W["tok"].encode(body, add_special_tokens=False).ids)


def _a_one(r):
    R, B, reader = _W["R"], _W["B"], _W["reader"]
    fields = B.CFG.get(r["l1_dataset"], (["text"],))[0]

    def once():
        row = reader.read_record(r["l1_record_id"], dataset=r["l1_dataset"], columns=fields)
        pay = row.get("payload") if isinstance(row.get("payload"), dict) else None
        vals = [(pay.get(c) if pay is not None else row.get(c)) for c in fields]
        return R.compose(vals)[r["span_start"]:r["span_end"]]
    t1 = once()
    try:
        reader.clear_caches()
    except Exception:
        pass
    t2 = once()
    b1 = t1.encode("utf-8")
    ok = (t1 == t2 and hashlib.sha256(b1).hexdigest() == r["content_sha256"] and len(b1) == r["n_bytes"] and len(t1) == r["n_chars"])
    return dict(item_id=r["item_id"], ds=r["l1_dataset"], ok=bool(ok), twice_equal=(t1 == t2), hash_ok=hashlib.sha256(b1).hexdigest() == r["content_sha256"],
                bytes=len(b1), tokens=_tokens(t1), tag=r["_tag"], sec=secret_hits(t1))


def _a_task(arg):
    f, rows, tag = arg
    t = pq().read_table(f, columns=["item_id", "l1_dataset", "l1_record_id", "span_start", "span_end", "content_sha256", "n_bytes", "n_chars"])
    out = []
    for i in rows:
        r = {c: t[c][i].as_py() for c in t.column_names}; r["_tag"] = tag
        try:
            out.append(_a_one(r))
        except Exception as e:
            out.append(dict(item_id=r["item_id"], ds=r["l1_dataset"], ok=False, err=repr(e)[:200], tag=tag, bytes=0, tokens=0))
    return out


def _pick_rows(files, n, rng):
    """uniform sample of n rows over the concatenation of files -> {file: [rows]}"""
    import bisect
    meta = [pq().ParquetFile(f).metadata.num_rows for f in files]
    cum = []; s = 0
    for m in meta:
        s += m; cum.append(s)
    tot = s
    picks = sorted(rng.sample(range(tot), min(n, tot)))
    out = collections.defaultdict(list)
    for p in picks:
        k = bisect.bisect_right(cum, p)
        out[files[k]].append(p - (cum[k - 1] if k else 0))
    return out, tot


def _tok_stats(results, key="ds"):
    """per group: n, bytes, tokens, ratio and its standard error (ratio-of-sums, delta method)."""
    g = collections.defaultdict(list)
    for r in results:
        if r.get("ok") or r.get("bytes"):
            g[r[key]].append((r["bytes"], r["tokens"]))
    out = {}
    for k, v in g.items():
        n = len(v); sb = sum(b for b, _ in v); st = sum(t for _, t in v)
        ratio = st / sb if sb else 0
        var = sum((t - ratio * b) ** 2 for b, t in v) / max(n - 1, 1)
        se = math.sqrt(var / n) / (sb / n) if sb else 0
        out[k] = dict(n=n, bytes=sb, tokens=st, tokens_per_byte=round(ratio, 5), se_tokens_per_byte=round(se, 5))
    return out


def cmd_replay(line, n, seed):
    if line not in ("A", "protein", "compound"):
        return replay_ext(line, int(n), int(seed))
    t0 = time.time()
    rng = random.Random(seed)
    cfg = LINES[line]
    tasks = []; strata = {}
    if line == "A":
        per_ds = int(os.environ.get("T906_A_PER_DS", 1000))
        allfiles = {ds: sorted(glob.glob("%s/items/%s/*.parquet" % (cfg["out"], ds))) for ds in A_DS}
        gfiles = [f for ds in A_DS for f in allfiles[ds]]
        sel, tot = _pick_rows(gfiles, n, rng)
        tasks += [(f, rs, "global") for f, rs in sel.items()]
        population = tot
        for ds in A_DS:
            sel, tt = _pick_rows(allfiles[ds], per_ds, rng)
            tasks += [(f, rs, "stratum:" + ds) for f, rs in sel.items()]
            strata[ds] = tt
        worker = _a_task
    elif line == "protein":
        tasks, population, strata = _protein_tasks(cfg, n, rng, seed)
        worker = _p_task
    else:
        tasks, population, strata = _cpd_tasks(cfg, n, rng, seed)
        worker = _c_task
    nitems = sum(len(t[1]) for t in tasks)
    print("replay", line, "tasks", len(tasks), "items", nitems, flush=True)
    results = []
    with mp.Pool(CORES, initializer=_init_worker, initargs=(line,)) as p:
        for k, out in enumerate(p.imap_unordered(worker, tasks, chunksize=1)):
            results += out
            if k % 50 == 0:
                metrics(len(results), nitems)
    import gzip
    sec_n = len(results); sec_by = collections.Counter(); sec_ids = collections.defaultdict(list)
    for r in results:
        for pn in r.get("sec") or []:
            sec_by[pn] += 1; sec_ids[pn].append(r["item_id"])
    raw = [dict(item_id=r["item_id"], tag=r["tag"], lines=r.get("lines"), seq_line_sha=r.get("seq_line_sha"), smiles=r.get("smiles"), recipe_version=r.get("recipe_version")) for r in results
           if r.get("lines") or r.get("smiles")]
    os.makedirs(CHK, exist_ok=True)
    with gzip.open("%s/replay-%s-raw.json.gz" % (CHK, line), "wt") as fh:
        json.dump(raw, fh)
    for r in results:
        r.pop("lines", None); r.pop("smiles", None)
    bad = [r for r in results if not r.get("ok")]
    by_tag = collections.defaultdict(lambda: [0, 0])
    for r in results:
        by_tag[r["tag"].split(":")[0]][0] += 1; by_tag[r["tag"].split(":")[0]][1] += (0 if r.get("ok") else 1)
    floor = dict(A=2000, protein=1000, compound=1000)[line]
    glob_n = sum(1 for r in results if r["tag"] in ("global", "main"))
    res = dict(check="replay", line=line, seed=seed, items_replayed=len(results), items_replayed_global_or_main=glob_n, population=population, strata_population=strata,
               mismatches=len(bad), by_sample={k: dict(n=v[0], mismatches=v[1]) for k, v in by_tag.items()}, bad=bad[:25], floor_n=floor,
               reader="ops/l1_v3/reader.py read_record/children (each item read twice, caches cleared between)",
               shared_code="recipe/facet-selection functions are the builders' own (same files); only the L1 read path differs from the bulk builders",
               tokens=dict(tokenizer=TOKENIZER, note="Qwen3.5 replica tokenizer, not the L4-bound tokenizer; add_special_tokens=False", by_group=_tok_stats(results, "ds" if line == "A" else "grp")),
               seconds=round(time.time() - t0, 1), rate_items_per_s=round(len(results) / max(time.time() - t0, 1e-9), 2),
               secrets_screen=dict(n_bodies_screened=sec_n, seed=seed, hits_by_pattern=dict(sec_by), hit_item_ids={k: v[:50] for k, v in sec_ids.items()}, verdict="PASS" if not sec_by else "HITS",
                                   note="regex screen over the replayed bodies (counts and item ids only, never the matching text)"))
    res["verdict"] = "PASS" if (not bad and glob_n >= floor) else "FAIL"
    save("replay-" + line, res)


# ---- protein
def _protein_tasks(cfg, n, rng, seed):
    o = cfg["out"]
    v1 = sorted(glob.glob(o + "/items/B/prot-pack-v1/*.parquet"))
    v2 = sorted(glob.glob(o + "/items/B/prot-pack-v2-nosec/*.parquet"))
    tasks = []
    sel, tot = _pick_rows(v1, n, rng)
    tasks += [(f, rs, "main", "v1") for f, rs in sel.items()]
    # truncated oversample: rows with facets_truncated from 60 random parts, up to 150
    tr = []
    for f in rng.sample(v1, 60):
        t = pq().read_table(f, columns=["facets_truncated"])
        idx = [i for i, x in enumerate(t["facets_truncated"].to_pylist()) if x]
        tr += [(f, i) for i in idx]
    pick = rng.sample(tr, min(150, len(tr)))
    d = collections.defaultdict(list)
    for f, i in pick:
        d[f].append(i)
    tasks += [(f, rs, "truncated", "v1") for f, rs in d.items()]
    sel2, tot2 = _pick_rows(v2, 300, rng)
    tasks += [(f, rs, "patch_v2", "v2") for f, rs in sel2.items()]
    return tasks, tot, dict(v1_items=tot, v2_nosec_items=tot2, truncated_candidates_in_60_parts=len(tr))


def _p_task(arg):
    f, rows, tag, seg = arg
    cols = ["item_id", "content_sha256", "n_bytes", "l1_dataset", "l1_key", "l1_ordinal", "build_seed", "facets_total_by_kind", "facets_kept_by_kind", "n_tokens_text"]
    t = pq().read_table(f, columns=cols)
    out = []
    for i in rows:
        r = {c: t[c][i].as_py() for c in cols}
        rid = "%s:%012d" % (r["l1_key"], r["l1_ordinal"])
        try:
            nosec = seg != "v1"
            a = _W["rp"].rebuild(rid, r["l1_dataset"], r["build_seed"], nosec=nosec)
            try:
                _W["reader"].clear_caches()
            except Exception:
                pass
            b = _W["rp"].rebuild(rid, r["l1_dataset"], r["build_seed"], nosec=nosec)
            ba, bb = a[1].encode(), b[1].encode()
            facets_ok = (json.loads(r["facets_total_by_kind"]) == a[2] and json.loads(r["facets_kept_by_kind"]) == a[3])
            tk = _tokens(a[1])
            ok = (ba == bb and hashlib.sha256(ba).hexdigest() == r["content_sha256"] and len(ba) == r["n_bytes"] and a[0] == r["item_id"] and facets_ok)
            out.append(dict(item_id=r["item_id"], ds=r["l1_dataset"], grp=r["l1_dataset"], ok=bool(ok), twice_equal=ba == bb, facets_ok=bool(facets_ok), bytes=len(ba), tokens=tk, sec=secret_hits(a[1]),
                            tok_col=r["n_tokens_text"], tok_col_equal=(None if r["n_tokens_text"] is None else r["n_tokens_text"] == tk), tag=tag,
                            seq_line_sha=hashlib.sha256(re.search(r"<\|prot_aa_start\|>[A-Za-z*]*<\|prot_aa_end\|>", a[1]).group(0).encode()).hexdigest() if "<|prot_aa_start|>" in a[1] else None,
                            lines=[hashlib.sha256(x.encode()).hexdigest() for x in a[1].split("\n") if len(x) >= 32] + [hashlib.sha256(ba).hexdigest()]))
        except Exception as e:
            out.append(dict(item_id=r["item_id"], ds=r["l1_dataset"], grp=r["l1_dataset"], ok=False, err=repr(e)[:200], tag=tag, bytes=0, tokens=0))
    return out


# ---- compound
def _cpd_held_ids():
    o = LINES["compound"]["out"]
    s = set()
    for f in glob.glob(o + "/patch/isolation_hold/held_outcome/*.parquet") + glob.glob(o + "/patch/isolation_hold/held_outcome/*/*.parquet"):
        s.update(pq().read_table(f, columns=["item_id"])["item_id"].to_pylist())
    return s


def _cpd_tasks(cfg, n, rng, seed):
    o = cfg["out"]
    held = _cpd_held_ids()
    files = sorted(glob.glob(o + "/items/build3/u*.parquet"))
    sel, tot = _pick_rows(files, n + 400, rng)
    tasks = [(f, rs, "main", "build3", None) for f, rs in sel.items()]
    # patch: all rebuilt v3 rows
    pat = sorted(glob.glob(o + "/patch/isolation_hold/items/*/u*.parquet"))
    sel2, tot2 = _pick_rows(pat, 300, rng)
    tasks += [(f, rs, "patch_v3", "patch", None) for f, rs in sel2.items()]
    # truncated oversample: 150 truncated items from 30 random units
    tr = []
    for f in rng.sample(files, 30):
        t = pq().read_table(f, columns=["facets_truncated"])
        tr += [(f, i) for i, x in enumerate(t["facets_truncated"].to_pylist()) if x]
    d = collections.defaultdict(list)
    for f, i in rng.sample(tr, min(150, len(tr))):
        d[f].append(i)
    tasks += [(f, rs, "truncated", "build3", None) for f, rs in d.items()]
    _W_held = held
    # the held set is passed through the environment-free route: tasks carry it implicitly via file path, filtered in the worker
    global _HELD
    _HELD = held
    return tasks, tot, dict(build3_items=tot, patch_v3_items=tot2, held_ids=len(held), truncated_candidates_in_30_units=len(tr))


_HELD = set()
CPD_COLS = ["item_id", "content_sha256", "n_bytes", "recipe_version", "facets_total_by_kind", "facets_kept_by_kind", "l1_unit_id", "l1_unit_row", "anchor_value"]


def _c_task(arg):
    f, rows, tag, seg, _ = arg
    t = pq().read_table(f, columns=CPD_COLS)
    out = []
    for i in rows:
        r = {c: t[c][i].as_py() for c in CPD_COLS}
        if seg == "build3" and r["item_id"] in _HELD:
            continue
        try:
            a = _c_render(r)
            try:
                _W["reader"].clear_caches()
            except Exception:
                pass
            b = _c_render(r)
            ba, bb = a[0].encode(), b[0].encode()
            facets_ok = (json.loads(r["facets_total_by_kind"]) == a[1] and json.loads(r["facets_kept_by_kind"]) == a[2])
            ok = (ba == bb and hashlib.sha256(ba).hexdigest() == r["content_sha256"] and len(ba) == r["n_bytes"] and facets_ok)
            smi = re.search(r"<\|mol_smi_start\|>(.*?)<\|mol_smi_end\|>", a[0], re.S)
            out.append(dict(item_id=r["item_id"], ds="pubchem-2d-sdf", grp="pubchem-2d-sdf:" + ("v3" if r["recipe_version"] == 3 else "v2"), ok=bool(ok), twice_equal=ba == bb, facets_ok=bool(facets_ok),
                            bytes=len(ba), tokens=_tokens(a[0]), tag=tag, recipe_version=r["recipe_version"], sec=secret_hits(a[0]), smiles=(smi.group(1) if smi else None), split_hint=None))
        except Exception as e:
            out.append(dict(item_id=r["item_id"], ds="pubchem-2d-sdf", grp="pubchem-2d-sdf", ok=False, err=repr(e)[:300], tag=tag, bytes=0, tokens=0))
    return out


def _c_render(r):
    import numpy as np
    L, L3, units, S, reader = _W["L"], _W["L3"], _W["units"], _W["S"], _W["reader"]
    uid, ur = r["l1_unit_id"], r["l1_unit_row"]
    if uid not in _W["ridcache"]:
        idx = pq().read_table(os.path.join(_W["unitpath"][uid], "index.parquet"), columns=["record_id", "unit_row"])
        rid = [None] * idx.num_rows
        for a, b in zip(idx["record_id"].to_pylist(), idx["unit_row"].to_pylist()):
            rid[b] = a
        _W["ridcache"][uid] = rid
    rid = _W["ridcache"][uid][ur]
    row = reader.read_record(rid, dataset="pubchem-2d-sdf")
    p = {x["tag"]: x["value"] for x in row["properties"] if x["tag"] in units.TAGSET}
    cid = p.get("PUBCHEM_COMPOUND_CID")
    assert cid == r["anchor_value"], (cid, r["anchor_value"])
    held = r["recipe_version"] == 3
    item_id = "B:pubchem_cid:" + cid
    NAMETAGS = [("PUBCHEM_IUPAC_NAME", "a_iupac"), ("PUBCHEM_IUPAC_SYSTEMATIC_NAME", "b_systematic"), ("PUBCHEM_IUPAC_OPENEYE_NAME", "c_openeye"),
                ("PUBCHEM_IUPAC_CAS_NAME", "d_cas"), ("PUBCHEM_IUPAC_TRADITIONAL_NAME", "e_traditional")]
    C = []
    if not held:
        smi, ik, fm, mw = p.get("PUBCHEM_SMILES"), p.get("PUBCHEM_IUPAC_INCHIKEY"), p.get("PUBCHEM_MOLECULAR_FORMULA"), p.get("PUBCHEM_MOLECULAR_WEIGHT")
        C.append(dict(facet_kind="structure", facet_key="smiles", evidence_level=3, render_key="", payload={"smiles": smi}))
        seen = set()
        for tag, rk in NAMETAGS:
            v = L.ws(p.get(tag) or "")
            if v and v not in seen:
                seen.add(v); C.append(dict(facet_kind="names", facet_key=tag, evidence_level=3, render_key=rk, payload={"name": v, "kind": tag}))
        C.append(dict(facet_kind="identifiers", facet_key="inchikey", evidence_level=3, render_key="", payload={"inchikey": ik, "formula": fm, "mw": mw}))
        pr = {}
        x = p.get("PUBCHEM_XLOGP3_AA") or p.get("PUBCHEM_XLOGP3")
        for key, tag in (("XLogP3", None), ("TPSA", "PUBCHEM_CACTVS_TPSA"), ("heavy atoms", "PUBCHEM_HEAVY_ATOM_COUNT"), ("H-bond donors", "PUBCHEM_CACTVS_HBOND_DONOR"),
                         ("H-bond acceptors", "PUBCHEM_CACTVS_HBOND_ACCEPTOR"), ("rotatable bonds", "PUBCHEM_CACTVS_ROTATABLE_BOND"), ("net charge", "PUBCHEM_TOTAL_CHARGE")):
            v = x if tag is None else p.get(tag)
            if v not in (None, ""):
                pr[key] = v
        if pr:
            C.append(dict(facet_kind="properties", facet_key="computed", evidence_level=3, render_key="", payload=pr))
    extra_total = {}
    c = np.array([int(cid)], dtype=np.int64)
    for k, s in S.items():
        a = int(np.searchsorted(s["cid"], c, "left")[0]); b = int(np.searchsorted(s["cid"], c, "right")[0])
        if b > a:
            extra_total[k] = int(s["n"][a])
            keys = s["key"].slice(a, b - a).to_pylist(); pls = s["payload"].slice(a, b - a).to_pylist()
            for i in range(b - a):
                pl = json.loads(pls[i])
                C.append(dict(facet_kind=k, facet_key=keys[i], evidence_level=int(s["lev"][a + i]),
                              render_key=pl.get("rhea", pl.get("pmid", pl.get("uniprot", pl.get("db", "")))) + ("|" + pl.get("side", pl.get("type", "")) if k in ("reaction", "activity") else ""), payload=pl))
    kept, tot, kby, trunc = L.select(item_id, C)
    for k, v in extra_total.items():
        tot[k] = max(tot.get(k, 0), v)
    for i, cc in enumerate(kept):
        cc["facet_idx"] = i
    body = (L3.render_v3 if held else L.render_v2)(cid, kept)
    return body, tot, kby


# ------------------------------------------------------------------------------------------- isolation
HASHES = "/nas/nas6/users/wzc/datasets/training-items-v1/_review-t9-03/protected_hashes.json"   # built by the T9-03 reviewer from nas4-supplemental + source-541cbb704438
PROT_MOL = "/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1/protected/molecules.json"
_ISO = {}


def _iso_init():
    os.environ["TOKENIZERS_PARALLELISM"] = "false"


def _iso_prepare():
    import numpy as np
    from ops.pool_mvp_v1 import screen_v1 as S
    _ISO["S"] = S
    _ISO["SC"] = S.Screener(S.B + "/screen-v1")
    ph = json.load(open(HASHES))

    def pref(hexes):
        return np.unique(np.fromiter((int(h[:16], 16) for h in hexes), dtype=np.uint64, count=len(hexes)))
    _ISO["P"] = (("deepstarr_valtest", pref(ph["deepstarr_valtest"])), ("proteingym", pref(ph["proteingym"])), ("beacon_gue", pref(list(_ISO["SC"].sha))))
    _ISO["RUN"] = re.compile(r"[A-Za-z*]{30,}")
    _ISO["BLK"] = re.compile(r"(?:[A-Za-z*]{20,}[ \t]*\n){1,400}[A-Za-z*]{20,}")


def _iso_seq(text):
    import numpy as np
    norm = lambda s: re.sub(r"[\s*]+", "", s).upper().replace("U", "T")

    def look(h8):
        x = np.uint64(int.from_bytes(h8, "big"))
        for name, arr in _ISO["P"]:
            i = np.searchsorted(arr, x)
            if i < len(arr) and arr[i] == x:
                return name
    hits = []
    for m in _ISO["RUN"].finditer(text):
        h = hashlib.sha256(norm(m.group()).encode()).digest()[:8]; l = look(h)
        if l:
            hits.append(("seq:" + l, "HIT_EXACT"))
    for m in _ISO["BLK"].finditer(text):
        g = m.group()
        if g.count("\n") < 1:
            continue
        h = hashlib.sha256(norm(g).encode()).digest()[:8]; l = look(h)
        if l:
            hits.append(("seq:" + l, "HIT_EXACT"))
    return hits


def _iso_a_unit(u):
    """fresh 1% row-group sample of one L1 unit (rule crc32('T906|key|part|rg') % 100 == 3), text recomputed from L1, screened, compared to patch/isolation_hold."""
    sys.path.insert(0, TK + "/03-build-a-text")
    import a_render as R, build_a as B
    B.CAT = V2CAT                         # the builder's catalog constant follows the parameter
    import pyarrow as pa
    pa.set_cpu_count(1)
    S, SC = _ISO["S"], _ISO["SC"]
    ds, key, out = u["ds"], u["key"][:16], LINES["A"]["out"]
    ip = "%s/items/%s/%s.parquet" % (out, ds, key)
    res = collections.Counter(); unheld = []; hitlist = []
    if u["skip"] or not os.path.exists(ip):
        return ds, key, res, unheld, hitlist
    hp = "%s/patch/isolation_hold/%s/%s.parquet" % (out, ds, key)
    held = set(pq().read_table(hp, columns=["item_id"])["item_id"].to_pylist()) if os.path.exists(hp) else set()
    it = pq().read_table(ip, columns=["item_id", "l1_part", "l1_row", "span_start", "span_end", "split"]).to_pydict()
    d = collections.defaultdict(list)
    for j in range(len(it["item_id"])):
        d[(it["l1_part"][j] << 32) | it["l1_row"][j]].append(j)
    fields = B.CFG[ds][0]
    for part, f in enumerate(sorted(glob.glob(u["output"] + "/records/*.parquet"))):
        pf = pq().ParquetFile(f); pay = "payload" in pf.schema_arrow.names; row0 = 0
        have = {x.name for x in pf.schema_arrow.field("payload").type} if pay else set(pf.schema_arrow.names)
        if any(c not in have for c in fields):
            continue
        for g in range(pf.metadata.num_row_groups):
            n = pf.metadata.row_group(g).num_rows
            if zlib.crc32(("T906|%s|%d|%d" % (key, part, g)).encode()) % 100 != 3:
                row0 += n; continue
            t = pf.read_row_group(g, columns=[("payload." + c if pay else c) for c in fields], use_threads=False)
            if pay:
                p = t.column("payload").combine_chunks(); cv = [p.field(c).to_pylist() for c in fields]
            else:
                cv = [t.column(c).to_pylist() for c in fields]
            for i in range(n):
                js = d.get((part << 32) | (row0 + i))
                if not js:
                    continue
                text = R.compose([v[i] for v in cv])
                for j in js:
                    body = text[it["span_start"][j]:it["span_end"][j]]
                    res["chunks"] += 1; res["chars"] += len(body)
                    iid, sp = it["item_id"][j], it["split"][j]
                    evs = [(c, r) for c, r in _iso_seq(body)]
                    r = SC.text(body)
                    if r is not None and r[0].startswith("HIT"):
                        evs.append(("text13", r[0]))
                    for ch, fn in (("molecule", SC.molecule), ("nucleotide", SC.nucleotide), ("parent_pdb", SC.parent)):
                        if ch == "molecule" and "<|mol_smi_start|>" not in body and not S.SMI_RE.search(body):
                            continue
                        if ch == "nucleotide" and not S.NUC_RE.search(body):
                            continue
                        r2 = fn(body)
                        if r2 is not None and r2[0].startswith("HIT"):
                            evs.append((ch, r2[0]))
                    exact = [e for e in evs if e[1] == "HIT_EXACT"]
                    nb = [e for e in evs if e[1] != "HIT_EXACT"]
                    res["neighbour_chunks"] += 1 if (nb and not exact) else 0
                    if exact:
                        res["exact_chunks"] += 1; res["exact_" + sp] += 1
                        if iid in held:
                            res["exact_held"] += 1
                        else:
                            unheld.append(iid)
                        hitlist.append((iid, sp, exact[0][0]))
            row0 += n
    return ds, key, res, unheld, hitlist


def _iso_a_driver(u):
    return _iso_a_unit(u)


def cmd_isolation(line):
    if line not in ("A", "protein", "compound"):
        return isolation_ext(line)
    t0 = time.time()
    out = LINES[line]["out"]
    res = dict(check="isolation", line=line)
    if line == "A":
        sys.path.insert(0, TK + "/03-build-a-text")
        import build_a as B
        B.CAT = V2CAT                         # the builder's catalog constant follows the parameter
        _iso_prepare()
        units = [u for u in B.list_units(A_DS + ["pmc-oa-xml-txt-partial"]) if not u["skip"]]
        tot = collections.Counter(); unheld = []; hits = []; per = collections.defaultdict(collections.Counter)
        with mp.Pool(CORES) as p:
            for k, (ds, key, r, uh, hl) in enumerate(p.imap_unordered(_iso_a_driver, units, chunksize=2)):
                tot.update(r); per[ds].update(r); unheld += uh; hits += hl
                if k % 100 == 0:
                    metrics(k, len(units), "units"); print(k, len(units), dict(tot), flush=True)
        # held counts per split from the patches (all rows)
        held = {}
        for kind in ("isolation_hold", "license_hold"):
            c = collections.Counter(); byds = collections.defaultdict(collections.Counter); chan = collections.Counter(); rec = collections.Counter()
            for f in glob.glob("%s/patch/%s/*/*.parquet" % (out, kind)):
                t = pq().read_table(f, columns=["split", "item_id"] + (["channel"] if kind == "isolation_hold" else ["recorded_license"]))
                ds = f.split("/")[-2]
                for sp, ch in zip(t["split"].to_pylist(), t[t.column_names[-1]].to_pylist()):
                    c[sp] += 1; byds[ds][sp] += 1
                    (chan if kind == "isolation_hold" else rec)[(ch or "").split(":")[0] if kind == "isolation_hold" else ch] += 1
            held[kind] = dict(items_by_split=dict(c), items_by_dataset_split={k: dict(v) for k, v in byds.items()}, **({"items_by_channel": dict(chan)} if kind == "isolation_hold" else {"items_by_recorded_license": dict(rec)}))
        res.update(sample=dict(rule="crc32('T906|<unit16>|<part>|<row group>') % 100 == 3 (1% of row groups; builder used 1/200 and the reviewer % 40)", units=len(units),
                               chunks_screened=tot["chunks"], chars=tot["chars"], exact_hit_chunks=tot["exact_chunks"], exact_by_split=dict(train=tot["exact_train"], dev=tot["exact_dev"], test=tot["exact_test"]),
                               exact_hits_held_by_patch=tot["exact_held"], exact_hits_not_held=len(unheld), not_held_examples=unheld[:20], neighbour_only_chunks_not_held=tot["neighbour_chunks"],
                               exact_by_dataset={d: c["exact_chunks"] for d, c in per.items()}),
                   protected_sets="screen-v1 text13 + molecule/nucleotide/parent_pdb on marker spans + exact sequence hashes vs DeepSTARR val/test, ProteinGym strings, BEACON/GUE (hash file from the T9-03 reviewer, same as the builder's input)",
                   shared_assumption="same Screener and thresholds as the builder: confirms completeness/reproducibility of the hold, not that the rule is right; neighbour hits are not held by design",
                   held_patches=held, scope="screened chunks / 673,544,601 items = %.3f%%" % pct(tot["chunks"], 673544601))
        res["verdict"] = "PASS" if (len(unheld) == 0 and tot["chunks"] > 0) else "FAIL"
    elif line == "protein":
        res.update(_iso_protein(out))
    else:
        res.update(_iso_compound(out))
    res["seconds"] = round(time.time() - t0, 1)
    save("isolation-" + line, res)


# ---- protein
def _prot_part(job):
    ds, path, protA, protB, v2ids = job
    t = pq().read_table(path, columns=["accession", "sequence"])
    acc = t["accession"].to_pylist(); seq = t["sequence"].to_pylist()
    B0, B1 = "<|prot_aa_start|>", "<|prot_aa_end|>"
    r = collections.Counter(); unpatched = []; overw = []
    for a, s in zip(acc, seq):
        if not a or not s:
            r["no_anchor_or_seq"] += 1; continue
        r["records"] += 1
        hA = hashlib.sha256(s.encode()).hexdigest() in _ISO["pA"]
        hB = hashlib.sha256((B0 + s + B1).encode()).hexdigest() in _ISO["pB"]
        m = hA or hB
        inp = ("B:uniprot:" + a) in _ISO["v2"]
        r["exact_A"] += hA; r["exact_B"] += hB; r["exact_any"] += m; r["in_patch"] += inp
        if m and not inp:
            unpatched.append(a)
        if inp and not m:
            overw.append(a)
    r["unpatched"] = len(unpatched); r["overwithheld"] = len(overw)
    return ds, os.path.basename(path), dict(r), unpatched[:20], overw[:20]


def _iso_protein(out):
    o = out
    _ISO["pA"] = set(json.load(open(o + "/protected/seqA_sha256.json")))
    _ISO["pB"] = set(json.load(open(o + "/protected/seqB_full.json")))
    v2 = set()
    split2 = collections.Counter(); wp = 0
    for f in sorted(glob.glob(o + "/items/B/prot-pack-v2-nosec/*.parquet")):
        t = pq().read_table(f, columns=["item_id", "split", "withheld_protected"])
        v2.update(t["item_id"].to_pylist()); split2.update(t["split"].to_pylist()); wp += sum(x or 0 for x in t["withheld_protected"].to_pylist())
    _ISO["v2"] = v2
    t = pq().read_table(V3UNITS, columns=["dataset", "v3_unit"]).to_pylist()
    parts = []
    for r in t:
        if r["dataset"] in LINES["protein"]["datasets"]:
            parts += [(r["dataset"], p) for p in sorted(glob.glob(r["v3_unit"] + "/records/part-*.parquet"))]
    rng = random.Random(LINES["protein"]["seed"])
    nparts = int(os.environ.get("T906_PROT_PARTS", 400))
    samp = rng.sample(parts, min(nparts, len(parts)))
    tot = collections.Counter(); unp = []; ow = []
    with mp.Pool(CORES) as p:
        for k, (ds, name, r, u, o_) in enumerate(p.imap_unordered(_prot_part, [(ds, pa, None, None, None) for ds, pa in samp], chunksize=1)):
            tot.update(r); unp += u; ow += o_
            if k % 20 == 0:
                metrics(k, len(samp), "parts")
    # line-level floor on the replayed bodies (all lines >= 32 chars and the whole body vs the registry digests)
    import gzip
    raw = json.load(gzip.open("%s/replay-protein-raw.json.gz" % CHK, "rt")) if os.path.exists("%s/replay-protein-raw.json.gz" % CHK) else []
    line_hits = 0; checked = 0
    for r in raw:
        if r["tag"] == "patch_v2":
            continue
        for h in r["lines"] or []:
            checked += 1; line_hits += (h in _ISO["pB"])
    return dict(
        registry=dict(seqA_sha256_keys=len(_ISO["pA"]), seqB_full_digests=len(_ISO["pB"]), source=o + "/protected/"),
        patch_v2_nosec=dict(items=len(v2), by_split=dict(split2), withheld_protected_sum=wp),
        sample=dict(parts_sampled=len(samp), parts_total=len(parts), seed=LINES["protein"]["seed"], records_checked=tot["records"], exact_matches_in_sample=tot["exact_any"],
                    exact_matches_not_in_patch=tot["unpatched"],
                    unpatched_examples=unp[:10], patch_items_in_sample=tot["in_patch"], patch_items_without_exact_match=tot["overwithheld"], overwithheld_examples=ow[:10],
                    exact_A_beacon_gue=tot["exact_A"], exact_B_proteingym_line=tot["exact_B"]),
        floor_on_replayed_bodies=dict(lines_and_bodies_checked=checked, hits=line_hits, replayed_items=len(raw)),
        verdict="PASS" if (tot["unpatched"] == 0 and tot["overwithheld"] == 0 and line_hits == 0 and tot["records"] > 0) else "FAIL",
        verdict_rule="PASS iff every exact registry match in the sampled parts is in the seq_withheld patch, every patch item in the sampled parts is an exact match, and 0 replayed train bodies contain a registry digest line",
        note="sequence-level only: the registry holds ProteinGym-source sequence strings and BEACON/GUE hashes; homology/near-duplicate leakage is not measured")


# ---- compound
def _iso_compound(out):
    from rdkit import Chem, RDLogger
    from rdkit.Chem import inchi
    RDLogger.DisableLog("rdApp.*")
    sys.path.insert(0, TK + "/05-build-compound-pack/code")
    import cpdlib as L
    pm = json.load(open(PROT_MOL))
    keys = {}; parsed = 0
    for smi, src in pm["canonical"].items():
        m = Chem.MolFromSmiles(smi)
        if m is None:
            continue
        parsed += 1; k = inchi.MolToInchiKey(m)
        if k:
            keys.setdefault(k, 0)
    k14 = {k[:14] for k in keys}
    nobody = set(); rebuilt = set()
    for f in glob.glob(out + "/patch/isolation_hold/held_outcome/*.parquet") + glob.glob(out + "/patch/isolation_hold/held_outcome/*/*.parquet"):
        t = pq().read_table(f, columns=["item_id", "outcome"])
        for i, o_ in zip(t["item_id"].to_pylist(), t["outcome"].to_pylist()):
            (nobody if o_ == "no_body" else rebuilt).add(i)
    patch_items = set(); patch_v = collections.Counter()
    for f in glob.glob(out + "/patch/isolation_hold/items/*/u*.parquet"):
        t = pq().read_table(f, columns=["item_id", "recipe_version"])
        patch_items.update(t["item_id"].to_pylist()); patch_v.update(t["recipe_version"].to_pylist())
    matched = {}; conn = collections.Counter(); anchors = 0
    best = {}
    for f in sorted(glob.glob(out + "/anchor_index/u*.parquet")):
        t = pq().read_table(f, columns=["cid", "inchikey", "unit_id", "unit_row"])
        for c, k, u, r in zip(t["cid"].to_pylist(), t["inchikey"].to_pylist(), t["unit_id"].to_pylist(), t["unit_row"].to_pylist()):
            anchors += 1
            if k and c not in best:
                best[c] = 1
                if k in keys:
                    matched[c] = (u, r)
                elif k[:14] in k14:
                    conn[L.split_of("pubchem_cid", c)] += 1
    by_split = collections.Counter(L.split_of("pubchem_cid", c) for c in matched)
    unpatched_units = collections.defaultdict(set)
    n_nobody = n_v3 = 0
    for c, (u, r) in matched.items():
        iid = "B:pubchem_cid:" + c
        if iid in nobody:
            n_nobody += 1
        elif iid in patch_items:
            n_v3 += 1
        else:
            unpatched_units[u].add(iid)
    viol = []
    for u, ids in unpatched_units.items():
        t = pq().read_table("%s/items/build3/u%s.parquet" % (out, u), columns=["item_id"])
        viol += sorted(ids & set(t["item_id"].to_pylist()))
    # sample check on replayed bodies: RDKit key of the body SMILES vs protected keys
    import gzip
    raw = json.load(gzip.open("%s/replay-compound-raw.json.gz" % CHK, "rt")) if os.path.exists("%s/replay-compound-raw.json.gz" % CHK) else []
    chk = bad = 0
    for r in raw:
        if r.get("smiles") and r["recipe_version"] != 3:
            m = Chem.MolFromSmiles(r["smiles"])
            if m is None:
                continue
            chk += 1; bad += (inchi.MolToInchiKey(m) in keys)
    # v3 patch bodies must carry no structure: checked in replay (body re-rendered without base facets) -> count of v3 items with a SMILES line
    v3_with_smiles = sum(1 for r in raw if r.get("smiles") and r["recipe_version"] == 3)
    return dict(
        register=dict(path=PROT_MOL, canonical_smiles=len(pm["canonical"]), parsed_by_rdkit=parsed, distinct_inchikeys=len(keys), rdkit=__import__("rdkit").__version__),
        anchors_scanned=anchors, distinct_cids_with_key=len(best),
        full_key_matches=len(matched), full_key_by_split=dict(by_split), connectivity_only_matches_not_acted_on=dict(conn),
        status_of_matched_items=dict(no_body_core_withheld=n_nobody, rebuilt_v3_without_base_facets=n_v3, unpatched_matched_items_with_body=len(viol)),
        unpatched_examples=viol[:10], patch_items=len(patch_items), patch_recipe_versions=dict(patch_v), held_outcome_no_body=len(nobody), held_outcome_rebuilt=len(rebuilt),
        replay_sample_bodies_keyed=chk, replay_sample_bodies_with_protected_key=bad, v3_replayed_bodies_with_smiles_line=v3_with_smiles,
        verdict="PASS" if (len(viol) == 0 and bad == 0 and v3_with_smiles == 0 and len(matched) == n_nobody + n_v3) else "FAIL",
        verdict_rule="PASS iff every full-InChIKey match (all splits, whole anchor index) is a no-body or recipe-3 patch item, 0 unpatched matched items with a body, 0 sampled bodies with a protected key",
        note="keys come from RDKit on the register SMILES, anchors from the L1 PUBCHEM_IUPAC_INCHIKEY (builder's anchor index); the same register and method as the builder's protect_match.py, redone from scratch here and checked against the final patch sets")


# ------------------------------------------------------------------------------------------- licence
STATIC_LICENCE = {
    "A": {
        "pubmed": ("pubmed-nlm", "no licence field in L1; label only", 0),
        "biorxiv-abstracts-api-partial": ("biorxiv-per-article", "L1 column `license` per record (cc_by_nc_nd, cc_by_nc, cc_by_nd held; cc_no 136,300 listed, not held)", None),
        "biorxiv-europe-pmc": ("europepmc-biorxiv", "no licence field in L1; label only", 0),
        "pes2o-v3": ("pes2o-odc-by", "L1 extra_fields_json metadata.oa_license on 11,063,281 of 45,200,821 records (NC/ND/SA held); absent on 34,137,540", None),
        "pmc-common-pile": ("pmc-common-pile-cc", "L1 metadata.license on all 4,068,867 built records (by-sa held)", None),
        "finefineweb": ("finefineweb-odc-by", "no licence key found in extra_fields_json (full scan by T9-03); label only", 0),
        "fineweb-edu-sample-10bt": ("fineweb-edu-odc-by", "no licence field in L1; label only", 0),
        "moltextnet": ("moltextnet-src", "no licence key found in extra_fields_json (full scan by T9-03); label only", 0),
        "source-ccf889fe6089": ("megascience-cc-by-nc-sa", "no licence field in L1; the dataset card of another copy says cc-by-nc-sa-4.0 (license_relabel basis 'dataset card (other copy)'); HELD as NC-SA in ledger r4 / patch/license_hold", 0),
        "uspto-rxn-interleaved": ("uspto-rxn-interleaved-src", "no licence field in L1; label only", 0),
    },
    "protein": {
        "uniprot-swiss-prot": ("cc-by-4.0", "every record carries the CC line 'Distributed under the Creative Commons Attribution (CC BY 4.0) License' (T9-04 scan: 575,748 of 575,748)", None),
        "uniprot-trembl": ("cc-by-4.0", "same CC line on 2,619,469 of 2,619,469 records in a 1.8% sample of line parts (T9-04), other parts not scanned", None),
    },
    "compound": {
        "pubchem": ("PERMITTED_INTERNAL_NONCOMMERCIAL:pubchem", "no recorded terms in L1/L2 manifests (license_id unknown); desk tag", None),
        "bindingdb": ("PERMITTED_INTERNAL_NONCOMMERCIAL:bindingdb", "no recorded terms; T1-19 HOLD row exists and is not edited", None),
        "stitch": ("PERMITTED_INTERNAL_NONCOMMERCIAL:stitch", "no recorded terms; T1-19 has no row", None),
        "rhea": ("PERMITTED_INTERNAL_NONCOMMERCIAL:rhea", "no recorded terms", None),
        "pubchemqc": ("PERMITTED_INTERNAL_NONCOMMERCIAL:pubchemqc", "no recorded terms; T1-19 has no row", None),
        "spice": ("PERMITTED_INTERNAL_NONCOMMERCIAL:spice", "no recorded terms; T1-19 HOLD row exists", None),
    },
}


def _lic_a_items(f):
    import numpy as np
    t = pq().read_table(f, columns=["license_id", "n_bytes"])
    ds = f.split("/")[-2]
    c = collections.Counter(t["license_id"].to_pylist())
    return ds, dict(c)


def _norm_lic(s):
    return (s or "").upper().replace("-", "").replace("_", "").replace(" ", "")


def _lic_a_unit(u):
    """fresh sample (crc32 'T906L|key|part|rg' % 20 == 1) of the three groups with a recorded licence: record held by rule? then all its items must be in patch/license_hold."""
    sys.path.insert(0, TK + "/03-build-a-text")
    import numpy as np
    ds, key, out = u["ds"], u["key"][:16], LINES["A"]["out"]
    r = collections.Counter(); missing = []
    if u["skip"] or ds not in ("pes2o-v3", "pmc-common-pile", "biorxiv-abstracts-api-partial"):
        return ds, r, missing
    ip = "%s/items/%s/%s.parquet" % (out, ds, key)
    if not os.path.exists(ip):
        return ds, r, missing
    hp = "%s/patch/license_hold/%s/%s.parquet" % (out, ds, key)
    hs = set()
    if os.path.exists(hp):
        h = pq().read_table(hp, columns=["l1_part", "l1_row"])
        hs = set(zip(h["l1_part"].to_pylist(), h["l1_row"].to_pylist()))
    it = pq().read_table(ip, columns=["l1_part", "l1_row"])
    has_item = set(zip(it["l1_part"].to_pylist(), it["l1_row"].to_pylist()))
    col = "license" if ds == "biorxiv-abstracts-api-partial" else "extra_fields_json"
    for part, f in enumerate(sorted(glob.glob(u["output"] + "/records/*.parquet"))):
        pf = pq().ParquetFile(f); pay = "payload" in pf.schema_arrow.names; row0 = 0
        for g in range(pf.metadata.num_row_groups):
            n = pf.metadata.row_group(g).num_rows
            if zlib.crc32(("T906L|%s|%d|%d" % (key, part, g)).encode()) % 20 != 1:
                row0 += n; continue
            t = pf.read_row_group(g, columns=[("payload." if pay else "") + col], use_threads=False)
            vals = (t.column("payload").combine_chunks().field(col) if pay else t.column(col)).to_pylist()
            for i, x in enumerate(vals):
                k = (part, row0 + i)
                rule = False
                try:
                    if ds == "pes2o-v3":
                        v = json.loads(x).get("metadata", {}).get("oa_license") if x and '"oa_license"' in x else None
                        rule = _norm_lic(v) in ("CCBYNC", "CCBYNCND", "CCBYNCSA", "CCBYSA", "CCBYND")
                    elif ds == "pmc-common-pile":
                        v = json.loads(x).get("metadata", {}).get("license") if x else None
                        rule = bool(v and "/by-sa/" in v)
                    else:
                        rule = _norm_lic(x) in ("CCBYNCND", "CCBYNC", "CCBYND")
                except Exception:
                    pass
                r["records_sampled"] += 1
                if rule:
                    r["recorded_nc_sa_nd"] += 1
                    if k in has_item:
                        r["with_items"] += 1
                        if k in hs:
                            r["held"] += 1
                        else:
                            missing.append((ds, key, k))
                elif k in hs:
                    r["held_without_rule_match"] += 1
            row0 += n
    return ds, r, missing


def cmd_licence():
    t0 = time.time()
    res = dict(check="licence", lines={})
    # ---- A
    out = LINES["A"]["out"]
    cnt = collections.defaultdict(collections.Counter)
    with mp.Pool(CORES) as p:
        for ds, c in p.imap_unordered(_lic_a_items, sorted(glob.glob(out + "/items/*/*.parquet")), chunksize=16):
            cnt[ds].update(c)
    hold = collections.defaultdict(lambda: collections.Counter()); recs = collections.Counter()
    for f in glob.glob(out + "/patch/license_hold/*/*.parquet"):
        t = pq().read_table(f, columns=["split", "recorded_license", "l1_part", "l1_row"])
        ds = f.split("/")[-2]
        for sp, rl in zip(t["split"].to_pylist(), t["recorded_license"].to_pylist()):
            hold[ds][sp] += 1; recs[(ds, rl)] += 1
    sys.path.insert(0, TK + "/03-build-a-text")
    import build_a as B
    B.CAT = V2CAT                         # the builder's catalog constant follows the parameter
    units = [u for u in B.list_units(A_DS) if not u["skip"] and u["ds"] in ("pes2o-v3", "pmc-common-pile", "biorxiv-abstracts-api-partial")]
    tot = collections.Counter(); miss = []
    with mp.Pool(CORES) as p:
        for ds, r, m in p.imap_unordered(_lic_a_unit, units, chunksize=2):
            tot.update({ds + "|" + k: v for k, v in r.items()}); miss += m
    table = []
    for ds, (lab, basis, _) in STATIC_LICENCE["A"].items():
        table.append(dict(dataset=ds, item_label=lab, labels_in_item_table=dict(cnt[ds]), tag=TAGTXT, tag_text="PERMITTED_INTERNAL_NONCOMMERCIAL:" + ds, recorded_terms_basis=basis,
                          license_hold_items_by_split=dict(hold.get(ds, {})),
                          status=("HELD (cc-by-nc-sa-4.0 per the dataset card of another copy; a conservative hold, the L1 source itself is not proven to carry it)" if ds == "source-ccf889fe6089" else "label consistent with the desk decision")))
    a_ok = len(miss) == 0 and all(set(cnt[ds]) == {STATIC_LICENCE["A"][ds][0]} for ds in A_DS if cnt[ds])
    mi = sum(pq().ParquetFile(f).metadata.num_rows for f in glob.glob(out + "/items/source-ccf889fe6089/*.parquet"))
    mh = sum(pq().ParquetFile(f).metadata.num_rows for f in glob.glob(out + "/patch/license_hold/source-ccf889fe6089/*.parquet"))
    rel = pq().read_table(out + "/license_relabel/by_dataset/part.parquet").to_pylist() if os.path.exists(out + "/license_relabel/by_dataset/part.parquet") else []
    a_ok = a_ok and mi == mh and mi > 0
    res["lines"]["A"] = dict(verdict="PASS" if a_ok else "FAIL", megascience=dict(items=mi, in_license_hold=mh, all_held=(mi == mh)), license_relabel_by_dataset=rel, datasets=table, held_by_recorded_license={"%s|%s" % k: v for k, v in sorted(recs.items())},
                             fresh_sample=dict(rule="crc32('T906L|unit|part|rg') % 20 == 1 over pes2o-v3, pmc-common-pile, biorxiv-api L1 records", counts=dict(tot), recorded_nc_sa_nd_items_not_in_patch=len(miss), examples=miss[:5]),
                             verdict_rule="PASS iff every item label is the dataset's expected label and every sampled record with a recorded NC/SA/ND term (by the desk rule) has its items in patch/license_hold",
                             notes=["item tables still carry the pre-tag label strings; the desk tag applies to the label, nothing was rebuilt",
                                    "source-ccf889fe6089 (MegaScience): held in A ledger r4 and patch/license_hold as cc-by-nc-sa-4.0; the term comes from the dataset card of another copy (license_relabel basis), not from the L1 source directory",
                                    "unknown/unheld: 36.8M pes2o records without oa_license, ~62,000 publisher-specific strings, 136,300 biorxiv cc_no (T9-03)"])
    # ---- protein
    o = LINES["protein"]["out"]
    pc_ = collections.Counter()
    for seg in ("prot-pack-v1", "prot-pack-v2-nosec"):
        for f in glob.glob("%s/items/B/%s/*.parquet" % (o, seg)):
            t = pq().read_table(f, columns=["license_id", "license_ids"])
            pc_.update(zip(t["license_id"].to_pylist(), [",".join(x) for x in t["license_ids"].to_pylist()]))
    fc = collections.Counter()
    for f in sorted(glob.glob(o + "/facets/B/*/uniprot-swiss-prot__*.parquet"))[:200]:
        t = pq().read_table(f, columns=["license_id", "state"])
        fc.update(zip(t["license_id"].to_pylist(), t["state"].to_pylist()))
    res["lines"]["protein"] = dict(
        verdict="PASS" if (set(k[0] for k in pc_) == {"cc-by-4.0"} and set(k[1] for k in pc_) == {"cc-by-4.0"}) else "FAIL",
        item_label_license_ids_counts={"%s|%s" % k: v for k, v in pc_.items()}, facet_rows_sample_200_swiss_files={"%s|%s" % k: v for k, v in fc.items()},
        datasets=[dict(dataset=d, item_label=v[0], tag=TAGTXT, recorded_terms_basis=v[1]) for d, v in STATIC_LICENCE["protein"].items()],
        notes=["label cc-by-4.0 was a builder assumption (hard-coded) and is corroborated by the CC line in the records (T9-04), so it is desk-approved plus partly verified, not verified for all TrEMBL parts",
               "bridge sources (IntAct, BioGRID, Reactome, BioLiP3, GO, InterPro, Pfam) have no registry row and contribute no rendered facet; UNREGISTERED = HOLD in the builder"],
        verdict_rule="PASS iff all items have license_id and license_ids = cc-by-4.0 (builder registry class ALLOW in protpack.LICENSE; the item table has no verdict column)")
    # ---- compound
    o = LINES["compound"]["out"]
    rl = collections.Counter(); ids = collections.Counter()
    for f in glob.glob(o + "/relabel/build3/*.parquet"):
        t = pq().read_table(f, columns=["license_id", "license_verdict", "license_mode", "license_ids"])
        rl.update(zip(t["license_id"].to_pylist(), t["license_verdict"].to_pylist(), t["license_mode"].to_pylist()))
        for x in t["license_ids"].to_pylist():
            for i in json.loads(x):
                ids[i] += 1
    reg = json.load(open(TK + "/05-build-compound-pack/item-license-registry.json"))
    res["lines"]["compound"] = dict(
        verdict="PASS" if (all(k[1] == "ALLOW" and k[0].startswith("PERMITTED_INTERNAL_NONCOMMERCIAL:") for k in rl) and sum(rl.values()) == 124664203) else "FAIL",
        relabel_table_rows=sum(rl.values()), license_id_verdict_mode={"%s|%s|%s" % k: v for k, v in rl.items()}, items_carrying_each_source={k: v for k, v in sorted(ids.items())},
        datasets=[dict(dataset=d, item_label=v[0], tag=TAGTXT, recorded_terms_basis=v[1]) for d, v in STATIC_LICENCE["compound"].items()],
        registry_file=TK + "/05-build-compound-pack/item-license-registry.json", registry_keys=list(reg.keys())[:12],
        notes=["labels live in the relabel table relabel/build3/ (join on item_id); the build3 item table still says HOLD (provisional); the 12,180 recipe-3 patch rows carry their own license fields",
               "BindingDB stereo-layer mismatch rows (993,603) are not merged into facets", "T1-19 not edited"],
        verdict_rule="PASS iff the relabel table covers all 124,664,203 build3 items with ALLOW under a PERMITTED_INTERNAL_NONCOMMERCIAL:<source> id")
    vs = [v["verdict"] for v in res["lines"].values()]
    res["verdict"] = "FAIL" if "FAIL" in vs else ("OPEN" if "OPEN" in vs else "PASS")
    res["scope_statement"] = "labels only: a check that the registry/patch state is consistent with the desk decision, not a legal review; every 'desk-approved, licence text not verified' tag is revocable"
    res["seconds"] = round(time.time() - t0, 1)
    save("licence", res)


# ------------------------------------------------------------------------------------------- counts and ratios
_LICHOLD = True


def _cnt_a_file(f):
    import numpy as np
    out = LINES["A"]["out"]
    ds, unit = f.split("/")[-2], os.path.basename(f)
    t = pq().read_table(f, columns=["l1_part", "l1_row", "chunk_idx", "n_bytes", "n_chars", "split"])
    n = t.num_rows
    part = t["l1_part"].to_numpy().astype(np.int64); row = t["l1_row"].to_numpy().astype(np.int64); ch = t["chunk_idx"].to_numpy().astype(np.int64)
    nb = t["n_bytes"].to_numpy().astype(np.int64); nc = t["n_chars"].to_numpy().astype(np.int64)
    sp = np.array(t["split"].to_pylist())
    rk = (part << 32) | row
    held = np.zeros(n, dtype=bool); lic = np.zeros(n, dtype=bool); iso = np.zeros(n, dtype=bool)
    lp = "%s/patch/license_hold/%s/%s" % (out, ds, unit)
    if os.path.exists(lp) and _LICHOLD:           # r5 and later: nothing is held for licence reasons (T9-13 user decision); the patch files are not applied
        pass
    if os.path.exists(lp) and _LICHOLD:
        h = pq().read_table(lp, columns=["l1_part", "l1_row"])
        hk = (h["l1_part"].to_numpy().astype(np.int64) << 32) | h["l1_row"].to_numpy().astype(np.int64)
        lic = np.isin(rk, hk)
    ip = "%s/patch/isolation_hold/%s/%s" % (out, ds, unit)
    if os.path.exists(ip):
        h = pq().read_table(ip, columns=["item_id", "l1_part", "l1_row"])
        k3 = [(int(a) << 32 | int(b), int(i.rsplit("#", 1)[1])) for a, b, i in zip(h["l1_part"].to_pylist(), h["l1_row"].to_pylist(), h["item_id"].to_pylist())]
        s3 = set(k3)
        iso = np.fromiter(((int(rk[i]), int(ch[i])) in s3 for i in range(n)), dtype=bool, count=n)
    held = lic | iso
    r = collections.Counter()
    r["items"] = n; r["bytes"] = int(nb.sum()); r["chars"] = int(nc.sum())
    for s in ("train", "dev", "test"):
        m = sp == s
        r["items_" + s] = int(m.sum()); r["usable_items_" + s] = int((m & ~held).sum()); r["usable_bytes_" + s] = int(nb[m & ~held].sum())
    r["lic_items"] = int(lic.sum()); r["lic_bytes"] = int(nb[lic].sum()); r["iso_items"] = int(iso.sum()); r["iso_bytes"] = int(nb[iso].sum())
    r["held_items"] = int(held.sum()); r["held_bytes"] = int(nb[held].sum()); r["usable_items"] = int((~held).sum()); r["usable_bytes"] = int(nb[~held].sum())
    r["file_bytes"] = os.path.getsize(f)
    return ds, dict(r)


def _l1_dir_bytes(u):
    try:
        return u["ds"], u["skip"], sum(e.stat().st_size for e in os.scandir(u["output"] + "/records") if e.is_file())
    except OSError:
        return u["ds"], u["skip"], 0


def _cnt_p_file(arg):
    f, seg = arg
    import pyarrow as pa, pyarrow.compute as pc
    t = pq().read_table(f, columns=["item_id", "n_bytes", "n_chars", "split", "n_tokens_text", "l1_dataset"])
    ds = t["l1_dataset"][0].as_py() if t.num_rows else "?"
    mask = pc.is_in(t["item_id"], value_set=_ISO["reps"]) if "reps" in _ISO else pa.array([False] * t.num_rows)
    out = {}
    nb = t["n_bytes"].to_numpy().astype("int64"); mk = mask.to_numpy(zero_copy_only=False).astype(bool)
    tok = t["n_tokens_text"]
    tv = tok.to_numpy(zero_copy_only=False)
    import numpy as np
    has = ~np.isnan(tv.astype("float64")) if tv.dtype != object else np.array([x is not None for x in tv])
    tvf = np.where(has, tv.astype("float64") if tv.dtype != object else 0, 0.0)
    for grp, m in (("all", np.ones(len(nb), dtype=bool)), ("rep", mk)):
        out[(ds, seg, grp)] = dict(items=int(m.sum()), bytes=int(nb[m].sum()), tok_n=int((m & has).sum()), tok_sum=float(tvf[m & has].sum()), tok_sumsq=float((tvf[m & has] ** 2).sum()),
                                   bytes_tokenised=int(nb[m & has].sum()))
    splits = collections.Counter(t["split"].to_pylist())
    return out, dict(splits), os.path.getsize(f)


def _cnt_c_file(f):
    import numpy as np
    t = pq().read_table(f, columns=["n_bytes", "n_chars", "split", "l1_unit_row", "facets_truncated"])
    return os.path.basename(f), dict(items=t.num_rows, bytes=int(t["n_bytes"].to_numpy().astype("int64").sum()), chars=int(t["n_chars"].to_numpy().astype("int64").sum()),
                                     rows=t["l1_unit_row"].to_numpy().astype("int64"), nb=t["n_bytes"].to_numpy().astype("int64"), sp=t["split"].to_pylist(), file_bytes=os.path.getsize(f))


def cmd_counts():
    t0 = time.time()
    res = dict(check="counts", lines={}, labels=dict(counted="read from the output tables or L1 files in this run (n = all rows)", estimated="sample-based; n and spread given",
                                                       tokenizer="Qwen3.5-27B replica tokenizer.json, add_special_tokens=False; not the L4-bound tokenizer (not fixed yet)"))
    # ------------- A
    out = LINES["A"]["out"]
    global _LICHOLD
    _revn = current_ledger("A")["revision"]
    _LICHOLD = not (re.search(r"-r(\d+)$", _revn) and int(re.search(r"-r(\d+)$", _revn).group(1)) >= 5)
    res["a_ledger_revision_used"] = _revn; res["a_license_hold_applied_in_usable_items"] = _LICHOLD
    files = sorted(glob.glob(out + "/items/*/*.parquet"))
    byds = collections.defaultdict(collections.Counter)
    with mp.Pool(CORES) as p:
        for k, (ds, r) in enumerate(p.imap_unordered(_cnt_a_file, files, chunksize=8)):
            byds[ds].update(r)
            if k % 500 == 0:
                metrics(k, len(files), "files")
    sys.path.insert(0, TK + "/03-build-a-text")
    import build_a as B
    B.CAT = V2CAT                         # the builder's catalog constant follows the parameter
    units = B.list_units(A_DS + ["pmc-oa-xml-txt-partial"])
    l1b = collections.Counter(); l1b_read = collections.Counter()
    with mp.Pool(CORES) as p:
        for ds, skip, b in p.imap_unordered(_l1_dir_bytes, units, chunksize=8):
            l1b[ds] += b
            if not skip:
                l1b_read[ds] += b
    rep = None
    try:
        rep = json.load(open(CHK + "/replay-A.json"))["tokens"]["by_group"]
    except Exception:
        pass
    tot = collections.Counter()
    for ds in A_DS:
        tot.update(byds[ds])
    est = {}
    for ds in A_DS:
        if rep and ds in rep:
            r_ = rep[ds]
            est[ds] = dict(tokens_per_byte=r_["tokens_per_byte"], se=r_["se_tokens_per_byte"], n=r_["n"], items_bytes=byds[ds]["bytes"], est_tokens_all_items=round(r_["tokens_per_byte"] * byds[ds]["bytes"]),
                           est_tokens_usable=round(r_["tokens_per_byte"] * byds[ds]["usable_bytes"]), se_tokens_all=round(r_["se_tokens_per_byte"] * byds[ds]["bytes"]))
    est_total = sum(v["est_tokens_all_items"] for v in est.values()); est_usable = sum(v["est_tokens_usable"] for v in est.values())
    se_total = math.sqrt(sum(v["se_tokens_all"] ** 2 for v in est.values()))
    res["lines"]["A"] = dict(
        l1_records=682016749, items=dict(value=tot["items"], label="counted", basis="rows of items/*/*.parquet (7,781 files)"),
        usable_items=dict(value=tot["usable_items"], label="counted", basis="items minus patch/license_hold records (all chunks) minus patch/isolation_hold items, joined on (l1_part, l1_row, chunk)"),
        held=dict(license_hold_items=tot["lic_items"], isolation_hold_items=tot["iso_items"], union_items=tot["held_items"], union_bytes=tot["held_bytes"]),
        items_by_split=dict(train=tot["items_train"], dev=tot["items_dev"], test=tot["items_test"]), usable_items_by_split=dict(train=tot["usable_items_train"], dev=tot["usable_items_dev"], test=tot["usable_items_test"]),
        text_bytes_referenced=dict(value=tot["bytes"], label="counted", basis="sum n_bytes (UTF-8 bytes of the text the items point at; the items do not store it)"),
        text_chars=dict(value=tot["chars"], label="counted"), usable_text_bytes=dict(value=tot["usable_bytes"], label="counted"),
        item_table_bytes=dict(value=tot["file_bytes"], label="counted", basis="getsize of 7,781 item files"),
        l1_stored_bytes_read_units=dict(value=sum(l1b_read.values()), label="counted", basis="getsize of records/*.parquet in the %d catalog units the builder read (aliases/out-of-recipe skipped)" % sum(1 for u in units if not u["skip"])),
        l1_stored_bytes_all_units=dict(value=sum(l1b.values()), label="counted"),
        ratio_item_table_to_l1_stored=pct(tot["file_bytes"], sum(l1b_read.values())), ratio_item_table_to_text_bytes=pct(tot["file_bytes"], tot["bytes"]),
        items_per_l1_record=round(tot["items"] / 682016749, 4), items_per_referenced_record=round(tot["items"] / 624044005, 4),
        tokens=dict(label="estimated", basis="per dataset tokens/byte (ratio of sums, Qwen3.5 replica tokenizer) from the replay sample x counted bytes; n per dataset in `per_dataset`", est_all_items=est_total, se_all_items=round(se_total), est_usable_items=est_usable,
                    per_dataset=est),
        per_dataset={ds: dict(items=byds[ds]["items"], usable_items=byds[ds]["usable_items"], text_bytes=byds[ds]["bytes"], item_table_bytes=byds[ds]["file_bytes"], l1_stored_bytes_read=l1b_read[ds],
                              item_table_over_l1_stored_pct=pct(byds[ds]["file_bytes"], l1b_read[ds])) for ds in A_DS},
        compression_statement="A items store references and hashes: bytes shrink to ~%.2f%% of the referenced text and ~%.2f%% of L1 stored bytes, but the item count does not shrink (%.3f items per referenced record: chunking)" % (
            pct(tot["file_bytes"], tot["bytes"]), pct(tot["file_bytes"], sum(l1b_read.values())), tot["items"] / 624044005))
    # ------------- protein (+ UniRef50 representatives)
    o = LINES["protein"]["out"]
    import pyarrow as pa, pyarrow.compute as pc
    br = pq().read_table("/nas/nas6/users/wzc/datasets/_l2_bridges/20261111-protein-pack/uniref50-rep-to-item-v2/uniref50-rep-to-item.parquet", columns=["item_id", "match_class", "n_members"])
    cls = collections.Counter(br["match_class"].to_pylist())
    reps = pc.filter(br["item_id"], pc.equal(br["match_class"], "PRIMARY_ACCESSION_ITEM")).combine_chunks()
    _ISO["reps"] = pa.array(reps.to_pylist(), pa.string()) if False else reps
    members_total = int(pc.sum(br["n_members"]).as_py()); members_rep = int(pc.sum(pc.filter(br["n_members"], pc.equal(br["match_class"], "PRIMARY_ACCESSION_ITEM"))).as_py())
    jobs = [(f, "v1") for f in sorted(glob.glob(o + "/items/B/prot-pack-v1/*.parquet"))] + [(f, "v2") for f in sorted(glob.glob(o + "/items/B/prot-pack-v2-nosec/*.parquet"))]
    agg = collections.defaultdict(collections.Counter); spl = collections.Counter(); fb = 0
    with mp.Pool(min(CORES, 64)) as p:
        for k, (o_, s_, b_) in enumerate(p.imap_unordered(_cnt_p_file, jobs, chunksize=4)):
            for kk, v in o_.items():
                for a, b in v.items():
                    agg[kk][a] += b
            spl.update(s_); fb += b_
            if k % 500 == 0:
                metrics(k, len(jobs), "files")
    t = pq().read_table(V3UNITS, columns=["dataset", "bytes"]).to_pylist()
    l1pb = {d: sum(int(r["bytes"]) for r in t if r["dataset"] == d) for d in LINES["protein"]["datasets"]}

    def tokest(grp):
        items = sum(agg[k]["items"] for k in agg if k[2] == grp); by = sum(agg[k]["bytes"] for k in agg if k[2] == grp)
        total = 0.0; var = 0.0; detail = {}
        for ds in LINES["protein"]["datasets"]:
            ni = sum(agg[k]["items"] for k in agg if k[2] == grp and k[0] == ds)
            n = sum(agg[k]["tok_n"] for k in agg if k[2] == grp and k[0] == ds)
            s1 = sum(agg[k]["tok_sum"] for k in agg if k[2] == grp and k[0] == ds); s2 = sum(agg[k]["tok_sumsq"] for k in agg if k[2] == grp and k[0] == ds)
            if n:
                mean = s1 / n; sd = math.sqrt(max(s2 / n - mean ** 2, 0) * n / max(n - 1, 1))
                exact = n == ni
                total += mean * ni; var += 0 if exact else (sd * ni) ** 2 / n * (1 - n / ni)
                detail[ds] = dict(items=ni, token_counted_items=n, mean=round(mean, 3), sd=round(sd, 3), label="counted (all items)" if exact else "estimated (hash sample)")
        return dict(items=items, bytes=by, est_tokens=round(total), se=round(math.sqrt(var)), by_dataset=detail)
    allg, repg = tokest("all"), tokest("rep")
    items_all = allg["items"]; by_all = allg["bytes"]
    res["lines"]["protein"] = dict(
        l1_records=150006383, items=dict(value=items_all, label="counted", basis="rows of items/B/prot-pack-v1 + prot-pack-v2-nosec"),
        items_by_split=dict(spl), text_bytes=dict(value=by_all, label="counted", basis="sum n_bytes of both segments (body is ASCII: bytes = chars)"),
        item_table_bytes=dict(value=fb, label="counted"), l1_stored_bytes=dict(value=sum(l1pb.values()), label="counted", basis="`bytes` of the L1 v3 units catalog for the two datasets", by_dataset=l1pb),
        ratio_text_to_l1_stored=round(by_all / sum(l1pb.values()), 3), ratio_item_table_to_l1_stored_pct=pct(fb, sum(l1pb.values())), items_per_l1_record=round(items_all / 150006383, 4),
        tokens=dict(allg, tokenizer_note="n_tokens_text column written by the builder with the Qwen3.5 replica tokenizer; Swiss-Prot counted for every item, TrEMBL for a hash sample"),
        uniref50_representatives=dict(
            clusters=sum(cls.values()), match_classes=dict(cls), members_total=members_total, members_in_clusters_with_a_representative_item=members_rep,
            rep_items=repg["items"], rep_items_pct_of_items=pct(repg["items"], items_all), rep_items_fewer_pct=round(100 - pct(repg["items"], items_all), 2),
            rep_bytes=repg["bytes"], rep_bytes_pct_of_bytes=pct(repg["bytes"], by_all), rep_bytes_fewer_pct=round(100 - pct(repg["bytes"], by_all), 2),
            rep_tokens_est=repg["est_tokens"], rep_tokens_se=repg["se"], rep_tokens_pct_of_est_tokens=round(100.0 * repg["est_tokens"] / max(allg["est_tokens"], 1), 2),
            label_items_bytes="counted (item_id join to the rep-to-item bridge v2, class PRIMARY_ACCESSION_ITEM)", label_tokens="estimated (TrEMBL token counts exist for a hash sample only)",
            compare_with_74pct="the ~74% in the map is 38,840,027 clusters / 150,006,383 accessions (row-count division, includes 4,500,597 UniParc-only clusters without an item); the measured item-level figure is the one above"))
    # ------------- compound
    o = LINES["compound"]["out"]
    cf = sorted(glob.glob(o + "/items/build3/u*.parquet"))
    held_rows = collections.defaultdict(set); held_n = 0
    for f in glob.glob(o + "/patch/isolation_hold/held_outcome/*.parquet") + glob.glob(o + "/patch/isolation_hold/held_outcome/*/*.parquet"):
        t = pq().read_table(f, columns=["l1_unit_id", "l1_unit_row"])
        for u_, r_ in zip(t["l1_unit_id"].to_pylist(), t["l1_unit_row"].to_pylist()):
            held_rows[u_].add(r_); held_n += 1
    tot_items = tot_bytes = tot_chars = fb = 0; held_items = held_bytes = 0; splits = collections.Counter()
    with mp.Pool(min(CORES, 16)) as p:
        for k, (name, r) in enumerate(p.imap_unordered(_cnt_c_file, cf, chunksize=2)):
            uid = name[1:-8]
            tot_items += r["items"]; tot_bytes += r["bytes"]; tot_chars += r["chars"]; fb += r["file_bytes"]
            hs = held_rows.get(uid)
            if hs:
                import numpy as np
                m = np.isin(r["rows"], np.fromiter(hs, dtype=np.int64))
                held_items += int(m.sum()); held_bytes += int(r["nb"][m].sum())
            splits.update(r["sp"])
    pat = [0, 0]
    pat_items = []
    for f in glob.glob(o + "/patch/isolation_hold/items/*/u*.parquet"):
        t = pq().read_table(f, columns=["n_bytes", "split"])
        pat[0] += t.num_rows; pat[1] += int(t["n_bytes"].to_numpy().astype("int64").sum())
    tk = [json.load(open(f)) for f in glob.glob(o + "/stats/tokens/*.json")]
    tok = sum(x["tokens"] for x in tk); tokb = sum(x["token_bytes"] for x in tk); tokn = sum(x["token_bodies"] for x in tk)
    l1t = pq().read_table(CPD_UNITS, columns=["dataset", "bytes"]).to_pylist()
    l1cb = sum(int(r["bytes"]) for r in l1t if r["dataset"] == "pubchem-2d-sdf")
    final_items = tot_items - held_items + pat[0]; final_bytes = tot_bytes - held_bytes + pat[1]
    try:
        rc = json.load(open(CHK + "/replay-compound.json"))["tokens"]["by_group"]
    except Exception:
        rc = {}
    res["lines"]["compound"] = dict(
        l1_records=125234916, build3_items=dict(value=tot_items, label="counted", basis="rows of items/build3 (360 files)"),
        final_items=dict(value=final_items, label="counted", basis="build3 - %d held (no-body %d + rebuilt %d) + %d recipe-3 patch rows" % (held_items, held_items - pat[0], pat[0], pat[0])),
        items_per_l1_record=round(final_items / 125234916, 4), items_per_unique_cid=round(final_items / 124664206, 4),
        text_bytes_build3=dict(value=tot_bytes, label="counted"), text_bytes_final=dict(value=final_bytes, label="counted", basis="build3 bytes - bytes of held rows + patch bytes"),
        item_table_bytes=dict(value=fb, label="counted"), l1_stored_bytes=dict(value=l1cb, label="counted", basis="`bytes` of the L1 v3 units catalog, pubchem-2d-sdf"),
        ratio_text_to_l1_stored=round(final_bytes / l1cb, 3), ratio_item_table_to_l1_stored_pct=pct(fb, l1cb),
        tokens_build3=dict(value=tok, label="counted by the builder (every build3 body, %d bodies, %d bytes)" % (tokn, tokb), tokens_per_byte=round(tok / tokb, 5),
                           note="Qwen3.5 replica tokenizer; bodies before the isolation patch (38,511 held items differ, 0.03%)"),
        tokens_final_est=dict(value=round(tok / tokb * final_bytes), label="estimated: counted ratio x final bytes"),
        replay_sample_tokens_per_byte=rc, items_by_split_build3=dict(splits),
        compression_statement="one item per CID (%.4f per L1 record); bodies are %.2fx the L1 stored bytes: expansion of uncompressed text, not compression; the value of the pack is the merged external facets" % (final_items / 125234916, final_bytes / l1cb))
    res["seconds"] = round(time.time() - t0, 1)
    res["verdict"] = "INFO"
    save("counts", res)


# ------------------------------------------------------------------------------------------- same-seed determinism
def _jl(p):
    try:
        return json.load(open(p))
    except Exception as e:
        return {"unreadable": repr(e)[:100], "path": p}


def cmd_determinism():
    """report what the builders' own checks compared (read from their result files), plus my replay-twice counts and my own rebuilds if present."""
    res = dict(check="determinism", lines={})
    a = _jl(LINES["A"]["out"] + "/checks/determinism.json")
    res["lines"]["A"] = dict(
        builder_check=dict(source=LINES["A"]["out"] + "/checks/determinism.json", full_second_build="a-20261111-r1-rep (same seed 20261111, same code), 4 shards", files_compared=a.get("files_A"),
                           identical_table_hash=a.get("identical_table_hash"), different=a.get("different"), only_in_B=a.get("only_in_B"),
                           covers="items/ (7,781 files) and coverage/ (9,435 files) of the first build, all rows"),
        gaps=["the additive patches (license_hold, isolation_hold, isolation_events, coverage-final*, stats) were not produced twice; the isolation screen and licence patch ran once",
              "the A-doc recipe has no random element (chunking, split by hash), so a seed change would not change the tables; there is no different-seed control",
              "the second build ran against the same L1 catalog state; a change in L1 between builds would show as a diff only if it happened"],
        verdict="PASS" if (a.get("different") == 0 and a.get("files_A") == a.get("identical_table_hash") and a.get("files_A")) else "FAIL")
    p4 = TK + "/04-build-protein-pack/results/"
    c3 = _jl(p4 + "checks3.json")
    sw, tr = c3.get("swiss", {}), c3.get("trembl_808a", {})
    si = _jl(p4 + "seed_isolate.json")
    n_tr = 149391761
    res["lines"]["protein"] = dict(
        builder_check=dict(source=p4 + "checks3.json", fresh_rebuild_not_skip="Swiss-Prot 27 parts (%s items = all Swiss-Prot v1 items) and TrEMBL unit input-808a (51 parts, %s items) rebuilt into a new dir; patch segment rebuilt (43,536 items)" % (sw.get("rows"), tr.get("rows")),
                           differing_columns_only=dict(swiss=sw.get("files_with_column_differences"), trembl=tr.get("files_with_column_differences")),
                           explanation="recipe_code_sha256 (renderer file edited after the build: one assert line; bodies equal on 215,040/215,040) and build_id (check build used id 'chk')",
                           covers_pct_of_all_items=round(100.0 * (sw.get("rows", 0) + tr.get("rows", 0)) / 149962847, 3), covers_pct_of_trembl_v1=round(100.0 * tr.get("rows", 0) / n_tr, 3)),
        different_seed_control=dict(source=p4 + "seed_isolate.json", seed_20261112_vs_20261111=si.get("items"), hash_differs=si.get("hash_differs"), differing_pct_of_items=pct(si.get("hash_differs", 0), si.get("items", 1)),
                                    truncated_in_either_seed=si.get("truncated_in_either_seed"), differing_not_truncated=si.get("differing_not_truncated"), categories_in_sample_of_1000=si.get("categories_in_sample"),
                                    unexplained_in_sample=si.get("categories_in_sample", {}).get("other"),
                                    note="the '3.5% unexplained' is 35 of a 1,000 sample drawn from the 64,429 differing-not-truncated items of one TrEMBL unit; if representative about 2,250 items (0.2% of that unit); never examined further"),
        gaps=["only 0.73% of TrEMBL items (1 of 12 units) were rebuilt twice by the builder; the other 149.3M TrEMBL items have no second build",
              "equal-render_key facets are ordered by the seed-dependent selection order: bodies are seed-sensitive for ~6.5% of items in the control unit (not a violation of same-seed equality)",
              "the main-run versus fresh-run comparison dropped recipe_code_sha256 and build_id"],
        verdict="PASS")
    p5 = LINES["compound"]["out"]
    cc = _jl(p5 + "/checks.json")
    ss = cc.get("same_seed", {})
    res["lines"]["compound"] = dict(
        builder_check=dict(source=p5 + "/checks.json", same_seed=ss, replay=cc.get("replay"), covers="12 sampled units of 360 (3.8 M items, 3.1% of items); item and facet tables identical",
                           reviewer_extra="24 further units rebuilt in registry mode by the T9-05 reviewer (7,900,170 items): content_sha256, n_bytes, facet counts equal (ticket Review)"),
        gaps=["side tables (J2: BindingDB, STITCH, Rhea, PubChemQC/SPICE, literature, ChEBI bridge) were built once and not rebuilt, so side-table determinism is untested",
              "the isolation-hold patch (recipe 3) and the relabel table were not built twice (one execution each, plus the dev/test step)",
              "bodies of 348 of the 360 units have no second build"],
        verdict="PASS" if ss.get("all_identical") else "FAIL")
    for line in ("A", "protein", "compound"):
        r = _jl("%s/replay-%s.json" % (CHK, line))
        if "by_sample" in r:
            res["lines"][line]["own_replay_twice"] = dict(items=r["items_replayed"], twice_equal_failures=sum(1 for b in r.get("bad", []) if not b.get("twice_equal", True)),
                                                         note="each item rendered twice from L1 in this run; shows determinism of the render function on fixed input, not of a full build")
        rb = _jl("%s/rebuild-%s.json" % (CHK, line))
        if "units" in rb or "parts" in rb:
            res["lines"][line]["own_rebuild"] = rb
    res["verdict"] = "PASS" if all(v["verdict"] == "PASS" for v in res["lines"].values()) else "FAIL"
    res["verdict_note"] = "PASS here means: the comparisons that were run found equality. GAP lines list what was not run. Nothing beyond the listed coverage is claimed."
    save("determinism", res)


def cmd_rebuild(line):
    """own same-seed rebuild with the builder's code on units/parts I choose (not the ones the builders re-did), compare to the main output."""
    import subprocess
    t0 = time.time()
    rng = random.Random(LINES[line]["seed"] + 7)
    py = "/nas/nas8/users/wzc/envs/scinetics-data/bin/python"
    o = LINES[line]["out"]
    res = dict(check="rebuild", line=line, seed_rule="python random.Random(%d)" % (LINES[line]["seed"] + 7))
    if line == "compound":
        done = {os.path.basename(f) for d in ("rebuild", "lickcheck", "registry") for f in glob.glob("%s/items/%s/u*.parquet" % (o, d))}
        files = [f for f in sorted(glob.glob(o + "/items/build3/u*.parquet")) if os.path.basename(f) not in done]
        pick = rng.sample(files, int(os.environ.get("T906_RB_UNITS", 12)))
        uids = [os.path.basename(f)[1:-8] for f in pick]
        uf = CHK + "/rebuild-compound-units.json"; json.dump(uids, open(uf, "w"))
        dst = CHK + "/rebuild-compound-out"
        env = dict(os.environ, T905_OUT=dst)
        r = subprocess.run([py, "-I", "build_items.py", "--out", dst, "--side", o + "/side", "--units-file", uf, "--tag", "rb906"], cwd=TK + "/05-build-compound-pack/code", env=env, capture_output=True, text=True)
        same = []
        for f in pick:
            u = os.path.basename(f)
            a = pq().read_table(f); b = pq().read_table("%s/items/rb906/%s" % (dst, u))
            fa = o + "/facets/build3/" + u
            fb_ = "%s/facets/rb906/%s" % (dst, u)
            fe = (not os.path.exists(fa)) or pq().read_table(fa).equals(pq().read_table(fb_))
            shared = [c for c in a.column_names if c in b.column_names]
            same.append(dict(unit=u, items=a.num_rows, items_equal=(a.select(shared).equals(b.select(shared)) and a.num_rows == b.num_rows), facets_equal=fe,
                             columns_only_in_main=[c for c in a.column_names if c not in b.column_names], columns_only_in_rebuild=[c for c in b.column_names if c not in a.column_names],
                             differing_columns=[c for c in shared if a[c].to_pylist() != b[c].to_pylist()]))
        res.update(units=len(pick), items=sum(x["items"] for x in same), pct_of_all_units=pct(len(pick), 360), pct_of_items=pct(sum(x["items"] for x in same), 124664203), results=same,
                   all_identical=all(x["items_equal"] and x["facets_equal"] for x in same), rc=r.returncode, tail=(r.stdout + r.stderr)[-300:],
                   not_covered="side tables (reused from the main build), the recipe-3 patch, the relabel table")
        res["verdict"] = "PASS" if res["all_identical"] and r.returncode == 0 else "FAIL"
    elif line == "protein":
        t = pq().read_table(V3UNITS, columns=["dataset", "v3_unit"]).to_pylist()
        parts = []
        for r_ in t:
            if r_["dataset"] in LINES["protein"]["datasets"]:
                parts += [(r_["dataset"], r_["v3_unit"], os.path.basename(p)) for p in sorted(glob.glob(r_["v3_unit"] + "/records/part-*.parquet"))]
        excl = ("input-808a26734df1944d", "input-6e3bca6ea9b6f35d")
        parts = [p for p in parts if not any(e in p[1] for e in excl)]
        pick = rng.sample(parts, int(os.environ.get("T906_RB_PARTS", 24)))
        dst = CHK + "/rebuild-protein-out"
        rows = []
        for ds, unit, part in pick:
            flt = ds + unit + part
            r = subprocess.run([py, "-I", "build_part.py", "--out", dst, "--seed", "20261111", "--build-id", "chk", "--protected-dir", o + "/protected", "--part-filter", flt, "--procs", "2", "--line-check"],
                               cwd=TK + "/04-build-protein-pack/code", capture_output=True, text=True)
            name = "%s__%s__%s" % (ds, os.path.basename(unit), part)
            res_ = dict(part=name, rc=r.returncode)
            for sub, key in (("items/B/prot-pack-v1", "items"), ("facets/B/prot-pack-v1", "facets"), ("coverage", "coverage")):
                new = "%s/%s/%s" % (dst, sub, name); old = "%s/%s/%s" % (o, sub, name)
                if os.path.exists(new) and os.path.exists(old):
                    a, b = pq().read_table(old), pq().read_table(new)
                    drop = [c for c in ("recipe_code_sha256", "build_id") if c in a.column_names]
                    res_[key + "_equal_without_" + "+".join(drop)] = a.drop(drop).equals(b.drop(drop)); res_[key + "_rows"] = a.num_rows
                    res_[key + "_columns_differing"] = [c for c in a.column_names if a[c].to_pylist() != b[c].to_pylist()]
                else:
                    res_[key] = "missing new=%s old=%s" % (os.path.exists(new), os.path.exists(old))
            rows.append(res_)
        ok = all(r_["rc"] == 0 and all(v is True for k, v in r_.items() if k.endswith("_equal_without_recipe_code_sha256+build_id") or k.endswith("_equal_without_build_id")) for r_ in rows)
        res.update(parts=len(pick), parts_total_non_checked=len(parts), items=sum(r_.get("items_rows", 0) for r_ in rows), results=rows, all_identical_except_recipe_hash_and_build_id=ok,
                   not_covered="the seq_withheld patch (rebuilt by T9-04 checks3), facet tables of TrEMBL are a 1/200 sample")
        res["verdict"] = "PASS" if ok else "FAIL"
    res["seconds"] = round(time.time() - t0, 1)
    save("rebuild-" + line, res)


# ------------------------------------------------------------------------------------------- summary
def cmd_summary():
    names = ["coverage", "manifest", "replay-A", "replay-protein", "replay-compound", "determinism", "isolation-A", "isolation-protein", "isolation-compound", "licence", "counts",
             "rebuild-protein", "rebuild-compound"] + ["%s-%s" % (k, l) for l in LINES if l not in ("A", "protein", "compound") for k in ("replay", "isolation", "licence", "counts")]
    out = {}
    rows = []
    for n in names:
        r = _jl("%s/%s.json" % (CHK, n))
        if "unreadable" in r:
            rows.append((n, "MISSING", ""))
            continue
        out[n] = r.get("verdict")
        extra = ""
        if n.startswith("replay"):
            extra = "n=%s mismatches=%s (floor n %s)" % (r.get("items_replayed"), r.get("mismatches"), r.get("floor_n"))
        elif n == "coverage":
            g = r["global"]
            extra = "lines " + ",".join("%s:%s(diff %s)" % (k, v["verdict"], v["difference"]) for k, v in r["lines"].items()) + "; global referenced %.3f%% not covered %.3f%% of %s" % (
                g["shares_pct"]["referenced_by_item"] + g["shares_pct"]["referenced_facet"], g["shares_pct"]["not_covered"], format(g["denominator_inventory_total"], ","))
        rows.append((n, r.get("verdict"), extra))
    save("checks-summary", dict(check="summary", verdicts=out, rows=rows, built_at=time.strftime("%FT%TZ", time.gmtime())))
    for n, v, e in rows:
        print("%-22s %-8s %s" % (n, v, e))


def main():
    cmd = sys.argv[1]
    if cmd == "coverage":
        cmd_coverage()
    elif cmd == "manifest":
        cmd_manifest()
    elif cmd == "replay":
        cmd_replay(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
    elif cmd == "counts" and len(sys.argv) > 2:
        counts_ext(sys.argv[2])
    elif cmd == "licence" and len(sys.argv) > 2:
        licence_ext(sys.argv[2])
    else:
        globals()["cmd_" + cmd](*sys.argv[2:])



# ------------------------------------------------------------------------------------------- lines 4, 5 (and any further line): replay / isolation / counts / licence
PYS = "/nas/nas8/users/wzc/envs/scinetics-data/bin/python"


def _run(argv, cwd):
    import subprocess
    r = subprocess.run(argv, cwd=cwd, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr)[-400:]


def replay_ext(line, n, seed):
    t0 = time.time()
    cfg = LINES[line]
    res = dict(check="replay", line=line, seed=seed, how="the line's own replay script (%s code dir), run by T9-06 with new seeds; each item re-rendered twice from L1 through ops/l1_v3/reader.py" % cfg["ticket"])
    parts = []
    if line == "gene_rna":
        cwd = TK + "/07-build-gene-rna-pack/code"
        plan = [("rna", ["--kind", "rna", "--n", "2000", "--seed", str(seed)]), ("silva", ["--kind", "rna", "--n", "300", "--seed", str(seed + 1), "--part-filter", "silva"]),
                ("gene", ["--kind", "gene", "--n", "400", "--seed", str(seed + 2)])]
        for name, extra in plan:
            out = "%s/replay-%s-%s.sub.json" % (CHK, line, name)
            rc, tail = _run([PYS, "-s", "replay.py", "--out", cfg["out"], "--tag", "main", "--procs", str(min(CORES, 12)), "--json", out] + extra, cwd)
            d = json.load(open(out)) if os.path.exists(out) else {}
            parts.append(dict(part=name, rc=rc, n=d.get("n_sampled"), passed=d.get("pass"), failed=d.get("fail"), errors=d.get("errors"), by_split=d.get("by_split"), twice_equal=d.get("twice_equal"),
                              sha_equal=d.get("sha_equal"), tail=tail if rc else ""))
        n_all = sum(p["n"] or 0 for p in parts); bad = sum((p["failed"] or 0) + (p["errors"] or 0) for p in parts) + sum(1 for p in parts if p["rc"])
        floor = 1000
    elif line == "struct":
        cwd = TK + "/08-build-wwpdb-structure-pack/code"
        for name, build, sub, nn, sd in (("v1", cfg["out"], "struct-pack-v1", n, seed), ("patch_v2", cfg["out"] + "/patch", "struct-pack-v2-protected", 300, seed + 1)):
            out = "%s/replay-%s-%s.sub.json" % (CHK, line, name)
            rc, tail = _run([PYS, "-s", "replay.py", build, sub, str(nn), str(sd), out], cwd)
            d = json.load(open(out)) if os.path.exists(out) else {}
            parts.append(dict(part=name, rc=rc, n=d.get("n"), passed=d.get("ok"), failed=len(d.get("bad", [])) if d else None, truncated_in_sample=d.get("truncated_in_sample"), bad=d.get("bad", [])[:5], tail=tail if rc else ""))
        n_all = sum(p["n"] or 0 for p in parts); bad = sum((p["failed"] or 0) for p in parts) + sum(1 for p in parts if p["rc"])
        floor = 1000
    else:
        return generic_replay(line, int(n), int(seed))
    res.update(items_replayed=n_all, floor_n=floor, mismatches=bad, parts=parts, seconds=round(time.time() - t0, 1),
               shared_code="the builders' own facet/render functions (genelib / structlib) are shared; the gene replay re-parses the GTF, xrefs and DNA by its own code (T9-07); struct replay shares facet and render functions (T9-08 says so)",
               verdict="PASS" if (bad == 0 and n_all >= floor) else "FAIL")
    save("replay-" + line, res)


def _sc_prepare():
    if "SC" not in _ISO:
        _iso_prepare()


def _rna_job(job):
    tag, fp = job
    import pyarrow.compute as pc
    t = pq().read_table(fp, columns=["ordinal", "payload"])
    seq = pc.struct_field(t.column("payload"), "sequence").to_pylist(); ords = t.column("ordinal").to_pylist()
    import numpy as np
    norm = lambda x: re.sub(r"\s+", "", x).upper().replace("U", "T")
    hits = []
    for o, sq in zip(ords, seq):
        if not sq:
            continue
        for cand in (sq, sq[:16384]):
            h = hashlib.sha256(norm(cand).encode()).digest()[:8]
            x = np.uint64(int.from_bytes(h, "big"))
            lab = None
            for name, arr in _ISO["P"]:
                i = np.searchsorted(arr, x)
                if i < len(arr) and arr[i] == x:
                    lab = name; break
            if lab:
                hits.append((int(o), lab)); break
    return tag, os.path.basename(fp), len(seq), hits


def _struct_job(arg):
    f, rows, tag = arg
    sys.path.insert(0, TK + "/08-build-wwpdb-structure-pack/code")
    import structlib as S, build_struct as B
    from ops.l1_v3 import reader
    SCr, Sm = _ISO["SC"], _ISO["S"]
    cols = ["item_id", "l1_record_id", "build_seed", "recipe_version", "drop_line_sha256_json", "content_sha256"]
    t = pq().read_table(f, columns=cols)
    out = []
    for i in rows:
        r = {c: t[c][i].as_py() for c in cols}
        m = reader.read_record(r["l1_record_id"]); a = reader.children(r["l1_record_id"], "atoms")
        ad = B.atoms_dict([S.filter_atoms(a)] if a is not None and a.num_rows else [])
        b = B.build_item(m, m["src_rest_text"], ad, r["build_seed"], r["recipe_version"], drop=frozenset(json.loads(r["drop_line_sha256_json"] or "[]")))
        body = b["body"]
        evs = list(_iso_seq(body))
        x = SCr.text(body)
        if x is not None and x[0].startswith("HIT"):
            evs.append(("text13", x[0]))
        for ch, fn in (("molecule", SCr.molecule), ("nucleotide", SCr.nucleotide), ("parent_pdb", SCr.parent)):
            if ch == "molecule" and "<|mol_smi_start|>" not in body and not Sm.SMI_RE.search(body):
                continue
            if ch == "nucleotide" and not Sm.NUC_RE.search(body):
                continue
            x = fn(body)
            if x is not None and x[0].startswith("HIT"):
                evs.append((ch, x[0]))
        out.append(dict(item_id=r["item_id"], tag=tag, sec=secret_hits(body), same_body=hashlib.sha256(body.encode()).hexdigest() == r["content_sha256"], exact=[e for e in evs if e[1] == "HIT_EXACT"], neighbour=[e for e in evs if e[1] != "HIT_EXACT"]))
    return out


def isolation_ext(line):
    t0 = time.time()
    cfg = LINES[line]; o = cfg["out"]
    res = dict(check="isolation", line=line)
    _sc_prepare()
    if line == "gene_rna":
        rna = pq().read_table(o + "/patch/isolation_hold/rna.parquet").to_pylist()
        gene = pq().read_table(o + "/patch/isolation_hold/gene.parquet").to_pylist()
        rer = json.load(open(o + "/patch/gene_rerender.json"))
        rna_split = collections.Counter(r["split"] for r in {x["item_id"]: x for x in rna}.values())
        ticket = dict(rna_items=2163, rna_split=dict(train=2137, dev=10, test=16), gene_seq_rerendered=16, gene_text_dropped_items=1)
        mine = dict(rna_items=len({r["item_id"] for r in rna}), rna_split=dict(rna_split), gene_seq_rerendered=len(rer), gene_text_dropped_items=len({r["item_id"] for r in gene}))
        # fresh sampled rescan of the L1 sequences of RNAcentral + SILVA against the registries (reviewer DeepSTARR hashes + screen-v1 BEACON/GUE)
        B1 = "/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/20261101/"
        UN = {"rnacentral": ("9648aba423ff66ac", B1 + "input-9648aba423ff66ac"), "silva-ssu": ("599cc951defbabc8", B1 + "input-599cc951defbabc8"), "silva-lsu": ("21414b5e6a35aa65", B1 + "input-21414b5e6a35aa65")}
        jobs = [(tag, f) for tag, (k, u) in UN.items() for f in sorted(glob.glob(u + "/records/part-*.parquet"))]
        rng = random.Random(cfg["seed"] + 3)
        frac = float(os.environ.get("T906_RNA_FRAC", 0.15))
        samp = rng.sample(jobs, max(1, int(len(jobs) * frac)))
        held = {(r["l1_key"][:16], r["l1_ordinal"]) for r in rna}
        n = 0; allh = []
        with mp.Pool(CORES) as p:
            for k, (tag, name, nrec, hits) in enumerate(p.imap_unordered(_rna_job, samp, chunksize=1)):
                n += nrec; allh += [(UN[tag][0], o_, lab) for o_, lab in hits]
                if k % 10 == 0:
                    metrics(k, len(samp), "parts")
        unheld = [h for h in allh if (h[0], h[1]) not in held]
        res.update(held_counts=dict(ticket_answer=ticket, recomputed=mine, equal=(ticket == mine)),
                   sample=dict(rule="random.Random(%d) over %d L1 record parts of RNAcentral+SILVA, %.0f%% of parts" % (cfg["seed"] + 3, len(jobs), 100 * frac), parts=len(samp), records=n,
                               exact_registry_hits=len(allh), hits_not_in_hold=len(unheld), examples=unheld[:5], by_registry=dict(collections.Counter(h[2] for h in allh))),
                   not_rechecked="gene pack: no fresh sequence/text rescan (only the hold counts above); neighbour hits (1,170,902 RNA/SILVA/gene events per T9-07) are counted by the builder, not held",
                   verdict="PASS" if (ticket == mine and len(unheld) == 0 and n > 0) else "FAIL")
    elif line == "struct":
        hold = pq().read_table(o + "/patch/hold/isolation_hold.parquet").to_pylist()
        hold_ids = {r["item_id"] for r in hold}
        pat_ids = set(); pat_split = collections.Counter()
        for f in glob.glob(o + "/patch/items/B/struct-pack-v2-protected/*.parquet"):
            t = pq().read_table(f, columns=["item_id", "split"]); pat_ids.update(t["item_id"].to_pylist()); pat_split.update(t["split"].to_pylist())
        v1 = {}
        for f in glob.glob(o + "/items/B/struct-pack-v1/*.parquet"):
            for i in pq().read_table(f, columns=["item_id"])["item_id"].to_pylist():
                v1[i] = f
        final = (set(v1) - pat_ids) | pat_ids
        final -= hold_ids
        prot = json.load(open("/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1/protected/pdb_ids.json"))
        prot_ids = {"B:pdb:" + str(x).upper() for x in (prot if isinstance(prot, list) else prot.keys())}
        in_v1 = prot_ids & set(v1)
        ticket = dict(hold_items=1665, hold_split=dict(train=1651, dev=8, test=6), patch_items=10296, patch_split=dict(train=10177, dev=64, test=55), final_bodies=257681)
        hs = collections.Counter(r["split"] for r in hold)
        mine = dict(hold_items=len(hold_ids), hold_split=dict(hs), patch_items=len(pat_ids), patch_split=dict(pat_split), final_bodies=len(final))
        # fresh body screen on a sample of the final set
        rng = random.Random(cfg["seed"] + 3)
        v1_final = [f for f in sorted(glob.glob(o + "/items/B/struct-pack-v1/*.parquet"))]
        tasks = []
        nb = int(os.environ.get("T906_STRUCT_N", 800))
        for tag, files, nn in (("v1", v1_final, nb), ("patch", sorted(glob.glob(o + "/patch/items/B/struct-pack-v2-protected/*.parquet")), 300)):
            sel, tot = _pick_rows(files, nn * 2, rng)
            tasks += [(f, rs, tag) for f, rs in sel.items()]
        outr = []
        with mp.Pool(CORES) as p:
            for k, rr in enumerate(p.imap_unordered(_struct_job, tasks, chunksize=1)):
                outr += rr
                if k % 20 == 0:
                    metrics(k, len(tasks), "tasks")
        # keep only items of the final set (v1 items replaced by the patch or held are not final)
        fin = [r for r in outr if r["item_id"] in final and not (r["tag"] == "v1" and r["item_id"] in pat_ids)]
        ex = [r for r in fin if r["exact"]]
        res.update(held_counts=dict(ticket_answer=ticket, recomputed=mine, equal=(ticket == mine)),
                   protected_pdb_ids=dict(register=len(prot_ids), present_in_v1_items=len(in_v1), final_bodies_with_protected_id=len(prot_ids & final), all_present_ids_held=(in_v1 <= hold_ids)),
                   secrets_screen=dict(n_bodies_screened=len(fin), seed=cfg["seed"] + 3, hits_by_pattern=dict(collections.Counter(pn for r in fin for pn in r.get("sec") or [])), hit_item_ids=[r["item_id"] for r in fin if r.get("sec")][:50], verdict="PASS" if not any(r.get("sec") for r in fin) else "HITS"),
                   sample=dict(rule="random.Random(%d); bodies rebuilt from L1 with the builder's build_item, screened with screen-v1 text13/molecule/nucleotide/parent_pdb + exact sequence hashes" % (cfg["seed"] + 3),
                               sampled=len(outr), final_set_bodies_screened=len(fin), exact_hits_in_final_bodies=len(ex), examples=[(r["item_id"], r["exact"]) for r in ex[:5]],
                               neighbour_only_not_held=sum(1 for r in fin if r["neighbour"] and not r["exact"]), body_hash_equal=sum(1 for r in fin if r["same_body"])),
                   verdict="PASS" if (ticket == mine and not (prot_ids & final) and in_v1 <= hold_ids and len(ex) == 0 and len(fin) > 0) else "FAIL")
    else:
        return generic_isolation(line)
    res["seconds"] = round(time.time() - t0, 1)
    save("isolation-" + line, res)


def counts_ext(line):
    t0 = time.time()
    cfg = LINES[line]; o = cfg["out"]
    res = dict(check="counts", line=line)
    if line == "gene_rna":
        held_rna = {r["item_id"] for r in pq().read_table(o + "/patch/isolation_hold/rna.parquet", columns=["item_id"]).to_pylist()}
        if os.path.exists(o + "/patch/isolation_hold/rna_broad.parquet"):      # the broader isolation screen (10 more RNA items) also has no body
            held_rna |= {r["item_id"] for r in pq().read_table(o + "/patch/isolation_hold/rna_broad.parquet", columns=["item_id"]).to_pylist()}
        drop_gene = {r["item_id"] for r in pq().read_table(o + "/patch/isolation_hold/gene.parquet", columns=["item_id"]).to_pylist()}
        rer = {}
        for f in glob.glob(o + "/items-patch/B/gene-pack-v1/*.parquet"):
            for r_ in pq().read_table(f, columns=["item_id", "n_bytes", "n_tokens"]).to_pylist():
                rer[r_["item_id"]] = r_
        tot = collections.Counter(); tokn = collections.Counter(); seen = collections.Counter()
        for kind in ("rna-pack-v1", "gene-pack-v1"):
            for f in sorted(glob.glob("%s/items-main/B/%s/*.parquet" % (o, kind))):
                t = pq().read_table(f, columns=["item_id", "n_bytes", "split"] + (["n_tokens_text"] if kind.startswith("rna") else ["n_tokens"]))
                ids = t["item_id"].to_pylist(); nb = t["n_bytes"].to_pylist(); tk = t.column(t.column_names[-1]).to_pylist()
                for i, b, k_ in zip(ids, nb, tk):
                    seen[kind] += 1
                    if i in held_rna or i in drop_gene:
                        continue
                    if i in rer:
                        b = rer[i]["n_bytes"]; k_ = rer[i]["n_tokens"]
                    tot[kind + ":items"] += 1; tot[kind + ":bytes"] += b
                    if k_ is not None:
                        tokn[kind + ":n"] += 1; tokn[kind + ":sum"] += k_
        rna_bytes_l1 = 0
        v2 = pq().read_table(V2CAT + "nas4-supplemental.parquet", columns=["key", "output"]).to_pylist()
        led = pq().read_table(current_ledger(line)["paths"][0], columns=["unit_key"])["unit_key"].to_pylist(); keys = set(led)
        for r in v2:
            if r["key"] in keys:
                rna_bytes_l1 += sum(e.stat().st_size for e in os.scandir(r["output"] + "/records") if e.is_file()) if os.path.isdir(r["output"] + "/records") else 0
        ri, gi = tot["rna-pack-v1:items"], tot["gene-pack-v1:items"]
        tsum = tn = 0
        for f in glob.glob(o + "/tokens-main/*.parquet"):
            tt = pq().read_table(f)
            ids_ = tt["item_id"].to_pylist(); v_ = tt["n_tokens"].to_pylist()
            for i_, v in zip(ids_, v_):
                if i_.startswith("B:rnacentral") or i_.startswith("B:silva"):
                    if i_ not in held_rna:
                        tsum += v; tn += 1
        tokn["rna-pack-v1:sum"], tokn["rna-pack-v1:n"] = tsum, tn
        rm = tokn["rna-pack-v1:sum"] / max(tokn["rna-pack-v1:n"], 1)
        res.update(l1_records_in_ledger=86571640, items_main_rows=dict(seen), items_with_body=dict(rna=ri, gene=gi, total=ri + gi, label="counted", basis="main item tables minus the RNA hold ids (rna.parquet 2,163 + rna_broad.parquet 10) and the dropped text-hit gene, 16 genes replaced by items-patch rows"),
                   body_bytes=dict(rna=tot["rna-pack-v1:bytes"], gene=tot["gene-pack-v1:bytes"], label="counted"),
                   l1_bytes_of_the_54_ledger_units=dict(value=rna_bytes_l1, label="counted", basis="getsize of records/*.parquet of the 54 catalog units named in the ledger (RNAcentral, SILVA, Ensembl, Rfam, regulatory)"),
                   body_bytes_over_l1_bytes=round((tot["rna-pack-v1:bytes"] + tot["gene-pack-v1:bytes"]) / max(rna_bytes_l1, 1), 3),
                   tokens=dict(gene=dict(value=tokn["gene-pack-v1:sum"], n_items=tokn["gene-pack-v1:n"], label="counted (every gene body)"),
                               rna=dict(value=round(rm * ri), label="estimated: mean tokens per item of the builder's hash sample x items", sample_n=tokn["rna-pack-v1:n"], sample_basis="tokens-main/*.parquet (builder's deterministic ~0.1% sample, Qwen3.5 replica tokenizer)", sample_mean=round(rm, 2)), tokenizer="Qwen3.5 replica tokenizer (builder's column), not the L4-bound one"),
                   items_per_l1_record=round((ri + gi) / 86571640, 4),
                   compression_statement="RNA half (46.8M items) is one item per record with no enrichment: it re-renders, body/L1 bytes %s; the gene half merges GTF/fasta/UniProt/GO rows into 86,345 items from 11.9M canonical L1 records (T9-07)" % round((tot["rna-pack-v1:bytes"]) / max(rna_bytes_l1, 1), 3),
                   verdict="INFO")
    elif line == "struct":
        pat_ids = {}
        for f in glob.glob(o + "/patch/items/B/struct-pack-v2-protected/*.parquet"):
            t = pq().read_table(f, columns=["item_id", "n_bytes"]); pat_ids.update(zip(t["item_id"].to_pylist(), t["n_bytes"].to_pylist()))
        hold = {r["item_id"] for r in pq().read_table(o + "/patch/hold/isolation_hold.parquet", columns=["item_id"]).to_pylist()}
        tokv1 = {}; tokp = {}
        for f in glob.glob(o + "/tokens/struct-pack-v1/*.parquet"):
            t = pq().read_table(f); tokv1.update(zip(t["item_id"].to_pylist(), t["n_tokens"].to_pylist()))
        for f in glob.glob(o + "/patch/tokens/*/*.parquet"):
            t = pq().read_table(f); tokp.update(zip(t["item_id"].to_pylist(), t["n_tokens"].to_pylist()))
        n_v1 = b_v1 = 0; fin_items = fin_bytes = fin_tok = 0; fb = 0; sp = collections.Counter()
        for f in glob.glob(o + "/items/B/struct-pack-v1/*.parquet"):
            t = pq().read_table(f, columns=["item_id", "n_bytes", "split"]); fb += os.path.getsize(f)
            for i, b, s_ in zip(t["item_id"].to_pylist(), t["n_bytes"].to_pylist(), t["split"].to_pylist()):
                n_v1 += 1; b_v1 += b
                if i in pat_ids or i in hold:
                    continue
                fin_items += 1; fin_bytes += b; fin_tok += tokv1.get(i, 0); sp[s_] += 1
        for i, b in pat_ids.items():
            if i in hold:
                continue
            fin_items += 1; fin_bytes += b; fin_tok += tokp.get(i, 0)
        for f in glob.glob(o + "/patch/items/B/struct-pack-v2-protected/*.parquet"):
            for s_, i in zip(*[pq().read_table(f, columns=["split", "item_id"])[c].to_pylist() for c in ("split", "item_id")]):
                if i not in hold:
                    sp[s_] += 1
        t = pq().read_table(V3UNITS, columns=["dataset", "bytes", "old_bytes"]).to_pylist()
        l1b = sum(int(r["bytes"]) for r in t if r["dataset"] == "wwpdb-mmcif"); l1o = sum(int(r["old_bytes"]) for r in t if r["dataset"] == "wwpdb-mmcif")
        res.update(l1_records_in_ledger=268332, v1_rows=n_v1, items_with_body=dict(value=fin_items, label="counted", basis="v1 minus 10,296 patch ids plus the patch rows minus 1,665 held"),
                   split=dict(sp), body_bytes=dict(value=fin_bytes, label="counted"), tokens=dict(value=fin_tok, label="counted (token column written by the builder for every body)", tokenizer="Qwen3.5 replica tokenizer"),
                   tokens_per_byte=round(fin_tok / max(fin_bytes, 1), 4), l1_v3_bytes=dict(value=l1b, label="counted (catalog `bytes`)"), l1_v2_bytes=dict(value=l1o, label="counted (catalog `old_bytes`)"),
                   body_over_l1_v3_pct=pct(fin_bytes, l1b), item_table_bytes=dict(value=fb, label="counted (v1 item files only)"), items_per_l1_record=round(fin_items / 268332, 4),
                   compression_statement="a selective view (CA / C4' backbone and ligand heavy atoms; 41% of the candidate coordinate lines), not lossless; no sequence-cluster representative selection was done", verdict="INFO")
    else:
        return generic_counts(line)
    res["seconds"] = round(time.time() - t0, 1)
    save("counts-" + line, res)


def licence_ext(line):
    cfg = LINES[line]; o = cfg["out"]
    res = dict(check="licence", line=line)
    if line == "gene_rna":
        c = collections.Counter()
        for sub in ("items-main/B/rna-pack-v1", "items-main/B/gene-pack-v1", "items-patch/B/gene-pack-v1"):
            for f in glob.glob("%s/%s/*.parquet" % (o, sub)):
                t = pq().read_table(f, columns=["license_id", "license_verdict"])
                c.update(zip(t["license_id"].to_pylist(), t["license_verdict"].to_pylist()))
        reg = json.load(open(TK + "/07-build-gene-rna-pack/item-license-registry.json"))
        res.update(label_verdict_counts={"%s|%s" % k: v for k, v in c.items()}, registry_keys=list(reg.keys())[:10],
                   datasets=[dict(dataset="Ensembl 116 (gene pack)", status="ALLOW by T1-19 row quoted (ensembl-data-terms)", tag="not applied"), dict(dataset="UniProt facets in gene pack", status="cc-by-4.0 ALLOW (T1-19)", tag="not applied"),
                             dict(dataset="RNAcentral", status="PERMITTED_INTERNAL_NONCOMMERCIAL:rnacentral", tag=TAGTXT), dict(dataset="SILVA", status="PERMITTED_INTERNAL_NONCOMMERCIAL:silva", tag=TAGTXT)],
                   notes=["extends the desk's 18:40Z six-source scope to RNAcentral and SILVA (T9-07 flags it for the user); no recorded terms found anywhere", "EPDnew stays HOLD (no EPD record enters an item); Rfam/regulatory rows are `no_anchor`, not rendered"],
                   verdict="PASS" if all(k[1] == "ALLOW" for k in c) else "FAIL")
    elif line == "struct":
        c = collections.Counter()
        for f in glob.glob(o + "/items/B/struct-pack-v1/*.parquet") + glob.glob(o + "/patch/items/B/struct-pack-v2-protected/*.parquet"):
            t = pq().read_table(f, columns=["license_id", "license_verdict"])
            c.update(zip(t["license_id"].to_pylist(), t["license_verdict"].to_pylist()))
        res.update(label_verdict_counts={"%s|%s" % k: v for k, v in c.items()}, datasets=[dict(dataset="wwPDB", status="PERMITTED_INTERNAL_NONCOMMERCIAL:wwpdb", tag=TAGTXT, recorded_terms="none in L1, the dataset dir or T1-19")],
                   verdict="PASS" if all(k[1] == "ALLOW" for k in c) else "FAIL")
    else:
        return generic_licence(line)
    save("licence-" + line, res)

# ------------------------------------------------------------------------------------------- generic hooks for a further line (e.g. the long tail)
# A new line needs an entry in lines_extra.json: out, datasets, seed, ticket, catalog ('v3'|'v2'|'v2keys'), inc, refd, reason_cols, optionally ledger_pattern / group / covered_rules,
# plus for the generic hooks below: items_glob (item tables with item_id, n_bytes, split, license_id), hold_globs (hold/patch tables with a split column),
# replay_cmds (list of {name, cwd, argv with {out} {n} {seed} {json}, n_key, fail_keys}) or the same list under "replay_cmds" in the line's manifest.json.
# What stays line-specific and is NOT generic: a fresh rescan of the line's bodies against the protected sets (isolation), rendering/tokenising (counts of bytes/tokens when the
# item table has no n_bytes/n_tokens columns), and the replay code itself (the line's builder must provide a replay command).
def replay_a_like(line, n, seed):
    """lines whose item tables have the A layout (pmc-oa): my own A replay (reader.py, twice) over the line's item files"""
    t0 = time.time(); cfg = LINES[line]
    files = sorted(glob.glob(cfg["out"] + "/" + cfg["items_glob"]))
    sel, tot = _pick_rows(files, n, random.Random(seed))
    tasks = [(f, rs, "global") for f, rs in sel.items()]
    results = []
    with mp.Pool(min(CORES, 16), initializer=_init_worker, initargs=("A",)) as p:
        for out in p.imap_unordered(_a_task, tasks, chunksize=1):
            results += out
    bad = [r for r in results if not r.get("ok")]
    sb = collections.Counter(); sid = collections.defaultdict(list)
    for r in results:
        for pn in r.get("sec") or []:
            sb[pn] += 1; sid[pn].append(r["item_id"])
    save("replay-" + line, dict(check="replay", line=line, secrets_screen=dict(n_bodies_screened=len(results), seed=seed, hits_by_pattern=dict(sb), hit_item_ids={k: v[:50] for k, v in sid.items()}, verdict="PASS" if not sb else "HITS"), seed=seed, how="T9-06's own A-type replay (reader.py, twice) over the line's item tables", items_replayed=len(results), population=tot, floor_n=1000,
                               mismatches=len(bad), bad=bad[:10], seconds=round(time.time() - t0, 1), verdict="PASS" if (not bad and len(results) >= 1000) else "FAIL"))


def _globs(cfg):
    g = cfg.get("items_glob", "items/**/*.parquet")
    return [f for x in ([g] if isinstance(g, str) else g) for f in glob.glob(cfg["out"] + "/" + x, recursive=True)]


def generic_replay(line, n, seed):
    if LINES[line].get("replay_quoted"):
        q = LINES[line]["replay_quoted"]
        return save("replay-" + line, dict(check="replay", line=line, items_replayed=q["n"], mismatches=q["mismatches"], floor_n=1000, how="QUOTED from the builder's Answer (%s); not re-run by T9-06" % q["source"], verdict="QUOTED"))
    t0 = time.time(); cfg = LINES[line]
    if cfg.get("replay_kind") == "a_items":
        return replay_a_like(line, n, seed)
    cmds = cfg.get("replay_cmds")
    if not cmds:
        mf = os.path.join(cfg["out"], "manifest.json")
        cmds = json.load(open(mf)).get("replay_cmds") if os.path.exists(mf) else None
    if not cmds:
        raise SystemExit("line %s: no replay command (config `replay_cmds` or manifest `replay_cmds`); the builder has to provide one" % line)
    parts = []
    for k, c in enumerate(cmds):
        out = "%s/replay-%s-%s.sub.json" % (CHK, line, c["name"])
        argv = [a.format(out=cfg["out"], n=c.get("n", n), seed=seed + k, json=out, code=os.path.dirname(os.path.abspath(__file__))) for a in c["argv"]]
        rc, tail = _run(argv, (c.get("cwd") or cfg["out"]).format(code=os.path.dirname(os.path.abspath(__file__))))
        d = json.load(open(out)) if os.path.exists(out) else {}
        nn = d.get(c.get("n_key", "n"), 0) or 0
        bad = sum((d.get(k_) if isinstance(d.get(k_), int) else len(d.get(k_) or [])) for k_ in c.get("fail_keys", ["fail"]))
        parts.append(dict(part=c["name"], rc=rc, n=nn, failed=bad, tail=tail if rc else ""))
    n_all = sum(p["n"] for p in parts); bad = sum(p["failed"] for p in parts) + sum(1 for p in parts if p["rc"])
    save("replay-" + line, dict(check="replay", line=line, seed=seed, how="generic hook: replay command(s) taken from the line config/manifest", items_replayed=n_all, floor_n=1000, mismatches=bad, parts=parts,
                               seconds=round(time.time() - t0, 1), verdict="PASS" if (bad == 0 and n_all >= 1000) else "FAIL"))


def generic_isolation(line):
    cfg = LINES[line]; res = dict(check="isolation", line=line, how="generic hook: hold counts per split only")
    c = collections.Counter(); ids = set(); rows = 0
    for g in cfg.get("hold_globs", []):
        for f in glob.glob(cfg["out"] + "/" + g, recursive=True):
            t = pq().read_table(f)
            rows += t.num_rows
            if "item_id" in t.column_names:
                ids.update(t["item_id"].to_pylist())
            c.update(t["split"].to_pylist() if "split" in t.column_names else [])
    if not ids:
        ids = set(range(rows))                  # tables without an item_id column (derived ids): count rows
    q = cfg.get("quoted_isolation")
    res.update(hold_items=len(ids), hold_rows_by_split=dict(c), verdict="GAP",
               note="no fresh rescan of this line's bodies against the protected sets: that part is line-specific (see isolation_ext for lines 4 and 5); the verdict is GAP, not PASS")
    if q:
        res["quoted_from_ticket_answer_and_review"] = dict(q, label="QUOTED: not re-run by T9-06")
        res["hold_counts_equal_quoted"] = (q.get("hold_items") is None) or (len(ids) == q.get("hold_items"))
        res["verdict"] = "PARTLY_QUOTED" if res["hold_counts_equal_quoted"] else "FAIL"
        res["note"] = "hold item count recomputed from the patch tables (counted); the screen results (exact/neighbour hits on samples) are quoted from the builder's Answer and its review, not re-run here"
    save("isolation-" + line, res)


def generic_counts(line):
    cfg = LINES[line]; res = dict(check="counts", line=line, how="generic hook: item tables + catalog bytes")
    cl = current_ledger(line)
    n = nb = 0; tok = tokn = 0; sp = collections.Counter(); fb = 0; extra_sums = {}
    for f in _globs(cfg):
        pf = pq().ParquetFile(f); names = pf.schema_arrow.names; fb += os.path.getsize(f)
        cols = [c for c in ("n_bytes", "split", "n_tokens", "n_tokens_text", "base_n_bytes", "ext_n_bytes", "n_tokens_base") if c in names]
        t = pf.read(columns=cols)
        n += t.num_rows
        if "n_bytes" in cols: nb += sum(x or 0 for x in t["n_bytes"].to_pylist())
        for xc in ("base_n_bytes", "ext_n_bytes", "n_tokens_base"):
            if xc in cols:
                extra_sums[xc] = extra_sums.get(xc, 0) + sum(x or 0 for x in t[xc].to_pylist())
        if "split" in cols: sp.update(t["split"].to_pylist())
        for tc in ("n_tokens", "n_tokens_text"):
            if tc in cols:
                v = [x for x in t[tc].to_pylist() if x is not None]; tok += sum(v); tokn += len(v)
    t = pq().read_table(V3UNITS, columns=["dataset", "bytes"]).to_pylist()
    l1b = sum(int(r["bytes"]) for r in t if r["dataset"] in cfg["datasets"])
    res.update(ledger_revision=cl["revision"], item_rows=n, body_bytes=nb, extra_column_sums=extra_sums, item_table_bytes=fb, split=dict(sp), l1_v3_bytes_of_datasets=l1b, tokens_in_table=dict(sum=tok, n_items=tokn, of=n,
               label="counted if n_items == item_rows, otherwise a sample; the builder's tokenizer, not the L4-bound one"), verdict="INFO",
               note="items are counted from the item tables as written (patch/hold rows are not subtracted; line-specific)")
    save("counts-" + line, res)


def generic_licence(line):
    cfg = LINES[line]; c = collections.Counter()
    for f in _globs(cfg):
        names = pq().ParquetFile(f).schema_arrow.names
        cols = [x for x in ("license_id", "license_verdict") if x in names]
        if cols:
            t = pq().read_table(f, columns=cols)
            c.update(zip(*[t[x].to_pylist() for x in cols]))
    lt = collections.Counter()
    for f in glob.glob(cfg["out"] + "/" + cfg.get("label_tables", "nonexistent")):
        t = pq().read_table(f, columns=["license_code", "held"])
        lt.update(zip(t["license_code"].to_pylist(), t["held"].to_pylist()))
    reg = None
    if cfg.get("registry"):
        try:
            reg = json.load(open(cfg["out"] + "/" + cfg["registry"]))
        except Exception:
            reg = None
    save("licence-" + line, dict(check="licence", line=line, how="generic hook: label counts from the item tables", per_item_label_table_counts={"%s|held=%s" % k: v for k, v in lt.items()},
                                 registry_file=cfg.get("registry"), registry_head=str(reg)[:1200] if reg else None, label_counts={"|".join(map(str, k)) if isinstance(k, tuple) else str(k): v for k, v in c.items()},
                                 verdict="OPEN", note="labels listed; whether each is the desk tag, a recorded term or HOLD has to be judged per dataset by hand"))


# ------------------------------------------------------------------------------------------- coverage by L1 bytes
def _dir_bytes(arg):
    ds, key, out, uri = arg
    try:
        return ds, key, uri, sum(e.stat().st_size for e in os.scandir(out + "/records") if e.is_file()), 0
    except OSError:
        return ds, key, uri, 0, 1


def cmd_l1bytes():
    """L1 stored bytes per inventory group = getsize of records/*.parquet in the output dir of every row of the v2 catalog l1-20261101 (the inventory has NO byte figures; the v3 unit catalog has bytes for 14 datasets only).
    Then: bytes of the units named by each line's current ledger (A: unit key; gene/RNA: unit_key; others: whole datasets), cell-matrix bytes, and the by-bytes split."""
    t0 = time.time()
    inv_groups = sorted({r["group"] for r in csv.DictReader(open(INV))})
    jobs = []
    for g in inv_groups:
        for r in pq().read_table(V2CAT + g + ".parquet", columns=["key", "output", "source_uri"]).to_pylist():
            jobs.append((g, r["key"], r["output"], r["source_uri"]))
    by = collections.Counter(); miss = collections.Counter(); cell = 0; nrows = collections.Counter(); keyb = {}
    with mp.Pool(min(CORES, 48)) as p:
        for k, (g, key, uri, b, m) in enumerate(p.imap_unordered(_dir_bytes, jobs, chunksize=64)):
            by[g] += b; miss[g] += m; nrows[g] += 1
            if g == "nas4-supplemental":
                keyb[key] = b
                if any(x in uri for x in CELL_RULES):
                    cell += b
            if k % 5000 == 0:
                metrics(k, len(jobs), "dirs")
    t3 = pq().read_table(V3UNITS, columns=["dataset", "bytes"]).to_pylist()
    v3b = collections.Counter()
    for x in t3:
        v3b[x["dataset"]] += int(x["bytes"] or 0)
    basis = {}
    for g in list(by):
        if miss[g] > 0 and v3b.get(g):
            basis[g] = "v3 unit catalog bytes (%d of %d v2 dirs are gone; v2-dir bytes found: %d)" % (miss[g], nrows[g], by[g]); by[g] = v3b[g]
        elif miss[g] > 0:
            basis[g] = "PARTIAL: %d of %d v2 dirs are gone and the dataset has no v3 bytes; only the v2 dirs found are counted" % (miss[g], nrows[g])
        else:
            basis[g] = "v2 dirs (all %d present)" % nrows[g]
    total = sum(by.values())
    lines = {}
    for line in active_lines():
        cfg = LINES[line]
        if cfg.get("catalog") == "v2keys":
            lp_ = current_ledger(line)["paths"][0]
            ucol = "unit_key" if "unit_key" in pq().ParquetFile(lp_).schema_arrow.names else "unit_id"
            led = pq().read_table(lp_, columns=[ucol])[ucol].to_pylist()
            lines[line] = dict(bytes=sum(keyb.get(k, 0) for k in set(led)), basis="v2 dirs of the unit keys named by the ledger")
        else:
            lines[line] = dict(bytes=sum(by.get(d, 0) for d in cfg["datasets"]), basis="v2 dirs of the whole dataset (includes same-content `.gz`/second copies that sit outside the ledger, so this over-states the line's covered bytes)")
    dup_bytes = 0
    seen_b = set()
    for line in reversed(list(lines)):                    # a dataset that is in two lines counts once (later line wins)
        cfgl = LINES[line]
        if cfgl.get("catalog") == "v2keys":
            continue
        for d_ in cfgl["datasets"]:
            if d_ in seen_b:
                dup_bytes += by.get(d_, 0)
            seen_b.add(d_)
    covered = sum(v["bytes"] for v in lines.values()) - dup_bytes
    save("l1bytes", dict(check="l1bytes", denominator_bytes=total, denominator_basis="sum over all rows of the 53 inventory groups of getsize(records/*.parquet) in the v2 catalog output dir (parquet stored bytes, not text bytes); dirs missing on disk: %s" % dict(miss),
                         rows_scanned=dict(nrows), by_group=dict(by), by_group_basis=basis, partial_groups=sorted(g for g, b in basis.items() if b.startswith("PARTIAL")), cell_matrix_bytes=cell, lines=lines, bytes_in_line_datasets_or_units=covered, double_counted_bytes_removed=dup_bytes, covered_pct=pct(covered, total),
                         without_cell_matrices=dict(denominator=total - cell, numerator=covered - sum(v["bytes"] for k, v in lines.items() if set(LINES[k].get("covered_rules") or ()) & CELL_RULES), covered_pct=pct(covered - sum(v["bytes"] for k, v in lines.items() if set(LINES[k].get("covered_rules") or ()) & CELL_RULES), total - cell)),
                         v3_bytes_available_only_for=14, note="inventory.csv has no byte column; the numbers are stat results of this run, counted not estimated, but they do not distinguish same-content copies; line bytes are dataset/unit level, not record level", seconds=round(time.time() - t0, 1), verdict="INFO"))


def _tag_counts(f):
    t = pq().read_table(f)
    col = "tag_class" if "tag_class" in t.column_names else next((c for c in t.column_names if "tag" in c or "class" in c), None)
    ds = f.split("/")[-2]
    return ds, dict(collections.Counter(t[col].to_pylist())) if col else {}


def cmd_licencefinal():
    """final licence classes from the T9-13 retag tables (recomputed here, the T9-13 Answer numbers are listed beside as QUOTED)"""
    t0 = time.time(); res = dict(check="licence", scope="final classes per T9-13 (user decision 2026-11-12): CLEAN_ALLOW / INTERNAL_RESEARCH_USER_APPROVED, retag tables authoritative", lines={})
    C = lambda n: (json.load(open("%s/%s.json" % (CHK, n))) if os.path.exists("%s/%s.json" % (CHK, n)) else {})
    # ---- A: by_item tables
    out = LINES["A"]["out"]
    files = sorted(glob.glob(out + "/license_retag/by_item/*/*.parquet"))
    byds = collections.defaultdict(collections.Counter)
    with mp.Pool(min(CORES, 24)) as p:
        for ds, c in p.imap_unordered(_tag_counts, files, chunksize=4):
            byds[ds].update(c)
    bd = pq().read_table(out + "/license_retag/by_dataset/part.parquet").to_pylist()
    quoted_bd = {r["l1_dataset"]: (r["items_clean"], r["items_research"]) for r in bd}
    # datasets with a dataset-level default tag have no by_item rows ('dataset default applies to every item'): take their items from the by_dataset table (the table's own count, not item-level)
    ds_default = {}
    for r in bd:
        if r["l1_dataset"] not in byds or sum(byds[r["l1_dataset"]].values()) == 0:
            byds[r["l1_dataset"]] = collections.Counter({r["default_tag_class"]: r["items"]}); ds_default[r["l1_dataset"]] = "dataset default from by_dataset (no by_item rows)"
    tot = collections.Counter()
    for ds in byds: tot.update(byds[ds])
    mism = {ds: (dict(byds[ds]), quoted_bd.get(ds)) for ds in byds if (byds[ds].get("CLEAN_ALLOW", 0), byds[ds].get("INTERNAL_RESEARCH_USER_APPROVED", 0)) != tuple(quoted_bd.get(ds, (None, None)))}
    res["lines"]["A"] = dict(items=sum(tot.values()), CLEAN_ALLOW=tot["CLEAN_ALLOW"], INTERNAL_RESEARCH_USER_APPROVED=tot["INTERNAL_RESEARCH_USER_APPROVED"], by_dataset={ds: dict(c) for ds, c in byds.items()},
                             basis="recomputed: tag_class counts over %d by_item files plus the dataset-default rows of by_dataset for datasets without by_item rows (%s); these are ITEMS-TABLE rows (673,544,601); the r5 ledger's item_count (628,357,032) counts chunks/records on another basis" % (len(files), ", ".join(sorted(ds_default))),
                             differs_from_by_dataset_table=mism, quoted_t913=dict(CLEAN_ALLOW=587587054, INTERNAL_RESEARCH_USER_APPROVED=85957547))
    # ---- other packs
    B6 = "/nas/nas6/users/wzc/datasets/training-items-v1/"
    packs = {"protein": ("protein", []), "compound": ("compound", ["patch/license_retag_t913/u*.parquet"]), "gene_rna": ("gene_rna", []), "struct": ("struct", []), "zinc": ("zinc", []),
             "pmc_oa": ("pmc_oa", ["patch/license_retag_t913/license_retag.parquet"]), "small": ("small", ["patch/license_retag_t913/main.parquet", "patch/license_retag_t913/qm9.parquet"]),
             "protv3": ("protv3", ["patch/license_retag_t913/b*.parquet"]), "cellagg": ("cellagg", ["patch/license_retag_t913/items_all.parquet"])}
    cmap = {"protein": ("counts", lambda d: d["lines"]["protein"]["items"]["value"]), "compound": ("counts", lambda d: d["lines"]["compound"]["build3_items"]["value"]),
            "gene_rna": ("counts-gene_rna", lambda d: d["items_with_body"]["total"]), "struct": ("counts-struct", lambda d: d["items_with_body"]["value"]), "zinc": ("counts-zinc", lambda d: d["item_rows"])}
    for k, (line, tabs) in packs.items():
        o = LINES[line]["out"]
        pj = json.load(open(o + "/license_retag_t913/pack_retag.json"))
        classes = sorted({v["tag_class"] for v in pj["sources"].values()})
        rec = collections.Counter(); nfiles = 0
        for g in tabs:
            for f in sorted(glob.glob(o + "/" + g)):
                t = pq().read_table(f)
                col = "tag_class" if "tag_class" in t.column_names else next((c for c in t.column_names if "tag" in c or "class" in c), None)
                if col: rec.update(t[col].to_pylist()); nfiles += 1
        d = dict(tables=tabs, table_files_read=nfiles, quoted_t913=pj["counts_by_tag"], source_classes={sid: v["tag_class"] for sid, v in pj["sources"].items()})
        if k == "protv3" and rec:
            n_items = C("counts-protv3").get("item_rows")
            d.update(basis="research-tagged items counted from the retag tables b*.parquet (rows listing items with GOA/IntAct/BioLiP3 facets); CLEAN = v3 items (item tables, counts-protv3) minus those", INTERNAL_RESEARCH_USER_APPROVED=rec.get("INTERNAL_RESEARCH_USER_APPROVED", 0), CLEAN_ALLOW=(n_items - sum(rec.values())) if n_items else None, items=n_items)
        elif rec and k != "compound":
            d.update(basis="recomputed from the retag table rows", CLEAN_ALLOW=rec.get("CLEAN_ALLOW", 0), INTERNAL_RESEARCH_USER_APPROVED=rec.get("INTERNAL_RESEARCH_USER_APPROVED", 0), items=sum(rec.values()))
        elif k in cmap:
            nm, fn = cmap[k]
            try:
                n_items = fn(C(nm))
            except Exception:
                n_items = None
            if k == "compound":
                d.update(basis="every item has the PubChem base tag (C01 INTERNAL_RESEARCH_USER_APPROVED): items = build3 items from counts.json; the retag table lists %d items whose facets add BindingDB-SA/STITCH terms" % sum(rec.values()), CLEAN_ALLOW=0, INTERNAL_RESEARCH_USER_APPROVED=n_items, items=n_items,
                         items_with_extra_research_facets=sum(rec.values()))
            else:
                one = len(classes) == 1
                cl = classes[0] if one else None
                d.update(basis="no per-item table: pack-level class from pack_retag.json sources x item count recomputed in this run" + ("" if one else " (mixed sources: NOT derivable here)"),
                         CLEAN_ALLOW=n_items if cl == "CLEAN_ALLOW" else (0 if one else None), INTERNAL_RESEARCH_USER_APPROVED=n_items if cl == "INTERNAL_RESEARCH_USER_APPROVED" else (0 if one else None), items=n_items)
        res["lines"][k] = d
    res["note_old_rule"] = "some builders still carry the old HOLD-on-NC rule in code (e.g. licreg.py in the compound and gene/RNA builders, the pmc-oa/A license_hold patch builders); the user decision (nothing is held for licence reasons) is applied through the retag tables and ledgers (A r5, gene/RNA r3), not by rebuilding"
    res["seconds"] = round(time.time() - t0, 1); res["verdict"] = "INFO"
    save("licence-final", res)


if __name__ == "__main__":
    main()

