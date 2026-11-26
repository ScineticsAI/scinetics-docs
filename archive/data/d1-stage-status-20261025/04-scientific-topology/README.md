# 04 · 科学数据拓扑

2026-11-02：当前职责以[四层数据基建](../../../../data_lake/design/layers.md)为准。本目录保留旧阶段编号与历史证据；旧 READY 不自动转为新层级验收通过。

本阶段连接来源记录、实体、表示、参与角色、关系、观测与证据，区分已确认、候选、歧义和冲突，不把同名或共现直接当作科学关系。

这些词的白话定义和一条可回源的真实案例见[管线术语说明](../../../../data_lake/design/glossary.md)；特别注意“原文证据”与“验收回执”证明的是不同事情。

## 当前结论与验收边界

截至 2026-10-26 UTC，冻结候选的**来源内拓扑及技术回源链路有条件通过**；跨源 accession 候选边、ORD 原始量值和 Rhea RDF 系数已作为独立扩展物化并通过技术审计。随后已继续扩展多个来源，最新覆盖范围见下节；完整科学语义和全部登记来源的拓扑仍未完成。不能把候选边提升为已确认的 `same_as`、化学计量、实验结论或 SFT 答案。[冻结的 12 小时规则构建和后续修复](../../../experiments/records/20261024-d1-rule-topology.md)是第一批结果，不代表 raw 登记的全部来源。

**实体级资料卡仍为 HOLD。**以阿司匹林为例，本地 PubChem 2D 的 CID 2244 结构记录已有原件定位和结构解析。2026-10-26 回读原始 SDF 记录并核对记录 SHA 后，确认它**直接包含**分子式 `C9H8O4`、分子量 `180.16`、InChIKey `BSYNRYMUTXBXSQ-UHFFFAOYSA-N` 和 IUPAC 名称等原生属性；结构计算值已与原值对账。此前只经结构侧表计算、未读取这些 SDF 属性的判断现已修正。ChEMBL 37 的 `CHEMBL25` 另有来源内 COX-1/2 实验观测、机制和适应症原表，但 `CID 2244 ↔ CHEMBL25` 仍只有结构键候选匹配，未验收跨源同一性。因此，来源内 `READY_SOURCE_LOCAL` 仍不能被读成“可直接生成完整分子与药理描述”。[PubChem 2D 结构侧表](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_resource_expansion/pubchem-graphs/Compound_000000001_000500000/receipt.json)、[ChEMBL 查询定义](/nas/nas8/users/wzc/audits/d1-topology-expansion-20261025/query.sql)和[实体查询自测回执](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/selfcheck.json)限定了上述证据范围。

**2026-10-26 固定样本试版：**已对 CID 2244 与 UniProt O26147 做两张按字段回源的[可运行查询卡](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/README.md)。原卡取回 ChEMBL `compound_properties` 的分子式、分子量原值及两个指定 COX 实验观测，也核 Swiss-Prot 与 BioLiP 的原记录 SHA、accession 和完整序列。随后通用试版补上了原卡遗漏的 PubChem SDF 原生 IUPAC、分子式、分子量、InChIKey，并找到 ChEBI 候选记录中已标型的 CAS 字段。CAS 对 CID 2244 的跨源归属、不可逆机制、临床用途及 BioLiP 坐标作用仍未独立验证；跨来源边保持候选。两卡均为 `HOLD_SFT_ENTITY_DESCRIPTION`，这项试验不改变全来源或训练准入状态。

**后续通用查询试版：**[lookup.py](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/lookup.py)可接收本地已安装的任意正整数 PubChem CID 或 Swiss-Prot accession。CID 查询回读 SDF 的 IUPAC、分子式、分子量、InChIKey 等原生字段并与规则计算值核对，也读取 CID-IUPAC/Title/SMILES、来源同义词和 ChEMBL 结构键候选；蛋白查询回读 Swiss-Prot 名称、序列、功能注释，以及有限数量的 BioLiP、ChEMBL 组件和已安装 AlphaFold 文件名候选。蛋白名称入口也接入[575,748 条已审 Swiss-Prot 原件的精确名称索引](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/swiss-name-index-receipt.json)，名称只用于寻找候选 accession。字段逐项标明来源实体与跨源转写状态，候选关系不能直接写成所查实体的已确认事实。[16 条真实查询、5 条非法输入及 8 条名称解析自测](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/selfcheck.json)通过；6 种异常的[故障注入](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/fault-injection.json)均保持 HOLD 且无跨源边；41,676 条图解析 review 行经[原件 CID 索引](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/pubchem-review-index-receipt.json)恢复按 CID 查询，但结构仍 HOLD；[1,024 条 SDF/图属性抽样](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/structure-spotcheck.json)发现 10 条 InChIKey 表示冲突，均禁止生成跨库结构边。这些仍是限定范围及抽样检查，不是全来源或 SFT 准入。

本次鲁棒性试查还将 Swiss-Prot 原记录中实际出现的全部 `FT` 特征和 `DR` 交叉引用按类型返回，并保留总数、行号与截断标记。BioLiP 的全侧表分类计数和逐件原件复核分开：P01308 有 497 条编号引用、0 条同记录全序列相符；P69905 有 890 条编号引用、3 条同记录全序列相符，限量输出优先复核这 3 条。阿司匹林到人源 COX-1/COX-2 的两条候选路径已有[逐段审计回执](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/aspirin-path-audit.json)，但药理关系仍不能从这些候选边直接确认。

蛋白预测结构需分别查[47 蛋白组 CIF/PDB 配对](/nas/nas8/users/wzc/audits/d1-topology-protein-structure-20261025/afdb47/receipt.json)、[原始 tar 成员目录](/nas/nas8/users/wzc/audits/d1-topology-hold-reactome-afdb-20261025/afdb-full-members-v1/topology.sqlite)及[Swiss-Prot CIF v4 的 542,378 个已下载模型桥](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/af-swiss-bridge-index-receipt.json)，不能以一套无命中推断本地完全没有模型。通用查询现逐件验 CIF 文件或原始 tar 成员的 SHA 与完整序列：P23219 在前一套视图中完整匹配；P0DJ31 在后一套视图中第 32 位有 K/E 差异，保持 HOLD，不生成蛋白→模型边。

Swiss-Prot CIF v4 查询只在桥接来源标记 `exact`、现场 CIF 序列与 Swiss-Prot 全长一致且 accession 候选唯一时返回预测模型候选边。[57 条来源实查](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/af-swiss-query-audit.json)覆盖 exact、mismatch、两类片段匹配与 17 个歧义模型。查询还按现场验过的 CIF SHA 标出跨视图重复字节；P23219 的 Swiss-Prot CIF 与 AFDB 47 文件相同，P0DJ31 的 Swiss-Prot CIF 与原 tar 成员解压内容相同，不能重复计数。预测质量和跨来源科学身份仍为 HOLD。

**PubChem 查询侧表的补充边界：**原始 SDF 的 359/359 文件、124,664,206 条记录已有独立来源审计；本次实体查询用的细粒度结构图侧表只有 352 个区间有完成回执，另 7 个停在 `BUILDING`，已写入 1,660,000 条部分记录。[区间核对与 7 个尾部 CID 实查](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/graph-interval-audit.json)确认，这 7 个区间保持 `HOLD_GRAPH_INTERVAL_INCOMPLETE`、零跨库边。为避免尾部 CID 查不到，[原 SDF 精确 CID 索引](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/pubchem-partial-native-cid-receipt.json)已将 7 个已审原件中的 3,133,582 条记录全部定位到字节范围并核整文件 SHA；逐条查询仍回读原件 SHA，可返回原生属性，但不把未完成的图侧表当作可跨库连边的结构证据。这个缺口属于实体查询用的衍生侧表，不改变 359 个原始 SDF 文件已审的结论。

阿司匹林卡还经[已审 ChEBI/PubChem 候选桥](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/chebi-candidate-index-receipt.json)指向 `CHEBI:15365`；ChEBI [原生 database_accession 表](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/chebi-native-index-receipt.json)将 `50-78-2` 明确标为该 ChEBI 记录的 CAS 字段。它比 PubChem 同义词中的 CAS 格式字符串有更清楚的字段类型，但因 CID↔ChEBI 身份仍是候选，不能无条件转写成 CID 2244 的已确认属性。水 CID 962 的三个 ChEBI 来源引用中只有一条符合当前连边规则，另外两条保持 HOLD。

[65 个 Ready 来源逐源证据复核与 11 类实体查询抽样](../../../experiments/records/20261026-d1-ready-topology-sampling.md)显示：65 项都有明确 HOLD 边界；实际样本中既有原值未投影，也有来源内字段完整但科学语义仍待验的情况。这个检查不能把未抽原件的来源判为“字段缺失”，因此实体级资料卡继续 HOLD。

下方冻结表中的 `READY_SCOPE` 只表示**当时冻结输入**的来源记录、产物完整性和回源检查通过。全来源清单改用 `READY_SOURCE_LOCAL`（列明子范围的来源内侧表独立审计通过）、`PARTIAL_SOURCE_LOCAL`（已安装范围可查但来源或证据清单仍有缺口）、`PARTIAL_LINK_ONLY`（只有精确标识符候选桥，来源内图未闭合）、`HOLD_BUILD`（已有部分 G1 证据但尚无本层已审侧表）和 `HOLD_G1`（原生记录级校验尚未闭合）。所有 `READY` 都不表示科学语义或第 05 层训练准入通过。

## 扩展构建：登记来源全表

[逐来源状态表](../../data-lake-20261115/02-scientific-evidence/20261025-topology-status.csv)以第 03 层登记的 **67 个独立 A/B 公开来源**为分母，另外追踪 4 个内部派生或同源视图。当前 **65 个**来源具有独立审计的**来源内子范围**，2 个只有部分来源视图或已安装范围；所有 67 个至少有一项可回源的第 04 层侧表，没有完全空白的 `HOLD_BUILD` 或 `HOLD_G1`。`READY_SOURCE_LOCAL` 的 65 个不一定覆盖来源的所有上游交付，例如 AlphaFold Swiss-Prot CIF 只覆盖已下载的 542,378 个模型，FoldComp 只覆盖已安装的 17,016,219 个 FCMP 载荷，Reactome 只覆盖已审 BioPAX/SBML 视图和旧归档原生核心图，GO 仅覆盖两份 OBO 视图及一份 OWL 的已审类/显式子类范围，bioRxiv 官方 API 只覆盖本次固定时间范围内的响应快照。表内逐行写明已建范围、HOLD 原因和证据；不把两个来源视图或多条关系边相加当作独立数据集。

**65/67 是第 04 层状态，不是四层端到端通过率。** 第 01 层仍有 2 个 A/B 来源 HOLD；第 02 层 45 个来源直接读取原件、22 个来源的列明工作视图 READY，当前没有未闭合的已登记副本映射（Reactome 仅核心图）。第 03 层有 65 个限定原生视图 READY、2 个 PARTIAL。每个来源在[四层矩阵](/nas/nas8/users/wzc/audits/d1-stage4-existing-scope-20261025/four-layer-matrix.csv)分别展示这些状态；第 02 层的新副本或重建视图仍须重新固定原件、目标和完整内容对账。

若要求同一来源**四层登记状态均通过**（第 02 层允许 `DIRECT_INPUT`），则有 **64/67 个**列明范围达到 `READY_LISTED_SCOPE`；余 3 项按最早未通过层分别为第 01 层 2 项、第 03 层 1 项。[3 项逐源 HOLD 原因与退出条件](/nas/nas8/users/wzc/audits/d1-stage4-existing-scope-20261025/four-layer-hold-reasons.csv)从各阶段状态表对齐，并附第 04 层已建范围；[逐行核对回执](/nas/nas8/users/wzc/audits/d1-stage4-existing-scope-20261025/hold-reasons-audit.json)为 PASS。本轮将 ZINC20 3D 的 49,799 件原件→当前完整 SDF 工作视图全字节闭合：历史 46,993 个配对项与后补 2,806 项分别审计，三个 partial sidecar 排除；[第二独立终审](/nas/nas8/users/wzc/audits/d1-l2-zinc20-3d-20261025/independent-acceptance.json)通过，仅将第 02 层限定范围提升 `READY_VIEW`。此前 PubChem 2D 359 件原件→当前 SDF 工作视图全字节闭合并通过[独立验收](/nas/nas8/users/wzc/audits/d1-l2-pubchem2d-20261025/acceptance.json)。本轮新增 FoldComp 已安装 340 分片/17,016,219 载荷的第 03 层限定验收，以及 Reactome 旧图 2,958,129 节点/11,535,888 关系与官方图逐行零差异的第 03/04 层限定验收；此前新增 PubChem 3D September 7,127 件原包→6,843 件等值旧视图加 284 件修复视图，重新解析后构成 101,868,033 条记录的统一来源内拓扑；TrEMBL 11 件 gzip→11 件 DAT、AlphaFold 47 件 tar→1,107,224 个 CIF/PDB、PubChem CID 六件原包→六张工作表以及 PPIRef 三 ZIP→2,359,337 个成员也已闭合。这个严格链路口径只覆盖各行写明的局部输入和原生视图，不代表整来源交付、跨源科学关系或 SFT 准入。[四层验收回执](/nas/nas8/users/wzc/audits/d1-stage4-existing-scope-20261025/acceptance.json)保留两种分母，避免把第 04 层 65 项误读成端到端 65 项。

[此前 11 项第 02 层 HOLD 逐源复核](/nas/nas8/users/wzc/audits/d1-l2-remaining-triage-20261025/README.md)显示，有些当前 G1 确实直接读原件，但登记范围还包含未映射的展开、缓存或兼容视图；因此没有把这些整来源状态提升为 READY。

FoldComp 的第 03 层已按[限定范围终审](/nas/nas8/users/wzc/audits/d1-foldcomp-l3-scope-20261025/scope-recommendation-v2.json)改为 `READY_SCOPE`：17,016,219 个已安装载荷全量解码并联查 214,683,829 行 index/lookup，340 个分片各抽一处官网原生数据库字节比对。发布方约 1.101 TB 原生数据库主体仍未落盘或全量验字节，所以这不是完整上游 214,683,829 条结构的验收。Reactome 第 02 层只对旧归档核心图和已审 BioPAX/SBML 视图 `READY_VIEW`；[旧归档原生图全量重放终审](/nas/nas8/users/wzc/audits/d1-l2-reactome-20261025/native-l3-l4-final-receipt.json)使第 03/04 层在同一限定范围 READY，旧归档辅助文件、事务历史和跨表示科学身份另验。

[统一查询 SQL](/nas/nas8/users/wzc/audits/d1-topology-expansion-20261025/query.sql)在同一 DuckDB 会话注册冻结修复表和新增侧表；[扩展目录](/nas/nas8/users/wzc/audits/d1-topology-expansion-20261025/catalog.json)绑定逐组审计、查询与状态表哈希。[四层一致性回执](/nas/nas8/users/wzc/audits/d1-stage4-existing-scope-20261025/acceptance.json)核对 71 行来源卡、154 个查询视图与 211 项组件绑定，当前为技术 PASS。该入口只统一**发现和查询**，不同边仍保留各自的来源声明、计算键候选或显式 ID 候选语义。AFDB50 v3 的 2.147 亿成员边懒读原 gzip，全量查询会再次解压。

| 新增来源内侧表 | 已审范围 | 主要 HOLD |
|---|---|---|
| UniRef50 | 38,840,027 条代表记录与代表引用边 | 完整成员表及跨源身份。 |
| UniProt TrEMBL | 11/11 个 DAT、149,430,635 条记录及 79,743 个输出 part 独立逐记录回源 | 蛋白注释、canonical 身份与跨源科学等价。 |
| FoldComp AFDB-v4 D21M | 340/340 个已安装 Parquet 分片、17,016,219 个 FCMP 载荷全量规则解码；逐模型序列、残基/原子数、坐标范围与 b-factor 摘要经独立逐行复读 | 发布方原生数据库字节、其余上游 lookup 行、跨源 AFDB/UniProt 身份；全部原子坐标按原件按需展开，尚未全量物化。 |
| AFDB50 作者 v3 映射 | 214,684,311 条成员边；2,302,908 条概览行 | v3 聚类到本地 v4 结构的版本/存在性。 |
| Proteina 官方索引 | 20,874,485 条成员边 | `d_FS` 的 484,225 个非主索引 ID、结构存在性和划分泄漏。 |
| JASPAR 2026 CORE；FANTOM5 hg19 | 912,846 条来源视图记录；269,789 条候选边 | TF 结合、靶基因及 hg19↔GRCh38 坐标。 |
| Rfam 15.1；SILVA 138.1 | 10,070,931 条 region、605,794 条序列及原生边 | 生物身份、位点和分类解释。 |
| EPDnew human；DeepSTARR | 29,598 条 promoter、484,052 条序列/activity 配对 | EPD 1 条染色体冲突与许可、活性测量语义。 |
| ChEMBL 37 | 4,891,586 个分子/assay 节点；24,527,044 条 activity | 缺数值、重复/有效性标记及实验解释。 |
| MoleculeNet DeepChem | 763,520 条任务行、763,466 条结构键候选 | 54 条结构异常、标签与单位解释。 |
| MolTextNet；PubChem 描述 | 2,904,786 条来源记录；5,784,852 条 ID/结构键/CID 边 | 14 条结构 reject、live API 快照版本与文本事实。 |
| GO ontology | 两份同源 OBO 各 48,340 个术语、73,634 / 71,496 条显式边；一份 OWL 的 51,986 个 GO 类及 73,634 条显式子类边另有可查询侧表、原件定位和独立审计 | 三个视图属于同一 GO 发布，不叠算来源；OWL 其他 axiom/property、跨视图科学身份、祖先闭包及 GOA。 |
| USPTO RXN Interleaved | 1,588,709 条反应；13,027,827 条原生 ID/SMILES 槽边 | 槽的反应角色与化学语义。 |
| GNPS libraries | ALL/LIBRARY 两视图共 2,106,600 条谱；503,849 条 ChEBI 键候选 | 同源视图重叠、154 条 review 与谱图质量。 |
| COCONUT 2026-10 | 三导出视图；SQL dump 的 15/15 张表、10,224,078 行；2,214,894 条 SQL→导出候选及来源声明的引用边 | 82 条 citation→molecule 缺目标、3 条 Report 目标表缺失、291 个 citation 字段非 UTF-8；276,231 条跨视图计算键差异。 |
| Open-AlphaSeq | 1,705,908 条报告实验行、3,411,816 条行内参与角色 | 786,408 个空序列角色、亲和力单位与实验质量。 |
| AlphaFold 47 蛋白组 | 553,612 个预测模型、1,107,224 条 CIF/PDB 表示边 | 模型质量、双格式残基等价与跨源身份。 |
| AlphaFold 原始归档 | 已安装 1,520/1,520 个 tar、699,158 个 CIF 模型、203,924,083 条残基和 1,579,148,220 个原子全量独立复读通过；699,158 个 confidence JSON、203,924,083 个分数与 CIF 逐值对齐；699,158 个 PAE 矩阵、88,537,412,421 个数值全量规则校验 | 上游 AFDB 完整性、accession 身份、预测质量、恢复视图对账；16,811 个 PAE 声明最大值与观测最大值差 0.25 的字段语义。 |
| RNAcentral 27.0 active | 已安装 active FASTA 46,210,324 条原件全量独立复读；46,209,998 条 `READY_LITERAL` 可查询原生 ID 与原样序列边，326 条 review 留原字节、行号和 SHA | 326 条非标准序列字符仍隔离；其他上游视图未安装，跨来源相同序列不等于同一转录本。 |
| PCQM4Mv2 | 3,378,550 条可解析 SDF 记录、56 条异常；13,611 条跨源字符串候选 | 目标属性语义与化学身份。 |
| ENCODE SCREEN V4 GRCh38 | 2,348,854 条 cCRE；2,276,491 条 Ensembl 空间相交候选 | 相交不代表靶基因或调控。 |
| RNAGenesis 三份 GSM | 326,033 / 100,017 / 106,530 条来源行；6,050 组跨 GSM 原样 UTR 候选 | GSM3130443 的 46,988 次重复原索引、测量量纲和样本身份。 |
| jglaser/binding_affinity | 1,836,729 条报告观测、3,673,458 条行内参与角色 | 亲和力单位、误差、实验质量与跨源身份。 |
| PPIRef | 2,359,337 条来源路径，含 26,644 条 review 与 237,144 条 noppi | 文件名链对不是已确认的相互作用/界面。 |
| PubChem 月度 SDF | 242 个文件、159,145 条可解析记录、119 条解析异常 | CID 跨月度/2D/3D 版本身份。 |
| FineWeb-Edu sample-10BT；FineFineWeb | 9,672,101 / 521,777,947 条懒查询文档 occurrence | 原生 ID 重复、去重、文本科学事实和训练准入。 |
| PubMed；peS2o v3 | 45,381,416 / 45,200,821 条懒查询来源记录及原生 ID 边 | PubMed 发布范围对账、更新/删除语义、S2ORC 外部 ID。 |
| bioRxiv / Europe PMC | 349,072 条已落地记录、698,143 条原生 ID/DOI 边 | 预印本与正式出版版本身份。 |
| ZINC20 2D；3D | 本地 8,550 / 49,799 文件，G1 行 3,860,620,052 / 810,395,542；按原件位置懒查询 | 仅冻结本地范围、结构异常、2D–3D 分子身份。 |
| STITCH v5.0 | 四张原生表；7,019,540,872 条来源声明的蛋白—化合物链接，另有化合物/别名/InChIKey 行 | 版本容量对账、实体身份及物理结合语义。 |
| BioGRID MITAB 5.0.262 | 2,950,299 条原生事件及来源声明的相互作用候选 | 参与方身份、证据和科学关系解释。 |
| IntAct MITAB | raw/clustered 四个成员视图共 2,962,608 表示行；530 条原生字段 HOLD | 视图重叠、参与方身份与实验语义。 |
| PubChem BioAssay CSV | 2,015 个 ZIP、1,981,698 个成员、274,394,103 条观测全部独立复核 | 548,119 条语义 review；CID/SID/AID 候选不是已核化学身份。 |
| PubChem 3D 单构象 | September 冻结 7,127 个 gzip 分片分别绑定 6,843 件原安装等值视图和 284 件修复视图；新 G1/来源内拓扑 101,868,033 条（101,865,197 accepted、2,836 review），可按 CID/来源行延迟回源核 SHA。[独立验收](/nas/nas8/users/wzc/audits/d1-topology-pubchem3d-sep284-20261025/release-overlay-independent-audit.json) | 旧 October 284 件历史索引 101,868,439 行保留但不进入 September 入口；36 个推算文件名不在登记清单，2D–3D 身份与训练准入待验。 |
| PubChem 全量 2D SDF | 359/359 个本地 SDF 文件、124,664,206 条记录和 124,851 个字节检查点 | 42,525 条记录需结构复核；2D/3D/CID 跨快照化学身份。 |
| PubChem CID 辅助表 | 已安装 current 五表 + retained CID-PMID 一表共 667,549,382 行；117,915,648 条本地过滤 synonym 字面边、51,878,601 条保留版原生 CID→PMID 技术边；SMILES 42,502 条 review 留原文 | 过滤捕获外的上游 synonym、CID-PMID 第三字段、跨快照 CID/化学身份及 review 的规范结构键。 |
| PubChemQC JCIM2017 B3LYP | 1,432 个原包成员；PG 主表 3,982,415 条记录选定原生字段，3,982,414 条正 CID 节点通过双重逐行审计 | CID 0 一条隔离；完整 JSONB 坐标、能量、单位和量化化学语义。 |
| Reactome v97 BioPAX；SBML；核心图 | 15 个 OWL 成员的 181,359 个限定事件及全部 469,449 条来源声明角色边；23,604 个 SBML XML、1,829,505 条参与边；旧 tgz 原生重放的 2,958,129 节点/11,535,888 关系与官方图逐行零差异，保留原生 ID、属性和端点 | 2,230 条物理角色边的目标及 58,776 个事件无唯一稳定 ID；旧 tgz 辅助/事务文件、其他 BioPAX 类型、跨表示身份。 |
| Azimuth git 84eb013 | 29,699 条 Excel/CSV 原生数据行；18,064 条显式 ENST 候选 | 959 条小鼠及 56 条其他 Excel 行隔离、靶向效应。 |
| BioLiP3 | 989,058 条注释；1,978,116 条 archive member-key 边 | 坐标链、配体 serial/CCD 与结合科学语义。 |
| CrossDocked2020 v1.3 | 42 个 `.types` 文件的 656,885,046 条路径引用与 22,590,982 个唯一 GNINA 坐标原件双向对账；另有 26,316,070 个未引用 GNINA 全量解析；物理目录 3,173,657 个 SDF 全量语法解析；52,126,979 个展开文件的路径/大小/SHA 与原解包账本双向闭合 | 本地两件原包到展开视图的全量内容映射已通过；发布方原包逐字节身份属第 01 层 HOLD，PDB/GNINA 原子等价、SDF/GNINA 分子身份及 docking 分数、实验语义仍待验。 |
| Change-seq；ENA DeepSTARR | 490 / 2 个双端 run 的文件来源关系 | 脱靶位点与跨来源样本同一性。 |
| bioRxiv official API abstracts partial | 155/155 个计划月窗的 verified-v2 快照：16,095 页、480,700 次原始记录出现、480,603 个 DOI+版本候选键；逐页 SHA 和记录位置可回源 | 92 组 DOI+版本重复含 97 次额外出现，保留 review；动态 API 响应时间不一，发布方完整性、预印本/期刊身份及文本事实 HOLD。早期无后缀 155 窗检查点有 74 项 builder 错误，已排除。 |

`PARTIAL_SOURCE_LOCAL` 的 2 项只对表中子范围可回源；HOLD 指尚未取得完整的原生范围或关系验收，不删除这些记录，也不把它们当作确定科学边。

| 来源 | 当前可查范围 | 主要 HOLD |
|---|---|---|
| Expression Atlas human | 18,350 个完整文件、442,376,123 条原生 ID | 四个 H5AD 原件全文件 SHA 与冻结 G0/G1 一致，但 HDF5 内部 EOF 大于物理文件长度；定向搜索无可验证的同版完整副本。官方 FTP 当前四文件均只返回 1,090,293,440 字节，低于各自内部 EOF；重下当前官方文件不能闭合缺口，四文件及矩阵语义继续 HOLD。 |
| Reactome pathways | BioPAX 已审 181,359 个限定事件、469,449 条角色边；SBML 已审 23,604 个 XML、1,829,505 条参与边；旧 GraphDB tgz 71 文件已核 SHA，2,958,129 个节点和 11,535,888 条关系直接原生重放，与独立官方 OCI dump 全量逐行零差异 | `Taxon.taxId=12637` 在两个原节点重复，不能作唯一键；旧 tgz 的 52 个辅助文件及两件 checkpoint/transaction 文件未证与 OCI 全归档等价。其他 BioPAX 类型、跨表示身份与科学语义待验。 |
| PMC OA XML TXT partial | 51,156 个 done 版本、153,468 个 JSON/XML/TXT 文件经路径、大小和 SHA 核验 | 9,262,561 个 pending 版本尚无本地原件；现有策略关闭自动续采，NAS6 空间低于抓取器的 1 TiB 保留线。文本事实及版本身份待验。 |

逐来源证据在[状态表](../../data-lake-20261115/02-scientific-evidence/20261025-topology-status.csv)；关键范围另见[PubChem 3D September 统一入口](/nas/nas8/users/wzc/audits/d1-topology-pubchem3d-sep284-20261025/release-overlay-independent-audit.json)、[CID 三表](/nas/nas8/users/wzc/audits/d1-topology-pubchem-cid-three-20261025/status.md)、[2D 全源](/nas/nas8/users/wzc/audits/d1-topology-pubchem2d-seven-20261025/full-audit.json)、[PubChemQC 全表](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261025_d1_pubchemqc_pg_full_v1/finalizer.json)、[COCONUT SQL 15 表](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261025_d1_topology_coconut_sql10_v1/summary.json)、[FoldComp 已安装原件解码全审](/nas/nas8/users/wzc/audits/d1-topology-foldcomp-native-20261025/independent-full-audit.json)、[AlphaFold 成员](/nas/nas8/users/wzc/audits/d1-topology-hold-reactome-afdb-20261025/afdb-full-members-v1/independent-audit.json)和[Reactome BioPAX/SBML](/nas/nas8/users/wzc/audits/d1-topology-reactome-combined-20261025/combined-audit-v2.json)。

Reactome 和 AlphaFold 的早期[小范围试建](/nas/nas8/users/wzc/audits/d1-topology-hold-reactome-afdb-20261025/README.md)已有更大范围的独立审计侧表替代。AlphaFold 已安装 CIF 坐标的[全量原件复读](/nas/nas8/users/wzc/audits/d1-topology-afdb-original-coordinates-20261025/independent-full-finalizer.json)、[confidence 对齐](/nas/nas8/users/wzc/audits/d1-topology-afdb-original-coordinates-20261025/confidence-finalizer.json)和[PAE 矩阵全审](/nas/nas8/users/wzc/audits/d1-topology-afdb-original-coordinates-20261025/pae-full-finalizer.json)通过，限定范围为 `READY_SOURCE_LOCAL`；Reactome 的旧归档核心图经全量原生重放与官方视图逐行零差异，限定 `READY_SOURCE_LOCAL`。未覆盖的科学关系继续 HOLD。

PAE 在全量扫描前的[有界原件审计](/nas/nas8/users/wzc/audits/d1-topology-afdb-original-coordinates-20261025/pae-bounded-audit.json)检查 190 个矩阵；随后 699,158 个矩阵的 N×N 形状、值域和原件哈希均完成全审，并用[独立样本](/nas/nas8/users/wzc/audits/d1-topology-afdb-original-coordinates-20261025/pae-independent-summary-audit.json)与模型级摘要对账。PAE 数值未展开成全部残基对边，16,811 个声明最大值与观测值相差 0.25 的原始现象单列保留。

CrossDocked 的[候选坐标全量回执](/nas/nas8/users/wzc/audits/d1-topology-crossdocked-coordinates-20261025/full_audit.json)、[未引用 GNINA 全量回执](/nas/nas8/users/wzc/audits/d1-topology-crossdocked-unreferenced-20261025/full_native_audit.json)、[全物理 SDF 回执](/nas/nas8/users/wzc/audits/d1-topology-crossdocked-unreferenced-20261025/all_physical_sdf_audit.json)和[角色化伴随候选回执](/nas/nas8/users/wzc/audits/d1-topology-crossdocked-unreferenced-20261025/extra_gnina_companion_index_audit.json)把 `.types` 引用、额外物理文件和同名候选文件分开验收。候选坐标中有 15,829 个路径的载荷 SHA 与别的路径相同；这是字节重复计数，不合并分子或结构。[本地两件原包至展开文件全量回执](/nas/nas8/users/wzc/audits/d1-crossdocked-archive-l2-20261025/full_archive_l2_audit.json)核对 52,126,979 个坐标成员和 42 个 `.types` 成员的 TAR header、内容、解包账本和独立读取输出，差集为零；这不证明发布方原包内容哈希。物理目录共 52,126,979 个文件；GNINA 的 22,590,982 个候选和 26,316,070 个未引用文件，以及 SDF 的 2,533,288 个候选和 640,369 个候选外文件，分别全量解析且分母守恒。未引用 GNINA 的伴随文件名候选中 26,315,785 个指向 SDF、285 个指向受体 PDB；这些边仍只是文件名与内容可读性证据。

文献侧另有 7 组、合计 15,035,373 条**跨源候选证据行**，涉及 PMC/CommonPile、PubMed、peS2o、bioRxiv/Europe PMC、PMC OA 和 bioRxiv API。上述来源的本地记录侧表后来已补；精确 ID 桥仍保持 candidate。同一文章的版本、更新和重复标识符均保留，证据行数不是唯一论文数。详情见[文献侧验收](/nas/nas8/users/wzc/audits/d1-literature-topology-20261025/status.md)。

另补 68,732 条[COCONUT citation DOI→PubMed article DOI 精确字符串候选](/nas/nas8/users/wzc/audits/d1-topology-coconut-pubmed-doi-20261025/independent-audit.json)，68,630 个 COCONUT citation 行匹配到 51,250 个 PubMed 来源记录。双向全量多重集复算差异为 0。该桥只说明 DOI 键相同，仍需核论文版本、引用事实及分子与论文的科学关系。

## 冻结候选逐来源状态

下表按 2026-10-24 跨组验收和 2026-10-25 修复回执整理；分母是**拓扑输入视图行数**，派生关系视图与原始记录分开列示，不能相加当独立来源量。状态只表示本轮拓扑范围，不代表第 01、03 或 05 层通过。

| 来源/视图 | 本轮纳入与解析 | 本层状态与可用边界 | 仍 HOLD 的内容 |
|---|---|---|---|
| PMC / Common Pile | 4,068,867 / 4,068,867 | READY_SCOPE：文本来源记录 | 文本事实语义、跨文献身份与 SFT 答案。 |
| UniProt Swiss-Prot | 575,748 / 575,748 | READY_SCOPE：蛋白来源记录和原生表示 | 完整跨来源生物身份。 |
| Ensembl 116 | 11,918,540 / 11,918,535；5 review | READY_SCOPE：已解析记录；5 条头部元数据隔离 | review 行及未核的调控/家族语义。 |
| ChEBI SDF / PG 关系视图 | 199,794 / 199,794；414,215 / 414,215 | READY_SCOPE：源内表示和 PG 派生关系 | PG→SDF 精确编号边仅为 candidate，科学身份另验。 |
| SPICE | 113,986 / 113,864；122 review | READY_SCOPE：已解析构象记录 | 122 条 review、部分原 HDF5 object 字段值回查。 |
| MassBank MSP | 278,012 / 278,012 | READY_SCOPE：谱图源内记录 | 跨库谱图—分子身份。 |
| Rhea 原生 / RDF 参与路径 | 36,552 / 36,552；90,303 / 90,303 | READY_SCOPE：原生反应和 RDF 来源路径；RDF 系数扩展通过原文回读 | 7,648 条路径无 ChEBI URI；原生 SMILES 计量及反应配平未验。 |
| AqSolDB | 9,982 / 9,982 | READY_SCOPE：来源观测字段 | 跨库化学态和实验语义。 |
| wwPDB mmCIF | 259,351 / 259,351 | READY_SCOPE：实验结构来源记录 | 结构质量与跨源生物身份仍按具体任务验。 |
| ORD | 2,428,291 / 2,428,289；2 review | READY_SCOPE：已解析反应和原始量值扩展 | 量值单位归一、科学正确性及化学计量；旧 `stoichiometry=1` 只是参与出现。 |
| BindingDB | 3,237,052 / 3,226,651；10,401 review | READY_SCOPE：规则通过的观测候选 | review 行、配体/靶标身份及实验质量。 |
| AlphaFold 部分集合 | 542,378 / 542,378 | READY_SCOPE：已下载的预测结构记录 | 其余上游范围、预测模型质量、结构与序列科学等价。 |

跨源扩展当前有 **1,113,219 条可查询候选边**，均保留 candidate 状态；17 条 AlphaFold 次级 accession claim 有歧义、118 条无匹配。ORD 扩展记录 **11,289,487 条报告量值**，原单位保留，未做单位归一。以上是规则回执及独立审计的技术结果，不是确认关系数或训练样本数。[详细分母、回执和修复监控](../../../experiments/records/20261024-d1-rule-topology.md#2026-10-25-规则修复与半小时监控)保留在实验正本。 [统一候选边双端回源复核](/nas/nas8/users/wzc/audits/d1-stage4-relation-acceptance-20261025/projection-v2.json)对 1,113,219 条投影与原侧表逐行双向比较，确认来源绑定及证据字段未丢失；[ChEBI/Rhea 原输入绑定复核](/nas/nas8/users/wzc/audits/d1-stage4-relation-acceptance-20261025/input-bindings.json)核对 570,976 条相关候选边的审计输入定位。文献 15,035,373 条精确标识符边的[定位元数据审计](/nas/nas8/users/wzc/audits/d1-stage4-relation-acceptance-20261025/first-pass.json)保留文件级 XML 定位，不把空行号当缺失；这些仍不是科学 `same_as`。

## 到 SFT 构造的任务准入门槛

已将冻结拓扑、修复侧表与独立审计绑定为[机器可读交接契约](/nas/nas8/users/wzc/audits/d1-topology-handoff-20261025/contract.json)。[校验回执](/nas/nas8/users/wzc/audits/d1-topology-handoff-20261025/verification.json)对目录绑定哈希、基础任务分母与三个核心查询视图完成 29/29 项检查。**此 PASS 仅确认现有技术产物可作为下一步的固定输入，不确认以下任务的答案质量；本契约准入的训练样本仍为 0。**

下表的 `PILOT_CONDITIONAL` 表示可以设计**来源内、字面字段**的规则任务并进行原件答案复核；未完成原件复核、异常隔离、重复父对象分组及 split 前，不进入第 05 层 READY。`HOLD` 表示所列答案类型当前禁止进入候选监督池。

| 来源/视图 | 可进入规则任务试验的来源内字段 | 必须 HOLD 的答案 |
|---|---|---|
| PMC / Common Pile | 来源记录和可定位的原文字段；科学事实任务暂 HOLD | 未独立核验的论文事实、跨文献实体身份。 |
| UniProt Swiss-Prot | 原生 accession、序列等字面字段 | 跨来源蛋白身份与未核的功能结论。 |
| Ensembl 116 | 已解析记录的原生字段；隔离 5 条 review | 未核的调控、家族和跨视图身份。 |
| ChEBI SDF / PG | 各视图原生字段及来源内表示 | PG→SDF 候选编号边的分子 `same_as`。 |
| SPICE | 已复核的数值及数据集元数据；隔离 122 条 review | 尚未重新核对原 HDF5 object 值的字段。 |
| MassBank MSP | 来源声明的谱峰或元数据字面字段 | 未验的跨库谱图—分子对应。 |
| Rhea 原生 / RDF | 原生左右侧、RDF 明示系数字面量；原文定位必须完整 | 反应 SMILES 化学计量、配平，GENERIC/POLYMER→ChEBI 身份。 |
| AqSolDB | 原来源报告的数值及单位 | 跨库化学态和实验可比性。 |
| wwPDB mmCIF | 原生结构及链元数据 | 未验的结构质量与跨源序列身份。 |
| ORD | 已解析反应的参与方角色、保留单位的原报告量值；隔离 2 条 review | `member.stoichiometry=1` 作为系数、1,670 个无单位 float yield 作为百分比、未验的科学产率。 |
| BindingDB | 来源内端点值、比较符和单位；隔离 10,401 条 review | 配体/靶标跨库身份及未验实验质量。 |
| AlphaFold 部分集合 | 已下载模型的来源元数据，明确标为预测 | 预测质量、结构与序列等价、未下载的上游范围。 |

所有任务都须将选中的实体、关系或观测回连到 `source_records.status=parsed`，按任务排除阻断 issue，保存原字段路径或文本跨度及原始定位。候选 accession 边只能用于检查重复与划分风险，不能直接作为监督答案。对候选输入另建立 `入选＋待复核＋拒绝＝总输入` 账本，再冻结父对象分组和训练/验证划分；这属于下一阶段的独立验收。

## 案例、未纳入项与下一步

[实体与关系真实案例](../../retired-pages/data/v1/02-scientific-evidence/20261024-entity-examples.md)展示截至 2026-10-24 的局部查询结果及其限制。其后的扩展以[逐来源状态表](../../data-lake-20261115/02-scientific-evidence/20261025-topology-status.csv)为准；4 项局部范围的未验部分继续 HOLD，不能外推为来源全量。跨阶段依赖另见[验收清单](../20261025-work-checklist.md)。

阶段输出须能由每条关系回查原件或原始记录；来源内拓扑完成不等于跨来源关联和完整 D1 拓扑通过。
