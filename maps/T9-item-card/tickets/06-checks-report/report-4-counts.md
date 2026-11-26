# T9-06 part 4: counts and ratios against L1 (check 5)

**The bases overlap across packs: do not sum item counts, bytes or tokens across lines** (the same proteins are in the base pack and in prot-pack v3; ZINC20 and small-molecule rows alias PubChem items; pmc-oa is also in the A ledger; the T9-12 aggregates cite records other lines also touch). Token cells say counted or estimated.

Each number is **counted** (all rows of the tables or L1 files read in this run) or **estimated** (sample; n and spread given) or QUOTED. Tokens: Qwen3.5-27B replica `tokenizer.json`, not the L4-bound tokenizer. `counts.json` regenerated 11-12T08:23Z.

## Lines 1 to 3 (`counts.json`)
| | 1 A text | 2 protein | 3 compound |
|---|---:|---:|---:|
| L1 records (ledger = catalog) | 682,016,749 | 150,006,383 | 125,234,916 |
| items (counted) | 673,544,601 (usable after isolation_hold: 673,459,438) | 150,006,383 | 124,637,872 final (124,664,203 build3) |
| text/body bytes (counted) | 2,763,375,383,755 referenced text (not stored) | 215,101,342,455 | 96,277,357,274 |
| item table bytes | 37,477,012,108 | 11,230,377,617 | 5,637,087,034 |
| L1 stored bytes | 1,900,160,245,278 (read units) | 92,666,594,368 | 74,255,258,589 |
| tokens | estimated 618.4 B +- 1.9 B (all items) | Swiss-Prot counted, TrEMBL estimated (hash sample): ~ 107.22 B estimated total | counted 48.65 B (build3 bodies) |

A licence-hold note: with ledger coverage-final-r5 the licence hold is not applied in 'usable' (nothing is held for licence reasons); only the 85,163 isolation_hold items are subtracted.

## Lines 4 to 9
| line | items | body bytes | L1 stored bytes | tokens | state |
|---|---:|---:|---:|---|---|
| 4 gene/RNA | 46,900,290 (RNA 46,813,945, genes 86,345) | 41,702,999,423 | 25,309,754,012 | genes 318,627,586 counted; RNA 20.44 B estimated | regenerated 11-12T08:51Z |
| 5 wwPDB | 257,681 | 4,654,796,059 | 44,347,847,773 | 3,945,845,288 counted | regenerated 11-12T07:44Z |
| 6a ZINC20 | 1,884,016,434 | 553,979,781,668 | 177,198,682,799 | ESTIMATED ~295.6 B (QUOTED: T9-09 sample, not re-measured) | regenerated 11-12T07:54Z |
| 6b pmc-oa | 159,195 | 2,133,609,003 | 2,936,328,976 | not counted | regenerated 11-12T07:49Z |
| 7 small mol | 398,296 | 129,995,178 | 5,988,691,839 | not measured | regenerated 11-12T08:04Z |
| 8 protein bridge v3 | 124,817,862 | 284,334,585,156 | 82,435,279,959 | base 197,455,327,699 bytes + ext 86,879,257,457 bytes; tokens: ESTIMATED +40.3 B (QUOTED from T9-10; base-token column sum 538,845,148) | regenerated 11-12T08:07Z |
| 9 cell aggregates | 71,974 | 153,418,693 | 1,983,449,205,496 | COUNTED 75,525,251 (QUOTED from T9-12, every body) | regenerated 11-12T08:33Z |

Line 7 (small molecules): library 398,296 items; **default view 304,039 main-segment items**: the qm9/qm8/qm7 patch items (94,257, 23.7%) stay in the library but are out of the default view until the FCD input-set protocol check (`benchmark/tasks.md` lines 104 to 110) is done (open item for the user/T7: 'qm9 protocol check'). Line 9 run-qc items (506) stay in the library but are out of the default stage-1 NTP mix.
Line 8 (prot-pack v3): `items/B/prot-pack-v3` is a patch segment: its 124,817,862 items are the same proteins as 124.8M of the 150,006,383 base items; the final protein set is the base minus those ids plus the v3 rows; the base and the v3 numbers are never added. Bodies +40.4% (+86.9 GB, `ext_n_bytes` above), tokens about +40.3 B (estimated by T9-10, QUOTED).
Line 9 (T9-12): 71,974 aggregate items (1,810 `ae_exp`, 69,658 `ae_gene`, 506 `sra_run`); bodies 153,418,693 bytes, 1 : 13,027 of the 1,998,620,604,494 L1 stored bytes cited (QUOTED, T9-12): a summary, not a compression.

## Compression: what merges or references and what does not (headline compression only from the first group)
**Merge / reference:** UniRef50 representatives (join to the rep-to-item bridge): 34,327,824 representative items = 22.88% of items (77.12% fewer), 37,163,106,680 bytes = 17.28% of bytes (counted); about 18.1 B tokens = 16.93% (estimated). The map's 'about 74%' is the complement of 38,840,027/150,006,383 = 25.9% (row-count division incl. UniParc-only clusters), not like for like. A-text references: item tables are 1.36% of the referenced text bytes and 1.97% of the L1 stored bytes, but there are 1.079 items per referenced record (chunking). Aliases onto existing items: A 49.45M `.xml.gz`/unpacked alias records not built; ZINC20 rows aliased to PubChem items 36,022,542 and to earlier ZINC rows 10,266,265; compound duplicate-CID rows 570,710.
**Not compression (1:1 re-renderings, expansions, summaries):** the 46,813,945 RNA items (1:1, body bytes 1.62x the L1 stored bytes of the 54 ledger units); ZINC20 items (0.976 items per `.txt` row, rendered text 3.13x the L1 bytes of both copies: expansion); compound items (0.9952 items per record, bodies 1.30x L1); the base protein pack without representative selection (text 2.32x L1 bytes); prot-pack v3 (+40.4% of body text bytes, QUOTED from T9-10; `ext_n_bytes` above); wwPDB (a selective view, 10.5% of L1 v3 bytes, not lossless); the 71,974 T9-12 aggregate items (summaries; about 3% of the cited records printed, QUOTED from T9-12). pmc-oa: A-type references (159,195 chunk items from 51,825 article records).

## Honest gaps
pmc-oa: 211,653 xml node fragments and 55,189 metadata fragments are `out_of_recipe`; ZINC20 L1 bytes differ between T9-06's stat of `records/*.parquet` and the T9-09 Answer's 199.4 GB (different stat, not reconciled); T9-10 tokens are an estimate; A output is on nas6 (spec says nas3); tokens from a non-L4 tokenizer.
