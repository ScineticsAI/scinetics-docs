# Report 5 - final refresh: T9-14, T9-15, T9-16, T9-17 (new lines)

Generated 2026-11-12T16:23:36Z (UTC) by `code/make_report_refresh.py` from `/nas/nas3/users/wzc/datasets/training-items-v1/t9-06-checks-20261111/refresh/l14..l17.json` (produced by `refresh/refresh_line.py`, one executor run per line, all on node-12 at the margins, leases = pool/duckdb threads actually used). Where numbers come from. Recounted by this script from pack tables and ledger parquet: all counts, bytes, ledger states, shares. Read from files: the builders' result JSON ('builder file'), the T9-18 `summary.json` and `reconcile_t906.csv` (represented 5.88% / 6.02%), `coverage.json` and `l1bytes.json` of this ticket. Parsed from ticket Answer text ('Answer says'): the figures in the comparison tables. TYPED or QUOTED (not recomputed): the two scope sizes 86,571,640 and 46,816,118 used in two T9-17 cross-checks (typed from the T9-17 Answer), the gene/RNA before-count 46,900,290 (typed; = 46,813,945 RNA + 86,345 genes in `compress_final_f.json`), the T9-15 expansion paragraph's 0.25 and 92.1 GB L1 bytes and its token estimates (+90.9 per item, about +11.3 B), the T9-14 token count (manifest), the builders' token figures in T9-17 (estimates). Every other number in the report is generated.

**What the replays prove.** The builder replay scripts were run UNCHANGED (their JSON output redirected into the checks dir, nothing written to the packs or tickets). They show that the read path (reader or direct L1 part read) and the renderer reproduce the stored bytes and that a same-seed rebuild equals the build. They do not show that the recipe is right, and the T9-14 `check_v4`, T9-15 `e1_replay` and T9-16 `replay_append` use the builders' own renderer functions (stated in the tickets).
**Catalogs actually read.** Only `replay_append` (T9-16, incl. bands) and `replay_gene3` (T9-17) go through the reader; they ran with `L1_V3_CATALOG=/nas/nas3/users/wzc/datasets/_catalog-v3-draft` set explicitly and the reader printed that CATALOG. `e1_replay`, `check_v4`, `replay_struct`, `replay_afdb`, `replay17`, `checks17` and `d1_iso_check` read L1 part files or pack tables directly (column 'what it really read'); the env variable was set for them but not used. My recounts read pack tables and ledger parquet only. The live-default replay is report 6.

**Earlier ten lines.** Not re-run: the top-level manifests of their packs have mtimes up to 2026-11-12 06:28Z (cellagg) and 03:33Z (others), before the coverage run of 07:38Z and the checks of 08:53Z; the only change is that the gene/RNA headline now uses T9-17 (section 5). Their reports 1-4 are unchanged.

## 0. Coverage headline: without bands and including bands

Denominator: the T9-01 inventory total 75,613,866,371 L1 records (`coverage.json` global, difference 0). Counting rules unchanged: 'referenced' = a record whose content is in an item body, or (facet lines) a record whose rendered text is in a body; merged members and aggregate-cited records are NOT counted. The new lines are in groups no earlier line covers (stitch, pubchem-cid, w1-nonprotein, pubchemqc, ppiref, PLINDER, proteina, pubchem-3d, zinc20-3d), so the additions are not double counted (one ledger state per record).

| component | records | share of total | basis |
|---|---|---|---|
| Earlier ten lines (report 1, `coverage.json`) | 3,969,877,810 | 5.2502% | referenced_by_an_item_in_a_line_ledger |
| T9-17 replaces T9-07 on scope S: item records 49,016,759 - old gene/RNA referenced 57,071,356 | -8,054,597 | -0.0107% | item records only; merged members (sequence not in a body) stay cited |
| T9-14 stitch: pair_shown + pair_collapsed rows | 2,233,935 | 0.0030% | link rows with a rendered (compound, UniProt) line |
| T9-15 pubchem-cid: rows in states 'rendered*' | 358,517,102 | 0.4741% | title, date, synonym, PMID rows whose text is in a body |
| T9-15 w1-nonprotein: rows in states 'rendered*' or 'counted*' | 276,644,843 | 0.3659% | includes 269,391,438 BioAssay result rows that appear only as per-CID counts and 1,107,718 spectra rows counted |
| T9-16 qc_b3lyp: ledger state 1 (rendered) | 3,507,725 | 0.0046% | records with a rendered section |
| T9-16 ppi_interface: ledger state 1 (rendered) | 1,820,637 | 0.0024% | records with a rendered section |
| T9-16 plinder_system: ledger state 1 (rendered) | 1,125,734 | 0.0015% | records with a rendered section; PLINDER rows are annotation/measurement lines |
| T9-16 afdb_train: ledger state 1 (rendered) | 11,262,673 | 0.0149% | records with a rendered section |
| T9-16 conformer3d-pubchem-3d: ledger state 1 (rendered) | 25,456,217 | 0.0337% | records with a rendered section |
| T9-16 conformer3d-zinc20-3d: ledger state 1 (rendered) | 27,565,223 | 0.0365% | records with a rendered section |
| **Without bands** | 4,669,957,302 | 6.1761% | sum of the rows above |
| T9-16 bands (attached): pubchem-3d: rev2 state 1 101,831,345 - main 25,456,217 = 76,375,128; zinc20-3d: rev2 state 1 55,129,484 - main 27,565,223 = 27,564,261 | 103,939,389 | 0.1375% | generated 3D coordinate text, not source text |
| **Including bands** | 4,773,896,691 | 6.3135% |  |

**Two definitions, both printed.** *Item-referenced* (T9-06 definition): a record named by a rendered line of an item body; the T9-15 BioAssay result rows that appear only as per-CID counts are counted, merged RNA/GO members and lookup records are not. *Represented* (T9-18 definition, the desk's primary): a record whose own content is in a body or is exactly reconstructible from a rendered row (merged members, lookups, BindingDB records behind the activity facets); count-only aggregates (BioAssay per-CID counts, T9-12, Rfam regions) are cited-only. Both are read from ledgers; the second is read from the T9-18 `summary.json` and `reconcile_t906.csv`.

| definition | without bands (records / share) | share | including bands (records / share) |
|---|---|---|---|
| item-referenced (T9-06) | 4,669,957,302 | 6.1761% | 4,773,896,691 / 6.3135% |
| represented (T9-18, summary.json status_records.built + built_not_attached_records) | 4,444,650,201 | 5.8781% | 4,548,589,590 / 6.0155% |

**Reconciliation (T9-18 `reconcile_t906.csv`, recounted here as the sum of its non-zero groups).** The gap of -225,307,101 records between the two definitions is fully explained by five groups:

| group | represented (T9-18) | item-referenced (T9-06) | difference | cause |
|---|---|---|---|---|
| bindingdb | 1,553,846 | 0 | +1553846 | I count the 1,553,846 distinct BindingDB records behind the activity facets (T9-05); T9-06 lists them as an external facet source outside its headline |
| nas4-supplemental | 57,075,583 | 49,016,759 | +8058824 | I count 8,058,824 merged-into-other-row / lookup / merged-member records as represented (content reconstructible from a rendered row); T9-06 does not |
| source-0975d15c28a0 | 109,469,219 | 109,437,805 | +31414 | I count 31,414 merged-into-other-row / lookup / merged-member records as represented (content reconstructible from a rendered row); T9-06 does not |
| source-545bc49813eb | 183,519,640 | 149,079,387 | +34440253 | I count 34,440,253 merged-into-other-row / lookup / merged-member records as represented (content reconstructible from a rendered row); T9-06 does not |
| w1-nonprotein | 7,253,405 | 276,644,843 | -269391438 | T9-06 counts 269,391,438 BioAssay result rows that appear only as per-CID counts; I file them as cited-only |

Check: 4,669,957,302 (item-referenced, this report) -225307101 (five groups) = 4,444,650,201; T9-18 represented = 4,444,650,201: equal. T9-06's strict variant (BioAssay count-only rows removed) is 4,400,565,864 (5.8198%); adding merged members, lookups and BindingDB gives T9-18's figure.

## 1. T9-14 STITCH facets (pack `t9-14-stitch-facets-20261112`, cpd-pack 4, segment `items/v4`)

**Cited vs represented (stitch group, 7,737,384,724 L1 records).** The ledger `hc700-state.parquet` has 185,180,346 rows (score >= 700); the other 7,552,204,378 records are below the threshold or table exclusions (ticket table). Represented in a body: `pair_shown` 2,233,623 + `pair_collapsed` 312 = **2,233,935 rows = 0.0289% of the group** (1.2064% of the hc rows). Everything else is evidence-backed exclusion, cited only.

| hc ledger state | rows (recounted) |
|---|---|
| chem_ambiguous | 72,798,434 |
| chem_unmapped | 91,539,210 |
| pair_collapsed | 312 |
| pair_cut_by_cap | 5,628,901 |
| pair_shown | 2,233,623 |
| prot_ambiguous | 166,649 |
| prot_unmapped | 12,813,217 |

**Counts (recounted from `items/v4`).** 68,671 items, 68,671 distinct item ids, 181,268,564 body bytes, 181,268,564 chars; `license_verdict`: {'INTERNAL_RESEARCH_USER_APPROVED': 68671}; rebuild (`items/rebuild`) joined on item_id: 68,671 rows, 0 differing `content_sha256`. Tokens QUOTED from the manifest (builder count with the Qwen3.5 replica tokenizer): 84,157,420.

**Licence.** Tag classes of the patch retag table: {'INTERNAL_RESEARCH_USER_APPROVED': 68671}; manifest `licence_use` = "internal non-commercial research only"; item table `license_verdict` as above (INTERNAL_RESEARCH_USER_APPROVED for all 68,671 items; no CLEAN_ALLOW item in this pack). T1-19 registry and R6 not touched.

**Isolation.** v4 items whose CID is in the hold list: 646 (builder: 646 items rebuilt WITHOUT base lines, so the join must equal it). Secrets screen on the 1,713 dumped bodies: hits none (counts only).

**Replay / determinism (builder script, unchanged).**
| script | what it really read | rc | s | cores | result |
|---|---|---|---|---|---|
| check_v4 | direct read of unit dirs + pack tables; env set, not used | 0 | 59.3 | 1 | bodies 3,359, mismatches 0; rebuild differing 0; protected-key bodies 0 |

**Compression / expansion as the ticket Answer gives it.** Expansion, not compression: the STITCH section adds text to 68,671 compound bodies. Answer vs recount:

| what | Answer says | JSON / recount | source | verdict |
|---|---|---|---|---|
| compound items with STITCH facets | 68671 | 68671 | recount items/v4 | same |
| shown lines | 1542648 | 1542648 | ledger-summary.json shown_lines | same |
| body bytes | 181268564 | 181268564 | recount items/v4 n_bytes | same |
| tokens (exact, builder) | 84157420 | 84157420 | manifest.json counts.tokens | same |
| represented link rows (shown+collapsed) | 2233935 | 2233935 | recount ledger | same |
| distinct (CID, UniProt) pairs | 6328128 | 6328128 | ledger-summary.json pairs | same |
| L1 records of the group | 7737384724 | 7737384724 | T9-01 inventory sum | same |
| legacy-recipe bytes of the same CIDs | 137265781 | 137265781 | recount items/legacy n_bytes | same |
| added bytes over legacy | 44002783 | 44002783 | recount | same |

## 2. T9-15 PubChem-CID and w1-nonprotein facets (pack `t9-15-cpd-facets-20261112`, cpd-pack 5, segment `items/final`)

**Cited vs represented.** pubchem-cid: 1,335,098,764 L1 records cited (ledger difference 0): 667,549,382 are retired duplicate copies of the canonical tables, 667,549,382 canonical rows, of which 358,517,102 rows (53.7065%) have their text in a body (states beginning `rendered`, summed over the canonical tables from `ledger.json`). w1-nonprotein: 391,908,169 records cited over 88 families (difference 0); rows in states beginning `rendered` or `counted` (own content, counted in the per-CID BioAssay aggregate, or counted in the spectra facets): 276,644,843 (70.5892%); of these 269,391,438 BioAssay result rows only appear as per-CID counts (not individual outcomes).

The ledger arithmetic was recomputed against the T9-01 inventory: pubchem-cid catalog 1,335,098,764 = inventory 1,335,098,764 (equal); w1-nonprotein catalog 391,908,169 = inventory 391,908,169 (equal). T9-15 keeps its ledger as JSON only (no row-level parquet), so the per-row structure check of the earlier lines does not apply.

**Counts (recounted from `items/final`).** 124,625,685 items (124,625,685 distinct ids), 119,051,559,981 body bytes, 119,051,428,262 chars, split {'dev': 622954, 'test': 622193, 'train': 123380538}, `license_verdict` {'INTERNAL_RESEARCH_USER_APPROVED': 124625685}, `withheld_license` sum 0; facet rows in `facets/final`: 367,415,931. Same-seed rebuild (`items/rebuild3`, 8 of 360 units) joined on item_id: 3,314,679 rows, 0 differing `content_sha256`.

**Licence.** Registry tags per source: {'pubchem-cid': 'INTERNAL_RESEARCH_USER_APPROVED', 'chebi': 'CLEAN_ALLOW', 'chembl-37': 'INTERNAL_RESEARCH_USER_APPROVED', 'coconut': 'INTERNAL_RESEARCH_USER_APPROVED', 'gnps': 'INTERNAL_RESEARCH_USER_APPROVED', 'massbank': 'INTERNAL_RESEARCH_USER_APPROVED', 'pubchem-bioassay': 'INTERNAL_RESEARCH_USER_APPROVED'}; manifest `licence_use` = "internal non-commercial research only". Items: INTERNAL_RESEARCH_USER_APPROVED 124,625,685 (all items carry that class because PubChem bases do).

**Isolation.** Builder script `d1_iso_check.py` re-run unchanged: see replay table (text13 positive control and held-key join are inside its JSON); secrets screen on the 4,103 dumped bodies: hits none.

**Replay / determinism (builder scripts, unchanged).**
| script | what it really read | rc | s | cores | result |
|---|---|---|---|---|---|
| e1_replay | direct read of L1 records/part-*.parquet (glob); env set, not used | 0 | 37.2 | 1 | {"sample_items": 3000, "seed": 20261113, "items_with_rendered_facets": 3000, "fragments_checked_equal": 8416, "fragments_checked_different": 0, "fragments_skipped_record_not_found": 0, "per_kind": {"p |
| d1_iso_check | pack tables + text13 data; env set, not used | 0 | 4.1 | 8 | {"text13": {"protected_items": 166546, "grams": 2769982, "positive_control": {"texts_tested": 300, "hit_exact": 300, "stream_items_scanned": 14951}, "dumped_bodies_ext_screened": {"n": 7443, "hit_exact": 0}}, "inchikey_c |

e1_replay (N=3000, seed 20261113 as the ticket): sampled 3,000, fragments equal 8,416 / different 0, whole appended texts equal 2,856 of 2,856. d1_iso_check: text13 positive control 300 of 300 hit_exact, dumped bodies re-screened 7,443 hit_exact 0, held-key items extended 0.

**Compression / expansion as the ticket Answer gives it.** Expansion (+23.7% bytes on the T9-05 bodies; added text 0.25 of the 92.1 GB L1 bytes the Answer names, not recomputed); tokens +90.9 per item from a hash sample of 7,443 and about +11.3 B in total are builder ESTIMATES (Qwen3.5 replica tokenizer), not recounted here.

| what | Answer says | JSON / recount | source | verdict |
|---|---|---|---|---|
| compound items with facets | 124625685 | 124625685 | recount items/final | same |
| bytes added | 22778881130 | 22778881130 | results/c1_summary.json ext_bytes | same |
| base bytes | 96272678851 | 96272678851 | results/c1_summary.json base_bytes | same |
| final bodies bytes | 119051559981 | 119051559981 | recount items/final n_bytes | same |
| base + added = final | 119051559981 | 119051559981 | arithmetic on c1_summary vs recount | same |
| pubchem-cid rows with text in bodies | 358517102 | 358517102 | ledger.json states 'rendered*' | same |
| w1 rows rendered or counted | 276644843 | 276644843 | ledger.json dispositions 'rendered*' + 'counted*' | same |
| w1 BioAssay result rows only as per-CID counts | 269391438 | 269391438 | ledger.json | same |

## 3. T9-16 structure and complex facets (pack `t9-16-facets-20261112`, patch segments, attached)

**Cited vs represented.** Every ledger state counts one L1 record (raw counts below; state 1 = rendered in all T9-16 ledgers, other codes differ per ledger and are explained in the builder scripts). 'Segment rows' = items gaining text.

| kind | ledger records | state 1 (rendered) | segment rows | appended bytes | lines kept | rows truncated | license_id |
|---|---|---|---|---|---|---|---|
| qc_b3lyp | 3,982,415 | 3,507,725 | 3,507,725 | 2,336,858,900 | 49,604,591 | 0 | {'pubchemqc-b3lyp': 3507725} |
| ppi_interface | 4,763,030 | 1,820,637 | 215,271 | 137,171,768 | 1,820,637 | 5,732 | {'ppiref': 215271} |
| plinder_system | 1,716,932 | 1,125,734 | 149,083 | 232,352,280 | 1,125,734 | 9,010 | {'plinder': 149083} |
| afdb_train | 67,401,532 | 11,262,673 | 5,686,394 | 1,552,385,408 | 0 | 0 | {'proteina-index': 5686394} |
| conformer3d-pubchem-3d | 147,089,609 | 25,456,217 | 25,456,217 | 19,746,305,899 | 624,496,997 | 0 | {'pubchem': 25456217} |
| conformer3d-zinc20-3d | 810,395,542 | 27,565,223 | 27,565,223 | 17,990,028,096 | 640,319,472 | 0 | {'zinc20': 27565223} |

Ledger states (raw): qc_b3lyp: {'1': 3507725, '2': 5, '3': 245434, '4': 7712, '8': 2889, '9': 218650}; ppi_interface: {'1': 1820637, '2': 2600, '3': 8153, '4': 353138, '6': 2202262, '7': 157075, '8': 219165}; plinder_system: {'1': 1125734, '2': 125, '3': 6236, '4': 584837}; afdb_train: {'1': 11262673, '2': 31071059, '3': 5353, '5': 6586239, '8': 4, '10': 18476204}; conformer3d-pubchem-3d: {'1': 25456217, '2': 17, '4': 15097, '5': 110321808, '6': 11296470}; conformer3d-zinc20-3d: {'1': 27565223, '2': 151, '3': 12037313, '4': 489, '5': 759742663, '6': 11049703}

**Licence.** Retag rows per kind: [('afdb_train', 'INTERNAL_RESEARCH_USER_APPROVED', 5686394), ('conformer3d-pubchem-3d', 'INTERNAL_RESEARCH_USER_APPROVED', 25456217), ('conformer3d-zinc20-3d', 'INTERNAL_RESEARCH_USER_APPROVED', 27565223), ('plinder_system', 'INTERNAL_RESEARCH_USER_APPROVED', 149083), ('ppi_interface', 'INTERNAL_RESEARCH_USER_APPROVED', 215271), ('qc_b3lyp', 'CLEAN_ALLOW', 3507725)]; manifest `licence_use` = "internal non-commercial research only". Classes: pubchemqc B3LYP CLEAN_ALLOW (CC BY 4.0); PubChem, ZINC20, ppiref, PLINDER, proteina INTERNAL_RESEARCH_USER_APPROVED (T9-13). Per-kind `license_id` counts in the table above.

**Isolation.** Builder controls (`results/controls2.json`) QUOTED, not re-run (planted records through the real `join_cpd.py`: states 4,4,4,1,3,9,8 as expected). Secrets screen on a hash sample of the segment text: qc_b3lyp: 6848 screened, hits none; ppi_interface: 398 screened, hits none; plinder_system: 291 screened, hits none.

**Replay / determinism (builder scripts, unchanged).**
| script | what it really read | rc | s | cores | result |
|---|---|---|---|---|---|
| replay_append qc_b3lyp | reader.py, catalog = draft (CATALOG printed by the run) | 0 | 185.9 | 1 | 500 identical of 500 |
| replay_append conformer3d-pubchem-3d | reader.py, catalog = draft (CATALOG printed by the run) | 0 | 26.1 | 1 | 500 identical of 500 |
| replay_append conformer3d-zinc20-3d | reader.py, catalog = draft (CATALOG printed by the run) | 0 | 26.7 | 1 | 500 identical of 500 |
| replay_struct ppi_interface | direct read of L1 records/part-*.parquet (ppi) and the shared PLINDER copy; env set, not used | 0 | 32.1 | 1 | 400 identical of 400 |
| replay_struct plinder_system | direct read of L1 records/part-*.parquet (ppi) and the shared PLINDER copy; env set, not used | 0 | 14.4 | 1 | 400 identical of 400 |
| replay_afdb | direct read of L1 member files (records/part-*.parquet); env set, not used | 0 | 45.1 | 1 | 300 identical of 300 |

**Compression / expansion as the ticket Answer gives it.** Expansion: appended text is new text (see ratio column). Answer vs recount:

| what | Answer says | JSON / recount | source | verdict |
|---|---|---|---|---|
| pubchemqc B3LYP: appended bytes (GB, 3 decimals as written) | 2.337 | 2.337 | recount seg n_bytes | same |
| pubchemqc B3LYP: ratio to L1 stored bytes (%) | 11.3 | 11.3 | recount / L1 bytes 20,687,319,210 (l1bytes.json by_group or group-numbers.csv catalog-v3). Answer cell: 11.3% | same |
| pubchemqc B3LYP: items gaining text | 3507725 | 3507725 | recount seg rows | same |
| ppiref: appended bytes (MB, 0 decimals as written) | 137.0 | 137.0 | recount seg n_bytes | same |
| ppiref: ratio to L1 stored bytes (%) | 0.51 | 0.51 | recount / L1 bytes 26,875,273,012 (l1bytes.json by_group or group-numbers.csv catalog-v3). Answer cell: 0.51% | same |
| ppiref: items gaining text | 215271 | 215271 | recount seg rows | same |
| PLINDER: appended bytes (MB, 0 decimals as written) | 232.0 | 232.0 | recount seg n_bytes | same |
| PLINDER: ratio to L1 stored bytes (%) | 0.94 | not recomputed: the PLINDER group spans several inventory sources and the Answer names no byte figure | Answer cell: 0.94% | NOT RECOMPUTED |
| PLINDER: items gaining text | 149083 | 149083 | recount seg rows | same |
| proteina-training-index: appended bytes (GB, 3 decimals as written) | 1.552 | 1.552 | recount seg n_bytes | same |
| proteina-training-index: ratio to L1 stored bytes (%) | 41.1 | 41.1 | recount / L1 bytes 3,780,821,397 (l1bytes.json by_group or group-numbers.csv catalog-v3). Answer cell: 39.2% of 3,962,816,295 B (all files of the five member directories, the group-list basis); 41.1% of 3,780,821,397 B (`records/*.parquet` only, the T9-06 `l1byte | same |
| proteina-training-index: items gaining text | 5686394 | 5686394 | recount seg rows | same |
| pubchem-3d: appended bytes (GB, 2 decimals as written) | 19.75 | 19.75 | recount seg n_bytes | same |
| pubchem-3d: ratio to L1 stored bytes (%) | 11.5 | 11.5 | recount / L1 bytes 171,946,548,056 (l1bytes.json by_group or group-numbers.csv catalog-v3). Answer cell: 11.5% | same |
| pubchem-3d: items gaining text | 25456217 | 25456217 | recount seg rows | same |
| zinc20-3d: appended bytes (GB, 2 decimals as written) | 17.99 | 17.99 | recount seg n_bytes | same |
| zinc20-3d: ratio to L1 stored bytes (%) | 4.9 | 4.86 | recount / L1 bytes 370,436,370,382 (l1bytes.json by_group or group-numbers.csv catalog-v3). Answer cell: 4.9% | same |
| zinc20-3d: items gaining text | 27565223 | 27565223 | recount seg rows | same |

## 3b. T9-16 bands (pubchem-3d bands 1-3, zinc20-3d band 1) - attached to the T9-16 pack as separate patch segments (README_attached.txt: moved from `t9-16-facets-bands-spec-20261112` into `t9-16-facets-20261112` on 2026-11-12, manifest 11:52Z)

Counted and checked like the main segments; in the headline they are shown on a separate line ("including bands"). Segment recount: conformer3d-pubchem-3d-band1: 25,461,062 rows, 19,748,279,764 bytes; conformer3d-pubchem-3d-band2: 25,456,318 rows, 19,745,397,659 bytes; conformer3d-pubchem-3d-band3: 25,457,748 rows, 19,747,899,219 bytes; conformer3d-zinc20-3d-band1: 27,564,261 rows, 17,989,140,080 bytes. Ledger rev2 (nested bands, one state per record): pubchem-3d: 147,089,609 rows, states {'1': 101831345, '2': 50, '4': 60482, '6': 45197732} (builder file: {'1': 101831345, '2': 50, '4': 60482, '6': 45197732}); zinc20-3d: 810,395,542 rows, states {'1': 55129484, '2': 304, '3': 24068243, '4': 998, '5': 709099781, '6': 22096732} (builder file: {'1': 55129484, '2': 304, '3': 24068243, '4': 998, '5': 709099781, '6': 22096732}). Builder numbers equal the recount for rows/bytes/heavy atoms/lines/truncated: 24 of 24 cross-checks equal. Band bodies are generated 3D coordinate text (computed conformers), not source text.

**Replay (builder `replay_append.py`, unchanged):**
| script | what it really read | rc | s | cores | result |
|---|---|---|---|---|---|
| replay_append conformer3d-pubchem-3d-band1 | reader.py, catalog = draft (CATALOG printed by the run) | 0 | 32.8 | 1 | 500 identical of 500 |
| replay_append conformer3d-pubchem-3d-band2 | reader.py, catalog = draft (CATALOG printed by the run) | 0 | 34.0 | 1 | 500 identical of 500 |
| replay_append conformer3d-pubchem-3d-band3 | reader.py, catalog = draft (CATALOG printed by the run) | 0 | 30.6 | 1 | 500 identical of 500 |
| replay_append conformer3d-zinc20-3d-band1 | reader.py, catalog = draft (CATALOG printed by the run) | 0 | 23.1 | 1 | 500 identical of 500 |

## 4. T9-17 gene/RNA merging (pack `t9-17-gene-rna-merge-20261112`, FINAL_SET trees `items-f`, `items-gf`, `ledger-f`, `coverage-t917`)

**Cited vs represented (scope S = 86,571,640 L1 records; `coverage-t917`, 17,823,138 ranges, structure: gaps 0, overlaps 0, bad starts 0; row_hi inclusive: 1).**

| disposition | records |
|---|---|
| item | 49,016,759 |
| excluded | 19,420,899 |
| aggregated | 10,075,158 |
| merged | 8,058,824 |

Largest reasons: item|rna-pack-v1 item unchanged: 35,666,626; excluded|alias_of_canonical: 14,838,048; item|: 10,257,411; aggregated|family aggregate of the region rows (count, sequences, bit-score range, truncated) in the rfam-family item; region coordinates are not rendered: 10,070,931; merged|near-identical sequence listed in the representative entry (substitutions in the member table): 7,566,044; item|rna-pack-v2 merged or linked entry (representative): 3,088,495; excluded|no_anchor: 2,885,141; excluded|facet_truncated: 945,512; excluded|out_of_recipe: 714,138; merged|identical sequence listed in the representative entry: 492,780. Ledger-f (RNAcentral/SILVA records) states: {'held': 2173, 'member_exact': 492780, 'member_near': 7566044, 'rep_v2_item': 3088495, 'single_v1_item': 35666626}.

Earlier T9-07 line `gene_rna` on the same scope (coverage.json): 86,571,640 records, 57,071,356 referenced (65.92%). T9-17 `item` records: 49,016,759; merged members (sequence NOT in a body): see above by disposition above. Counting rule kept: a merged member is cited, not represented.

**Counts (recounted).** rna-pack v2 (`items-f`): 3,088,495 entries, 4,333,547,174 bytes, tokens: n/a (`n_tokens_text` is empty in the table; the builder's token figures are samples/estimates); rfam-family v1: 4,227 items, 1,380,633 bytes; gene-pack v3 (`items-gf`): 86,346 rows, 645,955,860 bytes, `withheld_protected` sum 32. Members table `members-f`: 8,058,824 rows. Same-seed rebuild equality recomputed on item_id -> content_sha256: rna v2 3,088,495 joined / 0 differing; gene v3 86,346 joined / 0 differing.

**Licence.** Registry tags by source: {'ensembl': 'CLEAN_ALLOW', 'rnacentral': 'CLEAN_ALLOW', 'silva': 'CLEAN_ALLOW', 'uniprot': 'CLEAN_ALLOW', 'rfam': 'CLEAN_ALLOW'}; manifest/registry `licence_use` = "internal non-commercial research only (tags CLEAN_ALLOW per record source: item-license-registry.t917.json)".

**Replay / determinism (builder scripts, unchanged; tamper runs are negative controls and must FAIL).**
| script | what it really read | rc | s | cores | result |
|---|---|---|---|---|---|
| replay17 rna | direct read of L1 parts by record id; env set, not used | 0 | 186.0 | 8 | see builder-out |
| replay17 rna tamper | direct read of L1 parts by record id; env set, not used | 0 | 112.9 | 1 | see builder-out |
| replay_gene3 | reader.py, catalog = draft (catalog_used in its result) | 0 | 663.4 | 8 | see builder-out |
| checks17 (invariants + isolation) | pack tables + protected registries only; env set, not used | 0 | 21.3 | 1 | see builder-out |

- `t917_replay_rna`: {'tamper': False, 'sampled': 2343, 'passed': 2343, 'failed': 0}
- `t917_replay_rna_tamper`: {'tamper': True, 'sampled': 31, 'passed': 0, 'failed': 31}
- `t917_replay_gene3`: {'tamper': False, 'catalog_used': '/nas/nas3/users/wzc/datasets/_catalog-v3-draft', 'n': 520, 'equal': 520, 'unequal': 0, 'errors': 0}
- `t917_checks17_f`: {"v2_items": 3088495, "v2_distinct_item_ids": 3088495, "members_rows": 8058824, "members_distinct_record_ids": 8058824, "member_is_also_rep": 0, "members_whose_rep_has_no_item": 0, "n_members_column_equals_member_rows": 0, "ledger_rows": 46816118, "ledger_distinct_record_ids": 46816118, "ledger_by_s

**Gene table vs headline.** `items-gf` has 86,346 rows and 645,955,860 bytes; `patch/gene_v3_deductions.parquet` deducts 1 gene (29,819 bytes, text13 exact hit, as in T9-07); rows - deducted = 86,345 and bytes - deducted = 645,926,041 equal `compress_final_f_gf.json` gene_v3_items (86,345) and `fix17.json` gene_v3_bytes (645,926,041): equal. (Two cross-checks in `refresh/l17.json` - 'rows minus withheld_protected' and 'gene-pack v3 bytes' - compared the undeducted table and are superseded by this one; the first used the wrong flag.)

**Compression / expansion as the ticket Answer gives it.** Reduction, cap-bound (first-fit greedy at cap 2048; the Answer states the true redundancy is above the measured one by an unknown amount): items with a body 46,900,290 -> 38,845,693, bytes 41,702,999,423 -> 34,339,077,381; token figures are builder ESTIMATES. RNA item reduction 17.21%, byte reduction 17.97% (compress_final_f.json). Answer vs JSON/recount:

| what | Answer says | JSON / recount | source | verdict |
|---|---|---|---|---|
| gene items with a body (table rows - deducted) | 86345 | 86345 | compress_final_f_gf.json vs recount items-gf minus patch/gene_v3_deductions | same |
| gene bytes (table - deducted) | 645926041 | 645926041 | fix17.json vs recount | same |
| items with a body before (T9-07) | 46900290 | 46900290 | T9-07 pack (compress_final: v1 46,813,945 RNA + 86,345 genes = 46,900,290) | same |
| items with a body after | 38845693 | 38845693 | compress_final_f.json: rna_items_after + gene_v3_items + rfam_items | same |
| v2 entries bytes | 4333547174 | 4333547174 | recount items-f | same |
| bytes after | 34339077381 | 34339077381 | fix17.json total_bytes_after | same |
| rfam items | 4227 | 4227 | recount items-f/rfam-family-v1 | same |
| RNA entries with a body of their own after | 38755121 | 38755121 | compress_final_f.json | same |
| merged members | 8058824 | 8058824 | recount members-f rows | same |
| records referenced by an item (scope S) | 49016759 | 49016759 | recount coverage-t917 disposition item | same |

## 5. Builder result files vs this script's recount (all lines)

| line | what | recount | builder file | source | verdict |
|---|---|---|---|---|---|
| l14 | ledger hc rows | 185,180,346 | 185,180,346 | ledger-summary.json | equal |
| l14 | ledger state chem_ambiguous | 72,798,434 | 72,798,434 | ledger-summary.json | equal |
| l14 | ledger state chem_unmapped | 91,539,210 | 91,539,210 | ledger-summary.json | equal |
| l14 | ledger state pair_collapsed | 312 | 312 | ledger-summary.json | equal |
| l14 | ledger state pair_cut_by_cap | 5,628,901 | 5,628,901 | ledger-summary.json | equal |
| l14 | ledger state pair_shown | 2,233,623 | 2,233,623 | ledger-summary.json | equal |
| l14 | ledger state prot_ambiguous | 166,649 | 166,649 | ledger-summary.json | equal |
| l14 | ledger state prot_unmapped | 12,813,217 | 12,813,217 | ledger-summary.json | equal |
| l14 | items v4 rows | 68,671 | 68,671 | manifest.json counts.items | equal |
| l14 | body bytes | 181,268,564 | 181,268,564 | manifest.json counts.body_bytes | equal |
| l14 | items v4 distinct item ids (hash) | 68,671 | 68,671 | self | equal |
| l14 | shown lines | 1,542,648 | 1,542,648 | ledger-summary shown_lines vs check_v4 side_rows | equal |
| l15 | items rows | 124,625,685 | 124,625,685 | results/c1_summary.json | equal |
| l15 | distinct item ids (hash) | 124,625,685 | 124,625,685 | results/c1_summary.json | equal |
| l15 | n_bytes (final bodies) | 119,051,559,981 | 119,051,559,981 | results/c1_summary.json | equal |
| l16 | qc_b3lyp rows | 3,507,725 | 3,507,725 | results/numbers.json | equal |
| l16 | qc_b3lyp text_bytes | 2,336,858,900 | 2,336,858,900 | results/numbers.json | equal |
| l16 | qc_b3lyp heavy | 49,604,591 | 49,604,591 | results/numbers.json | equal |
| l16 | qc_b3lyp lines_kept | 49,604,591 | 49,604,591 | results/numbers.json | equal |
| l16 | qc_b3lyp truncated_rows | 0 | 0 | results/numbers.json | equal |
| l16 | qc_b3lyp atoms | 103,144,710 | 103,144,710 | results/numbers.json | equal |
| l16 | ppi_interface rows | 215,271 | 215,271 | results/numbers.json | equal |
| l16 | ppi_interface text_bytes | 137,171,768 | 137,171,768 | results/numbers.json | equal |
| l16 | ppi_interface heavy | 0 | 0 | results/numbers.json | equal |
| l16 | ppi_interface lines_kept | 1,820,637 | 1,820,637 | results/numbers.json | equal |
| l16 | ppi_interface truncated_rows | 5,732 | 5,732 | results/numbers.json | equal |
| l16 | ppi_interface atoms | 0 | 0 | results/numbers.json | equal |
| l16 | plinder_system rows | 149,083 | 149,083 | results/numbers.json | equal |
| l16 | plinder_system text_bytes | 232,352,280 | 232,352,280 | results/numbers.json | equal |
| l16 | plinder_system heavy | 0 | 0 | results/numbers.json | equal |
| l16 | plinder_system lines_kept | 1,125,734 | 1,125,734 | results/numbers.json | equal |
| l16 | plinder_system truncated_rows | 9,010 | 9,010 | results/numbers.json | equal |
| l16 | plinder_system atoms | 0 | 0 | results/numbers.json | equal |
| l16 | afdb_train rows | 5,686,394 | 5,686,394 | results/numbers.json | equal |
| l16 | afdb_train text_bytes | 1,552,385,408 | 1,552,385,408 | results/numbers.json | equal |
| l16 | afdb_train heavy | 0 | 0 | results/numbers.json | equal |
| l16 | afdb_train lines_kept | 0 | 0 | results/numbers.json | equal |
| l16 | afdb_train truncated_rows | 0 | 0 | results/numbers.json | equal |
| l16 | afdb_train atoms | 0 | 0 | results/numbers.json | equal |
| l16 | conformer3d-pubchem-3d rows | 25,456,217 | 25,456,217 | results/numbers.json | equal |
| l16 | conformer3d-pubchem-3d text_bytes | 19,746,305,899 | 19,746,305,899 | results/numbers.json | equal |
| l16 | conformer3d-pubchem-3d heavy | 624,496,997 | 624,496,997 | results/numbers.json | equal |
| l16 | conformer3d-pubchem-3d lines_kept | 624,496,997 | 624,496,997 | results/numbers.json | equal |
| l16 | conformer3d-pubchem-3d truncated_rows | 0 | 0 | results/numbers.json | equal |
| l16 | conformer3d-pubchem-3d atoms | 1,167,301,230 | 1,167,301,230 | results/numbers.json | equal |
| l16 | conformer3d-zinc20-3d rows | 27,565,223 | 27,565,223 | results/numbers.json | equal |
| l16 | conformer3d-zinc20-3d text_bytes | 17,990,028,096 | 17,990,028,096 | results/numbers.json | equal |
| l16 | conformer3d-zinc20-3d heavy | 640,319,472 | 640,319,472 | results/numbers.json | equal |
| l16 | conformer3d-zinc20-3d lines_kept | 640,319,472 | 640,319,472 | results/numbers.json | equal |
| l16 | conformer3d-zinc20-3d truncated_rows | 0 | 0 | results/numbers.json | equal |
| l16 | conformer3d-zinc20-3d atoms | 1,287,047,999 | 1,287,047,999 | results/numbers.json | equal |
| l16b | conformer3d-pubchem-3d-band1 rows | 25,461,062 | 25,461,062 | results/numbers.json | equal |
| l16b | conformer3d-pubchem-3d-band1 text_bytes | 19,748,279,764 | 19,748,279,764 | results/numbers.json | equal |
| l16b | conformer3d-pubchem-3d-band1 heavy | 624,534,191 | 624,534,191 | results/numbers.json | equal |
| l16b | conformer3d-pubchem-3d-band1 lines_kept | 624,534,191 | 624,534,191 | results/numbers.json | equal |
| l16b | conformer3d-pubchem-3d-band1 truncated_rows | 0 | 0 | results/numbers.json | equal |
| l16b | conformer3d-pubchem-3d-band1 atoms | 1,167,440,580 | 1,167,440,580 | results/numbers.json | equal |
| l16b | conformer3d-pubchem-3d-band2 rows | 25,456,318 | 25,456,318 | results/numbers.json | equal |
| l16b | conformer3d-pubchem-3d-band2 text_bytes | 19,745,397,659 | 19,745,397,659 | results/numbers.json | equal |
| l16b | conformer3d-pubchem-3d-band2 heavy | 624,454,401 | 624,454,401 | results/numbers.json | equal |
| l16b | conformer3d-pubchem-3d-band2 lines_kept | 624,454,401 | 624,454,401 | results/numbers.json | equal |
| l16b | conformer3d-pubchem-3d-band2 truncated_rows | 0 | 0 | results/numbers.json | equal |
| l16b | conformer3d-pubchem-3d-band2 atoms | 1,167,274,315 | 1,167,274,315 | results/numbers.json | equal |
| l16b | conformer3d-pubchem-3d-band3 rows | 25,457,748 | 25,457,748 | results/numbers.json | equal |
| l16b | conformer3d-pubchem-3d-band3 text_bytes | 19,747,899,219 | 19,747,899,219 | results/numbers.json | equal |
| l16b | conformer3d-pubchem-3d-band3 heavy | 624,552,663 | 624,552,663 | results/numbers.json | equal |
| l16b | conformer3d-pubchem-3d-band3 lines_kept | 624,552,663 | 624,552,663 | results/numbers.json | equal |
| l16b | conformer3d-pubchem-3d-band3 truncated_rows | 0 | 0 | results/numbers.json | equal |
| l16b | conformer3d-pubchem-3d-band3 atoms | 1,167,423,425 | 1,167,423,425 | results/numbers.json | equal |
| l16b | conformer3d-zinc20-3d-band1 rows | 27,564,261 | 27,564,261 | results/numbers.json | equal |
| l16b | conformer3d-zinc20-3d-band1 text_bytes | 17,989,140,080 | 17,989,140,080 | results/numbers.json | equal |
| l16b | conformer3d-zinc20-3d-band1 heavy | 640,289,566 | 640,289,566 | results/numbers.json | equal |
| l16b | conformer3d-zinc20-3d-band1 lines_kept | 640,289,566 | 640,289,566 | results/numbers.json | equal |
| l16b | conformer3d-zinc20-3d-band1 truncated_rows | 0 | 0 | results/numbers.json | equal |
| l16b | conformer3d-zinc20-3d-band1 atoms | 1,287,024,064 | 1,287,024,064 | results/numbers.json | equal |
| l17 | v2 entries (rna-pack v2 rows) | 3,088,495 | 3,088,495 | results/compress_final_f.json v2_items | equal |
| l17 | v2 entries bytes | 4,333,547,174 | 4,333,547,174 | results/compress_final_f.json v2_bytes | equal |
| l17 | rfam items | 4,227 | 4,227 | results/fix17.json | equal |
| l17 | rfam bytes | 1,380,633 | 1,380,633 | results/fix17.json | equal |
| l17 | gene-pack v3 rows (table) | 86,346 | 86,346 | results/fix17.json genes_total | equal |
| l17 | gene-pack v3 rows minus withheld_protected | 86,314 | 86,345 | results/compress_final_f_gf.json gene_v3_items | DIFFERENT - SUPERSEDED (see section 4: table keeps the deducted gene) |
| l17 | gene-pack v3 bytes | 645,955,860 | 645,926,041 | results/fix17.json gene_v3_bytes | DIFFERENT - SUPERSEDED (see section 4: table keeps the deducted gene) |
| l17 | members (rows of members-f) | 8,058,824 | 8,058,824 | results/compress_final_f.json members | equal |
| l17 | ledger-f rows (RNAcentral+SILVA records) | 46,816,118 | 46,816,118 | T9-17 Answer scope (46,816,118 RNAcentral/SILVA records) - typed in the ticket text, not JSON | equal |
| l17 | coverage-t917 scope S records | 86,571,640 | 86,571,640 | T9-17 Answer 'Scope S = 86,571,640' (typed in ticket text) | equal |

## 6. Differences between ticket Answers and the regenerated numbers

48 Answer-text comparisons made, 1 not the same. Full list: `refresh/answer_vs_json.csv`.

| line | what | Answer says | JSON / recount | source | verdict |
|---|---|---|---|---|---|
| T9-16 | PLINDER: ratio to L1 stored bytes (%) | 0.94 | not recomputed: the PLINDER group spans several inventory sources and the Answer names no byte figure | Answer cell: 0.94% | NOT RECOMPUTED |

