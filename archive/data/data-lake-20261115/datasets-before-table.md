> 快照整理：2026-11-15 UTC；上游：[L1 存储底座](../../../maps/T2-l1-all-v3/L1-storage-base.md)、[名称表](../../../maps/T2-l1-all-v3/L1-name-map.csv)、[模态表](../../../maps/T2-l1-all-v3/L1-by-modality.md)。仅转录既有证据，各层日期与分母见正文；未重算全量。

# L1 数据集总表

整理日期：2026-11-15。标识、显示名、模态与 live 注册逐字抄自 [名称底表](../../../maps/T2-l1-all-v3/L1-name-map.csv)；另列任务指定的四项未入 L1 来源（注册 N 依据任务，显示名与模态描述沿用原来源页）。CSV 未单列快照时间；其配套 [存储底座表](../../../maps/T2-l1-all-v3/L1-storage-base.md)注明盘点 2026-11-12 22:26 UTC、在线核对至 2026-11-13 02:23 UTC，并含 2026-11-13 19:34Z 尾项说明。本页引用这些文件的现有快照，不代表重新查询 live。

口径：底座表列 **90 个字面 dataset 标识**，不是去重数据集数；历史来源目录的 **53 个不同 dataset 值**、slot2 时 live 的 **38 个**与当前注册集合不可混算。最新在线集合沿用底座表所述 published candidate5-core46；本页不重新查 live。

范围列“底座”逐字抄存储底座表 records；“原件”及已有验收链接抄自[原来源页归档](../raw-20261115/sources.md)，沿用各自观察日期。未取得原件说明时保留 CSV source_uri（可能含工作视图或代表文件，不声称完整原件清单）；缺项写“未核”。各范围不可相加，注册 Y 不等于全历史目录覆盖或训练准入。

“原件现在是否存在”仅于 2026-11-15 对本机明确绝对路径运行 `test -e`，逐路径标“在/不在”；目录存在不代表其全部成员存在。“未查”用于未核路径、通配符、包内定位及独立 Pro5000 存储；未读取原件内容。

| dataset_id | 显示名 | 模态 | live 注册（CSV 原文） | 原件路径 | 原件现在是否存在 | 范围/条数 | 验收/回执链接 | 备注 |
|---|---|---|---|---|---|---|---|---|
| <a id="HuggingFaceH4--no_robots"></a>`HuggingFaceH4--no_robots` | HuggingFaceH4--no_robots | 文本/对话/代码 | Y | 未核 | 未查 | <br>底座：已登记 9,500 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="SWE-bench--SWE-smith-py"></a>`SWE-bench--SWE-smith-py` | SWE-bench--SWE-smith-py | 文本/对话/代码 | Y | 未核 | 未查 | <br>底座：已登记 50,928 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="SWE-bench--SWE-smith-trajectories"></a>`SWE-bench--SWE-smith-trajectories` | SWE-bench--SWE-smith-trajectories | 文本/对话/代码 | Y | 未核 | 未查 | <br>底座：已登记 24,120 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="allenai--Dolci-Instruct-SFT"></a>`allenai--Dolci-Instruct-SFT` | allenai--Dolci-Instruct-SFT | 文本/对话/代码 | Y | 未核 | 未查 | <br>底座：已登记 2,152,352 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="allenai--tulu-3-sft-mixture"></a>`allenai--tulu-3-sft-mixture` | allenai--tulu-3-sft-mixture | 文本/对话/代码 | Y | 未核 | 未查 | <br>底座：已登记 939,583 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="bern2"></a>`bern2` | bern2 | 未核 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `resources/normalization/rawdata/Chebi_names_20210801.tsv`；`resources/GNormPlusJava/Dictionary/CTDStopWord.tsv`；`resources/normalization/normalizers/gene/Dictionary/CTDAddWord.tsv`；`resources/GNormPlusJava/Dictionary/CTDAddWord.tsv`；`resources/normalization/normalizers/gene/Dictionary/CTDStopWord.tsv`；`resources/tmVarJava/corpus/mutation_annotation_guidelines.txt`；`resources/tmVarJava/corpus/test.txt`；`resources/tmVarJava/corpus/train.txt` | 未查 | <br>底座：来源目录逻辑总数 666,999,507<br>typed/packed 51,772,324 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="bindingdb"></a>`bindingdb` | bindingdb | 未核 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/bindingdb` | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/bindingdb`：在 | 原件：`BindingDB_All_202609_tsv.zip` 约 0.594 GB；TSV 解压约 8.985 GB。<br>底座：来源目录逻辑总数 3,237,052<br>表格底座 3,237,052 | [第 02 层回执](/nas/nas8/users/wzc/audits/d1-stage4-existing-scope-20261025/bindingdb-l2-byte-map.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-bindingdb-closure-20261102/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-bindingdb) |
| <a id="biolip3"></a>`biolip3` | biolip3 | 结构/复合物 | Y（所列标准底座已上线；非全历史目录覆盖声明） | Pro5000：`/nas/nas5/yjx/scinetics-unified-tokenizer/data/biolip3/`，原始下载 `raw-20261021/files/` | `/nas/nas5/yjx/scinetics-unified-tokenizer/data/biolip3/`：未查 | 原件：1976 份实验受体/配体压缩包及 4 份注释、序列和说明文件，共 1980 文件、19,179,762,193 bytes<br>底座：来源目录逻辑总数 2,764,989<br>已登记 2,852,810<br>docblock 520,167 | [实验正本](../../experiments/records/20261023-biolip3-structure-audit.md)；[缓存全量映射终审](/nas/nas8/users/wzc/audits/d1-l2-biolip-cache-20261025/finalization.json)；[BioLiP3结构pilot实验记录](../../experiments/records/20261023-biolip3-structure-audit.md)；[总体实验记录](../../experiments/records/20261023-biolip3-structure-audit.md)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-biolip-root-coverage-20261103/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-biolip3) |
| <a id="biorxiv-abstracts-api-partial"></a>`biorxiv-abstracts-api-partial` | biorxiv-abstracts-api-partial | 文本/对话/代码 | Y | 旧页：`/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/biorxiv-abstracts-v1/raw`；新页：`/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/increment-pages`。冻结 SQLite `pages.source_path` 逐页记录绝对路径、字节、SHA-256、窗口、游标和行数。 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/biorxiv-abstracts-v1/raw`：在<br>`/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/increment-pages`：在 | 原件：2013-11-01 至 2026-09-10 的 155/155 个计划月窗；16,095 个原始 JSON 响应页，共 1,081,549,562 B。旧 308 页保留在原始目录，新采 15,787 页另存，不将旧 308 页再相加一次。<br>底座：来源目录逻辑总数 480,700<br>已登记 480,700 | [固定回执](/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/checkpoints/windows-155-pages-016095-rows-000480700-verified-v2/checkpoint-receipt.json)；[独立审计](/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/checkpoints/windows-155-pages-016095-rows-000480700-verified-v2/independent-audit.json)；[构建器](/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/build_sidecar.py)；[独立审计器](/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/independent_audit.py)；[最终交接回执](/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/final-handoff.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-biorxiv-api-closure-20261103/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-biorxiv-abstracts-api-partial) |
| <a id="biorxiv-europe-pmc"></a>`biorxiv-europe-pmc` | biorxiv-europe-pmc | 文本/对话/代码 | Y | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/europepmc-biorxiv-v1/pages` | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/europepmc-biorxiv-v1/pages`：在 | 原件：历史查询登记遍历 349,072 条；当前原始 `pages/` 有 700 个 JSON 响应/回执文件，共 1,371,938,313 B（2026-10-23 stat）。<br>底座：来源目录逻辑总数 349,422<br>已登记 349,422 | 未核；专页所列记录入口见备注；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-biorxiv-epmc-20261102/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-biorxiv-europe-pmc) |
| <a id="biorxiv-europepmc-benchmark-probe"></a>`biorxiv-europepmc-benchmark-probe` | biorxiv-europepmc-benchmark-probe | 文本/对话/代码 | Y | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/benchmarks/europepmc-biorxiv-20260911-v1` | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/benchmarks/europepmc-biorxiv-20260911-v1`：在 | 原件：23 个文件、38,804,924 B；21 个 JSON 响应包含 10,040 条记录出现次数，对应 10,030 个不同的 Europe PMC ID 和 DOI<br>底座：来源目录逻辑总数 10,082<br>已登记 10,082 | [规则解析回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/europepmc-biorxiv-benchmark-probe/summary.json)；[独立原件回读](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/europepmc-biorxiv-benchmark-probe/independent-audit.json)；[ID+DOI 配对覆盖回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/europepmc-biorxiv-benchmark-probe/main-view-pair-audit.json)；[全量多重集独立审计](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/europepmc-biorxiv-benchmark-probe/exact-locator-bridge-v1/independent-audit.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-biorxiv-probe-closure-20261103/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-biorxiv-europepmc-benchmark-probe) |
| <a id="chebi20"></a>`chebi20` | chebi20 | 未核 | Y | 未核 | 未查 | <br>底座：底座 33,008 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="crossdocked2020-v1-3"></a>`crossdocked2020-v1-3` | crossdocked2020-v1-3 | 结构/复合物 | Y（所列标准底座已上线；非全历史目录覆盖声明） | 原压缩包 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/crossdocked/CrossDocked2020-v1.3/`；展开物理文件 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked` 与 `/nas/nas2/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked`。 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/crossdocked/CrossDocked2020-v1.3/`：在<br>`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked`：在<br>`/nas/nas2/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked`：在 | 原件：42 个 `.types` 文件的冻结候选范围；另记录 NAS5+NAS2 全物理目录。原始压缩包和解包视图不重复计源。<br>底座：来源目录逻辑总数 379,871,366<br>已登记 97,169,633<br>docblock 331,058,164 | [原包至展开文件全量回执](/nas/nas8/users/wzc/audits/d1-crossdocked-archive-l2-20261025/full_archive_l2_audit.json)；[候选范围总回执](/nas/nas8/users/wzc/audits/d1-topology-crossdocked-coordinates-20261025/combined_audit.json)；[全物理 GNINA](/nas/nas8/users/wzc/audits/d1-topology-crossdocked-unreferenced-20261025/full_native_audit.json)；[全物理 SDF](/nas/nas8/users/wzc/audits/d1-topology-crossdocked-unreferenced-20261025/all_physical_sdf_audit.json)；[文件名候选](/nas/nas8/users/wzc/audits/d1-topology-crossdocked-unreferenced-20261025/extra_gnina_companion_index_audit.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-crossdocked-archive-coverage-20261103/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-crossdocked2020-v1-3) |
| <a id="crossdocked2020-v1-3--ppiref"></a>`crossdocked2020-v1-3--ppiref` | crossdocked2020-v1-3--ppiref | 结构/复合物 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/x1/4x17-final-tot_A_D.pdb`；`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/f1/3f1i-final-tot_C_S.pdb`；`/nas/nas2/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked/CrossDocked2020_v1.3/DPOG1_HUMAN_70_1239_0/4ztz_A_rec_4ztz_dcp_lig_it2_tt_docked.sdf`；`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/g7/1g7y-final-tot_A_B.pdb`；`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/sj/5sja-final-tot_A_B.pdb`；`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/jl/6jla-final-tot_A_D.pdb`；`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/jl/6jll-final-tot_D_O.pdb`；`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/ew/2ewc-final-tot_A_J.pdb` | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/x1/4x17-final-tot_A_D.pdb`：不在<br>`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/f1/3f1i-final-tot_C_S.pdb`：不在<br>`/nas/nas2/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked/CrossDocked2020_v1.3/DPOG1_HUMAN_70_1239_0/4ztz_A_rec_4ztz_dcp_lig_it2_tt_docked.sdf`：不在<br>`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/g7/1g7y-final-tot_A_B.pdb`：不在<br>`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/sj/5sja-final-tot_A_B.pdb`：不在<br>`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/jl/6jla-final-tot_A_D.pdb`：不在<br>`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/jl/6jll-final-tot_D_O.pdb`：不在<br>`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref/pdb_redo_ppi_10A/ew/2ewc-final-tot_A_J.pdb`：不在 | <br>底座：来源目录逻辑总数 447,299<br>已登记 157,316<br>docblock 289,983 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="finefineweb"></a>`finefineweb` | finefineweb | 文本/对话/代码 | Y | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/finefineweb` | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/finefineweb`：在 | 原件：Biology：86,359,301 条；433.88 GB；Chemistry：34,015,312 条；142.96 GB；Medical：160,389,012 条；737.93 GB；Health：241,014,322 条；1,069.20 GB。当前五千余个 JSONL 物理文件合计 2,383,968,495,019 B（2026-10-23 stat）。<br>底座：来源目录逻辑总数 521,777,947<br>已登记 521,777,947 | [发布版本绑定回执](/nas/nas7/AI4AI/experiments/data/20261023_finefineweb_native_g1/publisher-binding-v1/receipt.json)；[实验计划、解析与审计记录](/nas/nas7/AI4AI/experiments/data/20261023_finefineweb_native_g1/record.md)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-small-gaps-20261103/finefineweb/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-finefineweb) |
| <a id="fineweb-edu-sample-10bt"></a>`fineweb-edu-sample-10bt` | fineweb-edu-sample-10bt | 文本/对话/代码 | Y | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/fineweb-edu-10bt` | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/fineweb-edu-10bt`：在 | 原件：14 个 Parquet；9,672,101 条；物理文件 28,518,193,415 B（2026-10-23 stat）。<br>底座：来源目录逻辑总数 9,672,101<br>已登记 9,672,101 | [L1 独立回执](/nas/nas8/users/wzc/audits/d1-fineweb-edu-l1-20261025/verification.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-fineweb-edu-sample-10bt) |
| <a id="genomicbenchmarks_human_nontata_promoters_v0"></a>`genomicbenchmarks_human_nontata_promoters_v0` | genomicbenchmarks_human_nontata_promoters_v0 | 核酸序列 | Y | 未核 | 未查 | <br>底座：底座 36,131 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="google-research-datasets--mbpp"></a>`google-research-datasets--mbpp` | google-research-datasets--mbpp | 文本/对话/代码 | Y | 未核 | 未查 | <br>底座：已登记 494 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="jglaser-binding-affinity"></a>`jglaser-binding-affinity` | jglaser-binding-affinity | 未核 | Y（所列标准底座已上线；非全历史目录覆盖声明） | H100-NAS1：`/nas/nas1/shared/wzc-missing-hf-raw-20261024/jglaser__binding_affinity/11e49b7ece33d62afd7f65bc05ce60ad37f9ba7b/data/all.parquet` | `/nas/nas1/shared/wzc-missing-hf-raw-20261024/jglaser__binding_affinity/11e49b7ece33d62afd7f65bc05ce60ad37f9ba7b/data/all.parquet`：不在 | 原件：固定 revision 的 `data/all.parquet`；1,836,729 条。<br>底座：来源目录逻辑总数 3,673,458<br>表格底座 3,673,458 | 未核；专页所列记录入口见备注；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-jglaser-binding-affinity) |
| <a id="lbdd"></a>`lbdd` | lbdd | 未核 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/example_molblock_charges.pkl`；`/nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses-test-scaffolds.csv.gz`；`/nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses-test.csv.gz`；`/nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses-train.csv.gz.lfs-pointer`；`/nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses_test_scaffold_molblock_charges.pkl`；`/nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses_aq_hdf5/molblock_charges_0.h5`；`/nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses_aq_hdf5/molblock_charges_1.h5`；`/nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses_aq_hdf5/molblock_charges_2.h5` | `/nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/example_molblock_charges.pkl`：在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses-test-scaffolds.csv.gz`：不在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses-test.csv.gz`：不在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses-train.csv.gz.lfs-pointer`：在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses_test_scaffold_molblock_charges.pkl`：在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses_aq_hdf5/molblock_charges_0.h5`：在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses_aq_hdf5/molblock_charges_1.h5`：在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/lbdd/moses_aq_hdf5/molblock_charges_2.h5`：在 | <br>底座：来源目录逻辑总数 3,522,714<br>typed/packed 3,522,714 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="matbench_dielectric"></a>`matbench_dielectric` | matbench_dielectric | 材料 | Y | 未核 | 未查 | <br>底座：底座 4,764 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="matbench_expt_gap"></a>`matbench_expt_gap` | matbench_expt_gap | 材料 | Y | 未核 | 未查 | <br>底座：底座 4,604 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="matbench_expt_is_metal"></a>`matbench_expt_is_metal` | matbench_expt_is_metal | 材料 | Y | 未核 | 未查 | <br>底座：底座 4,921 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="matbench_glass"></a>`matbench_glass` | matbench_glass | 材料 | Y | 未核 | 未查 | <br>底座：底座 5,680 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="matbench_jdft2d"></a>`matbench_jdft2d` | matbench_jdft2d | 材料 | Y | 未核 | 未查 | <br>底座：底座 636 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="matbench_log_gvrh"></a>`matbench_log_gvrh` | matbench_log_gvrh | 材料 | Y | 未核 | 未查 | <br>底座：底座 10,987 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="matbench_log_kvrh"></a>`matbench_log_kvrh` | matbench_log_kvrh | 材料 | Y | 未核 | 未查 | <br>底座：底座 10,987 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="matbench_mp_e_form"></a>`matbench_mp_e_form` | matbench_mp_e_form | 材料 | Y | 未核 | 未查 | <br>底座：底座 132,752 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="matbench_mp_gap"></a>`matbench_mp_gap` | matbench_mp_gap | 材料 | Y | 未核 | 未查 | <br>底座：底座 106,113 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="matbench_mp_is_metal"></a>`matbench_mp_is_metal` | matbench_mp_is_metal | 材料 | Y | 未核 | 未查 | <br>底座：底座 106,113 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="matbench_perovskites"></a>`matbench_perovskites` | matbench_perovskites | 材料 | Y | 未核 | 未查 | <br>底座：底座 18,928 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="matbench_phonons"></a>`matbench_phonons` | matbench_phonons | 材料 | Y | 未核 | 未查 | <br>底座：底座 1,265 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="matbench_steels"></a>`matbench_steels` | matbench_steels | 材料 | Y | 未核 | 未查 | <br>底座：底座 312 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="moltextnet"></a>`moltextnet` | moltextnet | 未核 | Y | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/moltextnet` | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/moltextnet`：在 | 原件：2,474,584 条 train JSONL；5,415,147,110 B。字段为 `id`、`canonical_smiles`、`description`。<br>底座：来源目录逻辑总数 2,474,584<br>docblock 2,474,584 | 未核；专页所列记录入口见备注；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-moltextnet) |
| <a id="nas4-supplemental"></a>`nas4-supplemental` | nas4-supplemental | 混合 | Y（candidate5-core46 已上线所列 FASTQ5；MTX 尾部2 已随 slot3 上线） | `/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/raw/` | `/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/raw/`：在 | 原件：19,509个落盘文件；各子来源与聚合交付视图分母见备注<br>底座：来源目录逻辑总数 54,676,100,523<br>已登记 52,207,043,781<br>尾部2 248,250,337<br>FASTQ5已登记 candidate5-core46 1,742,295,424 | [核验回执](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/deepstarr-zenodo-upstream-audit-a1.json)；[Expression Atlas G1方案与回执](../../../experiments/20261023-expression-atlas-g1/PLAN.md)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-nas4-supplemental-quality-acceptance-20261104/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-nas4-supplemental) |
| <a id="nvidia--Nemotron-Agentic-v1"></a>`nvidia--Nemotron-Agentic-v1` | nvidia--Nemotron-Agentic-v1 | 文本/对话/代码 | Y | 未核 | 未查 | <br>底座：已登记 335,142 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="open-alphaseq"></a>`open-alphaseq` | open-alphaseq | 未核 | Y（所列标准底座已上线；非全历史目录覆盖声明） | H100-NAS1：`/nas/nas1/shared/wzc-missing-hf-raw-20261024/aalphabio__open-alphaseq/3fb6b28b3ee758a7dfeaca5f14949dc505e90fda/data/YM_*/data.parquet` | `/nas/nas1/shared/wzc-missing-hf-raw-20261024/aalphabio__open-alphaseq/3fb6b28b3ee758a7dfeaca5f14949dc505e90fda/data/YM_*/data.parquet`：未查 | 原件：9 个公开配置；1,705,908 条实验记录。<br>底座：来源目录逻辑总数 3,411,816<br>表格底座 3,411,816 | [独立扫描回执](/nas/nas8/users/wzc/audits/d1-topology-protein-structure-20261025/verification.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-open-alphaseq) |
| <a id="open-r1--OpenR1-Math-220k"></a>`open-r1--OpenR1-Math-220k` | open-r1--OpenR1-Math-220k | 文本/对话/代码 | Y | 未核 | 未查 | <br>底座：已登记 20 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="open-thoughts--OpenThoughts-Agent-RL-5K"></a>`open-thoughts--OpenThoughts-Agent-RL-5K` | open-thoughts--OpenThoughts-Agent-RL-5K | 文本/对话/代码 | Y | 未核 | 未查 | <br>底座：已登记 10 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="open-thoughts--OpenThoughts-Agent-SFT-100K"></a>`open-thoughts--OpenThoughts-Agent-SFT-100K` | open-thoughts--OpenThoughts-Agent-SFT-100K | 文本/对话/代码 | Y | 未核 | 未查 | <br>底座：已登记 20 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="open-thoughts--OpenThoughts-Agent-SFT-ColdStartForRL-10K"></a>`open-thoughts--OpenThoughts-Agent-SFT-ColdStartForRL-10K` | open-thoughts--OpenThoughts-Agent-SFT-ColdStartForRL-10K | 文本/对话/代码 | Y | 未核 | 未查 | <br>底座：已登记 20 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="open-thoughts--OpenThoughts3-1.2M"></a>`open-thoughts--OpenThoughts3-1.2M` | open-thoughts--OpenThoughts3-1.2M | 文本/对话/代码 | Y | 未核 | 未查 | <br>底座：已登记 200 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="openai--grade-school-math"></a>`openai--grade-school-math` | openai--grade-school-math | 文本/对话/代码 | Y | 未核 | 未查 | <br>底座：已登记 7,473 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="pcqm4mv2"></a>`pcqm4mv2` | pcqm4mv2 | 分子 | Y | NAS6 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/pcqm4mv2/pcqm4m-v2-train.sdf.tar.gz` → NAS5 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pcqm4mv2/pcqm4m-v2-train.sdf/pcqm4m-v2-train.sdf`。 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/pcqm4mv2/pcqm4m-v2-train.sdf.tar.gz`：在<br>`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pcqm4mv2/pcqm4m-v2-train.sdf/pcqm4m-v2-train.sdf`：不在 | 原件：仅 OGB 官方 3D train SDF：原 tar.gz 1,559,712,928 B，唯一成员及 NAS5 SDF 9,746,078,962 B、3,378,606 条；不含验证/测试坐标。<br>底座：来源目录逻辑总数 3,378,606<br>已登记 3,378,606 | [终审](/nas/nas8/users/wzc/audits/d1-pcqm4mv2-l1-l2-20261025/finalization.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-pcqm4mv2-closure-20261102/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-pcqm4mv2) |
| <a id="pdbbind"></a>`pdbbind` | pdbbind | 结构/复合物 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/v2020-other-PL/1rbo/1rbo_protein.pdb`；`/nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/refined-set/2f2h/2f2h_protein.pdb`；`/nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/v2020-other-PL/3axm/3axm_protein.pdb`；`/nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/v2020-other-PL/3axk/3axk_protein.pdb`；`/nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/refined-set/3f33/3f33_protein.pdb`；`/nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/refined-set/3f37/3f37_protein.pdb`；`/nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/v2020-other-PL/2wik/2wik_protein.pdb`；`/nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/v2020-other-PL/2wig/2wig_protein.pdb` | `/nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/v2020-other-PL/1rbo/1rbo_protein.pdb`：在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/refined-set/2f2h/2f2h_protein.pdb`：在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/v2020-other-PL/3axm/3axm_protein.pdb`：在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/v2020-other-PL/3axk/3axk_protein.pdb`：在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/refined-set/3f33/3f33_protein.pdb`：在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/refined-set/3f37/3f37_protein.pdb`：在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/v2020-other-PL/2wik/2wik_protein.pdb`：在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/pdbbind/v2020-other-PL/2wig/2wig_protein.pdb`：在 | <br>底座：来源目录逻辑总数 339,572<br>已登记 147,541<br>docblock 256,080 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="pes2o-v3"></a>`pes2o-v3` | pes2o-v3 | 文本/对话/代码 | Y | `/nas/nas3/jiaxianyan/RSI-BioMatrix-data/pes2o-v3` | `/nas/nas3/jiaxianyan/RSI-BioMatrix-data/pes2o-v3`：在 | 原件：同一原始目录的 196 个 ZST、119,877,529,563 B，含 `pes2o/s2ag` 标题摘要 34,137,540 条与 `pes2o/s2orc` 全文 11,063,281 条，合计 45,200,821 条。两类原生记录由逐条 `source` 字段区分，不是两套单独文件。<br>底座：来源目录逻辑总数 45,200,821<br>已登记 45,200,821 | [分组与原始抽核回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-source-audit-v1.json)；[G2全量审计](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/science-g2-production-v1/independent-audit.json)；[全量分母与独立回读](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/independent-key-audit.json)；[候选边全量独立复核](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/independent-join-audit.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-pes2o-closure-20261102/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-pes2o-v3) |
| <a id="pmc-common-pile"></a>`pmc-common-pile` | pmc-common-pile | 文本/对话/代码 | Y | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pmc-commonpile-v1/raw/data` 有17个 `.jsonl.gz`，45,310,660,997 B，仓库revision `648b8cfc93953ca0663a9c96a8d842a91b98fb64`。[17包逐文件绝对路径及双侧SHA账本](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pmc-gzip-v1/absolute-source-paths.jsonl)、[独立最终对账](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pmc-gzip-v1/independent-finalizer.json)证明17/17包的上游压缩SHA、gzip CRC/EOF、解压SHA/字节与已独立审计的展开JSONL一致，0拒绝；压缩和展开不另计两个科学来源。 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pmc-commonpile-v1/raw/data`：在 | 原件：17 个 JSONL；4,068,867 条，其中 4,052,175 条有正文；物理文件 165,123,099,723 B（2026-10-23 stat）。<br>底座：来源目录逻辑总数 4,068,867<br>已登记 4,068,867 | [17包逐文件绝对路径及双侧SHA账本](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pmc-gzip-v1/absolute-source-paths.jsonl)；[独立最终对账](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pmc-gzip-v1/independent-finalizer.json)；[实验计划与验收记录](/nas/nas7/AI4AI/experiments/data/20261023_pubmed_native_g1/pmc-native-g1-record.md)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-pmc-common-pile) |
| <a id="pmc-oa-xml-txt-partial"></a>`pmc-oa-xml-txt-partial` | pmc-oa-xml-txt-partial | 文本/对话/代码 | Y | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pmc-oa-v1/articles`；原采集队列与上游清单位于同级 `queue.sqlite` 和 `inventory/`。 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pmc-oa-v1/articles`：在 | 原件：上游 inventory 目标 9,317,770 个版本；05:34 UTC 队列只读快照为 done 51,156、pending 9,262,561、inflight 32、skipped_non_oa 4,017、failed 4。仅对 done 的 **51,156 个版本、153,468 个已落地文件、7,241,861,711 B** 重算路径、大小和 SHA，全部匹配队列记录。逐文件[绝对路径清单](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/pmc-oa/absolute-source-paths.jsonl)和[审计回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/pmc-oa/summary.json)。`pending` 和 `inflight` **不是已验证原始文件**。<br>底座：来源目录逻辑总数 318,669<br>已登记 318,669 | [审计回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/pmc-oa/summary.json)；[交集回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/pmc-oa/pmcid-overlap.json)；[全量逐边独立复核](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/pmc-oa-to-pubmed-own-id/independent-audit.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-pmc-closure-20261103-night/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-pmc-oa-xml-txt-partial) |
| <a id="ppiref"></a>`ppiref` | ppiref | 结构/复合物 | Y | NAS6 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/ppiref` 三件 ZIP；NAS5 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref` 展开路径。 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/ppiref`：在<br>`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref`：在 | 原件：当前冻结清单含2,359,337个文件、115,252,683,636 B逻辑大小：2,122,193个PDB与237,144个零字节`.noppi`标记。分为6Å、10Å、PDB-REDO三个来源版本；不视为彼此无重合。旧登记 29.48 GB 是三件官方 ZIP 压缩原包，共 29,481,780,048 B；NAS5 的 115,252,683,636 B 是其 2,359,337 个 regular member 展开逻辑大小。<br>底座：来源目录逻辑总数 4,543,865<br>已登记 4,763,030 | [原件回执](/nas/nas8/users/wzc/audits/d1-l1-l2-ppiref-20261025/l1-receipt.json)；[独立终审](/nas/nas8/users/wzc/audits/d1-l1-l2-ppiref-20261025/l2-independent-finalizer.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-ppiref-closure-v2-20261103/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-ppiref) |
| <a id="protein-epistasis"></a>`protein-epistasis` | protein-epistasis | 未核 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/Processed_K50_dG_datasets.zip.lock`；`/nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/SOURCE_NOTES.md`；`/nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/autonomous_finisher.log`；`/nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/WATCHDOG_DONE`；`/nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/download_log.txt`；`/nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/autonomous_finisher.nohup`；`/nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/manifest_p0.1.json`；`/nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/manifest_p0.2.json` | `/nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/Processed_K50_dG_datasets.zip.lock`：不在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/SOURCE_NOTES.md`：不在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/autonomous_finisher.log`：不在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/WATCHDOG_DONE`：不在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/download_log.txt`：不在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/autonomous_finisher.nohup`：不在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/manifest_p0.1.json`：不在<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/protein-epistasis/megascale/manifest_p0.2.json`：不在 | <br>底座：来源目录逻辑总数 3,971,074<br>typed/packed 3,971,074 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="proteina-training-index"></a>`proteina-training-index` | proteina-training-index | 未核 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/proteina-training-data-indices-v1.0/proteina_training_data_indices.zip` | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/proteina-training-data-indices-v1.0/proteina_training_data_indices.zip`：在 | 原件：2026-10-19 来源登记：20,874,485 ID、2,094,880 reps、588,318 d_FS；ZIP 1,545,066,921 B。<br>底座：来源目录逻辑总数 67,401,532<br>表格底座 67,401,532 | 未核；专页所列记录入口见备注；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-proteina-closure-20261102/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-proteina-training-index) |
| <a id="pubchem-2d-sdf"></a>`pubchem-2d-sdf` | pubchem-2d-sdf | 分子 | Y | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/pubchem/compound-full-2026-09-11`：359 件 gzip，116,564,471,565 B；359/359 当前 SHA-256 与下载回执一致。[第 01 层回执](/nas/nas8/users/wzc/audits/d1-l1-pubchem2d-20261025/final-receipt.json) | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/pubchem/compound-full-2026-09-11`：在 | 原件：当前 G1 已对 359 件展开 SDF 做全量核对，得到 124,664,206 个记录定位；42,525 条仍需结构审查。<br>底座：来源目录逻辑总数 125,235,284<br>已登记 125,234,916 | [第 01 层回执](/nas/nas8/users/wzc/audits/d1-l1-pubchem2d-20261025/final-receipt.json)；[第 02 层独立验收](/nas/nas8/users/wzc/audits/d1-l2-pubchem2d-20261025/acceptance.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-small-gaps-20261103/pubchem-2d-sdf/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-pubchem-2d-sdf) |
| <a id="pubchem-3d"></a>`pubchem-3d` | pubchem-3d | 分子 | Y | NAS6 2026-09-12 `compound-3d-01conf`（专页未列完整绝对路径，未核） | 未查 | 原件：NAS6 2026-09-12 `compound-3d-01conf` SDF gzip 7,127 件、178,380,513,687 B；按已登记 manifest，不加推算的 36 个文件名。<br>底座：来源目录逻辑总数 147,096,740<br>已登记 147,089,609 | [合并终审](/nas/nas8/users/wzc/audits/d1-l2-pubchem3d-failures-20261025/combined-independent-finalizer.json)；[独立拓扑回执](/nas/nas8/users/wzc/audits/d1-topology-pubchem3d-sep284-20261025/release-overlay-independent-audit.json)；[逐路径与检索边界回执](/nas/nas8/users/wzc/audits/d1-topology-pubchem3d-lazy-20261025/gap-extended-local-search.json)；[查询回执](/nas/nas8/users/wzc/audits/d1-topology-pubchem3d-sep284-20261025/query-smoke.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-small-gaps-20261103/pubchem-3d/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-pubchem-3d) |
| <a id="pubchem-cid"></a>`pubchem-cid` | pubchem-cid | 未核 | Y（所列标准底座已上线；非全历史目录覆盖声明） | NAS6 `foundation-v1/public-batch2/raw/pubchem-extras-20260912-v1` 的五件 gzip 加 `raw/pubchem-extras/CID-PMID.gz` 一件保留版，共 6,854,006,170 B；NAS5 `pubchem-cid-current` 五表及 `pubchem-cid-pmid-retained` 一表，共 42,122,853,656 B。 | 未查 | 原件：5 张新快照表 + 1 张保留的 CID-PMID 表。<br>底座：来源目录逻辑总数 667,549,382<br>表格底座 667,549,382 | [原件回执](/nas/nas8/users/wzc/audits/d1-l2-pubchem-cid-20261025/l1-recommendation.json)；[视图终审](/nas/nas8/users/wzc/audits/d1-l2-pubchem-cid-20261025/finalizer.json)；[独立回执](/nas/nas1/shared/wzc-chem-bridge-20261024/pubchem-cid-three-audit/report.json)；[全源 EOF 审计](/nas/nas1/shared/wzc-chem-bridge-20261024/pubchem-cid-smiles-independent-audit/report.json)；[六表限定范围目录](/nas/nas8/users/wzc/audits/d1-topology-pubchem-cid-six-20261025/six-source-catalog.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-cid-closure-20261103/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-pubchem-cid) |
| <a id="pubchem-description-text"></a>`pubchem-description-text` | pubchem-description-text | 文本/对话/代码 | Y | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pubchem-descriptions-v1/raw` | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pubchem-descriptions-v1/raw`：在 | 原件：431 个 API JSON 响应页；833,034,315 B；430,202 个 annotations；430,588 条描述字符串；335,951 个 unique linked CID。采集时间为 2026-09-11。<br>底座：来源目录逻辑总数 430,202<br>已登记 430,202 | 未核；专页所列记录入口见备注；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-pubchem-description-20261102/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-pubchem-description-text) |
| <a id="pubchem-monthly-sdf"></a>`pubchem-monthly-sdf` | pubchem-monthly-sdf | 分子 | Y | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-monthly` | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-monthly`：在 | 原件：PubChem Compound Monthly/2026-09-01/SDF 冻结增量：242 件官方 `.sdf.gz`，原包压缩合计 191,948,446 B（历史登记约 0.192 GB）；242 件本地展开 SDF 合计 1,426,639,536 B。<br>底座：来源目录逻辑总数 162,624<br>已登记 169,344 | [L1 官方校验回执](/nas/nas8/users/wzc/audits/d1-pubchem-monthly-l1-20261025/receipt.json)；[L2 独立映射回执](/nas/nas8/users/wzc/audits/d1-pubchem-monthly-l1-20261025/l2-receipt.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-pubchem-monthly-sdf) |
| <a id="pubchemqc-jcim2017-b3lyp"></a>`pubchemqc-jcim2017-b3lyp` | pubchemqc-jcim2017-b3lyp | 未核 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/pubchemqc/b3lyp-jcim2017/postgrest-docker-compose-b3lyp_gin_and_ginp_index-20200725-230753.4168985229d8981ed5ed6c48ea92071c.tar.xz` | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/pubchemqc/b3lyp-jcim2017/postgrest-docker-compose-b3lyp_gin_and_ginp_index-20200725-230753.4168985229d8981ed5ed6c48ea92071c.tar.xz`：在 | 原件：24.99 GB 数据库包；导出 3,982,415 行。<br>底座：来源目录逻辑总数 3,982,423<br>typed/packed 3,982,423 | [原包回查证据与验收边界](../../experiments/records/20261024-pubchemqc-archive-audit.md)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-pubchemqc-closure-20261103-night/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-pubchemqc-jcim2017-b3lyp) |
| <a id="pubmed"></a>`pubmed` | pubmed | 文本/对话/代码 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubmed`：1,616 个 `.xml.gz`（baseline 1,334、updatefiles 282），70,859,131,199 B。[压缩包逐文件绝对路径及与展开XML的1:1名称/回执配对](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pubmed-gzip-v1/absolute-source-paths.jsonl)已冻结；全量 1,616/1,616 包均流式读至 gzip EOF、通过CRC/ISIZE，并且解压字节数与SHA-256逐包等于已独立审计的展开 XML 来源回执；0拒绝。[全量工作回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pubmed-gzip-v1/full-audit/worker-summary.json)、[独立最终对账](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pubmed-gzip-v1/full-audit/independent-finalizer.json)。2026-10-25 又按 NLM 官方目录逐件获取同名 MD5，当前 1,616/1,616 压缩包全字节匹配，并对 24 件分层样本再次重算；[官方 MD5 回执](/nas/nas8/users/wzc/audits/d1-pubmed-publisher-md5-20261025/receipt.json)、[独立账本复核](/nas/nas8/users/wzc/audits/d1-pubmed-publisher-md5-20261025/independent-ledger-replay.json)。压缩与展开不另计两个科学来源。 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubmed`：在 | 原件：1,334 个 baseline + 282 个 update XML；41,088,825 条为历史登记记录基线。当前展开 XML 物理视图：1,616 文件，502,949,121,207 B（2026-10-23 stat）。<br>底座：来源目录逻辑总数 63,797,280<br>已登记 45,369,494<br>docblock 18,427,786 | [压缩包逐文件绝对路径及与展开XML的1:1名称/回执配对](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pubmed-gzip-v1/absolute-source-paths.jsonl)；[全量工作回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pubmed-gzip-v1/full-audit/worker-summary.json)；[独立最终对账](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pubmed-gzip-v1/full-audit/independent-finalizer.json)；[官方 MD5 回执](/nas/nas8/users/wzc/audits/d1-pubmed-publisher-md5-20261025/receipt.json)；[独立账本复核](/nas/nas8/users/wzc/audits/d1-pubmed-publisher-md5-20261025/independent-ledger-replay.json)；[逐文件回执再汇总](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pubmed-baseline-update-reaggregation.json)；[计数回执](/nas/nas8/users/wzc/audits/d1-pubmed-publisher-md5-20261025/pmid-count-receipt.json)；[历史口径独立回执](/nas/nas8/users/wzc/audits/d1-pubmed-publisher-md5-20261025/historical-count-reconciliation.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-pubmed-closure-20261102/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-pubmed) |
| <a id="pubmedqa_pqal"></a>`pubmedqa_pqal` | pubmedqa_pqal | 文本/对话/代码 | Y | 未核 | 未查 | <br>底座：底座 1,000 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="rna-ensembles"></a>`rna-ensembles` | rna-ensembles | 未核 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-1-allcorrs.txt`；`/nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-0-allcorrs.txt`；`/nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-1-pairmap.bp`；`/nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-0-rings.txt`；`/nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-1-rings.txt`；`/nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1.bm`；`/nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-0-pairmap.txt`；`/nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-1-pairmap.txt` | `/nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-1-allcorrs.txt`：未查<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-0-allcorrs.txt`：未查<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-1-pairmap.bp`：未查<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-0-rings.txt`：未查<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-1-rings.txt`：未查<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1.bm`：未查<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-0-pairmap.txt`：未查<br>`/nas/nas5/users/wzc/pro5000-imports-20261031/rna-ensembles/GSE182552/GSM5531248_wt_0_rep1_danceoutput.tar.gz!/wt_0_rep1-1-pairmap.txt`：未查 | <br>底座：来源目录逻辑总数 37,887,040<br>typed/packed 37,887,040 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="source-0975d15c28a0"></a>`source-0975d15c28a0` | 未核（source-0975d15c28a0） | 未核 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/Pfam-A.clans.tsv.gz`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/Pfam-A.regions.tsv.gz`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/pfamA.txt.gz`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/Pfam-A.hmm.gz`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/Pfam.version.gz`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/Pfam-A.hmm.dat.gz`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/Pfam-A.seed.gz` | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/Pfam-A.clans.tsv.gz`：在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/Pfam-A.regions.tsv.gz`：在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/pfamA.txt.gz`：在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/Pfam-A.hmm.gz`：在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/Pfam.version.gz`：在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/Pfam-A.hmm.dat.gz`：在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_pfam/pfam38.2/Pfam-A.seed.gz`：在 | <br>底座：来源目录逻辑总数 129,443,437<br>表格底座 129,443,437 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 未核；保留稳定ID，不凭哈希猜真名 |
| <a id="source-10e11a844d41"></a>`source-10e11a844d41` | 未核（source-10e11a844d41） | 未核 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `BIOGRID-ALL-5.0.262.mitab.txt` | 未查 | <br>底座：来源目录逻辑总数 2,950,299<br>表格底座 2,950,299 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 未核；保留稳定ID，不凭哈希猜真名 |
| <a id="source-1b5a15586ce7"></a>`source-1b5a15586ce7` | 未核（source-1b5a15586ce7） | 未核 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_interpro/interpro110.0/interpro.xml.gz`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_interpro/interpro110.0/protein2ipr.dat.gz` | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_interpro/interpro110.0/interpro.xml.gz`：在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_interpro/interpro110.0/protein2ipr.dat.gz`：在 | <br>底座：来源目录逻辑总数 904,963,773<br>表格底座 904,963,773 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 未核；保留稳定ID，不凭哈希猜真名 |
| <a id="source-1fd0ec1af2eb"></a>`source-1fd0ec1af2eb` | 未核（source-1fd0ec1af2eb） | 未核 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S35_intact/2026-01-09/intact.zip!/intact.txt`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S35_intact/2026-01-09/intact.zip!/intact_negative.txt`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S35_intact/2026-01-09/intact-micluster.zip!/intact-micluster.txt`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S35_intact/2026-01-09/intact-micluster.zip!/intact-micluster_negative.txt` | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S35_intact/2026-01-09/intact.zip!/intact.txt`：未查<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S35_intact/2026-01-09/intact.zip!/intact_negative.txt`：未查<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S35_intact/2026-01-09/intact-micluster.zip!/intact-micluster.txt`：未查<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S35_intact/2026-01-09/intact-micluster.zip!/intact-micluster_negative.txt`：未查 | <br>底座：来源目录逻辑总数 2,962,608<br>表格底座 2,962,608 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 未核；保留稳定ID，不凭哈希猜真名 |
| <a id="source-2057c99a8d47"></a>`source-2057c99a8d47` | 未核（source-2057c99a8d47） | 文本/对话/代码 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/protein_3d/train-00005-of-00011.parquet`；`/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/molecule_1d_selfies/train-00007-of-00011.parquet`；`/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/protein_1d/train-00008-of-00015.parquet`；`/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/molecule_1d_smiles/train-00000-of-00007.parquet`；`/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/protein_1d/train-00011-of-00015.parquet`；`/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/protein_1d/train-00006-of-00015.parquet`；`/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/molecule_1d_smiles/train-00005-of-00007.parquet`；`/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/protein_1d/train-00005-of-00015.parquet` | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/protein_3d/train-00005-of-00011.parquet`：不在<br>`/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/molecule_1d_selfies/train-00007-of-00011.parquet`：不在<br>`/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/protein_1d/train-00008-of-00015.parquet`：不在<br>`/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/molecule_1d_smiles/train-00000-of-00007.parquet`：不在<br>`/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/protein_1d/train-00011-of-00015.parquet`：不在<br>`/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/protein_1d/train-00006-of-00015.parquet`：不在<br>`/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/molecule_1d_smiles/train-00005-of-00007.parquet`：不在<br>`/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/biomatrix-sft/protein_1d/train-00005-of-00015.parquet`：不在 | <br>底座：来源目录逻辑总数 23,592,042<br>表格底座 23,592,042 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 未核；保留稳定ID，不凭哈希猜真名 |
| <a id="source-3361f6950cf1"></a>`source-3361f6950cf1` | PLINDER | 结构/配体/关系表 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/ligand_sampling/directed_set_cover/reductions/metric=sucos_shape_pocket_qcov/source=a623536ae6eff281/directed=false/threshold=100.parquet`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/interface_sampling/directed_set_cover/reductions/metric=interface_qcov/source=63a0a1f72bda2f93/directed=false/threshold=70.parquet`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/interface_sampling/directed_set_cover/reductions/metric=interface_side_qcov/source=1a9ef9a241a3fabd/directed=false/threshold=30.parquet`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/ligand_archives/xx.parquet`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/ligand_archives/m8.parquet`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/ligand_sampling/directed_set_cover/reductions/metric=pocket_qcov/source=22361aa63a3f88f8/directed=false/threshold=50.parquet`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/ligand_archives/57.parquet`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/ligand_sampling/directed_set_cover/reductions/metric=pli_qcov/source=76485f505b55cdf6/directed=false/threshold=90.parquet` | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/ligand_sampling/directed_set_cover/reductions/metric=sucos_shape_pocket_qcov/source=a623536ae6eff281/directed=false/threshold=100.parquet`：在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/interface_sampling/directed_set_cover/reductions/metric=interface_qcov/source=63a0a1f72bda2f93/directed=false/threshold=70.parquet`：在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/interface_sampling/directed_set_cover/reductions/metric=interface_side_qcov/source=1a9ef9a241a3fabd/directed=false/threshold=30.parquet`：在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/ligand_archives/xx.parquet`：在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/ligand_archives/m8.parquet`：在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/ligand_sampling/directed_set_cover/reductions/metric=pocket_qcov/source=22361aa63a3f88f8/directed=false/threshold=50.parquet`：在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/ligand_archives/57.parquet`：在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/ligand_sampling/directed_set_cover/reductions/metric=pli_qcov/source=76485f505b55cdf6/directed=false/threshold=90.parquet`：在 | <br>底座：来源目录逻辑总数 1,238,576,187<br>表格底座 1,238,576,187 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源路径/代表manifest已核，非全成员身份审计 |
| <a id="source-42887feb0c12"></a>`source-42887feb0c12` | 未核（source-42887feb0c12） | 未核 | Y | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/SAMPL.csv`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/bace.csv`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/toxcast_data.csv.gz`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/BBBP.csv`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/tox21.csv.gz`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/qm7.csv`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/delaney-processed.csv`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/Lipophilicity.csv` | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/SAMPL.csv`：不在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/bace.csv`：不在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/toxcast_data.csv.gz`：不在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/BBBP.csv`：不在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/tox21.csv.gz`：不在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/qm7.csv`：不在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/delaney-processed.csv`：不在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07/Lipophilicity.csv`：不在 | <br>底座：来源目录逻辑总数 763,520<br>CSV底座 763,520 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 未核；保留稳定ID，不凭哈希猜真名 |
| <a id="source-541cbb704438"></a>`source-541cbb704438` | ProteinGym v1.3 | 蛋白序列/变异测量 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `DMS_supervised_substitutions_scores/fold_modulo_5/ADRB2_HUMAN_Jones_2020.csv`；`DMS_supervised_substitutions_scores/fold_modulo_5/SCIN_STAAR_Tsuboyama_2023_2QFF.csv`；`DMS_supervised_substitutions_scores/fold_contiguous_5/ENV_HV1BR_Haddox_2016.csv`；`DMS_supervised_substitutions_scores/fold_random_5/NKX31_HUMAN_Tsuboyama_2023_2L9R.csv`；`DMS_supervised_substitutions_scores/fold_random_5/Q837P5_ENTFA_Meier_2023.csv`；`DMS_supervised_substitutions_scores/fold_random_5/SRC_HUMAN_Nguyen_2022.csv`；`DMS_supervised_substitutions_scores/fold_random_5/CUE1_YEAST_Tsuboyama_2023_2MYX.csv`；`DMS_supervised_substitutions_scores/fold_modulo_5/ILF3_HUMAN_Tsuboyama_2023_2L33.csv` | 未查 | <br>底座：来源目录逻辑总数 76,360,296<br>表格底座 76,360,296 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源路径/代表manifest已核，非全成员身份审计 |
| <a id="source-545bc49813eb"></a>`source-545bc49813eb` | 未核（source-545bc49813eb） | 未核 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/go-2026-08-05/go.obo`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/go-2026-08-05/go.owl`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/goa-gcrp-20261011/goa_uniprot_gcrp.gpi.gz`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/goa-gcrp-20261011/goa_uniprot_gcrp.gpa.gz`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/goa-gcrp-20261011/goa_uniprot_gcrp.gaf.gz` | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/go-2026-08-05/go.obo`：不在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/go-2026-08-05/go.owl`：不在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/goa-gcrp-20261011/goa_uniprot_gcrp.gpi.gz`：在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/goa-gcrp-20261011/goa_uniprot_gcrp.gpa.gz`：在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/goa-gcrp-20261011/goa_uniprot_gcrp.gaf.gz`：在 | <br>底座：来源目录逻辑总数 1,259,666,838<br>表格底座 699,282,991<br>GO补充 560,383,847 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 未核；保留稳定ID，不凭哈希猜真名 |
| <a id="source-88504af8f2ce"></a>`source-88504af8f2ce` | BioMatrix 混合小文件集合 | 混合 | Y（既有CSV4）；新尾项12为N | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S08_proteingym/v1.3/DMS_substitutions.csv`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S08_proteingym/v1.3/DMS_indels.csv`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S08_proteingym/v1.3/clinical_indels.csv`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S08_proteingym/v1.3/clinical_substitutions.csv`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S20_spice/2.0.1/SPICE-2.0.1.hdf5.segs/.meta`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/HOLDOUT.txt`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_interpro/interpro110.0/ParentChildTreeFile.txt`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_interpro/interpro110.0/interpro2go` | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S08_proteingym/v1.3/DMS_substitutions.csv`：不在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S08_proteingym/v1.3/DMS_indels.csv`：不在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S08_proteingym/v1.3/clinical_indels.csv`：不在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S08_proteingym/v1.3/clinical_substitutions.csv`：不在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S20_spice/2.0.1/SPICE-2.0.1.hdf5.segs/.meta`：不在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/HOLDOUT.txt`：不在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_interpro/interpro110.0/ParentChildTreeFile.txt`：不在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S06_interpro/interpro110.0/interpro2go`：不在 | <br>底座：来源目录逻辑总数 261,412<br>CSV底座 4,363  <br>新尾项257,049 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源路径/代表manifest已核，非全成员身份审计 |
| <a id="source-995e05b92c35"></a>`source-995e05b92c35` | SPICE 2.0.1（recovered） | 分子3D | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1/SPICE-2.0.1.hdf5` | `/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1/SPICE-2.0.1.hdf5`：在 | <br>底座：来源目录逻辑总数 113,986<br>typed/packed 113,986 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源路径/代表manifest已核，非全成员身份审计 |
| <a id="source-ccf889fe6089"></a>`source-ccf889fe6089` | MegaScience | 文本/对话 | N | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/megascience/data/train-00000-of-00001.parquet` | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/megascience/data/train-00000-of-00001.parquet`：不在 | <br>底座：来源目录逻辑总数 1,253,230 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源路径/代表manifest已核，非全成员身份审计 |
| <a id="source-d5915ab673d7"></a>`source-d5915ab673d7` | Reactome 97 | 通路/关系/原生资源 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/all_species.3.1.sbml.tgz`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Mus_musculus.owl`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Xenopus_tropicalis.owl`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Bos_taurus.owl`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Gallus_gallus.owl`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Canis_familiaris.owl`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Dictyostelium_discoideum.owl`；`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Caenorhabditis_elegans.owl` | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/all_species.3.1.sbml.tgz`：不在<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Mus_musculus.owl`：未查<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Xenopus_tropicalis.owl`：未查<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Bos_taurus.owl`：未查<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Gallus_gallus.owl`：未查<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Canis_familiaris.owl`：未查<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Dictyostelium_discoideum.owl`：未查<br>`/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip#Caenorhabditis_elegans.owl`：未查 | <br>底座：来源目录逻辑总数 18,269,023<br>typed/packed 18,269,023 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源路径/代表manifest已核，非全成员身份审计 |
| <a id="stitch"></a>`stitch` | stitch | 未核 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/stitch`：四件 `.tsv.gz`，合计 36,017,049,909 B（36.02 十进制 GB）。下载时 URL、HTTP ETag、大小、本地 SHA-256 已留存；官网未提供独立内容哈希。 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/stitch`：在 | 原件：未核<br>底座：来源目录逻辑总数 7,378,462,798<br>表格底座 7,378,462,798 | [原件映射回执](/nas/nas8/users/wzc/audits/d1-stitch-compressed-expanded-20261025/independent-finalizer.json)；[逐表 G1 字节与审计](../../experiments/records/20261023-stitch.md)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-stitch-sharded-20261103/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-stitch) |
| <a id="uniprot-swiss-prot"></a>`uniprot-swiss-prot` | uniprot-swiss-prot | 蛋白序列 | Y | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/swissprot` | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/swissprot`：在 | 原件：冻结 DAT 来源；575,748 条；历史登记 487,476 条不同序列。<br>底座：来源目录逻辑总数 575,748<br>已登记 575,748 | [原源验收](/nas/nas7/AI4AI/experiments/data/20261022_raw_entity_foundation/uniprot-dat-streaming-v3/RESULT.md)；[第 02 层回执](/nas/nas8/users/wzc/audits/d1-l2-protein-single-20261025/swissprot-mapping-receipt.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-uniprot-swiss-prot) |
| <a id="uniprot-trembl"></a>`uniprot-trembl` | uniprot-trembl | 蛋白序列 | Y | NAS6 `foundation-v1/trembl-taxonomic-2026_03-v1/raw` 11 件 gzip，121,252,815,163 B → NAS5 `trembl` 11 件 DAT，615,133,536,651 B。 | 未查 | 原件：2026_03，11 个分类包；121.25 GB 压缩 / 615.13 GB DAT；149,430,635 条。<br>底座：来源目录逻辑总数 149,430,635<br>已登记 149,430,635 | [终审回执](/nas/nas8/users/wzc/audits/d1-l2-trembl-20261025/finalizer.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-uniprot-trembl) |
| <a id="uniref50"></a>`uniref50` | uniref50 | 蛋白序列 | Y | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/uniref50` | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/uniref50`：在 | 原件：38,840,027 条；12.1828B 残基。<br>底座：来源目录逻辑总数 38,840,027<br>已登记 38,840,027 | [第 02 层回执](/nas/nas8/users/wzc/audits/d1-l2-protein-single-20261025/uniref50-mapping-receipt.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-uniref50) |
| <a id="uspto-rxn-interleaved"></a>`uspto-rxn-interleaved` | uspto-rxn-interleaved | 未核 | N | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/uspto/USPTO_RXN_Interleaved/Interleaved` | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/uspto/USPTO_RXN_Interleaved/Interleaved`：在 | 原件：4 个 Arrow + 2 个元数据文件；1,588,709 条；物理文件合计 1,551,511,748 B（2026-10-23 stat）。<br>底座：来源目录逻辑总数 1,588,709<br>表格底座 1,588,709 | [版本绑定回执](/nas/nas8/users/wzc/audits/d1-uspto-l1-20261025/receipt.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-uspto-rxn-interleaved) |
| <a id="w1-nonprotein"></a>`w1-nonprotein` | w1-nonprotein | 混合 | N | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1`；SPICE 当前原件另见备注 | `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1`：在 | 原件：11个非蛋白化学/反应来源 ID，合计2,156个下载清单文件；owner 目录中2,155个现存原件<br>底座：来源目录逻辑总数 391,908,165 | [路径重映射回执](/nas/nas8/users/wzc/audits/d1-layer1-hold-closure-20261025/spice-path-remap.json)；[逐文件绝对路径、可读性、大小及下载回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/absolute-source-paths.jsonl)；[逐来源摘要与缺口](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/summary.json)；[独立内容哈希复核](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/content-audit-a1/summary.json)；[当前登记原件](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1/SPICE-2.0.1.hdf5)；[路径重映射与当前全读回执](/nas/nas8/users/wzc/audits/d1-layer1-hold-closure-20261025/spice-path-remap.json)；[原恢复回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1/receipt.json)；[G1 独立审计](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1/g1-native-v1/independent-audit.json)；[review 账本](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1/g1-native-v1/review-summary.json)；[独立原件比对回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/aqsoldb-dataverse-original-3407241-receipt.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-w1-closure-20261103-night/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-w1-nonprotein) |
| <a id="wwpdb-mmcif"></a>`wwpdb-mmcif` | wwpdb-mmcif | 结构/复合物 | Y | NAS6 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pdb-mmcif` 中 259,351 件 gzip → NAS5 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/wwpdb` 中 259,351 件 mmCIF。 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pdb-mmcif`：在<br>`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/wwpdb`：在 | 原件：冻结 mmCIF 清单 259,351 个文件；91.57 GB 压缩。<br>底座：来源目录逻辑总数 268,332<br>已登记 268,332 | [原件映射终审](/nas/nas8/users/wzc/audits/d1-l2-wwpdb-20261025/independent-finalizer.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-wwpdb-closure-20261102/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-wwpdb-mmcif) |
| <a id="zinc20-2d"></a>`zinc20-2d` | zinc20-2d | 未核 | Y（所列标准底座已上线；非全历史目录覆盖声明） | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/2D` (压缩原件) | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/2D`：在 | 原件：冻结 121 个 tranche；8,550 个文件；331.81 GB。<br>底座：来源目录逻辑总数 3,860,620,052<br>typed/packed 3,860,620,052 | [最终覆盖审计](../../../experiments/20261024-zinc20-final-coverage/PLAN.md)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-zinc2d-closure-20261103/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-zinc20-2d) |
| <a id="zinc20-3d"></a>`zinc20-3d` | zinc20-3d | 分子 | Y | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/3D`（压缩原件）；`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/zinc20-3d`（展开视图） | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/3D`：在<br>`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/zinc20-3d`：不在 | 原件：冻结压缩清单 49,799 个 `.sdf.gz` 原包、541,386,044,372 B；另记录 7 个空 tranche。2026-10-23 冻结时仅有 46,993 个配对展开 SDF、2,252,551,775,796 B，另外 2,806 个原包当时为 archive-only；当前这 2,806 个同名 SDF 已补齐并另验，完整展开视图为 49,799 个 SDF、3,610,740,885,604 B。三个 `.biomatrix-partial` 文件不计入完整 SDF。压缩包是解析分母，展开视图用于同源对账，不将两种形态相加。<br>底座：来源目录逻辑总数 810,395,544<br>已登记 810,395,542 | [最终覆盖审计](../../../experiments/20261024-zinc20-final-coverage/PLAN.md)；[第 02 层独立验收](/nas/nas8/users/wzc/audits/d1-l2-zinc20-3d-20261025/independent-acceptance.json)；[L1 CSV 回执](/nas/nas8/users/wzc/audits/l1-small-gaps-20261103/zinc20-3d/group-verification.json)；[存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用；[来源细节与待核项](#notes-zinc20-3d) |
| <a id="deepsol_original"></a>`deepsol_original` | deepsol_original | 未核 | N | 未核 | 未查 | <br>底座：62,478 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="nt_revised_splice"></a>`nt_revised_splice` | nt_revised_splice | 核酸序列 | N | 未核 | 未查 | <br>底座：90,000 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="pubmedqa_pqaa"></a>`pubmedqa_pqaa` | pubmedqa_pqaa | 文本/对话/代码 | N | 未核 | 未查 | <br>底座：211,269 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="rhea_reactions_20261113"></a>`rhea_reactions_20261113` | rhea_reactions_20261113 | 未核 | N | 未核 | 未查 | <br>底座：76,020 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="chebi_ontology_257"></a>`chebi_ontology_257` | chebi_ontology_257 | 未核 | N | 未核 | 未查 | <br>底座：219,130 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="sifts_chain_uniprot_20261108"></a>`sifts_chain_uniprot_20261108` | sifts_chain_uniprot_20261108 | 未核 | N | 未核 | 未查 | <br>底座：1,045,046 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="uniprot_idmapping_20261113"></a>`uniprot_idmapping_20261113` | uniprot_idmapping_20261113 | 未核 | N | 未核 | 未查 | <br>底座：154,222,205 | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="ensembl_grch38_release97_sharded"></a>`ensembl_grch38_release97_sharded` | ensembl_grch38_release97_sharded | 核酸序列 | N | 未核 | 未查 | <br>底座：54,640物理片段（593序列） | [存储底座依据](../../../maps/T2-l1-all-v3/L1-storage-base.md) | 来源名沿用 |
| <a id="afdb50-v3-cluster-mapping"></a>`afdb50-v3-cluster-mapping` | AFDB50 作者 v3 聚类映射 | 聚类映射 | N | `/nas/nas3/jiaxianyan/RSI-BioMatrix-dedup-v1/afdb-cluster-reuse-v1/raw/` 下 `2-repId_isDark_nMem_repLen_avgLen_repPlddt_avgPlddt_LCAtaxId.tsv.gz`、`5-allmembers-repId-entryId-cluFlag-taxId.tsv.gz`、`7-AFDB50-repId_memId.tsv.gz`；同目录后续Parquet不在原件范围。 | `/nas/nas3/jiaxianyan/RSI-BioMatrix-dedup-v1/afdb-cluster-reuse-v1/raw/`：在 | 原件：3 张表；2,987,295,680 B (约 2.99 GB)。 | [历史下载回执](/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/cpt-dedup-v1/afdb-cluster-reuse-v1/download-complete.json)；[独立全量回源回执](/nas/nas8/users/wzc/audits/afdb50-20261024/receipt.json) | 未入 L1（任务指定）；[来源细节与待核项](#notes-afdb50-v3-cluster-mapping) |
| <a id="alphafold-swiss-prot-cif-v4"></a>`alphafold-swiss-prot-cif-v4` | AlphaFold Swiss-Prot CIF v4 | 蛋白结构 | N | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/afdb-common/swissprot_cif_v4` | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/afdb-common/swissprot_cif_v4`：在 | 原件：2026-10-19 来源登记：542,378 CIF / 167G，部分集合。 | 未核；专页所列记录入口见备注 | 未入 L1（任务指定）；[来源细节与待核项](#notes-alphafold-swiss-prot-cif-v4) |
| <a id="foldcomp-afdb-v4-d21m"></a>`foldcomp-afdb-v4-d21m` | FoldComp AFDB-v4 D21M | 蛋白结构 | N | `/nas/nas7/lsz/external/foldcomp-afdb-v4-d21m-missing` | `/nas/nas7/lsz/external/foldcomp-afdb-v4-d21m-missing`：在 | 原件：G1 已逐行读取 340 个 Parquet shard 共 17,016,219 行至 EOF；全部 17,016,219 行都有冻结来源定位、blob SHA256、原生模型 ID 与结构摘要，累计 blob 字节 47,925,494,371 B。早期 G1 抽样审计之后已完成全量原生解码及独立逐行复读。`.index` 与 `.lookup` 各 214,683,829 行已全读、全 SHA 复核，并与已安装载荷全量联查；不得与已安装结构行数混淆。 | [限定范围终审](/nas/nas8/users/wzc/audits/d1-foldcomp-l3-scope-20261025/scope-recommendation-v2.json)；[全量载荷解码](/nas/nas8/users/wzc/audits/d1-topology-foldcomp-native-20261025/independent-full-audit.json)；[官网逐分片定位](/nas/nas8/users/wzc/audits/d1-foldcomp-l3-scope-20261025/per-shard-range-audit.json)；[早期清单复核](../../experiments/records/20261023-foldcomp-audit.md) | 未入 L1（任务指定）；[来源细节与待核项](#notes-foldcomp-afdb-v4-d21m) |
| <a id="jaspar-2026-core"></a>`jaspar-2026-core` | JASPAR 2026 CORE | 核酸基序 | N | `/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/raw/jaspar-2026-core` | `/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/raw/jaspar-2026-core`：在 | 原件：NAS4 `jaspar-2026-core` 下 3 个原始文件：PFM 文本 817,525 B、SQL gzip 2,228,558 B、`CC-BY-4.0.txt` 许可文本 18,657 B；合计 3,064,740 B。许可文本列入 G0，G1解析对象为 PFM 和 SQL。 | 未核；专页所列记录入口见备注 | 未入 L1（任务指定）；[来源细节与待核项](#notes-jaspar-2026-core) |

## 已退出来源

- `alphafold-47-proteomes`：已退出，原件已删（本任务指定；不计入总表）。
- `alphafold-original-archives`：已退出，原件已删（本任务指定；不计入总表）。

<a id="磁盘大小统计"></a>

2026-10-30 磁盘统计覆盖 41 个来源专页组，属于含辅助文件的目录占用历史快照，组间不可相加且不代表当前库存或可释放量，详见[归档逐路径 CSV](../raw-20261115/storage-20261030.csv)。

以下保留各来源专页的验收范围、SHA、条数和待核事项；其中旧层号与 G0/G1 沿用当时含义，不替代上表的 live 注册快照。

<a id="notes-afdb50-v3-cluster-mapping"></a>

## AFDB50 作者 v3 聚类映射

**存储保护（2026-10-30）**：依赖方lsz已声明本页登记路径为现有实验输入，禁止删除、移动或修改权限；重新封装为Parquet不解除此约束。

辅助聚类元数据。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **发布方**：[Steinegger Lab AFDB cluster发布目录](https://afdb-cluster.steineggerlab.workers.dev/)的v3同名三表；聚类映射是作者公开加工品，不是我们生成。
- **G0 状态**：当前三文件大小分别40,980,878、1,678,027,433、1,268,287,369 B，合计与登记的2,987,295,680 B相符。2026-10-24独立重算SHA-256分别为`e740aaa36c875bea5d31a0651636a0788a6d4ecdda07dfcc9411ed0059caad46`、`60dbaf19205e1a372a1852c5453ab5ba23e0413c3d4bc54257e5bcd9d9cf6e0e`、`517e01813b996e50afe94d126fc5f97b324fda71ad0ae324da4a9c96026c993a`，全部与[历史下载回执](/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/cpt-dedup-v1/afdb-cluster-reuse-v1/download-complete.json)一致；回执另记录三表gzip CRC与行数通过。发布方未给可核的SHA/MD5，故只验收**当前本地内容＝已登记接收内容及官网同名/大小**，不宣称发布方哈希匹配。
- **G1 原生表**：[独立全量回源回执](/nas/nas8/users/wzc/audits/afdb50-20261024/receipt.json) PASS：三份gzip均读至EOF并验CRC/ISIZE；2表2,302,908行/8列、5表214,684,311行/4列、7表214,684,311行/3列，逐行列宽异常和空行均0，解压字节数与历史接收回执一致。此G1只验原生行/列形式，不证明聚类键语义、v3标签与本地v4结构版本一致或实体同一。

**下一步**：核三表聚类键的重复/冲突及v3标签与本地v4结构关系，再与本地加工Parquet逐项对账；划分与污染隔离由具体[数据版本](../README.md)决定。上表的位置指发布原件，不把同根下加工索引重复计为来源。

<a id="notes-alphafold-swiss-prot-cif-v4"></a>

## AlphaFold Swiss-Prot CIF v4

**存储保护（2026-10-30）**：依赖方lsz已声明本页登记路径为现有实验输入，禁止删除、移动或修改权限；重新封装为Parquet不解除此约束。

预测蛋白结构。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：542,378/542,378 CIF 来源解析及独立 coverage/hash finalizer 已通过；文件名 accession→Swiss-Prot DAT 主/次 accession 与序列桥接的候选覆盖已完成，身份与序列语义仍需后续层验收。仍是预测结构，不是实验结构或 AFDB 全库。

来源内解析只确认文件、mmCIF entity/polymer/chain事实；它不等于全局蛋白实体已验证。文件名accession→Swiss-Prot DAT显式候选桥已对542,378条结构文件全量闭合并独立复算。542,195个token命中primary accession，65个仅命中secondary accession，118个未匹配；17条结构文件存在多个Swiss-Prot记录候选。结构文件行分母为542,378，候选边分母为542,277；候选序列关系包括540,393 exact、343结构序列连续片段、279 UniProt序列连续片段和1,262 mismatch，非exact均保留。结果不自动合并身份，也不接受预测结构质量。细节见[桥接实验](../../experiments/records/20261023-afdb-swiss-accession-bridge.md)与[来源解析记录](../../experiments/records/20261023-afdb-swissprot-map.md)。

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-bindingdb"></a>

## BindingDB

配体—靶标亲和力。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：来源可读 / 路径存在。NAS6 ZIP 593,578,299 B 的唯一 TSV 成员到当前 NAS5 工作文件 8,984,698,089 B 已全字节对照，ZIP CRC/EOF 通过，SHA-256 与 G1 冻结输入一致：[第 02 层回执](/nas/nas8/users/wzc/audits/d1-stage4-existing-scope-20261025/bindingdb-l2-byte-map.json)。10,401 条 G1 review 单列。

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-biolip3"></a>

## BioLiP3

BioLiP3 提供蛋白质—配体实验结构。原始归档、989,058 条注释/member 键关联和 1,223,117 个候选坐标成员的原生 G1 均已完成独立审计。蛋白—小分子候选和随机读取缓存也已生成；其中冻结选择的 694,609 个缓存成员已与 1,964 个原始 tar 逐字节对账。注释链语义关系和正式训练准入仍未完成。下文区分原始数据、候选配对和读取缓存，避免把它们算作三份数据。

[返回原始来源总表](../../../data_lake/01-source-records/datasets.md) · 来源观察时间：2026-10-21/22。

**用途**

蛋白质—配体实验结构来源。

**来源与范围**

本页是 [raw.md](../../../data_lake/01-source-records/datasets.md) 中 BioLiP3 来源的专页：原始下载是 raw 库存；类别候选与随机读取缓存是由该来源派生的视图，不重复计入原始字节或独立来源数。

**位置与格式示例**

已登记的原始文件位于 `raw-20261021/files/`；原始压缩包、注释文件与派生配对索引分别计量。

状态日期：2026-10-21。数据保存在独立 Pro5000 服务器的 `/nas/nas5/yjx/scinetics-unified-tokenizer/data/biolip3/`；这个绝对路径不等于当前 H100 集群的同名 `/nas/nas5` 挂载。以下规模和验收状态依据 Scinetics 数据记录 (`/nas/nas8/users/yjx/scinetics-docs/DATA.md`，第 2635 行)；本次未从当前机器重新读取 Pro5000 文件内容。

- **原始下载**：`raw-20261021/files/`；1976 份实验受体/配体压缩包及 4 份注释、序列和说明文件，共 1980 文件、19,179,762,193 bytes；本轮复核1,976个tar全部读至EOF且complete，枚举1,225,093成员（1,223,117 PDB候选）；989,058条注释均唯一命中受体及配体member键。成员/注释独立审计通过；坐标G1进度见 [实验正本](../../experiments/records/20261023-biolip3-structure-audit.md)。原始库包含各种配体类别。
- **蛋白—小分子类别候选**：`protein-small-molecule-v1/category-v1/`；筛选账本及 495,015 对候选，涉及 271,068 个受体文件、423,541 个配体实例文件；已做类别筛选；DNA、RNA、肽及少于 2 个重原子的配体不进入候选。另有 4,115 条化学信息缺失或无法解析，留待核对。495,015 是候选对数，不是去重后的复合物数。
- **随机读取缓存**：`protein-small-molecule-v1/reader-cache-v1/pairs.sqlite`、`shards/`；SQLite 保存 495,015 对候选的配对索引；分片缓存 694,609 个原始 PDB 成员，分片共 18,192,306,176 bytes（不含索引等小文件）；[缓存全量映射终审](/nas/nas8/users/wzc/audits/d1-l2-biolip-cache-20261025/finalization.json)核对 1,964/1,964 个所选原始 tar、1,964/1,964 个缓存分片和 694,609/694,609 个成员字节，0 错误、0 缓存独有键。原 G1 的 1,223,117 个候选中还有 528,508 个不在这个选择性缓存范围，继续由原 tar 回源；缓存不是新增科学数据或第二份独立样本集。

来源链为 `raw → category-v1 → pairs.sqlite + shards → 按需解析的统一 StructureSample`。蛋白按残基 atom14 表示，小分子只保留重原子；同一复合物的蛋白和配体共用坐标系与整体刚体变换。现有工程检查覆盖了少量真实样本的读取及模型前后向，**没有**逐条解析全库坐标。BioLiP3 当前 `split=unassigned`；结构质检、科学去重、跨来源隔离和正式训练配方尚未完成，因此不能将缓存完成记为科学训练准入。

**状态与依据**

证据入口：原始下载目录的 `download-receipt.json` 与 `attempt-v2/dataset-download-audit.json`，候选目录的 `protocol.json`、`receipt.json` 和筛选账本，缓存目录的 `protocol.json`、`receipt.json`、`shards/*.receipt.json`；统一读取器及接入检查见 Scinetics 数据记录 (`/nas/nas8/users/yjx/scinetics-docs/DATA.md`，第 2654 行)和 模型与训练记录 (`/nas/nas8/users/yjx/scinetics-docs/MODELS_AND_TRAINING.md`，第 2187 行)。这些路径是 Pro5000 原件或内部维护文档，分发此页不复制数据和回执。

**使用边界**

候选配对和读取缓存并非可直接训练的样本；member 键及全量 1,223,117 个坐标候选的原生 G1 已闭合。第 02 层 `READY_VIEW` 只覆盖选择性缓存的 694,609 个成员；余下 528,508 个仍从原始 tar 回源。当前第 04 层读取另行审计的注释/member 侧表，并不消费此缓存。注释字段的链名重编码和科学身份关系仍未验收。

**原始注释关联（2026-10-22）**

wzc 已从 Pro5000-3 只读复制注释、FASTA 和说明文件至独立实验目录，四个文件的 SHA 与生产者清单一致；未复制或重新解析全部结构归档。全量 989,058 条注释已建立来源记录和双参与方关系，其中 989,004 条通过当前原生定位／序列对应检查，54 条因 19 个原始 FASTA 序列含小写字符而待复核，原文均保留。FASTA 的 512,101 个键与注释中 511,644 个受体键按完整集合核对，差集为 457 个仅在 FASTA 中出现的键。

配体字段的小写 `dna`、`rna`、`peptide` 分别表示来源类别，不能当作 CCD 或具体序列身份；大写 `DNA`／`RNA` 保留原始 CCD 引用语义。v2 修订只改变这层字段分类，所有原文字节、定位、状态和亲和力字段均经全量前后对照。结构成员名仍是待核实的预期名称，以上不证明坐标、原子对应或规范分子身份。

**原始结构归档固定试样（2026-10-23）**

Pro5000-3上对receptor和ligand tar.bz2各固定抽64包；128包均成功打开，列出80,104个归档成员和79,976个PDB候选名。每包仅解析最多8个PDB成员，共994个坐标样本，格式错误0。后续独立固定64条注释/member join pilot读取Pro端已有的 `BioLiP.txt.gz`（78,570,940 B，SHA256 `c92229bbc8c55c3bd84a9813c3e278ba62f4cfa44e6315cc98d9bf63ed64b6ec`），并与H100 NAS7副本哈希逐字节核对一致，无需搬运注释文件。64/64行的原注释关键字段与candidate pair吻合，受体与配体member各64/64命中、非空坐标样本128/128且坏XYZ=0；6/64条注释链在PDB坐标中采用单字符重编码，保留复核。该pilot证明当前Pro存储域路径可读和固定样本的成员定位；不代表全量成员或注释关系已验收。后续全量范围、分母和剩余缺口见[BioLiP3结构pilot实验记录](../../experiments/records/20261023-biolip3-structure-audit.md)。

方案与独立验收见[原始数据实体关系正本](/nas/nas8/users/wzc/code/AI4AI/experiments/plans/20261022-raw-data-entity-foundation.md)；当前数据与反查入口由 [CURRENT.json](/nas/nas7/AI4AI/experiments/data/20261022_raw_entity_foundation/biolip-native-v1/CURRENT.json)绑定。反查会返回同一来源记录的全部参与方和原始观测字段，不因查询一方而丢掉另一方；该查询范围仅为这个 BioLiP 原始版本，未覆盖全部数据来源。


**全量 member-key 覆盖（2026-10-23）**

Pro5000-4规则解析全量扫描了1,976个tar（19,069,283,691 B），1,976包全部complete、错误0；共枚举1,225,093成员，PDB候选1,223,117。原始注释989,058行全部可解析，受体/配体各自均唯一命中预期member名称，pair状态989,058条均为`both_unique`。独立审计通过。坐标G1也已完成：1,223,117/1,223,117候选成员均解析，归档SHA和成员集合差异0，坐标语法全通过；独立审计核对全量输出覆盖并从32包重算122成员事实，差异0。worker摘要SHA和审计收据见[实验正本](../../../experiments/20261023-biolip3-coordinate-g1/PLAN.md)。这仍不证明BioLiP链注释语义、序列身份或结构科学质量；固定join样本中的6/64链重编码实例待复核。


**坐标与链原生解析（2026-10-23）**

使用Python标准库规则解析PDB/ENT及内嵌gzip，不调用LLM/VLM。固定pilot为32个tar（receptor/ligand各16）、19,827成员，独立重算32包SHA及全部成员事实无差异。全量G1 `biolip3-coordinate-g1-full-v1` 已闭合：1,976包、1,223,117候选成员全部输出，坐标语法全通过；独立finalizer核对全量候选键与16个输出分片，并从32包重解析122成员，结果完全一致。详细回执见[BioLiP3坐标G1计划与运行记录](../../../experiments/20261023-biolip3-coordinate-g1/PLAN.md)及[总体实验记录](../../experiments/records/20261023-biolip3-structure-audit.md)。坐标语法成功不代表原注释链字段语义匹配或全局生物实体同一。

<a id="notes-biorxiv-abstracts-api-partial"></a>

## bioRxiv 官方 API 摘要采集快照

这是 bioRxiv 官方 API 的月窗原始响应视图，用来建立可回源的预印本摘要和 DOI/version 候选记录。它与 [bioRxiv / Europe PMC](#biorxiv-europe-pmc) 分开保留来源定位。**当前 READY 只对本次捕获的 API 响应快照成立，不等于发布方不可变全集、全文或可直接用于 SFT。**

- **第 01 层**：`READY_LOCAL`，限上述捕获快照。原始页逐页字节/SHA 与 155 个窗口的分页分母均有[固定回执](/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/checkpoints/windows-155-pages-016095-rows-000480700-verified-v2/checkpoint-receipt.json)及[独立审计](/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/checkpoints/windows-155-pages-016095-rows-000480700-verified-v2/independent-audit.json)；API 动态响应没有发布方不可变包哈希。
- **第 02 层**：`DIRECT_INPUT`。G1 构建器直接打开上述两处原始 JSON；独立审计重新读取原始页。SQLite 是原生字段/locator 加工侧表，不是原件副本。[构建器](/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/build_sidecar.py)、[独立审计器](/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/independent_audit.py)。
- **第 03 层**：`READY_SCOPE`，限本次 16,095 页：480,700 次原生记录出现，480,603 个 DOI+version 字面键；92 个重复键组、97 次超额出现，189 次重复组中的出现都保留原件 locator 并标 review。82 组字段相同、10 组字段有差异；`source_path + row_ordinal` 可直接回查原始 JSON。
- **第 04 层边界**：DOI/version 只是本来源的候选身份。与 Europe PMC、期刊版之间的 `same_as`、摘要文本/版本科学身份和 SFT 准入仍需分别验收。

旧 308 页原采集 `status.json` 曾因第 308 页重复 DOI/version 而暂停；该目录及其历史回执不变。[旧页路径和 SHA 冻结清单](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/biorxiv-abstracts/absolute-source-paths.jsonl)仍可追溯。新快照已把旧页与新增页一并审计，重复字段差异没有被去重覆盖。

本次各月 API 响应采集时间不相同，因此“155/155”只表示**登记计划窗口已捕获并核验**，不能推断某一时刻 bioRxiv 全库的不可变镜像。[最终交接回执](/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/final-handoff.json)记录捕获与语义边界；HTTP 短暂重试只从 2026-10-25 15:41 UTC 的观测重启后记录，不据此宣称此前无重试。

<a id="notes-biorxiv-europe-pmc"></a>

## bioRxiv / Europe PMC

预印本摘要。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：仅上游分页响应 pages/；records.jsonl.gz 是整理索引，非原始全文，不列为raw来源。G1文章定位和摘要字段解析已通过全量独立审计：350/350页、700/700响应/回执文件、349,072条记录、1,371,938,313 B；response SHA与页回执相符，所有输出记录和摘要span逐条核对通过。此来源仍只是摘要分页视图，不等同于全文。

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-biorxiv-europepmc-benchmark-probe"></a>

## Europe PMC bioRxiv 有界 API 基准探针

这是 2026-09-11 对 Europe PMC bioRxiv 接口的一次有界性能探针，位于 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/benchmarks/europepmc-biorxiv-20260911-v1`。原采集 `summary.json` 明确写有 `complete_dataset=false`；它不是 bioRxiv 全库快照，也不能与正式 Europe PMC 700 页采集的记录数相加。

当前目录有 **23 个文件、38,804,924 B**：10 个 bulk 响应、10 个 single 响应、1 个 DOI-batch 响应，以及 `requests.json`、`summary.json` 两个控制文件。21 个 JSON 响应包含 10,040 条记录出现次数（bulk 10,000、single 10、DOI-batch 30），对应 10,030 个不同的 Europe PMC ID 和 DOI；同一探针的不同查询组有重复记录。所有 10,030 个不同 ID+DOI 配对均能在已登记的正式 Europe PMC G1 视图中精确找到，但这只证明标识符覆盖，不证明两次响应的字段或文本完全一致。

[23 个已落地文件的绝对路径、字节及 SHA-256 清单](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/europepmc-biorxiv-benchmark-probe/absolute-source-paths.jsonl)、[规则解析回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/europepmc-biorxiv-benchmark-probe/summary.json)和[独立原件回读](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/europepmc-biorxiv-benchmark-probe/independent-audit.json)固定了此次诊断视图。[ID+DOI 配对覆盖回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/europepmc-biorxiv-benchmark-probe/main-view-pair-audit.json)另证明 10,030/10,030 个不同配对存在于正式采集。解析结果保留原文件与页内序号、ID、DOI 和摘要哈希，不作论文实体合并或训练准入判断。

基于每次记录出现的精确 `(Europe PMC ID, DOI)`，另产生10,040条连接到正式视图的**双侧原始文件和页内序号**候选边，并经[全量多重集独立审计](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/europepmc-biorxiv-benchmark-probe/exact-locator-bridge-v1/independent-audit.json)通过。这只是诊断探针的回源关联，重复出现仍保留，也不证明摘要文本完全相同。

<a id="notes-crossdocked2020-v1-3"></a>

## CrossDocked2020 v1.3

蛋白—配体 docking poses。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：`.types` 42/42 文件、328,442,523 行、656,885,046 条坐标引用已验；其引用的 22,590,982 个唯一 GNINA 文件全部通过原件解析和 SHA，双向路径差集为 0。全物理目录另有 26,316,070 个未引用 GNINA，也已全量解析并与候选零重叠；GNINA 物理总分母 48,907,052 闭合。SDF 物理总分母 3,173,657 = 同名候选 2,533,288 + 候选外 640,369，全部通过规则语法解析。2,557,821 个原候选同名 PDB/SDF 跨 NAS5+NAS2 唯一定位，24,533 个原候选受体 PDB 独立解析；未引用 GNINA 的 26,315,785 个 SDF 和 285 个受体 PDB 文件名候选也逐条定位到已审内容。两个本地原压缩包分别双读 SHA；坐标 TAR 的 52,126,979 个成员和 `.types` TAR 的 42 个成员均与展开文件路径、大小、SHA 四方零差集，原包到展开视图的第 02 层 `READY_VIEW`。本地原包与发布方原件字节同一性、文件名配对的科学身份和 docking 分数语义仍 HOLD。详见[原包至展开文件全量回执](/nas/nas8/users/wzc/audits/d1-crossdocked-archive-l2-20261025/full_archive_l2_audit.json)、[候选范围总回执](/nas/nas8/users/wzc/audits/d1-topology-crossdocked-coordinates-20261025/combined_audit.json)、[全物理 GNINA](/nas/nas8/users/wzc/audits/d1-topology-crossdocked-unreferenced-20261025/full_native_audit.json)、[全物理 SDF](/nas/nas8/users/wzc/audits/d1-topology-crossdocked-unreferenced-20261025/all_physical_sdf_audit.json)和[文件名候选](/nas/nas8/users/wzc/audits/d1-topology-crossdocked-unreferenced-20261025/extra_gnina_companion_index_audit.json)。

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-finefineweb"></a>

## FineFineWeb

生物文本；化学文本；医学文本；健康文本。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：含四个领域子集；固定发布 revision `7fd92dc825a75cbff271a5a52eea0eda91a2c112` 的 5,220 件逐文件 LFS SHA-256 与大小均匹配冻结下载清单及独立全源 G1 审计；本次当前 stat 身份全匹配，并重哈希每域一件完整文件合计 1,866,493,314 B。[发布版本绑定回执](/nas/nas7/AI4AI/experiments/data/20261023_finefineweb_native_g1/publisher-binding-v1/receipt.json)。Health 与 Medical 有记录级重叠风险。四域全量原生G1索引完成：5,220/5,220 JSONL、2,383,968,495,019 B、521,777,947条有效记录，0失败/隔离；索引95,250,440,252 B。独立全源审计通过：重算每文件SHA、物理行/字节分母与EOF，核对隔离定位，并对每文件首/中/尾字段、文本哈希和locator回环；总计数与解析回执完全一致。保留global_id、URL、WARC路径、质量元数据、源文件SHA、原始行和字节区间及文本SHA，不复制原文。Health/Medical 重叠与重复ID后续单独统计，不在此处去重或合并。[实验计划、解析与审计记录](/nas/nas7/AI4AI/experiments/data/20261023_finefineweb_native_g1/record.md)

**下一步**：四域已登记文件的来源版本已绑定；仍需核对记录质量、划分与污染隔离，再由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-fineweb-edu-sample-10bt"></a>

## FineWeb-Edu sample-10BT

通用/教育文本。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：固定样本子集，不代表全库。固定发布 revision `87f09149ef4734204d70ed1d046ddc9ca3f2b8f9` 的逐文件发布方 SHA-256 与本地 14/14 Parquet 当前全字节重读完全相符：[L1 独立回执](/nas/nas8/users/wzc/audits/d1-fineweb-edu-l1-20261025/verification.json)。全量原生G1索引解析与独立审计通过：14/14 Parquet、9,672,101条、28,518,193,415 B、0失败/空ID；源SHA、文件/row-group分母、输出行数及每文件首/中/末ID、URL、WARC路径、元数据和行定位均回环相符。原生ID、URL、WARC文件路径、质量字段与精确row-group/行定位已入索引，全文仍直接从只读raw Parquet读取。[实验记录](/nas/nas7/AI4AI/experiments/data/20261023_fineweb_edu_native_g1/record.md)

**下一步**：已登记样本的来源版本已核；仍需核对记录质量、划分与污染隔离，再由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-foldcomp-afdb-v4-d21m"></a>

## FoldComp AFDB-v4 D21M

**存储保护（2026-10-30）**：依赖方lsz已声明本页登记路径为现有实验输入，禁止删除、移动或修改权限；重新封装为Parquet不解除此约束。

压缩蛋白预测结构。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：已安装限定范围 `READY_SCOPE`：340/340 个 Parquet 分片、17,016,219/17,016,219 个 FCMP 载荷完成 G1、规则解码和独立逐行复读；214,683,829 行的 index 与 lookup 全量独立读取，已安装载荷的源内键直接联查缺失和不符均为 0；官网原生数据库按 340 个分片各取一处 HTTP 206 原字节比对通过。发布方约 1.101 TB 数据库主体未落盘/全量校验，其余 lookup 行不能算作已安装结构，跨源 AFDB/UniProt 身份与 SFT 准入仍 HOLD。

**下一步**：如需扩大到发布方完整 214,683,829 行范围，先取得并全量核验约 1.101 TB 的 `afdb_uniprot_v4` 原生主体；跨源 accession→AFDB/UniProt 科学身份、划分和污染隔离独立验收后，再由具体[数据版本](../README.md)决定训练准入。[限定范围终审](/nas/nas8/users/wzc/audits/d1-foldcomp-l3-scope-20261025/scope-recommendation-v2.json)、[全量载荷解码](/nas/nas8/users/wzc/audits/d1-topology-foldcomp-native-20261025/independent-full-audit.json)和[官网逐分片定位](/nas/nas8/users/wzc/audits/d1-foldcomp-l3-scope-20261025/per-shard-range-audit.json)保留回执；此前的[原生载荷 G1 实验记录](../../../experiments/20261023-foldcomp-g1/PLAN.md)与[早期清单复核](../../experiments/records/20261023-foldcomp-audit.md)保留历史口径。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-jaspar-2026-core"></a>

## JASPAR 2026 CORE

转录因子结合位点 motif 矩阵和 JASPAR SQL 数据库原始导出。这里记录来源字段与来源表之间的候选引用，不把 motif 或 accession 提升为已经验证的蛋白身份或结合事实。

- **历史来源验收（按所引回执日期，当前注册见总表）**：G0 三文件 SHA/大小/mtime 已冻结并在执行前重核；规则 G1 与独立全量审计通过：2,633/2,633 PFM 矩阵、375,763/375,763 SQL `INSERT` 行、0隔离。SQL表分母和PFM原始偏移均通过逐记录独立核验。
- **关系边界**：从 SQL `MATRIX_PROTEIN` 表按其 `ID` 与 `MATRIX.ID` 的来源键，并与 PFM `BASE_ID.VERSION` 精确匹配，投影出 2,564 条 motif—蛋白 accession 候选边；另有 262 条空 accession 行、3,715 条非空 accession 行无法匹配当前 CORE PFM 键。候选 accession 未向 UniProt 复核，保留来源表与字面值，不做跨源实体合并。
- **许可**：本地包包含 `CC-BY-4.0.txt`；许可状态仍需按项目实际使用方式审查。G1通过不等于训练准入。

全量产物与独立回执：`/nas/nas7/AI4AI/experiments/data/20261023_jaspar_native_g1/full-v2/run0`；G0清单为同实验目录下 `source-manifest.json`。具体分母、审计方法、异常attempt及边界见[实验记录](../../experiments/records/20261023-jaspar-native-g1.md)。

<a id="notes-jglaser-binding-affinity"></a>

## jglaser/binding_affinity

结合亲和力。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：2026-10-24 新建的发布者固定版本原始快照；227,593,647 B、1,836,729 行。文件 SHA-256 与发布者 LFS 摘要 `d50f4cae794298f32c39f75a9e8603528d20e50e4fa757025def412f5b2a78d8` 一致；独立复读 Parquet 至 EOF，行数与 footer 相等。不是历史 D0 消费内容的同一性证明，也尚未验收配体/靶标的科学身份。

上游：[Hugging Face 固定 commit](https://huggingface.co/datasets/jglaser/binding_affinity/tree/11e49b7ece33d62afd7f65bc05ce60ad37f9ba7b/data)。逐文件 URL、大小和 LFS SHA 在 `/nas/nas1/shared/wzc-chem-bridge-20261024/missing-hf-source-manifest.json`；落地与独立内容审计在同目录 `missing-hf-download-complete.json`、`missing-hf-independent-audit.json`。2026-10-23 的本地旧副本搜索确实未定位原件，见[搜索记录](../raw-20261115/reports/source-location-search-20261023.md)；本条是新快照，不能拿它倒推旧副本路径。仓库脚本声明 BSD two-clause，但数据卡没有单独的 license 字段；包含多上游预处理材料，训练用途与数据分割仍需单独核查。

**规则解析状态**：固定快照的 1,836,729 行配体字段已全部按来源行号解析并独立复核；1,836,713 行有计算 InChIKey 候选，16 行保留 review（6 条 RDKit 解析失败、10 条无键）。源 `smiles_can` 与当前计算表示有 37,920 行不同，原值与差异标志均保留。此处不处理蛋白序列身份、不证明多来源汇编后的实验独立性或训练准入。大规模候选键连接的状态以私有工作清单为准。

<a id="notes-moltextnet"></a>

## MolTextNet

分子—描述配对。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：已定位 Hugging Face 原始仓库文件并冻结 G0，revision `7034d3bdeb2566b9219cf718de55b0ef1e721572`；JSONL SHA-256 与仓库 LFS hash 相同。规则 G1 已完成：2,474,584/2,474,584行、0隔离；为每行保留来源ID、原始SMILES、物理行号、半开字节范围、原始行SHA、description SHA/长度及来源文件SHA。独立逐行重读2,474,584行、全源EOF与SHA一致，`bad_count=0`、通过；源定位和结构检查不代表描述质量或训练准入。[G0/G1记录](../../experiments/records/20261023-text-source-discovery.md)。

G1索引输出：`/nas/nas7/AI4AI/experiments/data/20261023_moltextnet_native_g1/full-v1/run0`。托管运行 `moltextnet-g1-full-20261023`；独立审计运行 `moltextnet-g1-audit-20261023`。 |

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-nas4-supplemental"></a>

## NAS4 核酸目录中新增识别的原始来源

这页登记2026-10-23对 `/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/raw/` 做实际目录与交付manifest对账时，发现**未在原42项清单单列**的来源。文件数和字节数是物理路径清单或交付manifest范围，不是生物样本数；部分来源已有原生记录分母，其余仍待解析。19,509个落盘文件已完成本地SHA256读取及独立清单对账，其中1,000项带上游MD5且全部匹配；其他本地SHA不能替代上游完整性证明。[固定物理清单](../raw-20261115/nas4-inventory-20261023.json)提供目录计数及对账结果。

- **EPDnew human release 006**：`raw/epdnew-human/Hs_EPDnew.dat`，1文件、18,358,983 B；也在`human-dna`交付视图内；DAT分隔29,598条启动子原生记录，0解析隔离；源内基因引用与坐标仍待科学核验。来源registry为`license_review`，存在不代表训练准入。
- **DeepSTARR Zenodo 5502060**：`raw/deepstarr-zenodo-5502060`，12文件、195,874,757 B；Train/Val/Test FASTA与activity文本分别有402,296/40,570/41,186条，按原始行序配对共484,052条，首轮规则解析0隔离；活性表无独立ID，行序仍需来源核验。目录另含模型、元数据和下载日志，不能全算训练样本。2026-10-24 对照落盘 Zenodo 记录的8个文件，路径、大小、MD5 全部匹配，下载退出码文件内容为`0`（此前误将其2字节大小当退出码2）；[核验回执](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/deepstarr-zenodo-upstream-audit-a1.json)。FASTA header 含`chr2L`，不得并入human ENA来源。
- **Azimuth git 84eb013**：`raw/azimuth`，69文件、18,608,568 B；源码/模型/数据混合包；V1、V2 Excel分别有1,843与17,236个工作表行，两份预测CSV各5,310行、逐字段相同而文件哈希不同，故属同一逻辑表的两个序列化视图。Excel跨表去重/字段含义尚待核验；代码、模型和tests夹具不计科学样本。来源许可仍需复核。
- **Change-seq PRJNA625995**：`human-dna`交付manifest下997文件、742,887,111,132 B；996个FASTQ与1个GEO tar均完成逐文件原生解析，FASTQ共10,958,894,998条读段、0格式隔离；冻结manifest与997个回执的独立账本核对通过。另对490/490个双端run的5,274,443,711对读段独立复读两侧ID至gzip EOF，0不匹配；两侧逐run记录数均与生产回执相符。审核不含未配对FASTQ与GEO tar，也未完成读段到科学实体的关联。交付是硬链接视图，不重复计为新的下载。
- **ENA DeepSTARR PRJNA762359 human**：`human-dna`交付manifest下4文件、6,651,000,696 B；4文件原生解析72,960,228条读段、0格式隔离；两条run共36,480,114对读段的ID逐对独立核对通过。与Zenodo模型训练包不是同一文件视图。
- **Expression Atlas human**：`human-rna`交付manifest下18,354文件、461,222,218,544 B；NAS4冻结G0子清单SHA齐全；已分1,810实验视图；G0格式计划与SHA台账闭合。扩展pilot覆盖76文件及小/中/最大文件层；识别 h5ad↔MatrixMarket 仅是同实验候选视图，shape/nnz相同不能证明数值相同；E-ANND-5保留未验值候选，E-MTAB-2983和E-MTAB-6524展示标签/数值不一致。串行前缀及node3/node16的8-worker分片已聚合为18,354条唯一回执，覆盖源字节461,222,218,544 B；5条旧h5ad解析错误已由成功修复记录替换，另4个原始h5ad对象物理EOF小于HDF5 stored_eof而保留ERROR。全量529个MatrixMarket回执均记录到EOF且entries=declared nnz；独立审计的coverage/账本一致性通过，18,354文件与461,222,218,544 B闭合，442,376,123条native-ID gzip行与独立计数相符，55个固定样本通过。4个原始h5ad因stored_eof超过物理EOF保留ERROR，clean_parse=false；未作全部成功解析或生物身份验收。详见[Expression Atlas G1方案与回执](../../../experiments/20261023-expression-atlas-g1/PLAN.md)。
- **RNAGenesis UTR GSM3130435**：`human-rna`交付manifest下1文件、63,726,742 B；CSV.gz原生行326,033条，0格式隔离，保留UTR哈希、源行号与原文件定位。
- **RNAGenesis UTR GSM3130443**：`human-rna`交付manifest下1文件、17,332,142 B；CSV.gz原生行100,017条，0格式隔离；第一列原索引重复46,988次，不能当唯一记录ID。
- **RNAGenesis UTR GSM4084997**：`human-rna`交付manifest下1文件、15,437,518 B；CSV.gz原生行106,530条，0格式隔离；与其他GSM分开登记。

`human-dna`（1,023文件、751,632,909,084 B）和`human-rna`（18,359文件、461,543,627,385 B）是上述来源与已登记来源的**聚合交付视图**。两份manifest与NAS4新根下实际路径、字节数逐项一致，缺失、额外、大小不符均0；现有目录内24组硬链接让独立来源与交付视图复用同一文件。全目录本地内容SHA已闭合，但不能把聚合交付视图重复算为新样本；后续仍需按来源给出原生记录分母、解析失败账本和可复查定位。

<a id="notes-open-alphaseq"></a>

## Open-AlphaSeq

蛋白结合实验。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：2026-10-24 新建的发布者固定版本原始快照；9 个配置、44,292,448 B、1,705,908 行。九文件本地 SHA-256 均与各自发布者 LFS 摘要一致，独立复读 Parquet 至 EOF、各文件行数与 footer 相等。此结果不证明历史 D0 所用内容相同，也不验收蛋白身份或实验质量。

上游：[Hugging Face 固定 commit](https://huggingface.co/datasets/aalphabio/open-alphaseq/tree/3fb6b28b3ee758a7dfeaca5f14949dc505e90fda/data)。逐文件 URL、大小和 LFS SHA 在 `/nas/nas1/shared/wzc-chem-bridge-20261024/missing-hf-source-manifest.json`；落地与独立内容审计在同目录 `missing-hf-download-complete.json`、`missing-hf-independent-audit.json`。仓库含 MIT `LICENSE` 文件，数据卡没有单独 license 字段；训练用途仍需按实验来源核对。第 04 层[独立扫描回执](/nas/nas8/users/wzc/audits/d1-topology-protein-structure-20261025/verification.json)核得全 9 个配置的两个蛋白序列字段共有 **786,408 个空角色值**（`mata_sequence` 7,479、`matalpha_sequence` 778,929）；旧记的 7,539 仅是 `YM_0005` 一个配置的分母。保留来源原值。2026-10-23 的本地旧副本搜索见[记录](../raw-20261115/reports/source-location-search-20261023.md)。

**下一步**：用户当前暂缓蛋白来源关联，本来源只完成新快照的路径与内容验收；PPI角色、亲和力单位、重复实验及序列身份仍待后续逐项核查。

<a id="notes-pcqm4mv2"></a>

## PCQM4Mv2

DFT 训练构象。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：第 01 层 `READY_PUBLISHER`、第 02 层 `READY_VIEW`：原包现算 MD5 与 OGB 官网一致，唯一成员与当前 SDF 全字节一致，gzip EOF/CRC 和独立二次 SHA 复核通过。[终审](/nas/nas8/users/wzc/audits/d1-pcqm4mv2-l1-l2-20261025/finalization.json)。官方 train SDF 原始规则解析完成。EOF实测3,378,606条（3,378,550通过、56条RDKit parse/sanitize失败隔离），字节数和源SHA匹配冻结输入，输出SHA及行数已独立核对。这解决了登记3,378,606与3,378,006的差异；历史28条失败记录与当前严格解析口径不一致。解析闭合不代表全局身份关系或训练准入完成；不能把测试/验证集坐标补造进去。

**下一步**：复核56条隔离记录的原因分布，再核对PCQM与其他量化化学来源的原生身份和数据划分；由具体[数据版本](../README.md)决定是否纳入训练。当前执行与边界见[非 LLM 化学源规则解析实验](../../experiments/records/20261023-non-llm-chemistry.md)。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-pes2o-v3"></a>

## peS2o v3

科学全文候选；科学摘要候选。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：原生 G1 解析与独立审计覆盖 196/196 分片、45,200,821 行、119,877,529,563 压缩 B、424,139,822,036 解压 B，0 隔离/失败。2026-10-24 按全量 G1 `source` 字段复算：S2AG 为 train 33,858,910/30 文件、valid 278,630/30；S2ORC 为 train 10,996,485/106、valid 66,796/30。196 文件均单一 `source`，两个历史分母与本次总数精确相加。12 个分层原始 ZST 读到 EOF，36 个首/中/尾原始行的 ID/source/version/行 SHA 回环通过。[分组与原始抽核回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-source-audit-v1.json)。旧文档将 196 文件全部视为 S2ORC，因查找独立 S2AG 文件未果而误记“路径未定位”；现已纠正，原始路径仍为上表共同目录。G2 分来源命名空间的文档 ID 候选边覆盖 196/196 分片、45,200,821/45,200,821 行、0 拒绝，输入/输出 SHA 与每行边独立复核通过；不等于跨视图论文身份合并或训练准入。[G2全量审计](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/science-g2-production-v1/independent-audit.json)；[G1记录](/nas/nas7/AI4AI/experiments/data/20261023_pes2o_native_g1/record.md)；[修正过程](../../experiments/records/20261023-text-source-discovery.md)。

**原生外部标识边界（2026-10-24）：**S2AG 34,137,540 条中的显式外部 ID 可规则投影为有效 DOI 29,298,069 条、PubMedCentral→PMCID 118,511 条；598 条 DOI 不符合严格格式，保留原值和来源定位于[拒绝账本](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/invalid-doi-ledger-summary.json)。全量 S2ORC 11,063,281 条的原生元数据没有 `external_ids`；S2AG/S2ORC 的原生文档 ID 各自唯一且交集0，不能让S2ORC继承S2AG键。[全量分母与独立回读](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/independent-key-audit.json)、[ID集合复核](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/independent-source-id-overlap.json)。精确键候选可关联PubMed文章自身ID 10,716,779条和PMC CommonPile PMCID 39,031条；同键一对多与50个双键指向不一致的来源记录保留，不合并文章身份，[候选边全量独立复核](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/independent-join-audit.json)。这些是来源原始显式字段与关系范围，尚非正文语义或训练准入结论。

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-pmc-common-pile"></a>

## PMC / Common Pile

生物医学全文。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **位置**：`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pmc-commonpile`
- **历史来源验收（按所引回执日期，当前注册见总表）**：固定快照。全量G1解析与独立审计通过：17/17 JSONL、165,123,099,723 B、4,068,867行、0隔离/0失败，与登记分母和字节一致；源SHA、EOF、逐片Parquet行数及每文件首/中/末记录的ID、metadata、text、行号/精确字节区间、文本SHA和空行分隔span都回环相符。保留原生原文，不做LLM语义清洗、改写、去重或实体合并。[实验计划与验收记录](/nas/nas7/AI4AI/experiments/data/20261023_pubmed_native_g1/pmc-native-g1-record.md)。

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-pmc-oa-xml-txt-partial"></a>

## PMC OA 官方 XML/TXT（部分采集）

这是独立于已登记 [PMC / Common Pile](#pmc-common-pile) 的官方 OA 文章 XML、TXT 和元数据采集视图。**原队列大部分版本尚未落地，不能作为完整 PMC OA 数据集验收。**

- **采集状态**：`pause-policy.json` 明确用户已选择 CommonPile PMC 替代，官方 OA 下载标为 `paused_by_user_scope_replacement`，禁止自动恢复；本轮仅审计已落地文件。
- **与已有来源的关系**：51,156 个落地版本属于 49,752 个 PMCID；与 CommonPile 4,068,867 个 PMCID 精确键比较，交集 33,677，尚有 16,075 个本视图 PMCID 不在 CommonPile 当前快照。[交集回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/pmc-oa/pmcid-overlap.json)。两者是不同上游表示；不把相同 PMCID 的文本预设为字节或语义相同，也不把此处未下载的版本算进 CommonPile 行数。
- **已落地版本的解析与关联**：51,156个落地版本G1独立审计通过。PMCID→CommonPile有34,431条版本候选；显式PMID/DOI→PubMed文章自身ID有92,292条精确候选，覆盖44,810个本视图版本，[全量逐边独立复核](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/pmc-oa-to-pubmed-own-id/independent-audit.json)通过。多版本与多PubMed定位保留，不把候选直接合并为同一文章。

现阶段对**已落地部分**的G0/G1和上述显式键候选完成验收；不覆盖上游尚未落地的9,262,561个pending版本，也不表示正文语义关联通过质量门槛。

<a id="notes-ppiref"></a>

## PPIRef

蛋白—蛋白复合物。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：第 01 层 `READY_PUBLISHER`：三件 ZIP 当前 MD5/SHA 与 Zenodo 固定记录 14845086 的大小/MD5 及下载回执逐件吻合；[原件回执](/nas/nas8/users/wzc/audits/d1-l1-l2-ppiref-20261025/l1-receipt.json)。第 02 层 `READY_VIEW`：三件 ZIP 的 2,359,337 个 regular member、115,252,683,636 B 与 NAS5 工作文件逐字节一致，CRC/EOF、双向路径、历史 G1 SHA 和独立终审通过。[独立终审](/nas/nas8/users/wzc/audits/d1-l1-l2-ppiref-20261025/l2-independent-finalizer.json)。原源解析阶段已闭合：2,359,337/2,359,337路径覆盖通过独立finalizer与二次集合审计；2,095,549个结构complete、26,644个结构需复核（文件名链对与坐标观测链不一致）、237,144个`.noppi`负标记逐路径匹配，marker输出字段异常0。解析结果不证明实体身份、蛋白界面或生物学相互作用成立。

**下一步**：实体/界面关系仍需独立科学验收，尤其复核26,644条链名/坐标不一致记录，并按来源版本分别处理；再由具体[数据版本](../README.md)决定是否纳入训练。验收证据见[PPIRef实验正本](../../experiments/records/20261023-ppiref-source-map.md)。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-proteina-training-index"></a>

## Proteina 官方训练索引

上游采样索引/元数据。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：来源可读。2026-10-23已完整读取ZIP五成员并通过CRC/字节/格式审计：主索引20,874,485 ID行、d_FS 588,318 ID行、聚类TSV 20,874,485双列关系、代表FASTA 2,094,880序列。精确核对发现主索引、聚类成员与主FASTA非空记录ID一一对应；2,094,880个空标头与代表ID一一对应。`d_FS`有484,225个ID不在主索引中，不能当作主索引子集。上游索引包不是结构坐标库；receipt/inspection不计数据。

**下一步**：核对`d_FS`上游定义与独立结构对象范围，再核验索引引用的实际结构、上游划分与污染隔离；之后由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-pubchem-2d-sdf"></a>

## PubChem 全量 2D SDF

化合物结构/属性。当前范围是 2026-09-11 从 PubChem Compound `CURRENT-Full/SDF` 动态目录取得的本地冻结集合；它不是已证实的原子发布快照，也不是可直接训练的数据。

- **工作视图**：`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-2d`：359 件 SDF，955,007,325,198 B；359 件 gzip 均完整读取至 EOF，CRC 与展开内容逐字节核对通过；逐件展开 SHA 与 G1 输入一致。[第 02 层独立验收](/nas/nas8/users/wzc/audits/d1-l2-pubchem2d-20261025/acceptance.json)
- **第 01 层状态**：`READY_LOCAL`，仅证明已下载原件的本地完整性。官网当前同名文件有更新；未留存 9 月 11 日官网 MD5 清单，不能称为 `READY_PUBLISHER`。

旧 `354/359` 是 v9 解析进度，v10 完成剩余五件；它不是官网交付分母。第 02 层仅对这 359 件已登记本地 gzip 到当前展开 SDF 的字节映射记为 `READY_VIEW`。2026-10-25 22:38 UTC 独立终审核对 359 件双向清单与 955,007,325,198 B 展开内容；GNU gzip 另重放首、中、末 3 件、7,168,944,970 B。9 月 11 日官网 MD5 清单、42,525 条结构待审记录、跨快照化学身份和 SFT 准入仍分别待验。

<a id="notes-pubchem-3d"></a>

## PubChem 3D 单构象

3D 分子构象。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **第 02 层选用视图**：6,843 件 NAS4 原安装 SDF 与冻结 gzip 解码字节一致；另 284 件原安装文件是不同时间的内容，改用 NAS4 `d1-pubchem3d-sep2026-frozen-correction-20261025` 独立视图。选用视图共 7,127 件、738,654,151,798 B，合并独立终审 `READY_VIEW`。[合并终审](/nas/nas8/users/wzc/audits/d1-l2-pubchem3d-failures-20261025/combined-independent-finalizer.json)。
- **第 03–04 层选用范围**：新 September 查询索引 7,127 分片、101,868,033 原生记录，101,865,197 accepted、2,836 review；284 件重解析的全部源偏移/长度/SHA/CID 经独立回读，6,843 件只在原包→旧安装视图等值时复用旧 G1。[独立拓扑回执](/nas/nas8/users/wzc/audits/d1-topology-pubchem3d-sep284-20261025/release-overlay-independent-audit.json)。旧 October 安装索引 101,868,439 行保留作历史，不是本次 September 统一入口。
- **身份与用途**：2D–3D 化学身份、立体/构象语义、2,836 条 review 和训练准入继续按任务验收；此处只说明来源内原件、视图、记录和查询的技术回源。

2026-10-25 来源范围复核：按 25,000 CID 文件名网格推导出的 16 个区间、36 个 `.sdf` 路径，均不在冻结的 **7,127 件上游压缩包 manifest** 中；同名 `.sdf.gz` 在已安装归档及定向搜索范围内也未找到。因此 36 是**未登记的推导路径**，不是已登记原件缺失；900,000 是文件名覆盖的 CID 槽位，不是缺失分子数。[逐路径与检索边界回执](/nas/nas8/users/wzc/audits/d1-topology-pubchem3d-lazy-20261025/gap-extended-local-search.json)保留可复核清单。本次 September 7,127 件统一入口使用隔离 overlay：6,843 件等值旧视图与 284 件重建视图逐件绑定冻结 gzip；按 CID/来源记录延迟回读原 SDF 并逐次核 SHA。[查询回执](/nas/nas8/users/wzc/audits/d1-topology-pubchem3d-sep284-20261025/query-smoke.json)覆盖两组。旧安装索引的 613 条接受记录抽样均为 V2000，属于历史范围证据；新入口的 2,836 条 review 不升结构坐标 READY。

**下一步**：核验 2D/3D 发布版本关系、CID 跨源身份与训练隔离；September 冻结 7,127 项的原件→选用视图→G1→来源内拓扑已闭合，外部消费者必须显式采用新 overlay；回执见上表。抽样与 16-worker 基准、失败隔离和磁盘门槛见[非 LLM 化学源规则解析实验](../../experiments/records/20261023-non-llm-chemistry.md)。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-pubchem-cid"></a>

## PubChem CID 辅助表

SMILES、IUPAC、Title、Date、Synonym。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：第 01 层 `READY_LOCAL`：六件当前原件 SHA-256/MD5 与本地交付回执和采集时保存的上游 MD5 一致；五件 2026 current 与一件保留 2025 CID-PMID 不是共同发布快照，未做独立同版官网复取。[原件回执](/nas/nas8/users/wzc/audits/d1-l2-pubchem-cid-20261025/l1-recommendation.json)。第 02 层 `READY_VIEW`：六件 gzip 解码与六件 NAS5 视图全字节一致，独立 gzip CRC/双向清单复核通过。[视图终审](/nas/nas8/users/wzc/audits/d1-l2-pubchem-cid-20261025/finalizer.json)。已安装六表共 667,549,382 行的严格本地范围已独立审计。CID-Date 124,664,206、CID-IUPAC 123,762,515、CID-Title 124,664,206、CID-SMILES 124,664,206、CID-Synonym-filtered 117,915,648、保留版 CID-PMID 51,878,601。SMILES 有 124,621,704 条结构规则通过、42,502 条 review；Synonym 只代表一份本地过滤捕获，不能外推上游全部 synonym。

**保留的 CID-PMID 表**

`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-cid-pmid-retained/CID-PMID` 是压缩源展开后保留的视图；上游登记为 `public-batch2/raw/pubchem-extras/CID-PMID.gz`，两者是同一来源，不重复计数。冻结文件为 921,182,107 bytes，SHA-256 `45a245493f87a6fe7a678879ff72596c0d1c2963242ec65bf55d74970a7950a1`。

2026-10-23 UTC 的 G1 attempt `pubchem-cid-pmid-native-20261023-a1` 读到 51,878,601 行，结构有效 51,878,601 行，隔离 0 行；CID 与 PMID 字段均为正的规范整数。输出逐行保留原始 CID/PMID、第三字段原文、行序号、字节偏移和原行摘要，未去重。第三字段的含义尚未确认，因此这里只验收结构解析与字节/行数守恒，不把它解释为关系或实验属性。输出 519 个 Parquet 分片、51,878,601 行、2,431,950,083 bytes；独立审计复核全部分片元数据与摘要、schema 及行数守恒。机器回执与审计位于 `/nas/nas7/AI4AI/experiments/data/20261023_cid_pmid_native/`（`outcome.md`、`attempt01/receipt.json`、`attempt01/independent-output-audit.json`）。这不表示 CID 与 PMID 的科学身份或第三字段语义已验收。

Date/IUPAC/Title 三表的[独立回执](/nas/nas1/shared/wzc-chem-bridge-20261024/pubchem-cid-three-audit/report.json)、SMILES 的[全源 EOF 审计](/nas/nas1/shared/wzc-chem-bridge-20261024/pubchem-cid-smiles-independent-audit/report.json)和[六表限定范围目录](/nas/nas8/users/wzc/audits/d1-topology-pubchem-cid-six-20261025/six-source-catalog.json)可直接核验。SMILES 的 42,502 条 review 保留原始字节，不当作规范结构键；旧 `.partial` 留作历史，不是正式输出。CID-PMID 的第三字段保留原文，尚未解释；保留版与新快照不做无证据的身份合并。**下一步**：核对过滤捕获以外的上游 synonym 覆盖和跨来源 CID/结构身份。计划、分母与效率实测见[非 LLM 化学源规则解析实验](../../experiments/records/20261023-non-llm-chemistry.md)。同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-pubchem-description-text"></a>

## PubChem 描述文本

化合物自然语言描述。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：已定位直接来自 PubChem PUG View 官方 endpoint 的原始 HTTP 响应页，并冻结文件级 G0 SHA/分母。它是带采集时间的 live API 快照，不是发布方不可变包；本地逐页哈希与接收回执一致，但上游 hash 不可得。规则 G1 已完成：431/431页、430,202 annotations、0隔离；独立逐annotation回读、页/输出SHA、计数审计通过。保留annotation原JSON、ANID、来源字段、LinkedRecords及页内JSON Pointer，不推断角色或化学事实；这不是语义清洗或训练准入结论。[G0/G1记录](../../experiments/records/20261023-text-source-discovery.md)。

G1索引输出：`/nas/nas7/AI4AI/experiments/data/20261023_pubchem_description_native_g1/full-v1/run0`。托管运行 `pubchem-desc-g1-full-20261023`；独立审计 `pubchem-desc-g1-audit-20261023`，审计覆盖431页、430,202条，`bad_count=0`。 |

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-pubchem-monthly-sdf"></a>

## PubChem 月度 SDF

月度增量/关联。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：2026-10-23 已完成 242/242 文件的规则解析与独立核验；共159,264条记录，159,145条通过、119条隔离待复核。与全量 2D SDF 是不同时间/用途视图，不能无条件累加成独立化合物量。

**本轮核验**：242/242 件本地 SDF 经确定性重压缩后与官方 `.sdf.gz.md5` 和压缩字节数匹配，解释了历史 0.192 GB 与展开后 1.426 GB 的不同口径：[L1 官方校验回执](/nas/nas8/users/wzc/audits/d1-pubchem-monthly-l1-20261025/receipt.json)。242 件原包到展开文件的文件名双射、当前文件全字节 SHA-256 与解包台账及 G1 冻结输入均匹配：[L2 独立映射回执](/nas/nas8/users/wzc/audits/d1-pubchem-monthly-l1-20261025/l2-receipt.json)。逐文件输出行数与哈希独立复核无差异；119 条 RDKit 解析/清理失败保留来源 CID、字节证据并隔离，不作为通过记录。实验回执：[PubChem 月度 SDF 全量解析记录](../../experiments/records/20261023-pubchem-monthly.md)。这只是来源解析与 CID 字段核验，不代表实体全局去重或训练准入。

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-pubchemqc-jcim2017-b3lyp"></a>

## PubChemQC JCIM2017 B3LYP

量化化学数据库。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **原包 G0**：24,986,729,272 B；已重算全文件 SHA-256 `aee32e5d4915e4ae47e1a972d367460fe0dc1e61c49a5c693f3d63bbe8b002d5`，同时与历史传输回执及[PubChemQC项目官方发布页](https://nakatamaho.riken.jp/pubchemqc.riken.jp/b3lyp_2017.html)列出的同名PostgreSQL Docker原包SHA-256一致；发布原件字节身份G0通过。
- **解包视图**：`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchemqc`；不是独立原始来源，也不包括后续导出的训练表。
- **历史来源验收（按所引回执日期，当前注册见总表）**：发布原件字节级G0及原包内1,432文件对NAS5解包视图的逐字节核验通过。PostgreSQL表记录与化学语义尚未全量验收。原始包为用户提供；3,982,415行仅为历史数据库解析范围，不把官方页面另列的2 TB原始输入/输出包算入此交付。

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

[原包回查证据与验收边界](../../experiments/records/20261024-pubchemqc-archive-audit.md)。

<a id="notes-pubmed"></a>

## PubMed

文献摘要/索引。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **位置**：`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubmed`
- **历史来源验收（按所引回执日期，当前注册见总表）**：G1全量解析及独立审计通过：1,616/1,616 XML、502,949,121,207 B、45,381,416条（45,381,200 `PubmedArticle` + 216 `DeleteCitation`）、0失败。[逐文件回执再汇总](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pubmed-baseline-update-reaggregation.json)：baseline 1,334文件/39,994,988条，updatefiles 282文件/5,386,428条；故历史登记41,088,825条也**不是当前baseline单独计数**，与当前总物理出现次数相差4,292,591。另按当前 G1 PMID 主键字符串统计，41,095,689 个不同文章 PMID，比历史登记多 6,864；[计数回执](/nas/nas8/users/wzc/audits/d1-pubmed-publisher-md5-20261025/pmid-count-receipt.json)。历史 41,088,825 是 2026-09-15 旧管线按 PMID 最新 upsert/delete 事件得到的存活记录数：当前 41,095,689 个不同文章 PMID 中，6,864 个最后为删除，精确相减为 41,088,825；旧 1,616 XML 与当前文件大小、mtime_ns、inode 均一致。[历史口径独立回执](/nas/nas8/users/wzc/audits/d1-pubmed-publisher-md5-20261025/historical-count-reconciliation.json)。因此第 01 层只对当前安装的 1,616 件官方文件为 `READY_PUBLISHER`；未来更新、摘要质量与 SFT 准入另验。独立审计复读全源并核对SHA、行计数、Parquet分片与逐文件首/中/末字段回环，全部相符。旧469G台账未说明压缩/展开口径，不与当前展开XML字节直接比较。解析保留PMID、标题、摘要段落、ArticleId及源文件序号；不做更新合并、删除解析或实体合并。[实验记录](/nas/nas7/AI4AI/experiments/data/20261023_pubmed_native_g1/record.md)

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-stitch"></a>

## STITCH

化学物—蛋白相互作用及映射。当前交付是 STITCH v5 的四件压缩原件与四张展开工作表，不直接表示实验物理结合真值或可训练样本。

- **工作视图**：`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/stitch`：四件展开 TSV，合计 287,864,706,853 B。原包到视图逐字节一致，gzip EOF/CRC 和独立整文件哈希复核通过。[原件映射回执](/nas/nas8/users/wzc/audits/d1-stitch-compressed-expanded-20261025/independent-finalizer.json)
- **第 01/02 层状态**：`READY_LOCAL` / `READY_VIEW`，只覆盖这四件已交付文件。旧 36.02 GB 与现存 287.86 GB 的差别是压缩与展开口径，不是缺失或多下载。
- **原生拓扑**：四张表的来源声明行与键可定位；7,019,540,872 条 link 行的化学物、蛋白身份及物理结合语义仍需逐任务核实。

来源键连接只作候选关系，后续训练准入另验。[逐表 G1 字节与审计](../../experiments/records/20261023-stitch.md)。

<a id="notes-uniprot-swiss-prot"></a>

## UniProt Swiss-Prot

reviewed 序列及注释。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：2026-10-22：原 DAT 4,209,346,516 B / 575,748 条完整解析及独立 Biopython 对照通过，见[原源验收](/nas/nas7/AI4AI/experiments/data/20261022_raw_entity_foundation/uniprot-dat-streaming-v3/RESULT.md)。序列表示和原生编号不自动等于生物实体；次级 accession 可指向多个记录。NAS6 官方交付 gzip 为 700,301,138 B，解压至当前 NAS5 DAT 的 4,209,346,516 B 完整字节比对及 gzip EOF/CRC 通过：[第 02 层回执](/nas/nas8/users/wzc/audits/d1-l2-protein-single-20261025/swissprot-mapping-receipt.json)。

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-uniprot-trembl"></a>

## UniProt TrEMBL

unreviewed 序列及注释。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：第 02 层 `READY_VIEW`：11 件原始 gzip 到 11 件 DAT 全流内容相等、CRC/EOF 通过；独立终审重算全部原包 SHA、检查全量视图清单和 G1 回执，0 缺/多/不一致。[终审回执](/nas/nas8/users/wzc/audits/d1-l2-trembl-20261025/finalizer.json)。压缩与解压值是同一来源的两种表示，不相加；跨源蛋白身份与训练用途另验。

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-uniref50"></a>

## UniRef50

蛋白代表序列。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：原始解析与独立关系审计通过：38,840,027条记录、12,182,780,325个残基；原FASTA全源SHA256为`4942c5c0d3e5eb239e9258b3593033fef9bf245064f54346ef7d4eeb361027ec`。NAS6 冻结 gzip 8,780,552,383 B 到当前 NAS5 FASTA 16,956,977,214 B 的全字节对照及 gzip EOF/CRC 通过：[第 02 层回执](/nas/nas8/users/wzc/audits/d1-l2-protein-single-20261025/uniref50-mapping-receipt.json)。审计只核验原FASTA头部到产物`cluster_id → representative_id`候选关系、序列/原始记录哈希、长度与字节偏移；不表示cluster所有成员等同代表序列，也不建立全局蛋白实体。

**下一步**：如需成员级实体关联，须另接UniRef成员清单并核验，不可从代表序列边外推。划分与污染隔离仍由具体[数据版本](../README.md)决定。全量审计记录见[实验正本](../../experiments/records/20261023-uniref50-links.md)。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-uspto-rxn-interleaved"></a>

## USPTO RXN Interleaved

专利反应/交错语料。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：上游交付 Arrow，不是本地 CPT token 产物或原始专利 XML。固定发布版本 `a5ac02b057eedda0cc786110863bb231d555c866` 的四件 Arrow LFS SHA-256、两件元数据 Git blob 身份及六件大小，与当前本地 1,551,511,748 B 全字节重读吻合；[版本绑定回执](/nas/nas8/users/wzc/audits/d1-uspto-l1-20261025/receipt.json)。本机直连 Hugging Face API 遇到 TLS EOF，固定版本元数据由 HF 镜像 API 重取，并与下载时冻结清单对账。原生G1全量解析及独立逐行字段审计通过，1,588,709/1,588,709行；原文中含长篇自由文本，反应角色/事实提取尚未进行。

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-w1-nonprotein"></a>

## W1 新落地的非蛋白原始来源

**历史来源验收（2026-10-25 UTC）**：在 NAS1 的 `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1` 发现此前未进入历史53项工作队列的一批公开发布原件。本页登记其中11个非蛋白化学/反应来源 ID，合计2,156个下载清单文件；owner 目录中2,155个现存原件已逐文件重新计算内容哈希并与下载回执一致。SPICE 唯一 HDF5 的旧 owner 路径未落成；现将 Zenodo MD5 匹配的完整恢复路径正式登记为这一文件的**当前原件路径**。该文件 37,479,271,148 B 于 2026-10-25 再次全读，MD5 与 Zenodo 2.0.1 API 同名文件一致；[路径重映射回执](/nas/nas8/users/wzc/audits/d1-layer1-hold-closure-20261025/spice-path-remap.json)固定新旧路径及校验。全量 HDF5 G1 与独立审计覆盖 113,986 组，122 组保留 review。这是新的 W1 落盘范围，不自动证明它和任何历史 D0 原件同一。

[逐文件绝对路径、可读性、大小及下载回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/absolute-source-paths.jsonl)、[逐来源摘要与缺口](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/summary.json)、[独立内容哈希复核](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/content-audit-a1/summary.json)是 2026-10-24 owner 路径快照与 G0 核验入口；其中 SPICE 仍显示旧路径缺失，当前原件路径以上述 2026-10-25 重映射回执为准。下表的目录只便于定位，不替代逐文件清单。冻结依据是 `/nas/nas8/users/xux/code/data-wrangle/W1-FROZEN-MANIFEST-20261019.csv` 与原件 `_meta/jobs.tsv`/`_meta/status.tsv`，SHA已写入摘要。W1同批 ProteinGym/PLINDER 标作评测 holdout，不能进入训练候选；蛋白相关来源本轮暂缓。

- **ChEBI 2026-10**：`S12_chebi/2026-10/`，四份SDF.gz与PGSQL包；5/5 G0；四个SDF视图G1逐条独立审计通过，共199,794个原生ChEBI ID；PGSQL 14表/16,643,378行经第二次原件全表复读通过，414,215条源内有向typed relation和505,514条PG↔SDF原生ID候选边独立审计通过；显式外部引用中ChEMBL37有35,811条、PubChem CID-Title有181,219条版本限定候选独立复核通过，同源视图、外部ID与化学结构等价仍分开
- **COCONUT 2026-10**：`S14_coconut/2026-10/`，SQL、CSV/2D/3D ZIP；4/4 G0；CSV 738,794行、2D 738,790条、3D 737,310条及SQL dump 15表/10,224,078行G1独立复读通过；三视图原生ID候选桥及SQL五表原生关系投影独立审计通过，视图结构键差异待复核
- **SPICE 2.0.1**：[当前登记原件](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1/SPICE-2.0.1.hdf5)；旧 owner 预定路径 `S20_spice/2.0.1/SPICE-2.0.1.hdf5` 仍缺失；当前登记原件 1/1，37,479,271,148 B，全文件 MD5 `bfba2224b6540e1390a579569b475510` 与[Zenodo 2.0.1 发布记录](https://zenodo.org/records/10975225)一致，G0 发布方身份通过；旧 owner 路径仍为历史缺口，不再充当当前交付位置。G1 全量读 113,986 组/2,008,126 构象，113,864 组接受＋122 组 review＋0 失败；独立审计逐组 schema 和 3,255 固定样本字段数值通过。review 为 121 组缺 MBIS 四字段、1 组零构象，不自动修补。[路径重映射与当前全读回执](/nas/nas8/users/wzc/audits/d1-layer1-hold-closure-20261025/spice-path-remap.json)、[原恢复回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1/receipt.json)、[G1 独立审计](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1/g1-native-v1/independent-audit.json)、[review 账本](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1/g1-native-v1/review-summary.json)
- **MassBank 2026.03**：`S22_massbank/2026.03/`，JSON和两种MSP；3/3 G0；两份MSP各139,006谱G1逐条独立审计通过；JSON 278,012对象与两MSP的原生accession三视图候选桥合计417,018边通过审计；两份MSP按原生完整InChIKey→ChEBI共198,358条候选边独立审计通过，同源视图不重复计分子
- **GNPS libraries**：`S24_gnps/20261019/`，两份MSP；2/2 G0；ALL 2,090,500谱、LIBRARY 16,100谱G1独立审计通过，154条峰数异常待复核；与ChEBI的503,849条原生键候选边附加同记录RDKit证据并逐边复核：435,530条计算键完全一致、130条连接层不同，其他为同连接层键层差异或结构字段缺失/解析失败；LIBRARY有15,809条在ALL中原文字节相同，291条差异保留
- **AqSolDB official**：`S25_aqsoldb/official/curated-solubility-dataset.csv`；[Harvard Dataverse V1原始格式](https://doi.org/10.7910/DVN/OVHAW8)重新下载的3,750,208 B与登记CSV逐字节相同，发布原件G0通过；9,982行原生字段及观测候选独立审计通过；与ChEBI的4,089条精确原文结构键候选边已独立审计，测量语义待验。[独立原件比对回执](/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/aqsoldb-dataverse-original-3407241-receipt.json)
- **MoleculeNet**：`S27_moleculenet/deepchem-2020-07/`，15个CSV/CSV.gz；15/15 G0与G1；763,520条任务记录逐行复核通过，763,466条计算结构键候选及120,792个跨任务共享键独立审计通过；54条结构处理失败留review，标签语义待验
- **ChEMBL 37**：`S28_chembl/37/chembl_37_sqlite.tar.gz`；本地全文件SHA-256 `33c203740555f96067710cdfc1c3c55d890660e5908ec5cbf5817492c290d281`与[EBI官方checksums.txt](https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/releases/chembl_37/checksums.txt)同名文件值一致，发布原件G0通过；tar/SQLite原生数据库G1及核心外键诊断独立审计通过；molecule、assay、activity三表原生投影全量独立复核通过，结构与终点语义待验
- **PubChem BioAssay CSV**：`S29_pubchem_bioassay/CSV/`，2,015个ZIP；2,015/2,015 G0；1,981,698个嵌套CSV.gz成员、274,394,103条观测已全量独立原件复读通过；原生AID/SID/CID观测候选正式关联正在运行，重复CID表头列保留review
- **ORD**：`S30_ord/ord-data-46980f8c/`，105个文件；105/105 G0；其中93个Parquet源文件的2,428,291条reaction与14,623,048条原生参与关系全量独立审计通过；用源SMILES计算键与ChEBI得到7,970,535条候选边并逐边复核，505,430条无键参与者保留，计算候选不当原生身份
- **Rhea 142**：`S37_rhea/142/`，四文件；4/4 G0；反应SMILES TSV 36,552行、EB-eye XML 74,444条、Rhea RDF 326,097个一级元素和同包ChEBI OWL 335,364个一级元素均独立复读通过；RDF显式参与链90,303条路径中82,655条到达ChEBI原生URI、7,648条无ChEBI谓词，82,638条候选命中本轮SDF原生ID；XML显式引用另有68处未命中SDF，均保留待复核

G0证明落地文件与下载回执一致，G1证明指定格式的记录可回源；结构、实验/谱图意义与跨来源身份需要独立G2/G3审计。本页只展示原始来源及其验收边界，不把训练构造或D1内部分流同步到公开文档。

<a id="notes-wwpdb-mmcif"></a>

## wwPDB mmCIF

**存储保护（2026-10-30）**：依赖方lsz已声明本页登记路径为现有实验输入，禁止删除、移动或修改权限；重新封装为Parquet不解除此约束。

实验结构。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：第 02 层 `READY_VIEW`：91,572,552,170 B 压缩原件与 388,422,808,614 B 展开文件全量逐件同字节、gzip EOF/CRC、反向清单和独立账本终审均通过。[原件映射终审](/nas/nas8/users/wzc/audits/d1-l2-wwpdb-20261025/independent-finalizer.json)。259,351/259,351 mmCIF来源解析及coverage finalizer已通过，32个源文件/entry/entity/chain抽核一致； `_struct_ref*` 显式数据库accession→entity/chain投影已全量完成：259,351/259,351文件；独立全量计数复算及128个原始CIF reparse通过。128处accession值冲突与45处无效对齐区间保留复核；跨条目蛋白身份与结构质量仍待验收，不包含AlphaFold预测结构。

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。


全量投影独立审计：259,351/259,351路径唯一闭合，1,198,605条struct_ref_seq、621,287条struct_ref及3,972,837条seq_dif计数复算与工作器summary一致；ref孤儿、缺失entity和重复ref_id为0，accession值冲突128、无效区间45。另有两份独立全量finalizer报告（64文件和128文件固定CIF抽核）均通过；参见[wwPDB投影实验](../../experiments/records/20261023-wwpdb-explicit-accessions.md)。来源字段不证明外部accession有效，也不作为跨来源同一性结论。

<a id="notes-zinc20-2d"></a>

## ZINC20 2D

可采购/筛选化合物。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：2026-10-24 最终来源与正式输出审计通过：8,550/8,550 文件、331,805,448,341 B、3,860,620,052 条记录（3,859,663,983 通过、956,069 隔离）；旧 NAS6 与新 NAS1 回执互斥且覆盖完整，17,100 份正式输出重算 SHA-256 全部匹配。两路续跑服务因任务完成正常退出；旧停机 partial 保留，不计入完成数。见[最终覆盖审计](../../../experiments/20261024-zinc20-final-coverage/PLAN.md)。

**下一步**：按原生 ZINC ID 和结构键核验带来源的关系断言；结构键冲突与 2D/3D 差异需要单独核验，不能直接作为跨源身份合并。之后由具体[数据版本](../README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。

<a id="notes-zinc20-3d"></a>

## ZINC20 3D

docking-ready 3D 分子。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

- **历史来源验收（按所引回执日期，当前注册见总表）**：2026-10-24 最终来源与正式输出审计通过：49,799/49,799 原包、541,386,044,372 B、810,395,542 条记录（810,282,160 通过、113,382 隔离）；旧 NAS7 与新 NAS1 回执互斥且覆盖完整，99,598 份正式输出的字节数与重算 SHA-256 均匹配。2026-10-26 第 02 层原包→当前 SDF 的 49,799/49,799 全流逐字节映射与独立终审通过；历史 46,993 配对项和后补 2,806 项分别封口，三个 partial sidecar 排除。原件发布方身份、结构 review、2D–3D 分子身份和 SFT 准入仍单独判定。见[最终覆盖审计](../../../experiments/20261024-zinc20-final-coverage/PLAN.md)、[第 02 层独立验收](/nas/nas8/users/wzc/audits/d1-l2-zinc20-3d-20261025/independent-acceptance.json)。

**存储位置核验（2026-10-30）**：NAS5展开入口含48,224个常规完整SDF、3个旧partial及1,575条软链；软链目标全部位于NAS6的 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/unpacked-recovery-20261023`，逐目标stat成功。两处完整SDF的逻辑字节合计仍与上述验收分母一致；不能把全部展开物都算作NAS5占用，也不能将软链与目标重复计块。大小见[磁盘统计](#磁盘大小统计)和[逐路径CSV](../raw-20261115/storage-20261030.csv)。本轮未删除数据。

**并发基准与容量边界**：固定96文件对照中，24 worker 19,719条/s、32 worker 25,240条/s（+28.0%），输出逐文件一致。NAS7历史151 GiB保留线不变；旧输出不足以在NAS7完成全量，因此新任务迁往NAS1。node-3/12/16的共享挂载probe和SHA校验确认NAS1读取/写入路径一致。node-3同一96文件NAS1 pilot 96/96通过独立对照，实测index+review输出273,261,058 B / 9.6M行，质量与旧闭合receipt及解压内容一致。早期按pilot大文件样本外推余项约116.2 GiB，现已用6,065个已闭合包按源压缩字节加权修正为约5.06 GB（4.71 GiB）；两者差异来自pilot样本偏向大文件、不能代表全源大小分布。该估算仍非最终写出量。NAS1固定3,000 GiB保留线不变，分片各计65 GiB保守预算，2D并发预计220 GiB。新任务run、实际吞吐和controller门槛详见[化学实验记录](../../experiments/records/20261023-non-llm-chemistry.md)及NAS7证据目录 `/nas/nas7/AI4AI/experiments/data/20261023_zinc20_3d_rules/`。输出只记录源记录与ZINC ID/结构键候选事实，不跨源合并实体或代表D1准入。
