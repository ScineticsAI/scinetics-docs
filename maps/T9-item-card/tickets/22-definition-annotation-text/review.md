# Review of T9-22 (fresh reviewer, 2026-11-12)

Read-only. Recomputed from the output files and the L1 parquet footers with duckdb (threads=1) and pyarrow; tokenizer = `/nas/nas8/users/wzc/models/Qwen3.5-27B-h100-replica-20261023/tokenizer.json` (the file `build22.py` uses). The pubchemqc credentials record was not touched. No L1 reader was used, so `L1_V3_CATALOG` was not needed. Candidate2 was not used.

## Verdicts

- **Fair: FAIL (number and wording fixes only, no rebuild).** Worst: the go.owl axiom count in Derived findings (1) is wrong, 131,729 should be 131,774; also 710/240 and 724 (below).
- **Spec: FAIL (wording only).** Worst: "go.owl is a copy of go.obo" / "exact copies" claims more than the comparison covers (parents and relationships are not compared); the Answer does not say which fields were compared.
- **Code: PASS.** No change to numbers found; the independent replay does not import the builder (below). Notes only.

## Recomputed, matches the Answer

1. Ledger. L1 parquet footers of the 9 unit dirs plus 431 PubChem units (my own glob): 54,924 + 30,133 + 4x30,134 (hmm.dat, hmm, seed, txt) + 4 + 48,351 + 183,841 + 430,202 = 867,991; catalog sum (430,202 for PubChem) equal; ledger 867,991 rows, 867,991 distinct record_id. States: referenced 588,490; alias_of_canonical 199,896 (go.owl 183,709 + clans 16,187); isolation_hold 9,988 (382+132+59+9,415); out_of_recipe 30,283; no_anchor 33,173; ambiguous 6,068; facet_truncated 91; empty 2. All sums close. Pfam 150,673 = 30,133 + 4x30,134 + 4 holds; 120,540 = 4x30,134 + 4 holds.
2. 192,039,779 cited / 149,219,521 represented = 77.7% (ledger `cited_chars`, `repr_chars`). Basis is the per-record char counters written by `build22.py`; see the Fair note on what they count.
3. Size. Items 132,942 (54,540 + 30,101 + 48,281 + 20); bodies 104,200,442 B; 322,308 sections 123,784,543 B; total 227.98 MB. Stored `n_tokens_text`: 30,379,551 + 41,027,880 = 71.41 M. My recount with the tokenizer.json above on 3,000 random bodies + 3,000 random sections (reservoir seed 7): 6,000 of 6,000 equal, diff 0. The count is text only (no special tokens).
10. Licences. Strings in `main/licence-sources.json` equal `licence-table.rows.json` `found` for F01/F03/F04/C01/C07 and the tag classes equal `licence-table.csv`. Items: 132,922 CLEAN_ALLOW + 20 source notes INTERNAL_RESEARCH_USER_APPROVED. Sections: 306,232 CLEAN_ALLOW + 16,076 INTERNAL. `retag_table.csv` and `registry` present.
11. (a) vs (b): 4,082.9 tokens/protein x 124,817,862 = 5.096e11 (`estimate_a_vs_b.json`); labelled "an estimate with that n" in the Answer. OK.
9. Rebuild: 24 tables, all `equal`, rebuilt mtimes newer (`rebuild_compare.json`); manifest code sha256 equals current files. Seed control: content differs only where a cap bit.
12. Spec diff: no dates, status or progress words in the added lines.

## Must-fix (wording and numbers, doer fixes; none changes code or data)

1. **GO axioms wrong.** Answer says "131,729 of 131,783 axioms agree". Ledger `go.owl` detail: definition_refs 48,337 + synonym_refs 75,579 + xref_label 7,858 = 131,774 equal; unmatched = 3 + 3 + 3 = 9 (stats `owl_axiom_*`). 131,729 is wrong; 131,774 + 9 = 131,783.
2. **"go.owl is a copy of go.obo" / "exact copies" (Spec).** `build22.py` lines 255-318 compare label, definition, namespace, the four synonym classes, xrefs, comment, deprecated flag, alt ids, and for axioms definition refs, synonym refs, xref labels. It does not compare `is_a`/relationship (subClassOf) or other annotation properties (subset, consider, replaced_by, creation date). Reword to "agree field by field on the compared fields (list them)" in Answer, ledger wording and wherever "exact copies" stands for the 199,896. The spec page already says this correctly ("逐项核对 ... 全部一致") and does not need a change.
3. **Held counts disagree.** Answer (5) says "710 items/records ... 240 PubChem lines". Events: text13 HIT_EXACT 474 (InterPro 382 incl. 2 pdb_token, Pfam 33, GO 59) + 238 PubChem events = 712 (`screens_check.json` held_by_events 712); the ledger has 240 PubChem records on those 238 events, so 474 + 240 = 714 records. State 712 events / 714 records (or whichever you mean) once.
4. **InterPro "724 chars per entry".** `measure_full_interpro.json`: abstract_raw_chars 39,717,338 / 54,801 entries with abstract = 724.8 (raw, with cite artifacts); rendered 36.5 M / 54,924 = 665 (clean 36,322,799 / 54,801 = 663). The Answer pairs 724 with "36.5 M rendered". My own sample (n=6,000 entries, XML re-parse, own cleaning): 648 mean. Use 665 (rendered) and say 724 is raw. The probe is still about 2.3x too high either way. PubChem 175: my n=5,000 sample gave 184, consistent with the full scan's 175.3.
5. **Control wording (7).** Say what the controls test: the 100/100 positives append a whole protected text (>=80% containment by construction, screen-v1 `EXACT_CONTAIN`), so they show the detector fires on a full copy; they do not test partial overlap. Also state that 75 distinct protected texts were cycled across 100 rows per source and split (the Answer does say this; keep it next to the claim).
6. **Neighbour hits not reported.** `screens_check.json`: text13 HIT_NEIGHBOR 15,804 of 455,250 texts (3.5%) are kept in the tables (PASS rule is "no HIT_EXACT"); screen-v1 flags neighbour at >=3 shared 13-grams but <80% containment. The Answer only says "0 exact hits". Add the neighbour count. My independent screen (below) agrees: 2.3% have >=3 shared grams.
7. **C07 scope.** T9-13 row C07 is titled "ChEBI (bridge only, no text in bodies)". The Answer uses C07 for ChEBI text sections (174,484 lines). Say that the tag is carried over from the ChEBI row for text taken from PubChem's ChEBI annotation, an inference, not a verdict on text in bodies.

## Independent checks I ran

- (7) Own screen: I built 13-gram sets (own tokenizer `[a-z0-9]+`, no template filter beyond df<20) from all 1,435,332 protected strings of `screen_v1.text_items()` (380,220 with >=13 words, 2,290,682 distinct grams). Sample 25,000 texts (5,000 each GO/InterPro/Pfam bodies, 10,000 sections; reservoir seed 11). Containment >=0.8: 0. Shared >=3 grams, <0.8: GO 74, InterPro 102, Pfam 21, sections 388 (585 of 25,000 = 2.3%). 1-2 shared: 454. Consistent with the 0 exact hits; the neighbour tail is real. Note I used the same protected source files as the builder, not a different benchmark list.
- (8) `replay22.py` imports only collections, glob, hashlib, json, re, sys, ElementTree, duckdb, pyarrow.parquet; no render22, lib22 or build22 (grep for importlib/exec/sys.path: none). It is a second implementation by the same author from the same page rules, so shared misreadings of the rules would not be caught; 400 per source is about 0.7% of InterPro and 0.8% of GO/Pfam, which hits few cap-affected items (cap hits 116/100/273 items, expected 1 or fewer per source in the sample).
- (4) ledger detail, not the Answer's phrase, gave the counts above.

## Notes (not fails)

- 192.0 M is called "natural-language characters", but for Pfam seed it includes DR cross-reference lines (`tcited` sums DE, CC, RT, DR, WK, PI); the 77.7% mixes two counters (cited vs facet-value chars). It is a proxy ratio; say so.
- "4.15 GB uncompressed source records" and the 741.2 MB L1 storage (du of compressed parquet) mix compressed and uncompressed bases; the ratios 0.31 and 0.055 are labelled by basis in the Answer but the 4.15 GB figure I did not re-derive.
- The (a) estimate prices a full standalone body per id on every protein, so it is an upper bound and the 16,800x is a ratio of an upper bound; wording "about" already there; add "upper bound".
- The design page now carries two ticket-id pointers ("T9-13 登记行 ...") that the previous page version did not; harmless, but ids should ride in links (STYLE).
- Tokenizer is the Qwen3.5-27B replica `tokenizer.json`; the Answer says "Qwen3.5 tokenizer", add the path.
- Lean-dev: no needless frameworks. Many small scripts (`measure.py`, `est_a.py`, `check_*`) for a one-off ticket is in line with the rule; `replay22.py` (17 KB) duplicates render rules on purpose.
- Seed control covers the 3 item builds only, not the PubChem section cap (91 records).

## Open

- Whether ChEBI lines that restate the T9-15 facet belong in the mix (not decided here, per the Answer).
- Obsolete GO terms (10,248 terms; 10,247 items) and the HIT_NEIGHBOR tail are mix and screen-policy decisions for the map, not this ticket.
- The 132 held OWL out-of-recipe and 51 differing classes: fate is "out of recipe with reason", fine.

Skipped: I did not re-derive the ChEBI 160,830/174,484 overlap, the 4.15 GB source size, the Pfam/GO text-share measurements other than the InterPro and PubChem means, or the cap logic in `render22.py` line by line. Did not run the independent replay myself.
