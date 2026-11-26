# 03 · 原生解析与标准化

2026-11-02：当前职责以[四层数据基建](../../../../data_lake/design/layers.md)为准。本目录保留旧阶段编号与历史证据；旧 READY 不自动转为新层级验收通过。

2026-11-01 更新：记录级标准化现纳入[当前 L1](../../../../data_lake/01-source-records/l1.md)。本页保留历史原生解析证据，供复用与重新验收；这些旧 READY 不自动等于新 L1 完成。


## 这一层要解决什么

第 01 层登记原件，第 02 层核原件到工作视图的映射；第 03 层要回答：**处理程序究竟读出了哪些原生记录、哪些被隔离或失败，以及每条输出怎样回到输入位置？** 本层读取 FASTA、SDF、mmCIF、XML、Parquet 等来源格式，保留原生 ID、字段、记录位置和规则版本，生成可查询的来源记录及异常账本。上游本来交付的 Parquet 仍是原件；本项目解析后写出的 Parquet 才是加工产物。

如果只看“任务运行完成”或“索引已生成”，损坏行、重复读取、漏读以及尚未解析的原生类型都可能被掩盖。因此 READY 必须限定**文件/视图范围和记录单位**，核对输入＝接受＋待复核＋失败，并能由独立回执复查原件和输出；第 01/02 层的 READY 也不能自动代替本层状态。

## 当前结论

状态时间：2026-10-26 UTC。依据[71 行 G0/G1 调度队列](../g0-g1-source-queue.csv)、[第 01 层状态](../../d1-source-archive-20261025/stage01-status-20261025.md#逐数据集状态表)、[第 02 层状态](../02-local-copies/README.md#逐数据集状态表)、来源专页及已有独立回执做证据盘点；BioGRID/IntAct、PubChem 2D 已安装 359 件 SDF、TrEMBL 11 个 DAT、PubChemQC、AlphaFold 原始归档、CrossDocked、RNAcentral、PubChem CID 限定范围，以及 Reactome BioPAX/SBML 均有新增 G1 证据。[当前状态 CSV](20261025-standardization-status-v39.csv)汇总本层；[v39 ZINC20 3D 原件/视图修正](/nas/nas8/users/wzc/audits/d1-stage4-existing-scope-20261025/layer2-layer3-v39-zinc20-3d-correction.json)闭合当前 49,799 件 SDF 的原件映射，G1 原生范围不变；[v38 PubChem 2D 原件/视图修正](/nas/nas8/users/wzc/audits/d1-stage4-existing-scope-20261025/layer2-layer3-v38-pubchem2d-correction.json)闭合 359 件本地 gzip 到当前 G1 SDF 输入的物理映射；[v37 Reactome 原生图修正](/nas/nas8/users/wzc/audits/d1-stage4-existing-scope-20261025/layer3-layer4-v37-reactome-native-correction.json)闭合旧归档核心图；[v36 FoldComp/Reactome 限定修正](/nas/nas8/users/wzc/audits/d1-stage4-existing-scope-20261025/layer2-layer3-v36-reactome-foldcomp-correction.json)记录已安装 FoldComp 与 Reactome 核心视图；[v35 PubChem 3D September 修正](/nas/nas8/users/wzc/audits/d1-stage4-existing-scope-20261025/layer2-layer3-v35-pubchem3d-september-correction.json)对齐 7,127 个选用视图及重新解析的 284 件；[v34 TrEMBL 修正](/nas/nas8/users/wzc/audits/d1-stage4-existing-scope-20261025/layer2-layer3-v34-trembl-correction.json)对齐 11 件 gzip→DAT；[v33 AFDB47 修正](/nas/nas8/users/wzc/audits/d1-stage4-existing-scope-20261025/layer2-layer3-v33-afdb47-correction.json)对齐 47 tar→已安装成员；[v32 PubChem CID 修正](/nas/nas8/users/wzc/audits/d1-stage4-existing-scope-20261025/layer1-layer2-layer3-v32-pubchem-cid-correction.json)对齐六件冻结原包和六张工作表；v31 已对齐 PPIRef 原包成员映射和 Expression Atlas 当前 G1 原件直读；v30 已对齐 AlphaFold GCS/EBI 分母和 wwPDB 映射；v29 已对齐 PubMed、PubChem 2D、PPIRef、STITCH 和 PCQM4Mv2；本轮 FoldComp 已安装 17,016,219 条载荷完成限定范围终审，状态从 PARTIAL 提升至 READY；完整官网原生主体继续单列 HOLD。旧版 CSV、v28 及此前回执和原[生成回执](/nas/nas8/users/wzc/audits/d1-layer3-status-20261025/status-receipt.json)保留历史证据。

71 行是来源/视图的**分类索引**，其中 67 项 A/B 公开来源、2 项 C 项目派生和 2 项 V 同源/诊断视图；它不是原始文件、原生记录或训练样本的完成率分母。同一个来源下的压缩/展开、多个原生表和项目加工品不可相加。67 项 A/B 中，当前证据支持 65 项限定原生视图 `READY_SCOPE`、2 项 `PARTIAL_SCOPE`、0 项 `HOLD_G1`；另有 1 项同源恢复视图 HOLD、1 项有界诊断探针、2 项项目派生单列。BioLiP3、BioGRID、IntAct、AlphaFold 原始归档成员、PubChem 2D、TrEMBL、PubChemQC、PubChem CID 六表限定范围、RNAcentral active FASTA 和 Reactome 限定视图的后续独立证据已计入当前表。**这些条目数不能换算为 65/67 个整来源 G1 完成。**

本次[科学文件与辅助文件核对](/nas/nas8/users/wzc/audits/d1-nas4-l3-followup-20261025/reconciliation.json)将 Ensembl、SILVA、ENCODE SCREEN、FANTOM5 的 29 个独立已登记路径拆为 12 件科学记录文件和 17 件 README、校验、许可或元数据文件；全部 12 件科学文件的已安装范围有 G1 证据，因此这四项可记 `READY_SCOPE`。23 个聚合别名不重复计科学原件；Ensembl 发布方全范围、FANTOM5 两条缺席 library ID 和矩阵数值独立逐值复算仍各自保留边界。

[Rfam/JASPAR 独立核查](/nas/nas8/users/wzc/audits/d1-nas4-l3-rfam-jaspar-20261025/independent-audit.json)将 Rfam 四件科学原件与四件辅助文件分开，全读并逐行重放已选 full-region v2；JASPAR 的 PFM 与 SQL 原生视图分别核对，不相加为 motif 数。[EPDnew/DeepSTARR 全读核查](/nas/nas8/users/wzc/audits/d1-nas4-l3-epd-deepstarr-20261025/audit.json)核对 DAT 29,598 条和六件序列/活性文件的 484,052 个配对；DeepSTARR 模型文件不计入这些科学记录。这四项因此只在上述已安装科学文件范围记 `READY_SCOPE`，跨来源身份、坐标/许可及活性语义各自继续 HOLD。

FoldComp 的当前 `READY_SCOPE` 仅指 340 个已安装 Parquet、17,016,219 个 FCMP 载荷：[全量解码](/nas/nas8/users/wzc/audits/d1-topology-foldcomp-native-20261025/independent-full-audit.json)、[源内索引联查](/nas/nas8/users/wzc/audits/d1-foldcomp-index-followup-20261025/direct-join-receipt.json)和[官网 340 分片稀疏定位](/nas/nas8/users/wzc/audits/d1-foldcomp-l3-scope-20261025/scope-recommendation-v2.json)通过。完整约 1.101 TB 官网原生主体没有落盘或全量验字节，不能把其余 214,683,829 条 lookup 行算作已安装结构。

## 状态是什么意思

| 状态 | 条目数 | 含义 |
|---|---:|---|
| `READY_SCOPE` | 65 | 本行列出的原生视图有可核验的完整读取与输出证据；不延伸到该来源的其他文件、原生类型或 G2 科学关系。 |
| `PARTIAL_SCOPE` | 2 | 某个子视图或已落地范围可用，但本行仍有未解析文件、异常、缺少独立终审或采集范围缺口；已核与待核分别保留。 |
| `HOLD_G1` | 0 | 当前 67 项公开来源均至少有一项原生子范围；部分来源的其他文件或视图仍需 G1。 |
| `SAME_SOURCE_VIEW_HOLD` | 1 | AlphaFold 恢复对象是同源视图，不新增公开来源；对象范围与原生成员 G1 未闭合。 |
| `DERIVED_TRACKED` | 1 | 项目生成的预测标签已有原生行审计；它不是新增公开原件，也不自动成为可靠标签。 |
| `DERIVED_HOLD` | 1 | 项目生成的结构仍缺内容哈希和 PDB 解析验收。 |
| `DIAGNOSTIC_ONLY` | 1 | Europe PMC 有界 API 探针只用于诊断，不算独立生产来源。 |

`HOLD` 是“现有证据不足以按该范围验收”，不等于所有文件都损坏。`PARTIAL_SCOPE` 的已验子范围可以继续使用，但必须把未闭合部分留在分母和异常账本。第 03 层 READY 与上游状态相互独立：PubMed 的 1,616 个官网 MD5、旧管线最新事件语义和当前原生解析已经分别核对；PPIRef 的官网三件 ZIP、工作视图逐成员字节和当前原生解析已分别核对；26,644 条结构 review 及科学相互作用语义另验。下游若要求 G0/G1 连续可追溯，必须同时检查各层。

## 重要的部分范围和异常

| 对象 | 当前已经核实的部分 | 仍不能放行的部分 |
|---|---|---|
| PubChem 全量 2D SDF | v10 已安装 359/359 个 SDF 来源文件、124,664,206 条记录完成独立复审。 | 分子结构质量、跨快照身份及 review 记录仍需逐任务验。 |
| PubChemQC | tar.xz 的 1,432/1,432 个成员及字节、PG 表 3,982,415 条 CID/JSONB 摘要及选定字段均已独立复读。 | CID 0 一条隔离；完整 JSONB 化学内容、坐标、能量和单位仍待验。 |
| BioLiP3 / CrossDocked | BioLiP 注释/member 键及 1,223,117 个坐标候选成员 G1 独立终审通过；CrossDocked 48,907,052 个物理 GNINA 和 3,173,657 个物理 SDF 分别完成规则解析与来源内对账。 | BioLiP 注释链/配体到坐标的关系语义；CrossDocked 本地原包/L2 映射已通过；发布方原包身份及伴随文件的科学身份仍待验。 |
| Expression Atlas | 文件账本已闭合。 | 4 个 H5AD 内部截断，保持 `ERROR`、`clean_parse=false`，不能从文件清单推算细胞/基因记录。 |
| bioRxiv API / PMC OA | bioRxiv 本次 155/155 月窗、16,095 页、480,700 次原生记录出现；PMC OA 51,156 个 done 版本。 | bioRxiv 92 组重复键保留 189 次出现和原始字段差异；PMC OA 未落地 pending 不算完成。 |
| GO / Reactome / BioGRID / IntAct | GO 两份 OBO 和限定 OWL 类/显式子类视图已解析；Reactome 15 个 BioPAX 成员的限定事件范围和 23,604 个 SBML XML 独立复读，旧 GraphDB 的 2,958,129 个节点/11,535,888 条关系原生重放并与官方图逐行零差异；BioGRID 单成员和 IntAct 四成员 MITAB 原生事件全量复读。 | GO OWL 其他原生类型、Reactome 其他 BioPAX 类型和旧图辅助/日志仍 HOLD；MITAB 参与方身份、证据和科学相互作用另验。 |
| FoldComp | 340/340 Parquet 的 17,016,219 条已安装 FCMP 全量 G1、原生解码和独立复读；index/lookup 各 214,683,829 行全审并直接联查，官网原生数据库按 340 分片稀疏字节定位。 | 发布方约 1.101 TB 数据库主体及其余 lookup 行的结构覆盖未全验；跨源身份另验。 |

## 逐数据集状态表

下面完整列出与第 01/02 层相同的 71 个条目。`已核原生范围`只对本行写明的文件、记录类型和时点成立；来源名称链接到来源卡或实验记录。机器清单另保存第 01/02 层状态，避免把 G1 的局部通过误读成上游通过。每一行的“解除条件”是下一次升级本层状态所需的工作，不是已完成的结果。

<!-- standardization-status-table:start -->
| 来源 | 第 03 层状态 | 已核原生范围 | 缺口或边界 | 解除条件/后续 |
|---|---|---|---|---|
| [FineWeb-Edu sample-10BT](../../raw-20261115/datasets/fineweb-edu-sample-10bt.md) | READY_SCOPE | 14 Parquet；9,672,101 行 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [FineFineWeb](../../raw-20261115/datasets/finefineweb.md) | READY_SCOPE | 5,220 文件；521,777,947 行 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [PMC / Common Pile](../../raw-20261115/datasets/pmc-common-pile.md) | READY_SCOPE | 17 JSONL；4,068,867 行 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [peS2o v3](../../raw-20261115/datasets/pes2o-v3.md) | READY_SCOPE | 196 ZST；S2AG/S2ORC 共 45,200,821 行 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [PubMed](../../raw-20261115/datasets/pubmed.md) | READY_SCOPE | 1,616 XML；45,381,416 条当前解析记录 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [bioRxiv / Europe PMC](../../raw-20261115/datasets/biorxiv-europe-pmc.md) | READY_SCOPE | 349,072 条已落地记录 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [PubChem 描述文本](../../raw-20261115/datasets/pubchem-description-text.md) | READY_SCOPE | 431 页；430,202 条 annotation | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [MolTextNet](../../raw-20261115/datasets/moltextnet.md) | READY_SCOPE | 2,474,584 行；14 条 RDKit 失败隔离 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [USPTO RXN Interleaved](../../raw-20261115/datasets/uspto-rxn-interleaved.md) | READY_SCOPE | 4 Arrow；1,588,709 行 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [UniRef50](../../raw-20261115/datasets/uniref50.md) | READY_SCOPE | 38,840,027 条 FASTA 代表记录 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [UniProt Swiss-Prot](../../raw-20261115/datasets/uniprot-swiss-prot.md) | READY_SCOPE | 575,748 条原 DAT 记录 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [UniProt TrEMBL](../../raw-20261115/datasets/uniprot-trembl.md) | READY_SCOPE | 11/11 registered DAT source files; 149,430,635 raw records / 79,743 output parts independently replayed | Registered source/output G1 closed; canonical protein identity and cross-source equivalence remain HOLD. | Validate protein identity, annotations and task-specific semantics before scientific joins or SFT. |
| [wwPDB mmCIF](../../raw-20261115/datasets/wwpdb-mmcif.md) | READY_SCOPE | 259,351/259,351 个 mmCIF 来源文件 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [AlphaFold Swiss-Prot CIF v4](../../raw-20261115/datasets/alphafold-swiss-prot-cif-v4.md) | READY_SCOPE | 已下载 542,378/542,378 个 CIF | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [AlphaFold 47 蛋白组](../../raw-20261115/datasets/alphafold-47-proteomes.md) | READY_SCOPE | 47 组；553,612 对 CIF/PDB | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [Proteina 官方训练索引](../../raw-20261115/datasets/proteina-training-index.md) | READY_SCOPE | ZIP 五成员；主索引 20,874,485 ID 行等原生视图 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [AlphaFold 原始归档分片](../../raw-20261115/datasets/alphafold-original-archives.md) | READY_SCOPE | 1,520/1,520 original tar; 2,097,474 members: 699,158 each CIF/confidence/PAE | 已安装 1,520 原 tar 的全部 CIF 坐标、confidence 和 PAE 均独立复读；GCS 发布身份、accession、预测质量、恢复视图及全 AFDB 范围另验。 | 新增原包/表示另立 G0/G1 回执；跨源 accession、质量和恢复视图在后续层按任务验收。 |
| [AlphaFold 恢复原包](../../raw-20261115/datasets/alphafold-restored-archives.md) | SAME_SOURCE_VIEW_HOLD | 105,816 个现存恢复对象；同源视图 | 恢复对象与计划范围未闭合，且尚无成员/坐标记录级 G1 终审。 | 冻结原生记录范围，完成全量读取、守恒账本和独立回源审计。 |
| [FoldComp AFDB-v4 D21M](../../raw-20261115/datasets/foldcomp-afdb-v4-d21m.md) | READY_SCOPE | 340/340 已安装 Parquet；17,016,219/17,016,219 个 FCMP 载荷全量 G1、原生结构摘要解码和独立复读；index/lookup 各 214,683,829 行全读、已安装载荷源内键直接联查；官网原生数据库 340/340 个分片稀疏字节定位。 | READY 只覆盖已安装 17,016,219 载荷；发布方约 1.101 TB 原生数据库主体未全量落盘/验字节，不能把其余 lookup 行算成结构；跨源 AFDB/UniProt 身份和 SFT 准入 HOLD。 | 扩大范围时取得发布方原生主体并全量核验；跨源身份、训练切分和污染隔离另验。 |
| [AFDB50 作者 v3 聚类映射](../../raw-20261115/datasets/afdb50-v3-cluster-mapping.md) | READY_SCOPE | 3 个 gzip 表；原生行与 EOF/CRC | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [PubChem 全量 2D SDF](../../raw-20261115/datasets/pubchem-2d-sdf.md) | READY_SCOPE | 359/359 installed v10 SDF source files; 124,664,206 native SDF record locators | Installed v10 source bytes, record counts and sparse locators independently reaudited; 42,525 source records need structure review; chemical identity and cross-snapshot equivalence HOLD. | Review G1 anomalous records and validate chemical identity and version matching per task. |
| [PubChem 3D 单构象](../../raw-20261115/datasets/pubchem-3d.md) | READY_SCOPE | September 冻结 7,127 分片；101,868,033 原生 SDF 记录，101,865,197 accepted、2,836 review；6,843 件等值旧 G1 + 284 件 September 重新解析。 | 旧 October 尾段 4,217,439 行与 September 尾段 4,217,033 行不同，旧索引仅历史保留；36 个推算 CID 网格文件名非登记原件。2,836 review、化学身份和训练准入另验。 | 当前 G1/L4 消费须选择 September overlay；新分片或新发布版本另立 G1 回执，跨源化学身份逐任务验。 |
| [PubChem 月度 SDF](../../raw-20261115/datasets/pubchem-monthly-sdf.md) | READY_SCOPE | 242/242 SDF；159,264 条记录 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [PubChem CID 辅助表](../../raw-20261115/datasets/pubchem-cid.md) | READY_SCOPE | 已安装 current 五表 + retained CID-PMID 一表共 667,549,382 原件行；SMILES 124,621,704 结构 accepted + 42,502 review；Synonym-filtered 为 117,915,648 行本地过滤捕获 | READY 仅对六个已安装文件的原生/字面范围；上游全部 synonym 覆盖、CID-PMID 第三字段、跨快照版本身份及 42,502 条 SMILES 结构 review 仍 HOLD。 | 维护六表独立分母和回源定位；新上游文件须重新立 G1 门禁。 |
| [PCQM4Mv2](../../raw-20261115/datasets/pcqm4mv2.md) | READY_SCOPE | 官方 train SDF；3,378,606 条记录 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [PubChemQC JCIM2017 B3LYP](../../raw-20261115/datasets/pubchemqc-jcim2017-b3lyp.md) | READY_SCOPE | 1,432 tar.xz members; 3,982,415/3,982,415 PG b3lyp tuples with CID, JSONB checksum/type and selected source fields independently replayed | One CID-0 tuple isolated; full JSONB chemistry/coordinates/energies, units and scientific validity remain outside this selected-field G1 scope. | Validate full JSONB, chemistry semantics and task-specific quantum values before scientific identity or SFT. |
| [ZINC20 2D](../../raw-20261115/datasets/zinc20-2d.md) | READY_SCOPE | 8,550/8,550 原始文件；3,860,620,052 行 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [ZINC20 3D](../../raw-20261115/datasets/zinc20-3d.md) | READY_SCOPE | 49,799/49,799 原始包；810,395,542 行 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [BindingDB](../../raw-20261115/datasets/bindingdb.md) | READY_SCOPE | TSV；3,237,052 输入、3,226,651 解析、10,401 review | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [STITCH](../../raw-20261115/datasets/stitch.md) | READY_SCOPE | 4 份原始表的原生行与来源键 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [jglaser/binding_affinity](../../raw-20261115/datasets/jglaser-binding-affinity.md) | READY_SCOPE | 新固定快照的 ligand 原生字段 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [Open-AlphaSeq](../../raw-20261115/datasets/open-alphaseq.md) | READY_SCOPE | 9 个配置；1,705,908 行原生 Parquet | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [CrossDocked2020 v1.3](../../raw-20261115/datasets/crossdocked2020-v1-3.md) | READY_SCOPE | 本地两件原包分别双读 SHA；42 .types / 328,442,523 原生行；坐标原包 52,126,979 成员与展开文件四方闭合；48,907,052 GNINA 和 3,173,657 SDF 全量规则解析；伴随候选保留原始角色 | 仅本地原包至展开物理来源范围通过；发布方原包字节身份仍属第 01 层 HOLD，受体/配体科学身份及 docking 分数真实性仍属第 04 层 HOLD。 | 新增发布范围另立 L1/L2/G1 回执；科学关系和训练准入另验。 |
| [BioLiP3](../../raw-20261115/datasets/biolip3.md) | READY_SCOPE | 989,058 条原注释；受体/配体 member 键各 989,058；1,223,117/1,223,117 个坐标候选成员 G1 闭合 | 原注释、成员名和坐标原生语法的限定视图通过；注释链到坐标链、配体 serial/CCD 与结构科学质量仍待第04层关系验收。 | 下游逐任务回源并核注释链/配体到坐标语义；第03层已验视图新增版本须另立回执。 |
| [PPIRef](../../raw-20261115/datasets/ppiref.md) | READY_SCOPE | 2,359,337 路径；结构与 .noppi 标记 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [Ensembl 116 human GRCh38](../../../experiments/records/20261024-nucleic-source-validation.md) | READY_SCOPE | 4 件已登记 FASTA/GTF 科学原件；11,918,540 个 G1 来源记录；5 条 L4 review 单列 | 仅四件已安装科学原件。1,057 个 GTF→FASTA 精确候选缺口和 5 条 review 留在第 04 层；不外推发布方完整交付或跨源身份。 | 新增科学原件/视图须逐原件冻结并重做 G1；第 04 层异常与科学语义按任务独立审查。 |
| [Rfam 15.1](../../../experiments/records/20261024-nucleic-source-validation.md) | READY_SCOPE | 4 件已登记科学原件：seed 4,227、CM 4,227、clan 151、full-region v2 10,070,931 条；逐原件 EOF/输出核对 | 仅已安装四视图；full-region v1 隔离且不计入。家族/区间原生坐标、跨来源身份和科学语义另验。 | 新增科学原件或原生类型须另立 G1 原件与输出独立对账；下游关系和科学语义另验。 |
| [JASPAR 2026 CORE](../../../experiments/records/20261024-nucleic-source-validation.md) | READY_SCOPE | 已登记 PFM 2,633 与 SQL INSERT 375,763 条，分别按原生单位核对 | PFM 与 SQL 是不同表示，不能把行数相加当作 motif 数；TF 蛋白身份和调控语义另验。 | 新增科学原件或原生类型须另立 G1 原件与输出独立对账；下游关系和科学语义另验。 |
| [RNAcentral 27.0 active](../../../experiments/records/20261024-nucleic-source-validation.md) | READY_SCOPE | Installed active FASTA: 46,210,324 source rows / 925 G1 shards fully independently replayed; 46,209,998 READY_LITERAL and 326 review original bytes retained | READY only for installed active FASTA; 326 nonstandard literal sequences remain review; inactive/species-specific/by-database/by-species views not installed; scientific transcript identity not G1. | Already PASS for installed active FASTA; additional upstream views need separate G0/G1 scope and receipts. |
| [SILVA 138.1](../../../experiments/records/20261024-nucleic-source-validation.md) | READY_SCOPE | 2 件已登记 SSU/LSU FASTA 科学原件；605,794 个 G1 来源记录 | 仅已安装 SSU/LSU 原生视图；分类、位点和跨来源身份另验。 | 新增科学原件/视图须逐原件冻结并重做 G1；第 04 层异常与科学语义按任务独立审查。 |
| [ENCODE SCREEN V4 GRCh38](../../../experiments/records/20261024-nucleic-source-validation.md) | READY_SCOPE | 1 件已登记 cCRE BED 科学原件；2,348,854 个 G1 来源记录 | GCS metadata JSON 是采集出处文件，不是第二科学记录视图；空间重叠和目标基因语义另验。 | 新增科学原件/视图须逐原件冻结并重做 G1；第 04 层异常与科学语义按任务独立审查。 |
| [FANTOM5 human hg19](../../../experiments/records/20261024-nucleic-source-validation.md) | READY_SCOPE | 2 件 BED、2 件表达矩阵和 1 件 library ID 映射；267,225 个 BED 记录、267,225 个矩阵行、1,829 个映射行 | 仅已安装五件科学原件；两条 enhancer library ID 缺席已隔离。矩阵数值由生产解析检查，独立审计核结构/定位，未逐值独立复算。 | 新增科学原件/视图须逐原件冻结并重做 G1；第 04 层异常与科学语义按任务独立审查。 |
| [EPDnew human release 006](../../../experiments/records/20261024-nucleic-source-validation.md) | READY_SCOPE | 已登记 DAT 原件 29,598 条原生 ID/offset 记录逐条核对 | 仅 DAT 原生记录；一条 EPD–Ensembl 染色体冲突和许可、坐标科学解释在第 04 层 HOLD。 | 新增科学原件或原生类型须另立 G1 原件与输出独立对账；下游关系和科学语义另验。 |
| [DeepSTARR Zenodo 5502060](../../../experiments/records/20261024-nucleic-source-validation.md) | READY_SCOPE | 已登记 3 组 FASTA/活性文件共 484,052 个按原始行序配对的记录逐条核对 | 六件科学输入 READY；两件发布方模型文件属于不同原生类型，不计入序列/活性 G1。活性语义、目标基因及 ENA FASTQ 身份 HOLD。 | 新增科学原件或原生类型须另立 G1 原件与输出独立对账；下游关系和科学语义另验。 |
| [Azimuth git 84eb013](../../../experiments/records/20261024-nucleic-source-validation.md) | READY_SCOPE | Git 84eb013 中当前 G1 直读的 4 件 Excel/CSV 原件；29,699 条逐行对齐的原生来源记录（含 2 份各 5,310 行的独立 CSV 文件视图） | 仅四件指定物理文件和原生字段/行；两份 CSV 不叠算为独立生物样本。另 65 件 Git 路径（含 V1_suppl_data.txt、模型、源码、测试）、跨表去重、许可与发布方完整性均未由本项验收；959 小鼠及 56 其他 Excel 行、guide 靶向/效应留第 04 层。 | 新增 Git 文件或 G1 视图须逐原件冻结并核对原生行/字段；跨表实体去重、guide 靶向与测量语义及第 04 层例外按任务独立审查。 |
| [Change-seq PRJNA625995](../../../experiments/records/20261024-nucleic-source-validation.md) | READY_SCOPE | FASTQ/GEO；490 个 paired runs | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [ENA DeepSTARR PRJNA762359 human](../../../experiments/records/20261024-nucleic-source-validation.md) | READY_SCOPE | 4 FASTQ；2 个 paired runs | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [Expression Atlas human](../../../experiments/records/20261024-nucleic-source-validation.md) | PARTIAL_SCOPE | 文件账本；4 个 H5AD 内部截断 | 4 个 H5AD 的 stored EOF 超出物理文件 EOF，clean_parse=false；文件账本不等于可解析。 | 保留已核子范围，补齐所列未闭合视图/异常与独立终审。 |
| [RNAGenesis UTR GSM3130435](../../../experiments/records/20261024-nucleic-source-validation.md) | READY_SCOPE | CSV；326,033 行 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [RNAGenesis UTR GSM3130443](../../../experiments/records/20261024-nucleic-source-validation.md) | READY_SCOPE | CSV；100,017 行、46,988 个重复来源索引 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [RNAGenesis UTR GSM4084997](../../../experiments/records/20261024-nucleic-source-validation.md) | READY_SCOPE | CSV；106,530 行 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [caiqingran lig_labels project predictions](../../../experiments/records/20261023-all-source-g0-g1.md) | DERIVED_TRACKED | 项目派生预测标签原生行 | 项目派生物/有界诊断视图，不计公开原件 G1 完成率。 | 按父来源血缘或诊断用途单独验收；不增加公开来源分母。 |
| [caiqingran complex project structures](../../../experiments/records/20261023-all-source-g0-g1.md) | DERIVED_HOLD | 项目派生结构 manifest；PDB 待验 | PDB 内容哈希与原生结构解析待验。 | 核 PDB 内容、解析与父来源血缘。 |
| [ChEBI 2026-10](../../raw-20261115/datasets/w1-nonprotein.md) | READY_SCOPE | 4 个 SDF 与 PGSQL 14 表原生视图 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [COCONUT 2026-10](../../raw-20261115/datasets/w1-nonprotein.md) | READY_SCOPE | 4 个原生视图及 SQL 表 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [SPICE 2.0.1](../../raw-20261115/datasets/w1-nonprotein.md) | READY_SCOPE | 恢复 HDF5；113,986 组、122 review | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [MassBank 2026.03](../../raw-20261115/datasets/w1-nonprotein.md) | READY_SCOPE | 2 个 MSP 各 139,006 谱；JSON 原生视图 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [GNPS libraries](../../raw-20261115/datasets/w1-nonprotein.md) | READY_SCOPE | 2 个 MSP；ALL 2,090,500、LIBRARY 16,100 谱 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [AqSolDB official](../../raw-20261115/datasets/w1-nonprotein.md) | READY_SCOPE | 官方 CSV；9,982 行 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [MoleculeNet DeepChem](../../raw-20261115/datasets/w1-nonprotein.md) | READY_SCOPE | 15 任务表；763,520 行、54 review | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [ChEMBL 37](../../raw-20261115/datasets/w1-nonprotein.md) | READY_SCOPE | SQLite 三张原生表 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [PubChem BioAssay CSV](../../raw-20261115/datasets/w1-nonprotein.md) | READY_SCOPE | 2,015 ZIP；嵌套 CSV.gz 成员与观测行 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [ORD](../../raw-20261115/datasets/w1-nonprotein.md) | READY_SCOPE | 93 Parquet；2,428,291 条 reaction | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [Rhea 142](../../raw-20261115/datasets/w1-nonprotein.md) | READY_SCOPE | 4 原件；SMILES/XML/RDF/OWL 原生视图 | 仅对本行列明的原生记录/视图成立；科学身份、语义和训练准入另验。 | 下游逐任务回源；新增文件或原生类型须另立 G1 回执。 |
| [GO ontology](../../../experiments/records/20261024-go-reactome-graph-plan.md) | READY_SCOPE | 两份 OBO 全量；OWL 51,986 个 GO URI 类（48,340 术语、3,646 alt_id 类）及 73,634 条显式 subClassOf 边 | OWL 131,783 个 Axiom、62 个 AnnotationProperty、9 个 ObjectProperty 的原生语义未在本次 GO 类/边视图验收；推断祖先闭包、GOA 蛋白注释和训练准入另验。 | 新增 OWL 原生类型或科学语义消费须另立 G1/G2 回执；当前类/边按原件定位与独立回执回查。 |
| [BioGRID MITAB](../../../experiments/records/20261024-w1-remaining-source-discovery.md) | READY_SCOPE | 5.0.262 MITAB single archive member; 2,950,299/2,950,299 event rows independently replayed | Native rows closed; participant identity, evidence and scientific interaction semantics remain unverified. | Review held rows and verify scientific relation/participant identity per task before training use. |
| [IntAct MITAB](../../../experiments/records/20261024-w1-remaining-source-discovery.md) | READY_SCOPE | four MITAB ZIP members; 2,962,608 representation rows independently replayed, 530 event-field HOLD | Raw and clustered views overlap and are not independent event counts; 530 rows missing native ID or participant held; molecular identity unverified. | Review held rows and verify scientific relation/participant identity per task before training use. |
| [Reactome pathways](../../../experiments/records/20261024-w1-remaining-source-discovery.md) | READY_SCOPE | BioPAX 15/15 OWL 限定事件/实体类型；SBML 23,604/23,604 XML；旧 GraphDB tgz 原生图 2,958,129 节点和 11,535,888 关系直接重放，与已审官方 dump 逐行零差异（原生 ID、标签、属性、关系端点/类型/属性）。 | READY 限定上述来源内原生视图；旧 tgz 的 52 个辅助索引/计数/ID 文件及两件 checkpoint/transaction 文件未证与 OCI 字节等价；其他 BioPAX 原生类型、重复 Taxon.taxId=12637、跨表示身份和科学语义 HOLD/REVIEW。 | 需消费旧包辅助文件/日志或扩充 BioPAX 原生类型时另立原件重放回执；跨表示身份与科学语义单独验收。 |
| [bioRxiv official API abstracts partial](../../raw-20261115/datasets/biorxiv-abstracts-api-partial.md) | READY_SCOPE | 155/155 月窗；16,095 原始页、480,700 次 occurrence；480,603 个 DOI+version 字面键 | 92 个重复键组/189 次出现均保留 locator 并标 review；10 组字段差异。只对本次捕获快照的原生记录成立。 | 科学身份、跨源 same_as、摘要文本与全文另审；新增 API 捕获另立快照和 G1 回执。 |
| [PMC OA XML TXT partial](../../raw-20261115/datasets/pmc-oa-xml-txt-partial.md) | PARTIAL_SCOPE | 51,156 个 done 版本 G1；旧队列其余 pending | 只核 51,156 个 done 版本；旧采集队列的大量 pending 不在完成分母。 | 保留已核子范围，补齐所列未闭合视图/异常与独立终审。 |
| [bioRxiv Europe PMC benchmark API probe partial](../../raw-20261115/datasets/biorxiv-europepmc-benchmark-probe.md) | DIAGNOSTIC_ONLY | 23 文件有界探针；10,040 次 ID/DOI 出现 | 项目派生物/有界诊断视图，不计公开原件 G1 完成率。 | 按父来源血缘或诊断用途单独验收；不增加公开来源分母。 |
<!-- standardization-status-table:end -->

## 处理方法与后续

优先补 `PARTIAL_SCOPE` 中能用规则关闭的文件或记录级缺口，并为每个消费中的视图固定输入 manifest、原件定位、接受/待复核/失败计数及独立审计。对 `HOLD_G1` 先完成原生记录读取，不能以 G0 哈希或有界 pilot 代替。若仅有来源总量、没有每项异常分母，状态保持部分或 HOLD；不得把缺失项静默移出分母。

[字段级模型/规则分流](20261023-llm-routing.md)记录 2026-10-23 首批 42 项来源的方法判断：9 项的长文本语义是主要 LLM 候选，33 项可先用规则与领域工具。同一来源不同字段可走不同路线；该分流不是第 03 层完成率，也不覆盖新增来源。当前优先用规则完成原生字段和异常账本；需要文本语义的候选须保留原文跨度，质量由后续层独立审查。

第 03 层输出只是[科学数据拓扑](../04-scientific-topology/README.md)的可回源输入。原生记录 READY 不等于跨源身份、实验关系、SFT 答案或训练发布 READY。
