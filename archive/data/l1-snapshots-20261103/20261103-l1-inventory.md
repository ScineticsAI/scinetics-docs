# 全局 L1 完成情况盘点

> **已被替代的时点记录。** 当前 L1 状态见[转换推进与验收](../data-lake-20261115/01-source-records/snapshots/20261103-conversion-progress.md)；本页结论只代表下文观察时间。

后继进度见[并行适配与全局进度](20261103-parallel-adaptation.md)；下文保留 02:54 UTC 冻结盘点与计数纠正依据。

核对时间：**2026-11-03 02:54 UTC**。本轮读取冻结总库存、旧队列回执、后续专项回执和当前统一目录，继承已有验收；没有重新转换或删除数据。

**原登记 55 个处理组中，24 组完成，2 组转换通过但未闭合发布，27 组仍有处理缺口，2 组已退出。剔除退出项，当前保留范围为 53 组，完成率 24/53＝45.3%。**这里的完成仅覆盖登记的本地来源范围，不代表发布方全库齐备、全库去重完成或 L2–L4 通过。

| 状态 | 组数 | 判定依据 |
|---|---:|---|
| 已完成 | **24** | 11 组专项整组 PASS ＋ 13 组继承验收；当前统一目录已发布 |
| 转换通过、未闭合发布 | **2** | PubChem CID、ZINC20 2D：全部登记输入有成功回执，恢复产物未全部进入统一目录 |
| 仍有处理缺口 | **27** | 缺来源、异常输入、未适配成员或来源覆盖未闭合 |
| 已退出 | **2** | AlphaFold 47 蛋白组、AlphaFold 原始归档分片 |
| 原登记总数 | **55** | 上述四类互斥，合计 55 |

## 分母与前次计数纠正

55 来自 [2026-11-02 全库存清单](/nas/nas8/users/wzc/audits/l1-overnight-20261102/inventory.csv)的 55 个不同 `dataset`，共 58,640 个登记输入。旧执行队列只覆盖其中 47 组，不能用队列代替全库存。该清单含 NAS4/W1 聚合组、三个跨来源合批组、基准视图及内部来源，因此 **55 是历史处理组数，不是独立公开数据集数**。各表保留这一固定分组，避免通过拆分或合并改变完成率。

此前只报 11 组，漏计了能继承的旧成果。此前的“旧队列 15 ＋ 新回执 11 − Pfam 重合 1＝25”又包含 PubChem CID：它当时只有队列内 1 个输入完成，库存另有 11 个未入旧队列的输入。现已确认这些恢复输入转换通过，但未发布，因此从 25 中单列，形成当前 **24 组完成**。ZINC20 2D 也属于转换通过未发布，不能提前增加完成数。昨天口头“20 组”的逐组冻结名单本轮未找到，本表改用固定 55 组逐项重算。

“旧成果继承”不是要求重跑：核对旧 PASS 回执、全部登记父输入到成员的映射、辅助文件哈希、当前目录和产物元数据即可继承。13 组的 3,522 个目录单元均已核对，27,447 项文件大小或旧版 Parquet 元数据检查通过；压缩包父键、合并后的成员键及仅含 README 的批次已按实际映射处理。此次没有重新全量读取 TB 级记录载荷。11 组专项 PASS 则核对既有整组回执与当前目录单元数，不另声称完成一次全量内容重审。

[机器可读盘点](/nas/nas8/users/wzc/audits/l1-global-20261103/snapshot.json)保存来源文件哈希、每组判定和目录信息；[旧成果继承检查](/nas/nas8/users/wzc/audits/l1-global-20261103/inherited-unit-checks.json)保留逐输入/逐单元结果；[55 组 CSV](20261103-l1-inventory.csv)便于筛选。

## 已完成的 24 组

“登记输入”可以是文件、压缩包、冻结合批或导入目录；“目录单元”是记录产物的定位单元。二者不能相加，也不能据目录行数计算科学对象数。原包与展开视图可能重复出现，本文不汇总全库记录数。

| 数据组 | 验收继承方式 | 登记输入 | 当前目录单元 |
|---|---|---:|---:|
| BindingDB | [专项整组回执](/nas/nas8/users/wzc/audits/l1-bindingdb-closure-20261102/group-verification.json) | 2 | 1 |
| bioRxiv / Europe PMC | [专项整组回执](/nas/nas8/users/wzc/audits/l1-biorxiv-epmc-20261102/group-verification.json) | 3 | 700 |
| FineWeb-Edu sample-10BT | 旧验收完整继承 | 14 | 14 |
| jglaser/binding_affinity | 旧验收完整继承 | 2 | 2 |
| MolTextNet | 旧验收完整继承 | 2 | 1 |
| Open-AlphaSeq | 旧验收完整继承 | 18 | 18 |
| PCQM4Mv2 | [专项整组回执](/nas/nas8/users/wzc/audits/l1-pcqm4mv2-closure-20261102/group-verification.json) | 2 | 1 |
| PDBbind v2020 | [专项整组回执](/nas/nas8/users/wzc/audits/l1-pdbbind-index-20261102/group-verification.json) | 1 | 77,796 |
| PES2O-v3 | [专项整组回执](/nas/nas8/users/wzc/audits/l1-pes2o-closure-20261102/group-verification.json) | 137 | 196 |
| PMC / Common Pile | 旧验收完整继承 | 34 | 34 |
| Proteina 官方训练索引 | [专项整组回执](/nas/nas8/users/wzc/audits/l1-proteina-closure-20261102/group-verification.json) | 1 | 5 |
| PubChem 描述文本 | [专项整组回执](/nas/nas8/users/wzc/audits/l1-pubchem-description-20261102/group-verification.json) | 2 | 431 |
| PubChem 月度 SDF | 旧验收完整继承 | 245 | 484 |
| PubMed | [专项整组回执](/nas/nas8/users/wzc/audits/l1-pubmed-closure-20261102/group-verification.json) | 2,596 | 3,232 |
| Pfam 38.2 | [专项整组回执](/nas/nas8/users/wzc/audits/l1-pfam-20261102/group-verification.json) | 7 | 7 |
| BioGRID MITAB 5.0.262 | [专项整组回执](/nas/nas8/users/wzc/audits/l1-biogrid-20261102/group-verification.json) | 1 | 1 |
| BioMatrix SFT 原生来源 | 旧验收完整继承 | 47 | 47 |
| PLINDER | 旧验收完整继承 | 2,891 | 2,891 |
| MegaScience | 旧验收完整继承 | 1 | 1 |
| UniProt Swiss-Prot | 旧验收完整继承 | 2 | 2 |
| UniProt TrEMBL | 旧验收完整继承 | 22 | 22 |
| UniRef50 | 旧验收完整继承 | 2 | 2 |
| USPTO RXN Interleaved | 旧验收完整继承 | 5 | 4 |
| wwPDB mmCIF | [专项整组回执](/nas/nas8/users/wzc/audits/l1-wwpdb-closure-20261102/group-verification.json) | 186 | 259,351 |

PDBbind 的 1 个登记导入根已展开核对 77,798 个文件，其中 77,796 个进入记录 L1，2 个相同 PDF 作为辅助说明保留。PES2O 的 137 个父输入对应 196 个最终分片。PLINDER、BioMatrix SFT 等仅表示其本组登记文件已转换，跨来源混合批次中的同源补充文件仍按下表保留缺口。

## 转换通过但尚未发布闭合的 2 组

| 数据组 | 当前情况 |
|---|---|
| PubChem CID 辅助表 | 12/12 登记输入有成功回执；当前目录仅覆盖 1 个，11 个恢复输入未发布。 |
| ZINC20 2D | 749/749 登记输入有成功回执；当前目录覆盖 303 个，446 个恢复输入未发布。 |

这些恢复任务以独立产物运行，成功回执没有自动替换线上目录；下一步须核对源覆盖、重复表示和目录发布，再计为完成。

## 仍有处理缺口的 27 组

下列“旧队列”数字明确沿用其冻结范围；后续增量仅在有对应整组证据时消除缺口。未入旧队列的输入仍在总库存分母内。

| 数据组 | 登记输入 | 已完成部分与剩余阻塞 |
|---|---:|---|
| BERN2 资源包 | 1 | 仍有 JAR、词典等包成员待分类和适配；不能把软件资源都计为科学记录。 |
| BioLiP3 | 1 | 导入清单 12,092 文件；部分表格通过，1,979 个归档及其他成员未闭合，当前目录未发布。 |
| bioRxiv 官方 API 摘要快照 | 308 | 308 个旧登记路径缺失；内容与下方混合批次有交叉，须按来源哈希恢复并完成 JSON 记录适配。 |
| Europe PMC bioRxiv API 基准探针 | 1 | 1 个批次内 23 个 JSON/控制成员未闭合；这是同源基准视图。 |
| CrossDocked2020 v1.3 | 5,257 | 旧队列 5,217 个部分批次、1 个 HOLD，另 39 个待适配输入；gninatypes 等二进制成员未闭合。 |
| CrossDocked + PPIRef 混合批次 | 32 | 32 个混合批次全部部分完成；需成员级归属和适配，不算新增独立科学来源。 |
| FineFineWeb | 5,220 | 5,218/5,220 输入通过；剩余 2 个输入路径缺失，尚未找回有效来源。 |
| LBDD | 1 | 导入 10 文件，2 个 CSV 转换通过；另外 8 个文件尚需分类/适配，未整体发布。 |
| NAS4 核酸补充来源（聚合组） | 19,415 | 旧队列仅覆盖 11,469/19,415 输入；恢复已有增量，仍有 FASTQ/H5AD/矩阵及异常来源，不能以部分表格成功代表聚合组完成。 |
| PMC OA XML/TXT 部分采集 | 17 | 17 个批次均部分完成；XML、正文 TXT 等成员仍待记录适配，当前统一目录无该组。 |
| PPIRef | 231 | 231 个批次仍部分完成；结构记录已发布，.noppi 等辅助状态成员的覆盖未闭合。 |
| Protein Epistasis | 1 | 导入 1,050 文件；已转换大量 PDB/CSV，但归档、非通用格式及全目录发布未闭合。 |
| PubChem 全量 2D SDF | 703 | 旧队列 698/703 输入通过；1 个部分批次和 4 个直接输入仍待处理，恢复队列曾有进程失败。 |
| PubChem 3D 单构象 | 8,987 | 旧队列 8,980/8,987 输入通过；6 个部分批次含未完成下载等成员，另 1 个输入缺失。 |
| PubChemQC JCIM2017 B3LYP | 76 | 4 个批次部分完成，另 72 个输入待适配；PostgreSQL 物理文件需数据库恢复后按记录导出。 |
| RNA Ensembles | 1 | 导入 123 文件；仅部分恢复输入通过，33 个归档及其他文件未闭合，未统一发布。 |
| InterPro | 2 | 2 个输入：原生 XML 适配待完成，另有压缩数据解码错误。 |
| IntAct | 2 | 2 个归档未闭合；大 MITAB 成员需流式回放，其他成员需适配。 |
| bioRxiv API + MoleculeNet 混合批次 | 1 | 16,110 个来源成员的混合批次仍部分完成；主要是 bioRxiv JSON，MoleculeNet 的恢复成功不能代替整批完成。 |
| ProteinGym | 37 | 37 个登记输入；旧队列 6/21 通过，15 个部分完成，另 16 个待适配；后续单项修复未整组验收。 |
| GO / GOA | 5 | 5 个登记输入；部分恢复输入通过，另有压缩损坏及其他表示待适配，目录未整组发布。 |
| BioMatrix / MegaScience 等 11 来源混合批次 | 1 | 30 个原始成员的混合批次；旧回执仍有 12 个 HOLD，含 SPICE 分段元数据、PLINDER HOLDOUT 等。 |
| SPICE 补充目录 | 16 | 16 个登记输入待适配；HDF5 分段重组与记录导出尚未闭合。 |
| Reactome | 3 | 3 个归档未闭合；SBML/BioPAX/数据库表示需要相应记录适配。 |
| STITCH | 8 | 8 个输入中旧版 4 个通过、化学别名 2 个恢复通过；蛋白—化合物大表在 NAS2 重建，尚无整组 PASS。 |
| W1 非蛋白来源（聚合组） | 166 | 166 个登记输入，旧队列只含 146 个；新增 60 个单元已发布，仍有 1,981 个嵌套 BioAssay ZIP、ChEMBL、SPICE 等未闭合。 |
| ZINC20 3D | 10,252 | 旧队列 10,250/10,252 输入通过；1 个输入缺失，1 个部分批次含 2 个空来源待判定。 |

## 已退出的 2 组

AlphaFold 47 蛋白组、AlphaFold 原始归档分片已按用户要求退出。两组对应 NAS2/NAS3/NAS5 的四处工作目录删除回执均为 `DELETED`，当前统一目录索引已撤下；[退役回执目录](/nas/nas8/users/wzc/audits/l1-alphafold-retirement-20261103)保留具体范围。FoldComp、AlphaFold Swiss-Prot 与 AFDB50 不属于这两项退出范围。

## 55 组之外及聚合组内的来源

原 55 组不是全服务器来源全集。以下条目在来源登记中存在，却未作为独立组进入该转换库存；本轮单列，不能漏报，也不直接增加上述分母。根目录存在性已核对，载荷状态沿用各自历史验收，不冒充本轮全量复验。

| 来源 | 当前已知范围 | 本次 L1 结论 |
|---|---|---|
| [FoldComp AFDB-v4 D21M](../raw-20261115/datasets/foldcomp-afdb-v4-d21m.md) | 根目录存在；历史限定范围 340 个 Parquet、17,016,219 个 FCMP 载荷已全量解码及复读 | 已有记录级 Parquet 成果应继承；未在本轮统一 L1 目录建立独立组，契约/索引接入待对账。214,683,829 行 lookup 不代表已安装同量结构。 |
| [AlphaFold Swiss-Prot CIF v4](../raw-20261115/datasets/alphafold-swiss-prot-cif-v4.md) | 受保护来源根存在；历史 542,378 CIF 解析通过 | 历史解析成果保留，本轮独立 L1 发布范围尚未对账。 |
| [AFDB50 v3 聚类映射](../raw-20261115/datasets/afdb50-v3-cluster-mapping.md) | 受保护来源根存在；3 张 gzip 表的历史原生 G1 通过 | 需要核对后续 Parquet 与统一 L1 契约；不能将原生 G1 直接报作本轮完成。 |
| [AlphaFold 恢复原包](../raw-20261115/datasets/alphafold-restored-archives.md) | 三处历史登记根本轮仍缺失 | 历史恢复视图，路径和范围待对账；不作为新增独立上游来源。 |
| [JASPAR 2026 CORE](../raw-20261115/datasets/jaspar-2026-core.md) | 来源根存在，属于 NAS4 核酸聚合范围 | 不另增一组；不能由其局部验收推出 NAS4 整组完成。 |

W1 聚合组包含 ChEBI、COCONUT、SPICE、MassBank、GNPS、AqSolDB、MoleculeNet、ChEMBL、PubChem BioAssay、ORD、Rhea；NAS4 包含 JASPAR、Rfam、Ensembl、RNAcentral、SILVA 及其他核酸来源。它们的部分适配成功保留，但本次以聚合组为固定进度单位。下一次若改为独立来源计数，必须先发布完整的分组映射和新分母，不能与本表百分比直接比较。

当前优先收尾 PubChem CID、ZINC20 2D 的目录发布，以及 STITCH 大表；随后按上表逐组处理来源缺失和专项格式。完成数以后从同一份全库存盘点导出，保留旧成果继承依据。
