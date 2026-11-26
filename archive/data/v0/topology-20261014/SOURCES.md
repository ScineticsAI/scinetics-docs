# 数据源与原始位置

这里按 2026-10-14 的资料解释来源如何归入数据组。原始范围和今天的可用状态可能不同，使用前要核对版本。

核验日期：2026-10-14。区分四种位置：上游发布来源、原始落盘、处理/编码产物、实际训练选择。一个处理目录不是“原始数据”；副本与不同表示不能重复算独立实体。

## 路径前缀

| 前缀 | 完整路径 |
| --- | --- |
| Q9 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1` |
| Q2 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1` |
| BASE | `/nas/nas8/users/yjx/code/RSI-BioMatrix-CPT` |
| XDC | `/nas/nas3/dongchuxie/xdc-cpt-v1` |
| S5 | `/nas/nas3/jiaxianyan/RSI-BioMatrix-Qwen35-9B-sft-storage-v5` |
| GB | `$Q2/control/benchmark-preparation-beacon-gue-v1` |
| MIX | `$Q9/control/gue-beacon-continuation-data-v1` |
| EV | `$Q9/control/eval-qwen35-9b-continuation-v2-full-v1` |

CSV 中使用完整路径；这些前缀仅用于本页阅读，不是已设置的 shell 环境变量。

## CPT：原始源、缓存、消费入口

下面历史手册路径来自服务器已保存的 2026-09-24 文档快照。`/data`、`/data0` 是历史来源节点的本地路径，不能假定当前节点具有同一内容；NAS3 源文件本轮没有重新做正文审计。证据见 [历史路径索引](snapshot-2026-10-14/documented-paths.csv)，逐条带来源文档和行号。

| 来源 | 原始落盘或追踪入口 | 处理产物/连接关系 | 本次证据层级 |
| --- | --- | --- | --- |
| FineWeb-Edu sample-10BT | `/data/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/fineweb-edu-10bt/sample/10BT` | NAS3 `RSI-BioMatrix-text-tokenize-v1/selected/finewebedu` | 历史处理手册；转换回执确认 token 上游 |
| FineFineWeb：biology / chemistry / medical / health | 同上 `public-batch2/raw/finefineweb/{biology,chemistry,medical,health}` | NAS3 `RSI-BioMatrix-text-tokenize-v1/selected/` 对应四组 | 同上 |
| PMC / Common Pile 全文 | `/data0/jiaxianyan/RSI-BioMatrix-unpacked/data/pmc-commonpile/data`；归档交付入口 `/data/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pmc-commonpile-v1/raw/` | NAS3 Text `selected/pmc` | 两个历史位置分别为解包正文与交付归档，不是两份独立语料 |
| UniRef50（UniProt 2026_03） | `/data/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/uniref50/uniref50.fasta.gz` | protein presence / membership 后进入 A–E 组 | 历史交付文档有 SHA256，未重哈希正文 |
| Swiss-Prot / TrEMBL | `/data0/jiaxianyan/RSI-BioMatrix-unpacked/data/swissprot/uniprot_sprot.dat`、同父目录 `trembl/` | `/nas/nas3/jiaxianyan/RSI-BioMatrix-dedup-v1/protein-intersections-v1/recovery-v3/` | 历史手册中的 DAT/行偏移来源 |
| AFDB、PDB chains | AFDB 派生结构码 `/data/jiaxianyan/RSI-BioMatrix-data/foundation-v1/afdb-v4-full/stream-v1/`；原始坐标包需由 source_job 回执继续追踪 | `/nas/nas3/jiaxianyan/RSI-BioMatrix-protein-tokenize-v1/selected/{A,B,C,D,E}` | 结构码不是原始坐标；PDB 原始包逐文件定位待补 |
| MolTextNet / PubChemQC / PCQM4Mv2 / PubChem 2D、3D | `/nas/nas3/jiaxianyan/RSI-BioMatrix-molecule-catalog-v1/catalog.duckdb` 的 `sources`、`source_files`、`source_records` | `/nas/nas3/jiaxianyan/RSI-BioMatrix-molecule-cpt-15b-v1/selected/` | 身份目录为外部 Parquet 引用，不是原始文件自包含数据库；原始文件路径需查表补齐 |
| BindingDB | `/data0/jiaxianyan/RSI-BioMatrix-unpacked/data/bindingdb/BindingDB_All_202609_tsv/BindingDB_All.tsv` | Cross one-d 配对缓存 | 历史字段审计记录 |
| STITCH / jglaser / Open-AlphaSeq | Cross 原始映射与来源回执需继续展开 | `/nas/nas3/jiaxianyan/RSI-BioMatrix-cross-entity-9b-v1/one-d/shards/` | 来源名称已登记，不能把成品 shard 当原始下载文件 |
| CrossDocked / PPIRef | 原始压缩包与解压成员由 Cross 来源回执追踪 | 同上 `three-d/expansion-v1/materialization-v1/shards/`（CrossDocked）、`three-d/shards/`（仅选 PPIRef） | 读取必须遵循 catalog，不能全目录重复加入旧 CrossDocked |
| PubMed / bioRxiv / peS2o / USPTO | 文献、实体识别、ID 映射三层来源分开追踪 | 同上 `interleaved/shards/{pubmed,biorxiv,pes2o_full,pes2o_abstract,uspto}` | 不是普通 Text 全文池，也不是直接物理相互作用标签 |

上述 NAS3 token 缓存经 Qwen3.5 兼容转换落到 `$Q2/data/cpt-selected-v1/`。完整 9B 入口仍是：

```text
/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/control/dna-rna-v1/five-modality-catalog-v1/catalog.json
```

它合并 **1,028 个旧语料转换分片 + 139 个 DNA/RNA 分片引用**。每个旧分片的 `receipt.json/job` 给出转换前 token 路径与原回执；完整对照已导出为 [cpt-shards.csv](snapshot-2026-10-14/cpt-shards.csv)。

## DNA / RNA / DNA–RNA 原始资产

`$Q2/control/dna-rna-v1/preflight.py` 明确原始根目录 XDC，`preflight.json` 内嵌八类原始来源审计。以下版本来自审计，不是按数据库当前网站推测。

| 来源版本 | XDC 下原始路径 | 内容与边界 |
| --- | --- | --- |
| Ensembl 116 / GRCh38 | `raw/ensembl-116-human-grch38/fasta/homo_sapiens/{dna,cdna,ncrna}/`；`gtf/homo_sapiens/Homo_sapiens.GRCh38.116.gtf.gz` | 基因组、转录本、ncRNA、基因/转录本/外显子映射 |
| RNAcentral 27.0 active | `raw/rnacentral-27.0/sequences/rnacentral_active.fasta.gz` | 活跃非编码 RNA 序列 |
| Rfam 15.1 | `raw/rfam-15.1/{Rfam.seed.gz,Rfam.cm.gz,Rfam.full_region.gz}` | 家族、结构/类型注释；不是已验证逐条 RNA 二级结构训练视图 |
| SILVA 138.1 | `raw/silva-138.1/SILVA_138.1_{LSURef,SSURef}_NR99_tax_silva.fasta.gz` | rRNA 及分类来源 |
| ENCODE SCREEN registry v4 | `raw/encode-screen-registry-v4-grch38/GRCh38-cCREs.bed` | 功能区域锚点 |
| FANTOM5 2019-12-20 hg19 | `raw/fantom5-2019-12-20-human-hg19/{CAGE_peaks,Enhancers}/` | hg19 坐标；已交付不等于所有条目已通过 GRCh38 挂接 |
| JASPAR 2026 CORE | `raw/jaspar-2026-core/JASPAR2026_CORE_non-redundant_pfms_jaspar.txt` | motif 与相关数据库；原始资产登记不证明最终逐条使用 |
| DeepSTARR / Zenodo 5502060 | 审计已记录 `Sequences_{Train,Val,Test}.fa` 与活动标签文件名及哈希；绝对原始文件目录尚未核实 | `$Q2/control/dna-rna-v1/deepstarr-v1/` 是派生候选，不冒充原始下载根 |

全部 50 个文件条目见 [cpt-raw-sources.csv](snapshot-2026-10-14/cpt-raw-sources.csv)。存在于原始 inventory 不等于有非零最终训练贡献。DNA/RNA 最终消费须用 `catalog-final-v1/catalog.json` 和绑定的 `catalog_reader.py`，应用 mandatory row filter；物理计数与 effective 计数分别保留。

## SFT 原始源与任务

BioMatrix-SFT 七子集原始 Parquet 在 `$BASE/data/biomatrix-sft-public-v1/`；MegaScience 在 `$BASE/data/megascience-public-v1/data/`。历史数据手册记录发布 revision 分别为 `846118569f08c0f58006d0a5f2956f62d651a5be` 和 `8df5586005374acba25aecc4f5469ce30fec605c`；本次读取原始数据卡和 source-catalog，没有重新向上游验证发布状态。

| 子集 | 原始文件行数（历史来源手册） | 任务 |
| --- | ---: | --- |
| molecule_1d_smiles | 9,407,182 | 名称/性质/描述、反应、编辑、优化、问答 |
| molecule_1d_selfies | 9,425,897 | 对应 SELFIES 表示，不能额外计算为独立分子实体 |
| molecule_3d | 390,928 | QM9 无条件与性质条件结构生成 |
| protein_1d | 3,009,742 | 序列理解、注释、知识与文本条件设计 |
| protein_3d | 1,272,911 | 折叠、逆折叠、联合生成与结构理解 |
| interaction_1d | 67,369 | 亲和力/相互作用 |
| interaction_3d | 18,013 | PDBBind v2020 三维条件亲和力 |
| MegaScience | 1,253,230 | 科学问答 |
| 合计 | 24,845,272 | 删除270条空输出后的编码池为24,845,002 |

当前 `$MIX/source-catalog.json` 保留 **1,576 个旧编码分片**的 `raw_source`、`raw_signature`、Parquet row groups、拒收行序号、全局 offset；另有 **24 个核酸编码源**。这些字段允许反查原始 Parquet 及行组，不能把整个来源池计成此次回放量。

既有核酸版本根为 `/nas/nas3/dongchuxie/downstream_tasks/p_a/bm_inherited_v1/data_versions/`，包括 NT revised 的 D01、DeepSTARR 的 D03、MPRA 的 D04、bpRNA 的 R01、MRL 的 R02、OpenVaccine 的 R03。各任务来源、版本、完整路径、原始计数和协议已导出 [sft-inherited-nucleic-tasks.csv](snapshot-2026-10-14/sft-inherited-nucleic-tasks.csv)。R03 五个监督通道会形成多个采样组；组数不是独立任务数。本次没有读取受限 D04 test 内容。

## 新增 GUE / BEACON：来源到训练再到评测

| 数据源 | 固定上游版本 | 原始位置 |
| --- | --- | --- |
| GUE / DNABERT-2 | `MAGICS-LAB/DNABERT_2` commit `f25bed9ee20db966dff39e5c1571249d04e36404` | `$GB/raw/gue/GUE_v2.zip`，每端点 archive member 见 CSV |
| BEACON / RNABenchmark | `terry-r123/RNABenchmark` commit `da7f9c7ac3f39605af27e1dfcdf879adba963d79` | `$GB/raw/beacon/data/<task-folder>`；结构矩阵的公开镜像、原 Drive ID/MD5 由原 manifest 记录 |

原始来源清单：`$GB/benchmark-manifest.json`。训练派生目录：`$Q2/control/gue-beacon-sft-v1/`，其中 `train/` 保留原格式化输出，`eligible-4096/` 保存长度筛选版本。实际选用路径以 `$MIX/new-data-manifest.json` 为准，不直接 glob `train/`。

step11688 的 cases 清单位于 `$EV/standard/cases-prepared.json`，实际输入复用 `$Q9/control/eval-qwen35-9b-sft-v5-full-v1/standard/data/`；新模型结果写入 `$EV`。**输入复用不等于结果复用**。41 个端点逐项对应见 [sft2-and-eval-tasks.csv](snapshot-2026-10-14/sft2-and-eval-tasks.csv)。

## AI4AI 后续派生资产

当前登记 75 份 manifest：property_prediction 23、name_conversion 5、molecule_1d_design 24、molecule_1d 13、molecule_1d_language 1、molecule_1d_cpt 2、molecule_1d_reaction 7。来源路径、父版本、任务、记录路径和 manifest 行数见 [版本总表](snapshot-2026-10-14/ai4ai-data-versions.csv)。

这些是并行/后续研究数据，版本之间可共享、重复或派生样本，不能相加作为独立语料量。D3 等版本的训练使用情况需另连实验 admission/config/完成回执；manifest 存在不证明已训练。这里不把正在变化的实验进度写成全局静态事实。
