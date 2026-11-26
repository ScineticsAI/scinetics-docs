---
id: T9-20
title: pcqm4mv2、lbdd 的 3D 文件和 SPICE 的构象，能否复用 T9-16 的构象刻面行格式并入化合物包或 ZINC 包，新增多少被表示的构象行？
type: task
status: resolved (driver, 2026-11-12; review Fair/Code PASS, Spec wording fixed and checked by the driver against the ticket text and results/distinct_keys.json)
blocked_by: []
updated: 2026-11-12T12:55Z
jobs: none running (all COMPLETE; run ids in Assets)
---


## Question
T9-16 给出了构象刻面行格式（仅重原子、保留三位小数、上限 64 个重原子）并建成 pubchem-3d、zinc20-3d、pubchemqc 的补丁段。pcqm4mv2（3,378,606 条 3D 构象，无 CID，用 mol block 的 RDKit InChIKey 定身份）、lbdd 的 3D molblock+电荷文件（1,585,751 条）和 SPICE（113,986 条，同一 hdf5 文件在 `source-995e05b92c35` 与 `w1-nonprotein` 各摄入一次）能否沿用该格式，新增多少被表示的行，其中多少分子在包里没有任何构象？

## Expected yield (T9-18 probes)
- pcqm4mv2：平均原子数 29.48（n=881,582，约 26% 的记录，每第 4 个行组）；重原子占比 0.535 与每个重原子行 31.6 B 取自 T9-16 的 pubchem-3d 主段（`numbers.json`）→ 约 1.69 GB 构象文本、约 1.29 B token（T9-16 的 0.765 token/B，n=3,000 的估计）。T9-11 样本（n=30,000）里 55.0% 的键已在 PubChem 包，20.1% 两包都没有；评审抽样（n=4,000）显示后者里约 70% 与 PubChem 键在连接层匹配，所以真正的新分子约 6%。
- lbdd 3D 文件：分子多半已是 PubChem/ZINC 条目的别名，而这些条目会得到 T9-16 的构象：增量小（猜测 < 0.2 GB）。
- SPICE：113,986 条记录，存储 33 GB（T9-09）；有 CID 候选的路径 29,463 个（T9-01）；猜测 ≤ 80 MB。
- 与 T9-16 的额外哈希带（pubchem-3d 另 3 带、zinc 另 1 带，已建未挂接）的重叠必须先核对。

## Acceptance
- 组清单（记录、字节、锚点、桥状态）写在建造前；pcqm4mv2 的 InChIKey→条目命中率用全量而非 n=30,000 样本测出（执行器作业）。
- 账本差额 0；被引用 vs 被表示分列（重原子行数、占该组原子数的比）；所有划分的受保护 InChIKey 检查（对照有效）；许可标记与证据。
- 重放、同种子真重建、字节/token 比（计数或带 n 的估计）。
- 验证命令：账本求和；重放 0 不一致；pcqm4mv2 与已有构象段的条目交集为 0 或有说明。

## Assets
| name | what it is | where | result |
|---|---|---|---|
| group list | written before any extract or join job | `group-list.md` | amendments: none |
| extract pcqm4mv2 | `code/qm_extract.py` (reader.read_batch, RDKit key per mol block, 32 procs) | t9-20-ext-pcq-32-12-0@node-12 | 3,378,606 rows (338 tasks), 33 without InChIKey; earlier attempts at 64/48 cores on four nodes failed with `cpu_cooperative_lease_busy` (no work done) |
| extract lbdd 3D | same, 24 procs, v2 `raw_record` of the 7 3D units | t9-20-ext-lbdd-24-7-0@node-7 | 1,585,751 rows (79 tasks), 0 bad |
| extract SPICE | same, 16 procs, v2 payload | t9-20-ext-spice-16-16-0@node-16 | 113,986 rows (144 tasks); 84,908 multi-component, 2 bad |
| join / ledger / segments | `code/qm_join.py` (DuckDB; key -> cpd-pack item (min CID) else zinc-pack item; screens; segments; ledger) | t9-20-joinb-32-3-0@node-3 (first attempt t9-20-join-32-3-0 failed on a SQL keyword, no output) | 1,211,861 segment rows; `stats/join.json` in the output dir |
| checks | `code/checks20.py` (first run t9-20-chk-24-3-0 stopped by id after a nested-loop join in my own check SQL, fixed) | t9-20-chk3-24-3-0@node-3 | `results/checks20.json` |
| replay | `code/replay20.py`: other read paths (v3 child tables + index; payload floats; h5py on the original hdf5) | t9-20-replay2-pcqm4mv2-4-3-0@node-3 (first run t9-20-replay-pcqm4mv2-4-12-0 failed: pandas missing), t9-20-replay-lbdd-4-16-0@node-16, t9-20-replay-spice-4-12-0@node-12 | 500/500, 500/500, 1,812/1,812; `results/replay-*.json` |
| join controls | `code/control_join20.py`: 11 planted records through the real `qm_join.py` | t9-20-ctl-join-24-3-0@node-3 | 11 of 11 states as expected; `results/control_join.json` |
| same-seed rebuild | extract + join again into new dirs, `code/compare20.py` | t9-20-rb-ext-pcqm4mv2-32-3-0, t9-20-rb-ext-lbdd-32-3-0, t9-20-rb-ext-spice-16-3-0, t9-20-rb-join-32-3-0, t9-20-cmp-8-16-0 | ledger, segment and raw rows identical both ways, 0 differences; `results/rebuild_compare.json` |
| qc overlap sample | `code/qc_overlap20.py` | t9-20-qcov-8-3-0@node-3 | `results/qc_overlap.json` |
| tokens | `code/tokstats16.py` (copy of the T9-16 script, unchanged) | t9-20-tok-4-12-0@node-12 | `results/tokens.json` |
| output | `/nas/nas6/users/wzc/datasets/training-items-v1/t9-20-qm-facets-20261112` (310 MB on disk; work files on nas5 `_t9-20-work`; the `-rebuild`, `-ctl`, `_t9-20-work-rebuild`, `_t9-20-work-ctl` dirs are check copies) | - | segments `seg/conformer3d-{pcqm4mv2,lbdd,spice}`, `ledger/`, `license-registry.json`, `license_retag/retag.json`, `manifest.json` |
| spec page | `data/v1/03-tasks-samples/training-item.md`, diff `scratch/desk/T9-20-spec-page-changes.diff` (copy in `results/`), licence paragraph untouched | - | applied |
| licence | `results/licence-registry.json`, `results/retag-table.json` | - | pcqm4mv2 CLEAN_ALLOW, SPICE CLEAN_ALLOW, lbdd INTERNAL_RESEARCH_USER_APPROVED |

Catalog: v3 `_catalog-v3-draft/units.parquet` (pcqm4mv2, explicit via `L1_V3_CATALOG`) and v2 `_catalog/l1-20261101` (lbdd, SPICE; not in the v3 draft catalog). Every process that imports the l1_v3 reader ran single-threaded (pyarrow cpu/io threads 1).

## Answer
**Content coverage first (cited versus represented).** The three groups hold 5,078,343 L1 records (pcqm4mv2 3,378,606, lbdd 3D files 1,585,751, SPICE 113,986); every record has exactly one ledger state (difference 0 against the catalog counts). **1,211,861 records (23.9%) are represented, as one conformer section on an item that had no conformer or QC geometry before** (pcqm4mv2 797,260 = 23.6%; lbdd 412,789 = 26.0%; SPICE 1,812 = 1.6%). What is in the bodies is the heavy-atom coordinate lines only: 11,751,847 + 8,865,063 + 38,898 = 20,655,808 lines, which is 11.8% of the atoms of pcqm4mv2 (99.6 M), 14.1% of lbdd (62.8 M) and, for SPICE, 0.69% of the atoms of the first conformations and 0.055% of the atoms of all 2,008,126 conformations (only conformation 1 is shown). Hydrogens, bonds, and (lbdd) per-atom charges are not shown. The other 76.4% / 74.0% / 98.4% of the records are only cited by the ledger, each with a reason:

| source | records | rendered | has_geometry (item already has a conformer or QC section) | conn_only (14-char block matches, stereo differs; not attached) | no_item_full_key | duplicate_anchor | protected_key | bad / multi_component |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| pcqm4mv2 | 3,378,606 | 797,260 | 1,886,663 (55.8%) | 471,878 (14.0%) | 209,517 (6.2%) | 8,453 | 4,802 | 33 / 0 |
| lbdd 3D | 1,585,751 | 412,789 | 1,039,585 (65.6%) | 42,448 (2.7%) | 90,388 (5.7%) | 276 | 265 | 0 / 0 |
| SPICE | 113,986 | 1,812 | 25,574 (22.4%) | 508 | 837 | 48 | 297 | 2 / 84,908 (74.5%) |

(source: `stats/join.json`, `results/checks20.json` A_ledger_states.) No held-item state (4) occurred: a held item's key is in the protected register and is caught earlier as `protected_key`.

**Real compression/expansion.** The appended text is new text, so bodies grow: 619,874,262 bytes in total (pcqm4mv2 367,697,405; lbdd 250,974,113; SPICE 1,202,744), about 474.7 M tokens (estimate, Qwen3.5 tokenizer of T9-04, sample n = 3,000 per kind, 1,812 for SPICE: 0.753, 0.785, 0.762 tokens/byte; `results/tokens.json`). Against the L1 stored bytes of the groups (text bytes vs compressed parquet-stored L1 bytes, for context only): 35.6% of pcqm4mv2 (1,033,774,001 B), 10.1% of lbdd 3D (2,485,407,545 B), 0.0035% of SPICE (34,134,531,811 B), 1.6% of the three together (37,653,713,357 B). The T9-18 expectation for pcqm4mv2 (1.69 GB, 1.29 B tokens if every record were rendered) was 4.6 times too high: 4.2x from the rendered share (23.6%) and 1.085x from row size (500 B expected per record vs 461 B per rendered row). Of the 76.4% not rendered, has_geometry is 55.8% (alone worth 2.3x), conn_only 14.0%, no_item_full_key 6.2%, other (duplicate, protected, bad) 0.4%.

**How many molecules had no conformer.** All 1,211,861 sections sit on items with no conformer or QC geometry (item-level intersection with the seven existing geometry segments: 0; the check includes the four former extra bands and `qc_b3lyp`). By full pass over all records (not the n = 30,000 sample): 79.6% of the pcqm4mv2 keys (2,591,051 of 3,254,972 distinct) and 91.6% of the lbdd keys (1,451,829 of 1,584,576) match a pack item by full InChIKey (T9-11's sample said 55.0% + 24.9% = 79.9% for pcqm4mv2). Molecules with no pack item by full key: pcqm4mv2 209,517 records (a further 471,878 match at connectivity level but are other stereoisomers or charge states and are not attached), lbdd 90,388 (+42,448), SPICE 837 (+508).

**Why the has_geometry share is large.** PCQM4Mv2 molecules overlap the PubChemQC B3LYP set that T9-16 already attached. Sample n = 3,000 pcqm4mv2 records whose item has a `qc_b3lyp` section (sha256 order; it covers only items that have such a row): 2,773 (92.4%) have the same elements and heavy-atom coordinates within 0.0015 Angstrom in the same order (346 identical as text). The 227 others were classified by the reviewer (`review.md` item 8): 46 are the same molecule in another frame or atom order, 25 a near-same shape, 156 (5.2% of the 3,000) a genuinely different conformer. So "same geometry" holds for about 92-95% of this sample, and for the remaining ~5% the has_geometry rule drops a different conformer.

**Checks (all from files in `results/` and the output `stats/`).**
- Ledger: counts vs catalog sums 3,378,606 / 1,585,751 / 113,986, difference 0, ids unique (a duplicate id aborts `qm_join.py`), ledger id sets equal raw id sets, segment record ids equal ledger state 1 (0 differences), item ids unique. The SPICE "second ingest" (`w1-nonprotein`) is the same 16 L1 units (equal keys and output dirs), counted once.
- Isolation, all splits (train/dev/test rows: pcqm4mv2 789,268 / 4,000 / 3,992; lbdd 408,642 / 2,016 / 2,131; SPICE 1,796 / 8 / 8): protected register 68,639 keys, held CIDs 38,511. Segment rows with a protected key: 0; on a held CID: 0; rows without a key: 0. Positive controls: 5,364 real records were stopped by `protected_key` (4,802 / 265 / 297), so the protected set is non-empty on these data; a planted protected key on 5 segment rows is flagged 5 of 5; 11 planted records through the real join gave the expected state in 11 of 11 (clean, duplicate winner and loser, protected key, has_geometry, conn_only, no_item, bad, multi, text13 hit, secret). text13 over all 1,211,861 texts: 0 hits; control: only 75 distinct protected texts were available (not 300), appended to 100 real sections per source and split (8 in the small SPICE splits): 100% hits, 0 hits on the real sections. Only the text13 and secret screens ran on the texts; PDB-id screens do not apply to small-molecule sections.
- Replay on other read paths: pcqm4mv2 500 of 500 (v3 child tables + index for text, `reader.raw` for the key), lbdd 500 of 500 (payload floats for text), SPICE 1,812 of 1,812 (the original hdf5 through h5py); every replayed key equals the key of the item the row sits on (0 mismatches).
- Same-seed rebuild: extract and join rerun into new directories (338 + 79 + 144 raw files, no part skipped): raw rows, ledger rows and segment rows identical in both directions (0 differences). The seed 20261112 enters no rule (hash ranks and ties are deterministic), so this shows determinism, not seed sensitivity.
- Base body unchanged: `base_sha256` is copied from the pack tables (cpd `content_sha256` through the T9-16 index, zinc items table), not recomputed here. No final-body hash is stored.

**Decisions.** Built: three conformer segments (kind `conformer3d`, T9-16 row format, spec page statement added). Not built, by rule: stereo-different matches (conn_only), second geometries, multi-component SPICE entries (84,908; what they are was not examined), SPICE conformations 2..k. Licence: pcqm4mv2 CLEAN_ALLOW (OGB page "License: CC BY 4.0"), SPICE CLEAN_ALLOW (Zenodo record metadata `"license": {"id": "cc-zero"}`), lbdd INTERNAL_RESEARCH_USER_APPROVED with licence string unverified (no card with the data; only the MOSES code licence, MIT, was read); strings re-read from the T9-13 evidence files, not retyped.

**Unchecked / open.** The conn_only matches (471,878 pcqm4mv2 records, 42,448 lbdd) could be attached under a connectivity-level rule; I did not, because that would put one stereoisomer's coordinates on another molecule's item. Distinct-key denominators recomputed in `results/distinct_keys.json`. `code/qm_extract.py` has mtime 12:53, after the extract and rebuild jobs (last at 12:36): the only edit after the jobs was appending the two `shortcut:` comment lines at its end (my edit; no earlier copy or job argv copy exists to diff, so this is my statement, not a proof), and the identical rebuild shows no output changed. In `checks20.json` the key `C_control_protected_key_join_finds_NONE_on_real_segment_expected_0` (renamed; value 0 is the expected negative) is not a positive control; the positive controls are `C_control_planted_protected_key_flagged` (5) and the join controls.

## Log
- 2026-11-12T12:55Z (worker) Built, checked and written up; claim time corrected to `date -u` after the desk's note. Review pending (delegate per `review`).
- 2026-11-12T13:25Z (worker) Review fixes applied to the Answer (wording only, no rerun): 4.6x split, QC-overlap classification, 1,585,751, byte-ratio label, mtime statement, denominators file, renamed check key.
