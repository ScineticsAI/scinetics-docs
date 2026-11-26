# T9-17 group list: gene/RNA pack, merge patch

Order of events, stated plainly: the ticket was opened 07:15Z, the design was written during the timing hold (07:17 to 07:38Z, reading and smoke tests only), and this page was written from the L1 catalog counts of that design phase and then completed with the final ledger numbers. It was not a gate that stopped the first build; the first executor run started 07:38Z, after the driver's `switch window closed`. Denominator and basis: records of the 54 L1 units of the T9-07 scope S, `coverage-final-r3` (86,571,640 records); bytes are the on-disk sizes of the unit `records/` directories (du -sb, 2026-11-12).

| group | L1 records | L1 bytes | item type | anchor | bridge status | built or excluded, with reason |
|---|---:|---:|---|---|---|---|
| RNAcentral 27.0 active | 46,210,324 | 20,816,477,219 | B (entity) | `rnacentral:URS` | exact sequence hash to Ensembl transcripts (new, 221,353 of 669,547 transcripts); no Ensembl or Rfam identifier in the L1 header | built: v1 items kept for 35,666,198 sequences, 3,088,455 merged or linked entries (rna-pack v2), 7,453,498 members merged, 2,173 held (isolation) |
| SILVA SSU 138.1 | 510,508 | 322,800,543 | B | `silva:SSU:acc` | none | built: 492,780 exact + 112,546 near members across SSU/LSU merged; see ledger |
| SILVA LSU 138.1 | 95,286 | 95,450,243 | B | `silva:LSU:acc` | none | as above |
| Ensembl 116 cDNA + ncRNA fasta | 669,547 (+ equal second path copy) | 284,474,379 | B-gene transcripts | `ensembl_gene` | HGNC / NCBI Gene / RFAM identifiers in the description (new bridge) | gene-pack v3 facets (T9-07 ledger states kept: 622,669 item, 46,774 facet_truncated, 104 isolation) |
| Ensembl GTF, DNA | 11,248,799 + 3,128 | see T9-07 | B-gene | `ensembl_gene` | UniProt by DR Ensembl (T9-07) plus HGNC/GeneID (new, 497 genes newly merged) | unchanged from T9-07 ledger |
| Rfam 15.1 `Rfam.full_region` | 10,070,931 | 287,584,366 | C (relation aggregate) | `rfam:RF` | Rfam to Ensembl gene by the `[Source:RFAM;Acc:...]` identifier (1,470 genes in 40 families); Rfam to RNAcentral only through those Ensembl transcripts; no region to RNAcentral or contig to Ensembl mapping exists in L1 | built as per-family aggregate in 4,227 family items; region coordinates are NOT rendered (see Answer: aggregated, not covered) |
| Rfam 15.1 `Rfam.cm` | 8,454 | 76,319,883 | B (family) | `rfam:RF` | n/a | INFERNAL block (4,227) is the family item, HMMER3 block (4,227) is the cross-check |
| EPDnew, ENCODE cCRE, FANTOM5, small files | see T9-07 | | | | none | unchanged from T9-07 (`not_built` / `no_anchor` / `out_of_recipe`); not in this ticket's list (EPDnew has an anchor via `DR EnsemblT` and could become a promoter facet later) |

Final per-group disposition counts are in `coverage-t917/summary.json` of the output directory (ledger difference 0).

## Amendments (dated, `date -u` of the shell)

- 2026-11-12T10:20Z Final numbers of the RNA rows: records of RNAcentral 46,210,324 and SILVA 605,794 end as 38,755,121 item records (35,666,626 unchanged v1 items, 3,088,495 v2 entries), 8,058,824 merged members, 2,173 held. SILVA: 605,326 of 605,794 are merged under 490,116 RNAcentral entries (RNAcentral already contains these sequences). Source of every number: `coverage-t917/summary.json`, `results/finalize.json`, `results/compress_final_f_gf.json`.
- 2026-11-12T10:20Z The Rfam region rows are covered only as aggregates (10,070,931 rows into 4,227 family aggregates); region coordinates are not rendered. Excluded groups unchanged from T9-07 with their recorded reasons (no new exclusion, none left as "later"): ENCODE cCRE / FANTOM5 (`no_anchor`: coordinates and TPM matrices, no Ensembl or UniProt identifier), EPDnew (`not_built`), Ensembl GTF start/stop codon rows (`out_of_recipe`), second path copies (`alias_of_canonical`).
- 2026-11-12T10:20Z Output directory `/nas/nas6/users/wzc/datasets/training-items-v1/t9-17-gene-rna-merge-20261112/`; bridge `/nas/nas6/users/wzc/datasets/_l2_bridges/20261112-t917-gene-rna-merge/`.
