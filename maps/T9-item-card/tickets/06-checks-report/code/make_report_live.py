#!/usr/bin/env python3
"""writes ../report-6-live-default.md from replay-set/results/live-*.{summary.json,csv,json} and the earlier candidate/control csv (all produced by replay-set/replay_set.py)"""
import csv, collections, glob, json, os, time
H = os.path.dirname(os.path.abspath(__file__)) + "/.."; R = H + "/replay-set/results/"
F = lambda x: format(int(x), ",")
pairs = [("A text, 10 datasets", "A", "cand-A", "ctrl-A"), ("pmc-oa + protein + compound", "B", "cand-B", "ctrl-B"), ("ZINC20", "Z", "cand-Z", "ctrl-Z"), ("RNA + SILVA (0.3 sample)", "R", "candq-R", "ctrlq-R"), ("wwPDB (0.3 sample)", "W", "candq-W", "ctrlq-W"), ("small molecules, read-level (0.3 sample)", "S", "candq-S", "ctrlq-S")]
def load(p): return {(r["line"], r["item_id"], r["record_id"]): r for r in csv.DictReader(open(R + p + ".csv"))}
rows = []; reader = set()
for lab, k, c, t in pairs:
    s = json.load(open(R + "live-%s.summary.json" % k)); reader.add((s["reader_module"], s["reader_CATALOG"], str(s["catalog"])))
    lv, cd = load("live-" + k), load(c)
    diff = sum(1 for x in lv if x in cd and lv[x]["got_sha256"] != cd[x]["got_sha256"]); only = len(set(lv) ^ set(cd))
    rows.append((lab, F(s["items"]), F(s["failed"]), diff, only, s["seconds"], s["workers"]))
g = json.load(open(R + "live-G.gene.builder.json")); gc = json.load(open(R + "candq-G.gene.builder.json"))
rows.append(("gene builder replay.py (400 genes)", F(g["n_sampled"]), F(g["fail"] + g["errors"]), "n/a (pass %d vs %d)" % (g["pass"], gc["pass"]), "-", "-", 6))
l = json.load(open(R + "live-L.json")); lc = json.load(open(R + "list178-fixed-candidate.json"))
rows.append(("178-item list (seed 908101)", F(len(l["results"])), F(sum(not x["ok"] for x in l["results"])), "same id set: %s" % ({x["item_id"] for x in l["results"]} == {x["item_id"] for x in lc["results"]}), "-", "-", 1))
ls = json.load(open(R + "live-LS.json")); lz = json.load(open(R + "live-LSZ.json")); lsa = json.load(open(R + "live-LSA.json")); cz = json.load(open(R + "ctrl-draft-LSZ.json"))
A = [x for x in ls["results"] if x["hash_of"] == "A_text_item"]; O = [x for x in ls["results"] if x["hash_of"] != "A_text_item"]
Ofail = collections.Counter(x["dataset"] for x in O if not x["ok"])
md = ["# Report 6 - replay on the LIVE DEFAULT reader (after switch2)", "",
      "Generated %s from `replay-set/results/live-*` by `code/make_report_live.py`. Same seed (910001) and same groups as `replay-set/results-fixed-reader-20261112T1011Z.md`. The process env had `L1_V3_CATALOG` removed (`env -u` in the task argv plus `os.environ.pop`), no `--reader-ops`, no `--catalog`; one single-threaded process per worker (pyarrow cpu/io threads 1); explicit exit; leases = workers + 2 cores, all on node-12." % time.strftime("%FT%TZ", time.gmtime()), "",
      "**Reader actually used (printed by every run, `live-*.summary.json`):** module `%s`; `reader.CATALOG` = `%s`; `--catalog` argument = %s (i.e. the reader's own default; `_catalog/l1-v3` resolves to `_catalog-v3-candidate-20261112`)." % (list(reader)[0][0], list(reader)[0][1], list(reader)[0][2]), "", "(all six summary files agree: %d distinct (module, CATALOG) pair)" % len(reader), "",
      "| group | n | failed | digest differences vs earlier candidate run | id-set differences | seconds | workers |", "|---|---:|---:|---:|---:|---:|---:|"] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows] + ["",
      "Digest comparison: `got_sha256` per (line, item_id, record_id) of `live-*.csv` against `cand-*.csv` / `candq-*.csv` (fixed reader tree + candidate catalog); a difference would mean the live reader returns different bytes for the same item. The earlier runs on the DEFAULT catalog (before switch2) failed 172 of 178 on the A-text / pmc-oa list (`replay-default-catalog-failures.md`); now 0.", "",
      "## ledger-sample.jsonl re-read through the live reader (%d rows)" % ls["n"], "",
      "- A-text rows (BINDING; 150 A text + 20 pmc-oa): n = %d, pass = %d, fail = %d (`live-LS.json`; re-run alone in `live-LSA.json`: n = %d, fail = %d)." % (len(A), sum(x["ok"] for x in A), sum(not x["ok"] for x in A), lsa["n"], sum(not x["ok"] for x in lsa["results"])),
      "- Other rows (informational; expected sha = the item table's `content_sha256`, re-rendered by the builders' replay code): in the FIRST run 80 of 100 passed and all 20 zinc20-2d rows failed with `ValueError('<zinc id>' is not in list)` (console lines and ids kept in `live-LS-firstrun-zinc-failures.txt`; the run's task log with the failing summary lines is `live-LS3-task.log`, lines 16 to 153). `live-LS.json` was OVERWRITTEN at 11:05:29Z by a later pass of the same job (a builder module re-execs the interpreter for PYTHONHASHSEED and so restarts `replay_set.py` with the same argv; not verified), so the JSON now in the file (n = %d, pass = %d, fail = %d, %s s) is the post-fix pass, not the failing one. I stopped that job by run id at ~11:42Z after seeing it was still looping." % (len(O), sum(x["ok"] for x in O), sum(not x["ok"] for x in O), ls["seconds"]),
      "- The 20 failing zinc20-2d rows were a bug of this checker (zinc id looked up with `list.index(str)` in an integer column, before any reader call; expected shas untouched). After the fix the same 20 rows: live default %d/%d ok (`live-LSZ.json`); control, same fixed script with `L1_V3_CATALOG=_catalog-v3-draft` on the live ops tree: %d/%d ok (`ctrl-draft-LSZ.json`). The pre-fix script was not re-run on the draft catalog (its failure is before the reader call, so it cannot depend on the catalog)." % (sum(x["ok"] for x in lz["results"]), lz["n"], sum(x["ok"] for x in cz["results"]), cz["n"]),
      "- Earlier ledger attempts `liveLS`/`LS2` produced 0 items (importing `replay_set` re-ran its own main); replaced by the `--ledger` mode of `replay_set.py`. The first full 270-row run took 639.7 s (protein item lookups scan about 7,000 item files serially).", "",
      "Known limits from T2 (not tested here): SPICE and pubchem-cid excluded in the reader; `keys()` lookups not for pubmed/finefineweb; payload views only for pes2o/pmc-cp pinned, others via the interim v2 fallback. These replays call `read_record` by record id only. The replays show read path + determinism, not that the recipes are right."]
md += ["", "## Candidate2 and the criterion change (2026-11-12 14:0xZ)", "The f12 digest/pass criterion was CHANGED after the first failing candidate2 run (13:2xZ): base digest = payload of pattern 1, or of read_batch([payload, ordinal]) when the v3 default row has none (core row by design). The control was reused (f12-ctl-draft.csv) and recomputed with the new rule (f12-ctl-draft-newrule): 0 digest differences. Results: replay-set/results-t32-candidate2-20261112.md."]

import hashlib as _h
def _ld(k):
    sm = json.load(open(R + "ld-%s.summary.json" % k)); lv = {(r["line"], r["item_id"], r["record_id"]): r for r in csv.DictReader(open(R + "live-%s.csv" % k))}; c = {(r["line"], r["item_id"], r["record_id"]): r for r in csv.DictReader(open(R + "ld-%s.csv" % k))}
    return sm, sum(1 for x in c if x in lv and c[x]["got_sha256"] != lv[x]["got_sha256"]), len(set(lv) ^ set(c))
_rows = []
for k, lab in (("A", "A text"), ("B", "pmc-oa + protein + compound"), ("Z", "ZINC20"), ("R", "RNA + SILVA (0.3)"), ("W", "wwPDB (0.3)"), ("S", "small (0.3)")):
    sm, df, on = _ld(k); _rows.append((lab, F(sm["items"]), F(sm["failed"]), df, on, sm["reader_sha256"][:8]))
_f = json.load(open(R + "ld-f12.summary.json")); _g = json.load(open(R + "ld-G.gene.builder.json")); _ls = json.load(open(R + "ld-LS.json")); _l = json.load(open(R + "ld-L.json"))
_fc = list(csv.DictReader(open(R + "ld-f12.csv"))); _o = {r["record_id"]: r for r in csv.DictReader(open(R + "f12-ctl-draft-newrule.csv"))}
_A = [x for x in _ls["results"] if x["hash_of"] == "A_text_item"]
md += ["", "## Live default after the catalog window closed (live link = candidate2, no env, no --catalog, no --reader-ops)", "",
       "Reader module `%s`, sha256 `%s`, `reader.CATALOG` = `%s`. Digests of A..S compared with the live-default runs of the candidate1 era (`live-*.csv`); f12 with the recomputed draft control `f12-ctl-draft-newrule.csv`." % (_f["reader_module"], _f["reader_sha256"], _f["reader_CATALOG"]), "",
       "| group | n | failed | digest differences | ids only in one | reader sha |", "|---|---:|---:|---:|---:|---|"] + ["| " + " | ".join(str(c) for c in r) + " |" for r in _rows] + [
       "| f12, 19 groups (incl. 996 fastq) | %s | %s | %s | %s | %s |" % (F(_f["items"]), F(_f["failed"]), sum(1 for r in _fc if _o[r["record_id"]]["got_sha256"] != r["got_sha256"]), len(set(_o) ^ {r["record_id"] for r in _fc}), _f["reader_sha256"][:8]),
       "| gene builder replay | %s | %s | n/a | - | %s |" % (_g["n_sampled"], _g["fail"] + _g["errors"], _f["reader_sha256"][:8]),
       "| ledger sample (A-text %d rows: %d failed; other %d rows: %d failed) | %d | %d | - | - | %s |" % (len(_A), sum(not x["ok"] for x in _A), len(_ls["results"]) - len(_A), sum(not x["ok"] for x in _ls["results"] if x["hash_of"] != "A_text_item"), _ls["n"], sum(not x["ok"] for x in _ls["results"]), _ls["reader_sha256"][:8]),
       "| 178-item list | %d | %d | same ids as live-L.json | - | - |" % (len(_l["results"]), sum(not x["ok"] for x in _l["results"])), "",
       "In the f12 group pattern 1 returned no payload for %d of the 996 fastq ids (reference payload from `read_batch(['payload','ordinal'])`, see the criterion-change note above)." % sum("P1_NO_PAYLOAD" in r["error"] for r in _fc)]
open(H + "/report-6-live-default.md", "w").write("\n".join(md) + "\n"); print("report-6 written")
