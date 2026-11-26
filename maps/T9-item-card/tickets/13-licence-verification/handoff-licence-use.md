# Licence handoff (T9-13) for T9-06, T9-10, T9-12 and the L4/export step

User decision 2026-11-12 (ticket Decision): all item packs are `licence_use: internal non-commercial research only`. Two tag classes:
- `CLEAN_ALLOW`: permissive terms found for the source (CC0, CC BY, ODC-By, MIT, Apache-2.0, public domain, NLM-style acknowledgement terms read).
- `INTERNAL_RESEARCH_USER_APPROVED`: recorded NC, SA or ND terms, mixed per-record terms, or no terms found ('unverified'). Any external release or commercial use must filter these out by tag.

Where to read the tags
- per source: licence-retag-sources.csv / .json (string found, evidence URL and UTC, previous tag)
- per pack: <pack>/license_retag_t913/pack_retag.json (counts per tag, table paths); the same text is copied to each ticket folder as item-license-registry.t913.json
- per item: A pack `license_retag/by_item` (pes2o, bioRxiv API, Common Pile: record string) and `license_retag/by_dataset`; pmc-oa `patch/license_retag_t913/license_retag.parquet`; other packs: dataset or source rule plus the exception tables under `patch/license_retag_t913/`
- old patch/license_hold, license_relabel, relabel/build3 and item-license-registry.json files are untouched; the retag supersedes them for the default view
- A pack ledger: coverage-final-r5 (license_hold rows moved back to item; isolation_hold untouched; difference 0). Gene/RNA ledger: coverage-final-r3.

For T9-06 (checks/handoff): add the field `licence_use: internal non-commercial research only` with the two tag classes and the pack_retag.json paths to the handoff; the pack manifest.json files already carry it (backup manifest.json.pre-t913). T9-10 and T9-12 builds were still running or just finished at retag time: re-run `code/other_retag.py t910` / `t912` (idempotent per file) if their final item tables differ from the counts in pack_retag.json. R6 and the T1-19 registry are unchanged (R6's own NC/SA/ND hold stays as frozen).

## Count notes (re-check wording)
- A pack: tag totals (587,587,054 CLEAN_ALLOW + 85,957,547 INTERNAL_RESEARCH_USER_APPROVED = 673,544,601) are rows of the items tables. The ledger coverage-final-r5 `item_count` sums to 628,357,032 (items inside `item` runs only; per dataset e.g. finefineweb 521.7M vs 546.7M, peS2o 47.18M vs 59.06M). The 45,187,569 gap existed in r4.
- Isolation: 4,127 formerly licence-held items (4,110 in patch/isolation_hold, 17 in isolation_hold_smp) are also in the item-level isolation patch; their records are `item` in r5 (the ledger did the same for 15,565 other isolation-patch items). The item-level hold lives in patch/isolation_hold* (unchanged): consumers must still apply it. 82 + 2 other items stay excluded.
- Proteins: the base protein pack (150,006,383 items) and T9-10 prot-pack v3 (124,817,862 items) cover the same proteins; do not add the two. With v3 bodies 61,075,068 proteins are research-only; the base items stay CLEAN_ALLOW (same-class rule per pack version).
- EPDnew: Hs_EPDnew.dat has 29,598 ID lines; the ledger run covers 29,597 rows (already in coverage-final-r2), a one-record gap that predates T9-13.
