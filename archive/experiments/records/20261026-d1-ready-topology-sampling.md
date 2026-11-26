# D1 第四层 Ready 来源的实体查询抽样

## 当前结论

2026-10-26 UTC 的检查显示：**来源内技术 Ready 与可生成完整实体资料卡之间存在普遍的验收口径差异；原值未投影则不是每个来源都已证实。**登记的 67 个 A/B 公开来源中，65 个为 `READY_SOURCE_LOCAL`。本轮逐一读取这 65 个来源在[状态表](../../data/data-lake-20261115/02-scientific-evidence/20261025-topology-status.csv)指定的证据回执：65/65 可读，65/65 有明确的未覆盖范围或语义 HOLD。另对 63 个来源读取了一条当前侧表记录或来源文件/分片登记行；AFDB50 与 STITCH 当前源存储读取超时，使用其既有独立审计中保存的具体样本。完整的[65 源抽样索引](/nas/nas8/users/wzc/audits/d1-ready-topology-sampling-20261026/spotcheck-index.csv)区分记录、文件登记与既有审计样本。**这些检查均不能误称为 65 个来源的原始字节今日逐条复读。**

其中对 11 个来源/视图作了较深入的字段与关系抽样，覆盖化学、药理、蛋白、核酸、反应、基因组、谱图与本体。观察到多种原值只在原件或 G1 中、拓扑查询只给定位或哈希；同时也看到原值已接入的正例。抽样不是随机分层估计，不能把 11 个例子的比例外推至 65 个来源。[65 源逐项回执表](/nas/nas8/users/wzc/audits/d1-ready-topology-sampling-20261026/receipt-sweep.csv)含每一行的已建范围、HOLD 原因、证据路径与本次读取 SHA；[机器回执](/nas/nas8/users/wzc/audits/d1-ready-topology-sampling-20261026/receipt-sweep.json)说明检查方法。

## 问题与方法

问题是：阿司匹林资料卡暴露的“原件有信息，但第四层不能直接回答”是否为系统性问题？判断分两层：① `READY_SOURCE_LOCAL` 是否真实指向有界的来源内产物及证据；② 抽样实体所需的原值和关系，是否已在查询层显式出现，并保留原件定位。第一层对全部 65 行检查一个登记回执，并读取一条当前侧表记录或来源范围登记；AFDB50 与 STITCH 改用已有审计样本。第二层优先选容易暴露字段和关系边界的来源，逐字段比较选定实际产物及其原件/G1 信息。**第一层的来源文件登记行不能当作分子、论文或实验观测原记录；第二层也不是 65 源逐项字段覆盖率统计。**

2026-10-26 UTC 执行的是只读检查。没有改写任何来源原件、拓扑侧表或 Ready 标记。现有独立审计与本次新抽样分开解释；本次没有重算全来源文件 SHA，也没有复核科学结论的真实性。

## 逐源检查结果

| 检查项 | 结果 | 可以推出什么 |
|---|---:|---|
| A/B 公开来源登记 | 67 | 本轮分母；2 项 `PARTIAL_SOURCE_LOCAL` 不纳入 Ready 抽样。 |
| `READY_SOURCE_LOCAL` | 65 | 逐一读取其登记证据回执并保存 SHA。 |
| 回执可读取与解析 | 65/65 | 登记证据路径没有失效；不是原件逐行复读。 |
| 状态行显式保留 HOLD 边界 | 65/65 | 没有一项声明“完整实体资料卡或科学语义全部通过”；各 HOLD 严重程度不同。 |
| 当前侧表记录或来源文件/分片登记抽样 | 63/65 | 每项的样本键见抽样索引；其中若干项只有文件级定位，不能证明具体实体字段。 |
| 使用既有独立审计样本 | 2/65 | AFDB50、STITCH 的当前源存储读取超时；不冒称今日重新读取原件。 |

一个额外的证据绑定问题：CrossDocked 的第四层 Ready 行当前指向[原包到展开的第 02 层回执](/nas/nas8/users/wzc/audits/d1-crossdocked-archive-l2-20261025/full_archive_l2_audit.json)，它单独不能证明该行列出的全部第四层候选关系。第四层另有[坐标和伴随候选审计](/nas/nas8/users/wzc/audits/d1-topology-crossdocked-unreferenced-20261025/extra_gnina_companion_index_audit.json)，但状态表的单一证据指针应补成覆盖对应断言的回执集合。本轮未因此改动既有 Ready 状态。

## 实际查询产物抽样

| 来源与选定样本 | 当前可查询内容 | 未达到实体资料卡要求的部分 |
|---|---|---|
| PubChem 2D：CID 2244，SDF 序号 2095 | [结构侧表](/nas/nas7/AI4AI/experiments/data/20261022_resource_expansion/pubchem-graphs/Compound_000000001_000500000/part-000000.parquet)有字节范围、原记录 SHA、结构 SMILES；本地从该 SMILES 计算出 `C9H8O4`、`180.159 g/mol`、`BSYNRYMUTXBXSQ-UHFFFAOYSA-N`。 | [第四层入口](/nas/nas8/users/wzc/audits/d1-topology-pubchem2d-seven-20261025/query.py)未显式投影这三个值及计算规则。尚未核对原 SDF 是否也有独立原生属性字段。 |
| ChEMBL 37：CHEMBL25，activity 1724150/1724154 | [实体和观测](/nas/nas7/AI4AI/experiments/data/20261025_d1_topology_expansion_v1/chembl37/independent-audit.json)有与人 COX-1/2 相关的来源内实验；条件为 30 µM、21.9%/15.7% 抑制。 | 原库的 `drug_mechanism`、`drug_indication` 未进[第四层入口](/nas/nas8/users/wzc/audits/d1-topology-expansion-20261025/query.sql:81)；CID 2244 到 CHEMBL25 未有已审 `same_as`。实验不能外推无条件机制。 |
| PubChem 描述：第 1 页第 0 条、CID 180 | [G1 记录](/nas/nas7/AI4AI/experiments/data/20261023_pubchem_description_native_g1/full-v1/run0/page-0001.jsonl)保留 `annotation_json`，其中有 `Description`；[第四层记录](/nas/nas7/AI4AI/experiments/data/20261025_d1_topology_additional_sources_v1/pubchem_description/source_records.parquet)只含来源、注释 ID 和链接 CID 等元数据。 | 描述原文未在这一查询视图中投影；文本事实仍未逐条验证。 |
| MolTextNet：原生 ID 1 | [来源内侧表](/nas/nas7/AI4AI/experiments/data/20261025_d1_topology_additional_sources_v1/moltextnet/source_records.parquet)有结构、描述哈希与长度、原文位置。 | 描述原文不在这张侧表中，需要回源读取；文本事实未验。 |
| UniRef50：首条 UniRef50_A0ACN6ENM0 | [查询库](/nas/nas8/users/wzc/audits/d1-topology-protein-expansion-20261025/uniref50/topology.duckdb)有代表引用、序列 SHA 与长度、原件字节位置。 | 查询表没有序列原文；完整成员及跨源蛋白身份也不在已建范围。 |
| RNAGenesis：GSM3130435 第 1 行 | [来源表](/nas/nas7/AI4AI/experiments/data/20261025_d1_topology_rnagenesis_v1/source_records.parquet)有 UTR SHA、长度、原行定位。 | UTR 字符串不在此表；跨 GSM 的同字符串组不等于测量可合并。 |
| Rhea：RHEA:10000 的 RDF 左侧参与者 | [系数侧表](/nas/nas7/AI4AI/experiments/data/20261025_d1_topology_repairs_v1/rhea_rdf_coefficients/reported_coefficients.parquet)直接保留原文系数 `1`、参与 URI 与 RDF 元素序号。 | 这项字段投影已具备；但不能由此推断全部反应配平或其他视图等价。 |
| GO：GO:0000001 | [术语](/nas/nas7/AI4AI/experiments/data/20261025_d1_topology_go_v1/terms.parquet)保留名称， [显式边](/nas/nas7/AI4AI/experiments/data/20261025_d1_topology_go_v1/edges.parquet)保留 `is_a → GO:0048308` 与原行。 | 这项来源内查询已具备；祖先闭包、GOA 与跨视图身份另验。 |
| ENCODE SCREEN：EH38D4327497 | [cCRE 记录](/nas/nas7/AI4AI/experiments/data/20261025_d1_topology_encode_screen_v1/ccre_records.parquet)有 GRCh38 坐标、类别与原行 SHA；[空间候选](/nas/nas7/AI4AI/experiments/data/20261025_d1_topology_encode_screen_v1/spatial_candidates.parquet)保留几何关系。 | 空间重叠不能升级为靶基因调控事实；这是语义边界，并非坐标字段缺失。 |
| GNPS：gnps-all 第 1 条谱 | [谱来源记录](/nas/nas7/AI4AI/experiments/data/20261025_d1_topology_gnps_v1/source_records.parquet)有峰数、结构键和原件字节位置；[ChEBI 候选边](/nas/nas7/AI4AI/experiments/data/20261025_d1_topology_gnps_v1/candidate_edges.parquet)可查。 | 谱图质量与跨源化合物身份未确认；候选边不能写成已证实同一物。 |
| MoleculeNet：BBBP.csv 第 1 行 | [SQLite 来源表](/nas/nas8/users/wzc/audits/d1-topology-moleculenet-20261025/moleculenet-topology.sqlite)保留原值 JSON 和 SMILES；计算键候选另表可查。 | 原值投影已具备，任务标签和单位的科学解释仍待验。 |

## 判断与下一步验收条件

观察支持一个**架构层面的普遍缺口**：现有 Ready 多数是记录、定位、来源内边的技术状态，而非面向实体的“属性值＋关系＋条件＋逐字段证据”查询契约。缺口形式不同：有的是原值未投影，有的是跨来源身份未定，有的是候选关系不能升级为科学结论。Rhea、GO、ENCODE、MoleculeNet 的样本说明不能把全部 Ready 一概判为“字段没建好”。

在宣称某个来源能生成 D1 训练用实体资料卡前，应为选定任务列出必需字段，对每项回答完成“查询值→原字段或计算规则→原记录定位”的回源检查；跨源关系要单独验身份、证据与语义。下一轮若要估计**65 个来源中原值未投影的真实比例**，须按每个来源选定一个任务和记录、实际回读原件并比较投影；本轮 11 个有目的样本不提供该比例。
