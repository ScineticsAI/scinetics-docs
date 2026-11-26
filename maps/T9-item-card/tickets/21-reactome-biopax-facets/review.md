# Review T9-21 (independent, read-only)

- Fair: FAIL (wording-level; numbers reproduce). Worst: headline "about 15 times below the 340 MB guess" compares unlike things (see must-fix 1).
- Spec: FAIL. Worst: "criterion set before the sample" is not in the ticket (Acceptance has no threshold); and "cited 0 ... SBML 23,604 cited by T9-10" contradicts T9-18 (cited 23,323, 281 ledger reason).
- Code: PASS. Traversal does what the ticket says; counts reproduce.

## Re-derived (what I ran)
- results/trav_per_species.jsonl sums: records 3,751,386; complexes 112,226; with UniProt 95,648; sum_members 391,724; Homo 17,565 / 15,013 / 6,523 accessions. All match the Answer.
- est.py rerun on all 15 files (copy in scratchpad `r/`): records 3,751,386, 49,844 accessions, 391,724 pairs, 275,772 lines, 22,856,727 B (22.9 MB) = match. Time 24.2 s (wall 25.2 s) vs claimed 21.8 s: same order, not identical; per-file read_s+trav_s in the jsonl sum to 28.0 s. Say "22-28 s over runs".
- trav.py rerun on Xenopus_tropicalis.owl: identical to the jsonl line (221,878 elements, 6,617 / 5,591 complexes, 3,165 accessions).
- ledger_units.csv: 66 rows, 18,269,023 = 3,751,401 (E1, 15) + 14,494,018 (E2, 35) + 23,604 (SBML, 16 rows); difference 0 vs the T9-18 group total (groups.csv line 45: 18,269,023). 49,844/150,006,383 = 0.033%.
- The 15 records between E1 3,751,401 and traversed 3,751,386: one `owl:Ontology` header per file with no rdf:ID, skipped by the regex (checked in Xenopus: 221,879 rows, 1 unmatched).
- Licence label difference (F07 CC0 vs W1 CC BY 4.0) is stated. OK.

## Must-fix
1. "About 15 times below the guess" (340 MB / 22.9 MB) is not like-for-like: guess is 32 lines x 120 B x 89,616 proteins; the draft is capped at 16 lines, 49,844 proteins, ~83 B/line, no member names. With the answer's own 2-5x guess for names it is ~46-115 MB, i.e. 3-7x. Reword to a range or drop the "15 times"; keep "0.56x proteins, 22.9 MB draft" only as labelled.
2. "criterion given in the task, set before the sample": Acceptance says only "decide build or exclude, attach sample evidence"; no numeric threshold. The "far below the guess / 0.03% of items" rule is post-hoc. State it as post-hoc, or cite where it was pre-registered. The 0.03% compares distinct accessions (49,844) with 150,006,383 pack items: different units, label it.
3. SBML coverage: ledger marks all 23,604 SBML records "cited_T9-10". T9-18 groups.csv says cited 23,323 and 281 with a ledger reason. Fix the ledger state (281 not cited) so "cited 0, represented 0" for this ticket's 18,245,419 and the SBML split agree with T9-18. Answer also says "2 SBML units"; the CSV has 16 SBML rows (one URI).
4. "every record read, n = 3,751,386": n counts rdf:ID elements; the 15 headers are not counted (ledger 3,751,401). Say so.
5. Graph-sample numbers (n=139,264; Complex 3,351; hasComponent 1,893; referenceEntity 1,534) and the est.py output (275,772 / 22.9 MB) have no result file in results/ (neo2.py and est.py print only). Save the stdout. Graph claim is correctly labelled expectation (not traversed): OK.
6. Ticket body has a duplicated empty Assets header; Question asked "rendered bytes for how many proteins" and the overlap with the 89,616 proteins is unmeasured (stated). Minor.

## Skipped
Did not re-run neo2.py (graph sample) or reread T9-13 registry for F07; did not check T9-18 drafts beyond groups.csv line 45, and did not open reactome_kinds.json. No protected records read; nothing written outside scratchpad except this file.
