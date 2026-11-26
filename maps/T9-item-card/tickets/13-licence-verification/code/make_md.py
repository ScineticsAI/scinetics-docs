import json, os, csv
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(f"{T}/licence-table.csv")))
out = []
out.append("""# Licence table (T9-13)

Written 2026-11-12 from primary sources only (provider pages, dataset cards, licence files and licence strings in L1/L2 records). Each `found` text is quoted; the evidence column gives the URL, the saved copy under `evidence/` and the UTC retrieval time. A licence that could not be pointed to is `unclear`. User decision 2026-11-12 (see ticket Decision): nothing is held for licence reasons. `terms class` is what the terms read like (ALLOW, NC/SA/ND, unclear); `tag class` is the tag the item layer carries: `CLEAN_ALLOW` only when permissive terms were found for that source, otherwise `INTERNAL_RESEARCH_USER_APPROVED` (recorded NC/SA/ND, mixed per-record terms, or no terms found), always with the string found or 'unverified'. Terms-class text that says HOLD is the desk-rule reading before the decision; it no longer removes anything.

Web reach: direct connection from node-3 worked for EBI, NCBI FTP, SIB, Zenodo, BindingDB, STITCH, wwPDB, RCSB, Reactome, BioGRID, ChEBI, GO and others. Not reachable or not readable: PubChem docs pages (reCAPTCHA shell), ZINC (human-verification page), UniProt website (script shell; the FTP LICENSE file was read instead), IntAct website (script shell), github.com and raw.githubusercontent.com (api.github.com worked), huggingface.co direct (timeout; hf-mirror.com worked, the same mirror the L1 downloads used), pubchemqc.riken.jp (DNS), wiki.docking.org (DNS). One batch of GitHub/HF requests went through the opt-in proxy (small files only); all of them failed, no bulk transfer was made. The W1 manifest licence labels were typed by the manifest author and are cited only as labels, never as evidence.

## Summary of classes
""")
from collections import Counter
c = Counter()
for r in rows:
    k = r["tag_class"]
    c["CLEAN_ALLOW" if k == "CLEAN_ALLOW" else "INTERNAL_RESEARCH_USER_APPROVED" if k == "INTERNAL_RESEARCH_USER_APPROVED" else "per record (both tags)"] += 1
out.append(", ".join(f"{k}: {v}" for k, v in c.items()) + f" ({len(rows)} rows)\n")
out.append("""
## Table (source | licence string as found | evidence | class | change vs current tag)

| id | source | licence string as found | evidence (URL, saved copy, UTC) | class | change vs current tag |
|---|---|---|---|---|---|""")
def esc(s): return s.replace("|", "\\|").replace("\n", " ")
for r in rows:
    out.append(f"| {r['id']} | {esc(r['source'])} | {esc(r['found'])} | {esc(r['evidence'])} | {esc(r['terms_class'])} | {esc(r['tag_class'])} | {esc(r['change'])} |")
out.append("""
## Per row: tickets, registry, items, terms, caveats

| id | tickets | registry file | items under the current tag | restrictions (attribution, SA, ND, database right, consent, redistribution) | within internal non-commercial research use | allowed under an internal-NC reading | caveat |
|---|---|---|---|---|---|---|---|""")
for r in rows:
    out.append(f"| {r['id']} | {esc(r['tickets'])} | {esc(r['registry'])} | {esc(r['items'])} | {esc(r['restrictions'])} | {esc(r['intended_use'])} | {esc(r['allowed_under_internal_NC_reading'])} | {esc(r['caveat'])} |")
out.append("""
## CLEAN_ALLOW rows that carry a caveat
T06 FineFineWeb and T07 FineWeb-Edu (web-page rights, CommonCrawl terms), G03 SILVA (the page read is the current one), X01 Expression Atlas (data-owner terms), C05 PubChemQC (own string CC BY 4.0; molecules originate from PubChem).

## Would be allowed under an internal-NC reading (tagged INTERNAL_RESEARCH_USER_APPROVED)
C01 PubChem (depositor NC terms on about 0.3% of substances), C02 BindingDB (SA, BY), C03 STITCH (only if the organisation is not a commercial entity), F08 BioLiP3 (NC), T10 MegaScience (NC-SA), the CC BY-NC items of pmc-oa, bioRxiv and peS2o already held.

## Unclear (no terms found), tagged INTERNAL_RESEARCH_USER_APPROVED ('unverified')
L01 ZINC20, M01 LBDD, M02 MoleculeNet, M03 jglaser binding_affinity (0 items), X02 ENA Change-seq, F05 IntAct, T03 bioRxiv Europe PMC (no field), pmc-oa TDM and null, bioRxiv cc_no/cc0_ng/empty, peS2o publisher-specific values.
""")
open(f"{T}/licence-table.md", "w").write("\n".join(out) + "\n")
print("ok")

open(f"{T}/licence-table.md", "a").write("""
## Notes on counts
- A pack: the tag totals (CLEAN_ALLOW 587,587,054 + INTERNAL_RESEARCH_USER_APPROVED 85,957,547 = 673,544,601) count rows of the items tables. The ledger `coverage-final-r5` `item_count` sums to 628,357,032 because the ledger counts only items inside `item` runs (records still referenced); per dataset they differ (finefineweb 521.7M vs 546.7M, peS2o 47.18M vs 59.06M). The gap of 45,187,569 items (alias, short, isolation and other excluded records whose items still sit in the tables) already existed in coverage-final-r4.
- Isolation: r5 moves 3,584,175 records formerly excluded as `license_hold` back to `item`. 4,127 of the items concerned (4,110 in patch/isolation_hold, 17 in patch/isolation_hold_smp) are also in the item-level isolation patch; their records are `item` in r5, as the ledger already did for 15,565 other isolation-patch items. The item-level isolation hold lives in patch/isolation_hold* (unchanged); consumers must still apply it. 82 + 2 other items stay excluded.
- EPDnew: Hs_EPDnew.dat has 29,598 ID lines; the T9-07 ledger run covers 29,597 rows (already so in coverage-final-r2), a one-record gap that predates T9-13.
- Protein lines: the base protein pack (150,006,383 items) and the T9-10 `prot-pack` v3 items (124,817,862) cover the same proteins; do not add them. With v3 bodies 61,075,068 proteins are research-only (same-class rule applied per pack version); the base items stay CLEAN_ALLOW.
""")
