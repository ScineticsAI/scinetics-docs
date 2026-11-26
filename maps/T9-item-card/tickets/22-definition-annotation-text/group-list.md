# T9-22 group list: definition and annotation text

Written before any item was built (measurement scans and the design only had run). Denominator: the records of the L1 units listed here (catalog: v2 catalog `/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/` for the units of the four sources, as in T9-10 `src_units.parquet` and T9-18 probes; no unit of the L1 v3 catalog is involved). Bytes are `du -sb` of the unit `records/` directories (2026-11-12). Record counts come from the catalog; the text measurements are `results/measure_full_*.json` (full scans, not samples).

| group (L1 unit) | L1 records | L1 bytes | item type | anchor | bridge status | planned fate |
|---|---:|---:|---|---|---|---|
| InterPro `interpro.xml.gz` (54,922 entries + 1 release + 1 deletion list) | 54,924 | 56,491,354 | B (definition item) | `interpro:IPR…` | IPR id is the key of the `domain_match` facets already on protein items (T9-10); member-signature cross-references to Pfam in the entry | build: one item per entry |
| Pfam 38.2 `pfamA.txt.gz` | 30,134 | 11,909,368 | B | `pfam:PF…` | accession without version; same key as `pfam_region` facets | build: description + comment text |
| Pfam `Pfam-A.seed.gz` | 30,134 | 181,053,829 | B | `pfam:PF…` | as above | build: header lines (references, cross-references, comment); alignment (594.8 MB of 630.8 MB raw) is sequence data, not text |
| Pfam `Pfam-A.clans.tsv.gz` | 30,133 (+1 row lost into the field names, T9-10 finding) | 885,321 | lookup | | | build: clan name for the item |
| Pfam `Pfam-A.hmm.dat.gz` | 30,134 | 1,719,653 | | | | header fields compared with the seed header; equal fields are copies |
| Pfam `Pfam-A.hmm.gz` | 30,134 | 384,377,940 | | | | header 14.8 MB of 2.25 GB raw is text (same fields as hmm.dat); the 2.23 GB profile matrix is numbers: out of recipe |
| Pfam `Pfam.version.gz` | 4 | 8,701 | | | | out of recipe (release metadata; the release line is stated once in the manifest) |
| GO `go.obo` | 48,351 (48,340 Term + 11 Typedef) | 12,391,290 | B | `go:GO:…` | GO id is the key of `go_goa` facets (T9-10); alt ids | build: one item per Term stanza |
| GO `go.owl` | 183,841 | 16,163,647 | | | | compared with `go.obo`: 48,340 term classes + 3,646 alias classes + 131,783 axioms + 72 property/ontology records; fate per record in the ledger |
| PubChem description text (431 units) | 430,202 | 76,196,481 | annotation section on compound items + source notes | `pubchem_cid` for the section; `pubchem_annotation_source:<slug>` for the 20 source descriptions | `linked_cids` of the record (explicit PubChem CID) | build: sections on compound items for records with exactly one CID that has a compound item; the 20 source-level descriptions once each as source notes |

## Amendments (dated, `date -u` of the shell)
- 2026-11-12T13:2xZ Final fates (ledger `results/ledger_check.json`, difference 0, 867,991 records): InterPro 54,924 = 54,540 items-cited + 382 held + 2 out of recipe (release, deleted ids). Pfam 150,673 = pfamA.txt 30,101 + seed 30,101 + hmm.dat 30,101 + clans 13,913 cited; clans 16,187 alias (no clan, repeats family fields); 132 held (33 families, one record in each of four files); hmm 30,134 and version 4 out of recipe. GO: go.obo 48,281 cited, 59 held, 11 typedefs out; go.owl 183,709 alias of go.obo, 132 out of recipe (declarations 72, differing classes/axioms 60). PubChem 430,202 = 381,453 cited + 9,415 held + 33,173 no CID + 6,068 several CIDs + 91 cap + 2 empty. No group left as "later".
