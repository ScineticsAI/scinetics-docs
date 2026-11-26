# T9-19 review (independent reviewer, fresh context)

Dispatched 2026-11-12T14:50Z (`date -u`), finished 2026-11-12T15:21Z. Read-only; no reader calls by me (no L1/L2/pack/catalog writes; the pubchemqc credentials record was not touched). Own scripts and outputs are in the session scratchpad, not in the ticket.

## Verdict
- Fair: PASS (wording fixes below)
- Spec: FAIL (wording/spec-page only; no code or number changes needed)
- Code: PASS (two notes)

## Must-fix (wording or record only; none changes a number)
1. Spec page vs ledger: the `rel-pack` paragraph says repository files, logs and notes get state `not_a_table_row`. In the build all 6,111 `no_domain_key` records have kind `row`, including ~4,469 non-csv/tsv files (my count by extension: pdf 3,416; pdb 982; ipynb 15; log 7; other 49) and only 4 are `not_a_table_row`. Fix the spec sentence (repository files without a domain land in `no_domain_key`) or the code. The group list already says "includes the repository files", the spec page does not.
2. Answer, `no_domain_key` sample: "n=400: 293 + 108" sums to 401. No result file for this sample exists in `results/` (only `epi_random_sample.json`, which is the bytes sample). Commit the sample file and correct the counts. My population check supports the estimate: csv 1,342 + tsv 300 = 1,642 of 6,111 = 26.9% (full count, not a sample). Quote 1,642 and drop "about 1,650 from n=400".
3. Answer, bytes paragraph: "higher because the section lines carry the protein sequences" does not explain epistasis (3.06 GB vs 2.42 GB bound; epistasis lines carry no sequence over 120 chars). The causes are 868 B/row (n=6,000) vs 822 B and the held share 11.8% (467,332/3,971,074) vs the assumed 25.7%. State that.
4. Planted control wording: `seq_planted_control` is `x in reg` for an element taken from `reg`, so it is true by construction (checks_main_*.json). Say that the control that has power is the held sets (451,149 and 467,332 flagged). For AlphaSeq (0 held) see item (3) below: my independent screen supports the zero, but the Answer's "rests on that same check being shown to flag" is only true through jglaser/epistasis. No molecule planted control exists either; held 24,215/47,265 flagged is the control. Reword "planted" to what was done.
5. `results/code_sha256.json` is stale for `c2_replay.py` and `c3_tokens.py` (both edited 15:14Z, after hashing). `replay_main.json` and `tokens_main.json` (14:45Z) ran an earlier version; the `*_draft100.json` reruns ran the new one. Re-hash and say which result ran which version.
6. No manifest/build record in the output root (code hash of `relib.py`, seed, catalog path, `licence_use`). The task asks for `licence_use` in the manifest; it exists only in `licence-registry.t919.json` and `licence-retag.t919.json`. Write it. Also the appended `seg/` tables carry no `recipe_code_sha256` column; they were built at 14:12Z, before `relib.py` changed (14:14Z). The same-seed rebuild with the current `relib.py` gives equal tables (my own EXCEPT: 0 rows both ways on seg, items, ledger), so the output is what the final code produces, but the recorded hash exists only for items. Record this.

## Axis notes
### Fair
- Ledger: recomputed from `ledger/final/*.parquet`: record_id unique; jglaser 3,673,458; aseq 3,411,816; bindingdb 3,237,052; epistasis 3,971,074 rows plus 13 records in unreadable units that have no per-record ledger rows (counted by unit; catalog says 3,971,087). Denominators equal the v2 catalog sums and T9-18 `groups.csv` (BindingDB remainder 3,237,052 - 1,553,846 = 1,683,206). Total 14,293,413. Rendered 1,265,484 / 1,705,870 / 3,497,627 / 144,329 match `ledger.json`; state sums match. BindingDB: `stereo_layer_held` 1,063,289 is in the Answer and not rendered (seg `match_level` is `full` for all 88,820 sections); 1,063,289 + 144,329 + 43,062 + 8,643 = 1,259,323 = candidates.
- Aliases: the builder compares an 8-byte blake2b of the row fields per (file, ordinal) (`e1_extract.py` lines 52, 72). I compared directly, all payload fields, no hash: jglaser B vs A 1,836,729 of 1,836,729 equal on all 6 keys (seq, smiles, smiles_can, affinity_uM, neg_log10_affinity_M, affinity); AlphaSeq 1,705,908 of 1,705,908 equal on all 10 keys. The Answer wording "compared by a hash of the row payload" is accurate; "identical" is confirmed.
- Protected sequences, own screen from raw L1 (sequence-line sha256, streamed against `seqB_full.json`, 26.8M entries): jglaser 662,016 rendered rows: 0 hits; 247,647 held rows: all 534 distinct hashes hit. AlphaSeq 415,925 rendered rows (83,455 distinct sequences): 0 hits. Epistasis 751,876 rendered rows (324,033 distinct sequence-column hashes): 0 hits; 96,567 held rows: 79,496 hashes hit. Samples are the first 4 jglaser parts / 6 random AlphaSeq files / 6 random units with more than 20,000 records, so not uniform; all above the 20,000 minimum. Limit: exact full-line hash only, same convention as the register; a padded or trimmed variant of a protected sequence would not be caught (the register's design, not this ticket's).
- Molecules (own join of `rec/*` with `idx/protected_keys.parquet`): rendered 0 full-key hits in both groups; held all hit (24,215; 47,265). Connectivity-level overlap with the register among rendered: BindingDB 605 (reported), jglaser 9,625 (not reported in the Answer; add one line).
- Same-domain exposure: 372,900 epistasis rows in 70 domains with a protected row are rendered (counted only). This follows the map's 2026-11-11 weakened isolation line, but ProteinGym stability assays overlap Megascale data; leave to the human as an open item.
- Tokens: my recount (Qwen3.5 tokenizer, own seed, n=200 sections each): ligand_affinity 0.510 tokens/byte (Answer 0.515), bdb_measure 0.379 (0.384). Not recounted: aseq, stab (needs reader). Sum of the four estimates = 2.966 B tokens, matches "about 2.97 B". Byte sums 964,815,962 and 4,627,252,559 re-add; 1.61x vs 2.876 GB is flagged as not like with like. Low information per token for epistasis (0.72) is flagged.
- Truncation counts equal the ledger (jglaser 3,804 + 13,054; BindingDB 43,062).
- Percentages 46.27% and 24.79% re-derived.
- Time stamps in the Answer/Log are `date -u` style. Lean-dev rule: note only.

### Spec
- Cited vs represented is in the first paragraph; no "covered" for citation. Nit: aliases are described as "represented through the first copy", which is a representation claim on rows not rendered; say "alias of canonical, not rendered".
- Must-fix 1 and 2 above. Also the group list says candidates 1,259,323 for BindingDB "a part match on the connectivity layer only and say so in the text"; the later hold makes that stale (group list is a pre-build record, but add a one-line note).
- Spec diff `scratch/desk/T9-19-spec-page-changes.diff`: already applied (reverse dry-run detects it; 4 of 4 hunks); no dates, versions or progress statements in added text.
- Licence: tag class, string and evidence for C02/M03/M04/M05 equal `licence-retag-sources.json` (all four checked equal in code); tags in seg/items tables: INTERNAL_RESEARCH_USER_APPROVED for ligand_affinity (738,348), bdb_measure (88,820), aseq (255,426); CLEAN_ALLOW for stab (243,338).
- Replay shares the rendering rules with the builder: stated in the Answer. The reader runs with `L1_V3_CATALOG` set explicitly (setdefault to the draft path) and falls back to v2 units; stated.

### Code
- Same-seed rebuild is real: rebuild directory has its own rec/resolve/part/seg built 14:15-15:02Z by `rebuild_driver.py` from L1 (E1 through ledger); my EXCEPT comparison: 0 differing rows both directions for seg_ligand_affinity, seg_bdb_measure, items aseq, items stab and all four ledgers; `same_seed.json` has 16 entries all equal. It shows determinism, not correctness. The seed only orders lines for the cap, as stated.
- Item code hash `f90d6922...` equals the sha256 of `relib.py` now.
- `relib.line_bdb` still has a connectivity-only branch; unreachable after the hold. Harmless.
- `c1_checks.py` assertion `h == 0 and n2 > 0 and h2 == n2 or g == "open-alphaseq" and h == 0` is sound.

## Open items for the human
- Same-domain epistasis rows (372,900) rendered next to protected rows; and 9,625 + 605 rendered rows share a connectivity layer with a protected molecule. Both are counted, not held.
- Release of the 1,063,289 `stereo_layer_held` BindingDB records.
- About 1,642 csv/tsv rows in `no_domain_key` (26.9% of the bucket).

## Skipped
Did not recount aseq/stab tokens or rerun the reader replay (no reader calls made); my sequence screens use samples, not all rows; did not re-add the per-kind byte ratios against L1 stored bytes.
