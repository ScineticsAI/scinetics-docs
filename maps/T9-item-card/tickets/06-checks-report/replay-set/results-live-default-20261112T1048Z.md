# Replay on the LIVE DEFAULT reader - results 20261112T1048Z

Process env: L1_V3_CATALOG removed (`env -u` in the task argv and `os.environ.pop` in replay_set.py); no --reader-ops, no --catalog. Reader module actually used (printed in every live-*.summary.json): /nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3/reader.py ; reader.CATALOG = /nas/nas3/users/wzc/datasets/_catalog/l1-v3 (-> _catalog-v3-candidate-20261112). Seed 910001, one single-threaded process per worker, explicit os._exit, runs on node-12, cores = workers + 2.

| group | n | failed | digest differences vs earlier candidate run (fixed tree + candidate catalog) |
|---|---:|---:|---:|
| A text, 10 datasets (24 workers, 26 cores, 240 s) | 12000 | 0 | 0 |
| pmc-oa + protein + compound (12 workers) | 4500 (1500+1300+1700) | 0 | 0 |
| ZINC20 | 3000 | 0 | 0 |
| RNA + SILVA (n-scale 0.3, as before) | 690 | 0 | 0 |
| wwPDB (0.3) | 360 | 0 | 0 |
| small molecules, read-level (0.3) | 600 | 0 | 0 |
| gene builder replay.py | 400 | 0 (400 pass) | n/a (pass count 400 vs 400) |
| 178-item list (seed 908101) | 178 | 0 | same id set, 0 failed |
| ledger-sample A-text rows (BINDING; 150 A + 20 pmc-oa) | 170 | 0 | - |
| ledger-sample other rows (informational) | 100 | 0 after zinc fix | - |

Digest comparison: got_sha256 per (line, item_id, record_id) from results/live-*.csv against cand-*/candq-*.csv; id sets equal in all six csv groups.

Ledger-sample zinc story: first run (run t9-06rs-liveLS3-1032580; its results/live-LS.json was OVERWRITTEN at 11:05:29Z by a later pass of the same job, so only a console copy exists: results/live-LS-firstrun-zinc-failures.txt and the task log results/live-LS3-task.log) had 20/20 zinc rows fail with ValueError('<id>' is not in list). Cause: my checker looked the zinc id up with `list.index(str)` in a column of integers - a check-script bug before any reader call, not a catalog or sample problem (the ledger rows and expected shas are unchanged). Fix in replay_set.py (compare as str). Rerun of the 20 zinc rows: live default 20/20 ok (results/live-LSZ.json); control, same fixed script with L1_V3_CATALOG=_catalog-v3-draft on the live tree (ops tree = code/scinetics-data/ops): 20/20 ok (results/ctrl-draft-LSZ.json). The pre-fix script was not re-run on draft: its failure occurs before the reader is called, so it cannot depend on the catalog (reasoning, not a run).
Earlier ledger runs: live-LS first run (270 rows, 640 s, slow because protein item lookups scan ~7000 item files serially), liveLS/LS2 produced 0 items because importing replay_set re-ran its main (cause not found; replaced by --ledger mode inside replay_set.py).
Files: replay-set/replay_set.py (--ledger), submit_replay.py, list178_live.py, live/launch.sh, results/live-*.

Correction 2026-11-12 (review): the file results/live-LS.json now present holds the post-fix pass (270/270 ok, 153 s), not the failing run; the failing run is documented only by the txt copy and the task log named above.
