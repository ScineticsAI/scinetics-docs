# T9-06 scripts that read the DEFAULT link (`_catalog/l1-v3`), for the ack of the combined slot (list made 2026-11-12 14:4xZ by grep of the T9-06 trees)

"Default link" = `reader.CATALOG` when neither `L1_V3_CATALOG` nor `--catalog` is given, or a direct read of `/nas/nas3/users/wzc/datasets/_catalog/l1-v3/...`. `submit_replay.py` and `submit_refresh.py` start every task with `env -u L1_V3_CATALOG`, so a task has the default unless the script sets it from an explicit argument.

| script | when it reads the default link | how to make it explicit |
|---|---|---|
| `replay-set/replay_set.py` | reader: when started WITHOUT `--catalog` (the "live default" runs `live-*`); direct parquet read: `--units-catalog` default `.../_catalog/l1-v3/units.parquet` (unit list for the compound and ZINC item locators, read as a file even when `--catalog` is explicit) | always pass `--catalog <dir>`; pass `--units-catalog <dir>/units.parquet` of the same catalog |
| `replay-set/list178_live.py`, `code/catalog_failure_repro.py` | reader without `--catalog` | `--catalog` (list178_live) / `L1_V3_CATALOG=` set before the call |
| `replay-set/run_builder_replay.py` (gene builder replay, started by `replay_set.py --lines gene`) | reader without `--catalog` (it passes on what `replay_set.py` got) | follows `replay_set.py --catalog` |
| `replay-set/ledger_compare.py` (superseded by `replay_set.py --ledger`) | reader without a catalog (its docstring: normal ops tree, env removed) | not used any more |
| `code/item_checks.py` | direct read `V3UNITS` default `.../_catalog/l1-v3/units.parquet` (coverage of protein, wwPDB, biolip3; l1bytes) unless `T906_CATALOG_V3_UNITS` is set; the replays of protein/compound/ZINC/gene/struct start the builders' reader without a pin (only the A worker pins the draft via `T906_READER_CATALOG_A`) | set `T906_CATALOG_V3_UNITS` and `L1_V3_CATALOG` in the task environment; not run since 08:53Z |
| `refresh/run_builder.py` | imports the reader to print its header (`CATALOG=`): uses whatever `L1_V3_CATALOG` the caller set | callers set it (draft); never started without it |
| `refresh/refresh_line.py`, `refresh/agnostic_rerun.py` | explicit: `L1_V3_CATALOG=<draft or the catalog under test>` in the child env | already explicit |
| `code/make_report_*.py`, `replay-set/mk_consumers.py`, `compare_f12.py` | none (read csv/json only) | - |

Every run of this session after the T2 switch was either explicit (`--catalog` draft / candidate / candidate2, printed as `reader_CATALOG` in each `summary.json`) or a deliberate live-default run (`results/live-*`, `results/f12-live` not run). At the slot start: start nothing without `--catalog`; no T9-06 process is alive at 14:4xZ except the executor runs listed in the report (all explicit).
