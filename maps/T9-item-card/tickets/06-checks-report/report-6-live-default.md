# Report 6 - replay on the LIVE DEFAULT reader (after switch2)

Generated 2026-11-12T16:19:01Z from `replay-set/results/live-*` by `code/make_report_live.py`. Same seed (910001) and same groups as `replay-set/results-fixed-reader-20261112T1011Z.md`. The process env had `L1_V3_CATALOG` removed (`env -u` in the task argv plus `os.environ.pop`), no `--reader-ops`, no `--catalog`; one single-threaded process per worker (pyarrow cpu/io threads 1); explicit exit; leases = workers + 2 cores, all on node-12.

**Reader actually used (printed by every run, `live-*.summary.json`):** module `/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3/reader.py`; `reader.CATALOG` = `/nas/nas3/users/wzc/datasets/_catalog/l1-v3`; `--catalog` argument = None (i.e. the reader's own default; `_catalog/l1-v3` resolves to `_catalog-v3-candidate-20261112`).

(all six summary files agree: 1 distinct (module, CATALOG) pair)

| group | n | failed | digest differences vs earlier candidate run | id-set differences | seconds | workers |
|---|---:|---:|---:|---:|---:|---:|
| A text, 10 datasets | 12,000 | 0 | 0 | 0 | 239.7 | 24 |
| pmc-oa + protein + compound | 4,500 | 0 | 0 | 0 | 43.2 | 12 |
| ZINC20 | 3,000 | 0 | 0 | 0 | 76.0 | 6 |
| RNA + SILVA (0.3 sample) | 690 | 0 | 0 | 0 | 44.9 | 6 |
| wwPDB (0.3 sample) | 360 | 0 | 0 | 0 | 9.4 | 6 |
| small molecules, read-level (0.3 sample) | 600 | 0 | 0 | 0 | 3.6 | 6 |
| gene builder replay.py (400 genes) | 400 | 0 | n/a (pass 400 vs 400) | - | - | 6 |
| 178-item list (seed 908101) | 178 | 0 | same id set: True | - | - | 1 |

Digest comparison: `got_sha256` per (line, item_id, record_id) of `live-*.csv` against `cand-*.csv` / `candq-*.csv` (fixed reader tree + candidate catalog); a difference would mean the live reader returns different bytes for the same item. The earlier runs on the DEFAULT catalog (before switch2) failed 172 of 178 on the A-text / pmc-oa list (`replay-default-catalog-failures.md`); now 0.

## ledger-sample.jsonl re-read through the live reader (270 rows)

- A-text rows (BINDING; 150 A text + 20 pmc-oa): n = 170, pass = 170, fail = 0 (`live-LS.json`; re-run alone in `live-LSA.json`: n = 170, fail = 0).
- Other rows (informational; expected sha = the item table's `content_sha256`, re-rendered by the builders' replay code): in the FIRST run 80 of 100 passed and all 20 zinc20-2d rows failed with `ValueError('<zinc id>' is not in list)` (console lines and ids kept in `live-LS-firstrun-zinc-failures.txt`; the run's task log with the failing summary lines is `live-LS3-task.log`, lines 16 to 153). `live-LS.json` was OVERWRITTEN at 11:05:29Z by a later pass of the same job (a builder module re-execs the interpreter for PYTHONHASHSEED and so restarts `replay_set.py` with the same argv; not verified), so the JSON now in the file (n = 100, pass = 100, fail = 0, 153.1 s) is the post-fix pass, not the failing one. I stopped that job by run id at ~11:42Z after seeing it was still looping.
- The 20 failing zinc20-2d rows were a bug of this checker (zinc id looked up with `list.index(str)` in an integer column, before any reader call; expected shas untouched). After the fix the same 20 rows: live default 20/20 ok (`live-LSZ.json`); control, same fixed script with `L1_V3_CATALOG=_catalog-v3-draft` on the live ops tree: 20/20 ok (`ctrl-draft-LSZ.json`). The pre-fix script was not re-run on the draft catalog (its failure is before the reader call, so it cannot depend on the catalog).
- Earlier ledger attempts `liveLS`/`LS2` produced 0 items (importing `replay_set` re-ran its own main); replaced by the `--ledger` mode of `replay_set.py`. The first full 270-row run took 639.7 s (protein item lookups scan about 7,000 item files serially).

Known limits from T2 (not tested here): SPICE and pubchem-cid excluded in the reader; `keys()` lookups not for pubmed/finefineweb; payload views only for pes2o/pmc-cp pinned, others via the interim v2 fallback. These replays call `read_record` by record id only. The replays show read path + determinism, not that the recipes are right.

## Candidate2 and the criterion change (2026-11-12 14:0xZ)
The f12 digest/pass criterion was CHANGED after the first failing candidate2 run (13:2xZ): base digest = payload of pattern 1, or of read_batch([payload, ordinal]) when the v3 default row has none (core row by design). The control was reused (f12-ctl-draft.csv) and recomputed with the new rule (f12-ctl-draft-newrule): 0 digest differences. Results: replay-set/results-t32-candidate2-20261112.md.

## Live default after the catalog window closed (live link = candidate2, no env, no --catalog, no --reader-ops)

Reader module `/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3/reader.py`, sha256 `f17da37d380c085a062c43e8cd08705f78d5d38b18fc00d58d8cbed05aab7c33`, `reader.CATALOG` = `/nas/nas3/users/wzc/datasets/_catalog/l1-v3`. Digests of A..S compared with the live-default runs of the candidate1 era (`live-*.csv`); f12 with the recomputed draft control `f12-ctl-draft-newrule.csv`.

| group | n | failed | digest differences | ids only in one | reader sha |
|---|---:|---:|---:|---:|---|
| A text | 12,000 | 0 | 0 | 0 | f17da37d |
| pmc-oa + protein + compound | 4,500 | 0 | 0 | 0 | f17da37d |
| ZINC20 | 3,000 | 0 | 0 | 0 | f17da37d |
| RNA + SILVA (0.3) | 690 | 0 | 0 | 0 | f17da37d |
| wwPDB (0.3) | 360 | 0 | 0 | 0 | f17da37d |
| small (0.3) | 600 | 0 | 0 | 0 | f17da37d |
| f12, 19 groups (incl. 996 fastq) | 3,696 | 0 | 0 | 0 | f17da37d |
| gene builder replay | 400 | 0 | n/a | - | f17da37d |
| ledger sample (A-text 170 rows: 0 failed; other 100 rows: 0 failed) | 270 | 0 | - | - | f17da37d |
| 178-item list | 178 | 0 | same ids as live-L.json | - | - |

In the f12 group pattern 1 returned no payload for 991 of the 996 fastq ids (reference payload from `read_batch(['payload','ordinal'])`, see the criterion-change note above).
