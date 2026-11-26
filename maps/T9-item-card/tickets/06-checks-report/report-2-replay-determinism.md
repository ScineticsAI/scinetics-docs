# T9-06 part 2: rendering replay (check 2) and same-seed determinism (check 3)

Replay rule (PASS: 0 mismatches, n at or above the floor): each item is re-rendered twice from L1 through `ops/l1_v3/reader.py` and compared on sha256 and n_bytes (B lines also on the kept/total facet counts). Recipe/facet code is the builders' own in every replay (only the read path and the sample are new). QUOTED = taken from the builder's Answer, not re-run.

| line | seed | n replayed | mismatches | verdict | how | file state |
|---|---:|---:|---:|---|---|---|
| 1 A text | 908101 | 12,000 | 0 | PASS | T9-06 replay over the line's item tables via reader.py (twice) | regenerated 11-12T07:54Z |
| 2 protein | 908202 | 1,450 | 0 | PASS | T9-06 replay over the line's item tables via reader.py (twice) | regenerated 11-12T07:57Z |
| 3 compound | 908303 | 1,848 | 0 | PASS | T9-06 replay over the line's item tables via reader.py (twice) | regenerated 11-12T07:58Z |
| 4 gene/RNA | 908198 | 2,700 | 0 | PASS | the line's own replay script (T9-07 code dir), run by T9-06 with new seeds; each item re-rendered twice from L1 through ops/l1_v3/reader.py | regenerated 11-12T07:57Z |
| 5 wwPDB | 908623 | 1,168 | 0 | PASS | the line's own replay script (T9-08 code dir), run by T9-06 with new seeds; each item re-rendered twice from L1 through ops/l1_v3/reader.py | regenerated 11-12T08:23Z |
| 6a ZINC20 | 908511 | 3,000 | 0 | PASS | generic hook: replay command(s) taken from the line config/manifest | regenerated 11-12T08:13Z |
| 6b pmc-oa | 908155 | 1,500 | 0 | PASS | T9-06's own A-type replay (reader.py, twice) over the line's item tables | regenerated 11-12T07:51Z |
| 7 small mol | - | 33,949 | 0 | QUOTED | QUOTED from the builder's Answer (T9-11 Answer: main segment 20,567 + patch segment 13,382 items, independent reading path); not re-run by T9-06 | regenerated 11-12T08:04Z |
| 8 protein bridge v3 | - | 250 | 0 | QUOTED | QUOTED from the builder's Answer (T9-10 Answer: TrEMBL 150 of 150 and Swiss-Prot 100 of 100 byte-exact through reader.py (seed 20261112), base body re | regenerated 11-12T08:05Z |
| 9 cell aggregates | - | 18,000 | 0 | QUOTED | QUOTED from the builder's Answer (T9-12 Answer: mtx_reader 30 windows (18,000 records) equal, tab_replay 49 units, fastq replay, render; a replay of w | regenerated 11-12T07:54Z |

Timing: replay jobs ran after the T2-15 `docblock.py` change (2026-11-11 20:59Z); rates are post-change and not comparable with earlier tickets.
ZINC20 (6a): the replay is the builder's OWN `zinc_check.replay` (via `code/zinc_replay_wrapper.py`), not independently re-run; a reviewer's own 400-item run did not finish in 35 minutes. Lines 4 and 5 run each builder's own `replay.py` with new seeds; 6b and lines 1 to 3 use T9-06's replay; lines 7, 8 and 9 are QUOTED.

## Same-seed determinism (what was compared; gaps stated)
- Line 1 A: builder's full second build, 17,216 of 17,216 items+coverage files equal (2026-11-11, QUOTED; not repeated; the A ledger/retag revisions r4, r5 were produced once).
- Line 2 protein: builder rebuilt 2.17M items (2026-11-11); own rebuild this run: 516,086 items in 24 random parts, equal except `recipe_code_sha256`/`build_id` (regenerated 11-12T06:41Z). Gap: about 98.5% of items have no second build.
- Line 3 compound: builder rebuilt 12 units (2026-11-11); own rebuild this run: 4,756,822 items in 12 units (regenerated 11-12T06:43Z), shared columns and facets equal. Gap: side tables, recipe-3 patch and relabel built once.
- Lines 4, 5, 6a, 7, 8, 9: same-seed results QUOTED from the builders' Answers (gene/RNA tables + 25 RNA parts equal; wwPDB fresh rebuild equal in 200 files; ZINC20 43 tranches (6.2% of items) equal; T9-11 main and patch tables equal; T9-10 rebuild check; T9-12 'rebuild' directory); not re-run here. Line 6b: no same-seed check reported.
- Protein different-seed control (T9-04, unit 808a, QUOTED): 71,100 of 1,085,955 hashes differ (6.55%); 35 of a 1,000 sample of the 64,429 non-truncated differences (3.5% of the sample, about 0.2% of the unit if representative) unexplained; never examined further.

