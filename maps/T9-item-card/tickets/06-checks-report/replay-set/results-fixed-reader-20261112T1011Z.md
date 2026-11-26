# Replay on the fixed reader (T2-26 fixed-ops) - results 20261112T1011Z

Reader tree: /nas/nas8/users/wzc/docs/maps/T2-l1-all-v3/tickets/26-default-catalog-unknown-columns/fixed-ops/ops. Candidate = L1_V3_CATALOG=/nas/nas3/users/wzc/datasets/_catalog-v3-candidate-20261112; control = L1_V3_CATALOG=/nas/nas3/users/wzc/datasets/_catalog-v3-draft (same tree, same items, seed 910001). Explicit --reader-ops and --catalog in every run; nothing read through the default catalog. Processes only (one process per worker, pyarrow cpu/io threads 1).

| line / dataset | candidate n | candidate failed | control n | control failed | hash differs (cand vs ctrl) | errors |
|---|---:|---:|---:|---:|---:|---|
| A|biorxiv-abstracts-api-partial | 1000 | 0 | 1000 | 0 | 0 | - |
| A|biorxiv-europe-pmc | 1000 | 0 | 1000 | 0 |  | - |
| A|finefineweb | 2628 | 0 | 2628 | 0 |  | - |
| A|fineweb-edu-sample-10bt | 1026 | 0 | 1026 | 0 |  | - |
| A|moltextnet | 1007 | 0 | 1007 | 0 |  | - |
| A|pes2o-v3 | 1181 | 0 | 1181 | 0 |  | - |
| A|pmc-common-pile | 1032 | 0 | 1032 | 0 |  | - |
| A|pubmed | 1117 | 0 | 1117 | 0 |  | - |
| A|source-ccf889fe6089 | 1004 | 0 | 1004 | 0 |  | - |
| A|uspto-rxn-interleaved | 1005 | 0 | 1005 | 0 |  | - |
| compound|pubchem-2d-sdf | 1700 | 0 | 1700 | 0 | 0 | - |
| pmc_oa|pmc-oa-xml-txt-partial | 1500 | 0 | 1500 | 0 |  | - |
| protein|uniprot-swiss-prot | 38 | 0 | 38 | 0 |  | - |
| protein|uniprot-trembl | 1262 | 0 | 1262 | 0 |  | - |
| zinc|zinc20-2d | 3000 | 0 | 3000 | 0 | 0 | - |
| rna|nas4-supplemental | 600 | 0 | 600 | 0 | 0 | - |
| silva|nas4-supplemental | 90 | 0 | 90 | 0 |  | - |
| struct|wwpdb-mmcif | 360 | 0 | 360 | 0 | 0 | - |
| small|lbdd | 457 | 0 | 457 | 0 | 0 | - |
| small|source-42887feb0c12 | 143 | 0 | 143 | 0 |  | - |
| gene (builder's own replay.py via run_builder_replay.py, 400 genes) | 400 | 0 | 400 | 0 | n/a (pass/sha_equal 400 vs 400) | - |
| 178-item failure list (seed 908101) | 178 | 0 | 178 | 0 | | - |

Notes: small molecules are read-level (digest of the read row), no body replay. A text and ZINC20/protein/compound/pmc-oa runs are the full-size sets (12,000 / 3,000 / 1,300 / 1,700 / 1,500); RNA, wwPDB and small are reduced samples (n-scale 0.3) because the full-size combined run t9-06rs-candC-0930440 gave no output after 34 minutes and was stopped by run id. No failing item in any run, so no failure csv; per-item results: results/*.csv (columns line, dataset, item_id, record_id, ok, got_sha256, error). A first small-molecule candidate run failed 118 of 143 MoleculeNet records because of a record-id form error in this script (fixed; kept as candq-S-badform.*).
Leased cores per run (cpu_cores requested = workers + 2 margin): A 26 (24 workers), protein/pmc-oa/compound 14 (12), ZINC20 8 (6), RNA/wwPDB/small/gene reduced runs 8 (6) each; busy workers were not measured separately (runs ended 3 to 9 minutes). Two runs (wwPDB candidate and control) stayed alive after finishing (pool shutdown hang) until stopped by run id; the script now exits explicitly.
