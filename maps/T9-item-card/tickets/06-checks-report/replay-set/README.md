# T9-06 replay set (for T2: draft vs candidate / fixed reader)

Script: `replay_set.py` (+ `run_builder_replay.py` for the gene builder's own replay). No catalog path is hard-coded: `--reader-ops` (directory that contains the package `l1_v3`) and `--catalog` (value of `L1_V3_CATALOG`, set before the reader is imported) are arguments; `--units-catalog` only locates unit dirs for compound items (default `_catalog/l1-v3/units.parquet`).

```
python -I replay_set.py --reader-ops <DIR_with_l1_v3> --catalog <CATALOG_DIR> --out <PREFIX> [--seed 910001] [--workers 8]
       [--lines A,pmc_oa,protein,compound,rna,struct,zinc,small,gene] [--n-scale 1.0] [--per-ds 1000] [--tiny]
```
Output: `<PREFIX>.csv` (line, dataset, item_id, record_id, ok, got_sha256, error: one row per replayed item) and `<PREFIX>.summary.json` (per group n / failed / error texts, reader module path, reader CATALOG, seed, workers).

## Threads
Processes only. `--workers N` = N forked processes (default 8), each single-threaded: `pyarrow.set_cpu_count(1)`, `set_io_thread_count(1)`, OMP/MKL/OpenBLAS/RAYON threads 1, no ThreadPoolExecutor, no lock needed (nothing is shared between processes). The gene builder replay (`replay.py --procs`) also uses processes.

## The read calls (exactly the builders'/checkers' forms)
| line | call | record id form | columns |
|---|---|---|---|
| A text (10 datasets) | `reader.read_record(record_id, dataset=ds, columns=fields)` then `a_render.compose` and `[span_start:span_end]`, read twice with `reader.clear_caches()` between | `l1_record_id` of the item row (`<key>:v2:<ordinal>`; some `<key>:v2:00`) | `build_a.CFG[ds]`: pubmed `[title, abstract]`; biorxiv `[title, abstract_text]`; pes2o-v3, pmc-common-pile, finefineweb, fineweb-edu-sample-10bt, moltextnet, uspto-rxn-interleaved `[text]`; MegaScience `[question, answer]` |
| pmc-oa | same call, `dataset='pmc-oa-xml-txt-partial'` | `<member>:pmc:<ordinal>` as stored in `l1_record_id` | `[text]` |
| protein | T9-04 `replay.rebuild`: `read_record(rid, dataset=ds, columns=None)`; `children(rid, 'features', columns=[key, location, qualifiers])`, `children(rid, 'xrefs', columns=[database, id, rest])`, `children(rid, 'lines', columns=[tag, text])` | `'%s:%012d' % (l1_key, l1_ordinal)` | None / lists as shown |
| compound | T9-05: `read_record(rid, dataset='pubchem-2d-sdf')` (full row, `properties` list) + side tables | rid from the unit's `index.parquet` (`l1_unit_id`, `l1_unit_row`) | none |
| rna / silva | T9-07: `read_record(rid, dataset='nas4-supplemental', columns=None)`, fasta in `raw_record` | `'%s:%012d' % (l1_key, l1_ordinal)` | None |
| wwPDB | T9-08: `read_record(l1_record_id)` and `children(l1_record_id, 'atoms')` | `l1_record_id` | none |
| ZINC20 | T9-09: `read_record('<txt_key>:v2:<row:012d>', dataset='zinc20-2d')`, `payload.fields` | tranche key + unit row | none |
| small molecules | `read_record('<l1_key>:v2:<l1_ordinal:012d>', dataset=<lbdd|source-42887feb0c12>, columns=None)`; READ-LEVEL ONLY: the body needs RDKit/lookup tables, so a digest of the returned row is stored (`got_sha256`), compare draft vs candidate digests | `key:v2:ordinal` | None |
| gene | the builder's own `07-build-gene-rna-pack/code/replay.py --kind gene` run through `run_builder_replay.py` (reader preloaded from `--reader-ops`) | | |

Comparison: for A, pmc-oa, protein, compound, rna, wwPDB, ZINC20 the sha256 of the re-rendered body/text is compared with the item table's `content_sha256` (ZINC: raw 32 bytes) and the byte length; `ok` = equal and both reads equal. Error text = `ExceptionType(message[:240])`.

## ID lists (draft vs candidate for exactly the ledger ids)
See `lists/README_lists.md` (size estimate, the extraction script `extract_ids.py`, the ledger paths and the deterministic samples).
