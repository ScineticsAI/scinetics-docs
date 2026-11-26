# Replay of the f1/f2 datasets on candidate2 (group `f12` of `replay_set.py`)

Purpose: the T9 lines that read f1 (table) and f2 (FASTQ/MTX) datasets through the reader must not regress when T2 publishes candidate2 (like the 08:35Z case: source-name columns on typed/table units). Who reads what: `candidate2-consumers.md` / `.csv`.

**What the group does** (code: `replay_set.py`, function `replay_f12`). Datasets: jglaser-binding-affinity, open-alphaseq, protein-epistasis, stitch, bindingdb, pubchem-cid, w1-nonprotein, proteina-training-index, PLINDER (source-3361f6950cf1), InterPro (source-1b5a15586ce7), Pfam (source-0975d15c28a0), GO, IntAct, BioGRID, Reactome, lbdd, source-42887feb0c12, nas4-supplemental (mtx and fastq units separately) = 19 groups; uspto-rxn-interleaved is the existing A group. Sample: `--f12-n` record ids per dataset (default 120) drawn with a fixed seed (`--seed`, default 910001, +12) from the v2 catalog (`--v2-catalog`, default `_catalog/l1-20261101/`), weighted by unit size, retired dedup copies skipped; the record id prefix and zero-pad width are read from the first record of the unit (as T9-10 `rid_fmt`). Per record four call patterns, as the builders use them:
1. `read_record(rid, dataset=ds)` (T9-10 `replay_ext`),
2. `read_record(rid, dataset=ds, columns=<source names>)` (names = up to 8 payload keys of pattern 1; the A-text pattern, the regression mode `KeyError unknown columns`),
3. `read_batch([rid], columns=['payload','ordinal'], dataset=ds)` (T9-12 `s5_checks`),
4. `read_many([rid], dataset=ds, with_raw=False)` (T10 style).
`ok` = no error and patterns 2 to 4 return the same values as pattern 1. `got_sha256` = digest of the payload.

**What it compares.** Within a run: the four paths against each other (above). Across runs: `got_sha256` per record id against a control run. There are no stored hashes for these datasets in the item tables, so the control is a read of the SAME ids on another catalog: today the draft catalog (it has no rows for most of these datasets, so the reader serves them through the v2 fallback) or the live default; after the first candidate2 build: control (live default or draft) vs candidate2 on the same ids, same seed. A digest difference between catalogs is a regression to look at; equal digests with `ok` everywhere is the pass.

**Not covered:** `scan()` (no T9 builder calls it; add when T2 pins the signature), `keys()` lookups, the direct-parquet readers (they bypass the reader), items built from these datasets (item hashes are not recomputed here).

## Running (executor, CPU only, lease = workers actually started + 2)
Use `submit_replay.py NAME CORES MEM_GIB WORKERS OUTPREFIX READER_OPS CATALOG LINES [replay_set args]`; `-` means "not set". Reader processes are single-threaded (one process per worker, pyarrow threads 1); stop only by run id (`resources.py stop --node N --run-id ID`).

(a) candidate2 copy tree (paths from T2; take them as arguments):
```
python3 submit_replay.py f12c2 8 48 6 $PWD/results/f12-cand2 <ops-copy-dir-containing-l1_v3> <candidate2-catalog-dir> f12 --f12-n 150
```
(`<ops-copy-dir>` = `-` if the live ops tree is meant.) Group-level pass: `results/f12-cand2.summary.json` `by_group.*.failed == 0` for all 19 groups; then compare digests with the control csv.

(b) live default (after the switch; no env, no path argument):
```
python3 submit_replay.py f12live 8 48 6 $PWD/results/f12-live - - f12 --f12-n 150
```
Control (today): `... f12ctl 8 48 6 $PWD/results/f12-draft-n150 - /nas/nas3/users/wzc/datasets/_catalog-v3-draft f12 --f12-n 150` (done 12:5xZ, results in `results/f12-draft-n150.*`).

Digest comparison between two runs (same seed and n, so the same ids):
```
python3 - <<'X'
import csv; a={r['record_id']:r for r in csv.DictReader(open('results/f12-draft-n150.csv'))}; b={r['record_id']:r for r in csv.DictReader(open('results/f12-cand2.csv'))}
print(len(a), len(b), sum(1 for k in a if k in b and a[k]['got_sha256']!=b[k]['got_sha256']), 'digest differences;', sum(1 for r in b.values() if r['ok']!='True'), 'failed in b')
X
```
Other groups of `replay_set.py` (A, pmc_oa, protein, compound, zinc, rna, struct, small, gene) re-run unchanged on candidate2 as the regression of already registered datasets (same call lines as in `results-live-default-*.md`).

## Control results so far (draft catalog, explicit, 2026-11-12 12:5xZ)
`results/f12-draft-n150.*`: 19 groups x 150 = 2,850 records, 433.7 s with 6 workers (8 cores leased): 2,845 ok, 5 failed, all w1-nonprotein; the 5 were a sampler bug (record id built with the prefix of another key in a packed output dir), fixed in `f12_tasks`; the w1 group re-run alone with the fix: `results/f12-draft-n150-w1.*`. The draft catalog has no rows for these datasets, so the control reads went through the reader's v2 fallback (about 0.15 s per record per worker on average over the four call patterns). Timing basis for a candidate2 run: 2,850 records = 434 s at 6 workers; scales linearly with `--f12-n`.

## Ready commands for the candidate2 (FASTQ-only) run, 2026-11-12 13:20Z (NOT started: waiting for the go after readback2 + selfcheck2 PASS)
Reader tree (composed slot-1, reader sha256 bcd5141e): `S1=/nas/nas8/users/wzc/docs/maps/T2-l1-all-v3/tickets/31-combined-slot/ops`; candidate2 catalog `C2=/nas/nas3/users/wzc/datasets/_catalog-v3-candidate2-20261112` (93,417 units = 92,422 base + 995 FASTQ); draft `DR=/nas/nas3/users/wzc/datasets/_catalog-v3-draft`. Same ids in all runs (seed 910001, v2 catalog `l1-20261101` and the T9-12 unit table; nothing depends on the catalog under test).

Ids for `nas4-supplemental:fastq`: ONE random ordinal in each of the 996 `kind == fastq` keys of the T9-12 unit table `tickets/12-cell-level-aggregation/out/units.parquet` (the table `s5_checks.py` uses; rid `<read_key>:v2:<ordinal:012d>`); T9-12 cites 996 fastq keys, candidate2 registers 995 FASTQ v3 units (one key of the 996 may be unregistered: it will show up as a failure or a v2-fallback read; check). `nas4-supplemental:mtx`: one id in each of 150 of the 529 `kind == mtx` keys. The other 17 datasets: 150 ids each from the v2 catalog. nas4-supplemental records are read with five patterns: the four of the group plus `read_batch(columns=['ordinal','payload','raw_record'])` (the T9-12 tab_replay/fastq_replay pattern); `ok` requires all payloads equal.

```
cd /nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/06-checks-report/replay-set; P=/nas/nas8/users/wzc/envs/scinetics-data/bin/python
# control: same reader tree, draft catalog (no v3 rows for these datasets: reads go through the v2 fallback)
$P submit_replay.py f12ctl2 8 48 6 $PWD/results/f12-ctl-draft  $S1 $DR f12 --f12-n 150
# (a) candidate2
$P submit_replay.py f12c2   8 48 6 $PWD/results/f12-cand2      $S1 $C2 f12 --f12-n 150
# comparison (per group: n / failed in control / failed in run / digest differences / ids only in one)
python3 compare_f12.py f12-ctl-draft f12-cand2
```
Run the control first (or together on two nodes if the probe has idle cores): each run is one executor job with 6 single-threaded worker processes, lease = 6 workers + 2 = 8 cores, node-12 or the probe's idle node. Stop only by run id: `python3 /nas/nas8/users/wzc/.codex/skills/cluster-resource-executor/scripts/resources.py stop --node <node> --run-id <run-id>` (the run id is printed by `submit_replay.py`). (b) live default later: `$P submit_replay.py f12live 8 48 6 $PWD/results/f12-live - - f12 --f12-n 150` and `python3 compare_f12.py f12-ctl-draft f12-live`.

ETA basis (timed): the earlier control of 2,850 records took 433.7 s at 6 workers. This set is 996 + 150 + 17 x 150 = 3,696 records (nas4 records are read with five patterns): estimate 9 to 12 minutes per run at 6 workers, a guess scaled from that sample; FASTQ records in 996 different units pay the first-read cost of 1.0 to 1.7 s per key on the v2 fallback in the control (about 996 x 1.4 s / 6 = 4 minutes of that), which candidate2 should not need. A tiny run (3 ids per nas4 group, slot-1 reader + draft catalog, 6 records) passed on 13:16Z (`results/f12-tiny2.*`).
