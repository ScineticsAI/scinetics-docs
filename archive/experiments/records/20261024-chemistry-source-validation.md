# 非蛋白化学来源的路径、内容与候选关联复核

状态（2026-10-24 UTC）：执行中。本轮以原始来源为起点，先核路径及冻结范围，再复核原生解析回执，最后生成带来源定位的候选关系。此前的 ZINC20、STITCH 等全量解析结果仍按各自原有实验的分母验收；本轮不重复解析以凑计算量，也不宣称这些来源已经完成科学实体合并。

## 问题与方案

问题是：化学、分子与配体侧原始数据是否都有可读的精确路径、内容校验及可回指的来源内关系；目前哪些证据足以支持跨来源分子候选链接？

以 `data_lake/g0-g1-source-queue.csv` 的非蛋白化学来源和 NAS4 项目派生视图为范围。原始文件、解包视图、硬链接、回执输出和 D0 文档分开登记，不重复计数。路径核对记录 storage domain、绝对路径、文件类型、大小、可读性和已有冻结 manifest；路径存在不等于内容正确。内容校验优先核 frozen manifest 与逐文件源 SHA/EOF、输出哈希、记录守恒及异常隔离；有历史独立审计者先验回执并抽核，不重跑数十亿行。候选关联只接受来源显式 ID、来源内结构断言或两端可回指的等值键；InChIKey、CID、ZINC ID、蛋白 ID 不因字符串相同自动升格为全局实体等价。

优先序：① PubChem CID 四表的未闭合 `CID-SMILES` 与其余三表回执；② PubChemQC 隔离克隆中源/计算 InChIKey 0/1000 匹配的字段语义诊断，诊断前不得生产导出；③ jglaser/binding_affinity 与 Open-AlphaSeq 精确原件定位（未定位前不以 D0 替代）；④ PubChem 2D/3D/月度与 ZINC、PCQM 的 CID/结构候选桥及冲突账本；⑤ CrossDocked 的配体路径、NAS4 `lig_labels`/`complex` 项目派生视图。STITCH 与 BindingDB 已有大规模规则候选关系及独立审计，先复核其边界，后续只补未覆盖的分子端。

`CrossDocked` 本轮仅纳入配体侧和 `.types` 显式文件关系，受体结构/序列不在本轮；`BindingDB` 和 `Open-AlphaSeq` 涉及蛋白端，仅核化合物或来源路径，不展开蛋白身份。PubChem 描述文本交给文本来源任务。项目预测标签不是实验真值。所有异常保留原始定位和分类。

运行前检查 H100 目标节点空闲 CPU、NAS1/NAS5/NAS7 空间与已有生产进程；普通持久任务以独立 run ID、冻结输入 manifest 和资源门槛启动。计算效率以有效闭合源文件/记录每秒和错误率衡量，不以 CPU 利用率本身为目标。若读盘成为瓶颈，限制并发。长时任务每分钟写机器可读状态、失败与续跑回执，不靠 Codex 逐条处理。

通过条件按来源分别判定：G0 为精确原件路径和内容身份有依据；G1 为冻结全源范围 EOF、源/产物哈希、记录数和异常账本独立复核；候选关系为每条边可回指两端源记录及规则版本、全量分母与未命中/多值冲突可复算。未定位、原件损坏和语义冲突保持明确阻塞；不把局部通过说成所有化学来源通过。

## 初始证据与缺口

已通过历史独立解析审计的范围：PubChem 3D installed 7,127 个 SDF、月度 242 文件、PCQM4Mv2 原始 train SDF、ZINC20 2D 8,550 文件/3D 49,799 原包、STITCH 四表、BindingDB 原始记录与候选链、CrossDocked 42 个 `.types` 文件。其科学实体身份和 D1 准入仍未验收；ZINC 全源正式输出 SHA 审计见[最终报告](../../../experiments/20261024-zinc20-final-coverage/PLAN.md)。

待闭合：`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-cid-current` 的 `CID-SMILES` 仍在生产读取，不能把前三张 EOF 当四张完成；PubChemQC 仅有隔离克隆 1,000 行 pilot，源/计算 InChIKey 0/1,000 匹配；jglaser/binding_affinity 与 Open-AlphaSeq 只有历史登记，没有本地精确原件路径。NAS4 `/nas/nas4/caiqingran/data/lig_labels` 的 64 个 JSONL/22,948 行及相邻 `/nas/nas4/caiqingran/data/complex/manifest.json` 的 22,948 个键已有项目派生视图审计，不能计为新的外部实验来源。

以上是开工时证据，不替代本轮复核回执。后续每次 attempt 附 UTC 时间、代码/输入身份、实际配置、完成量、错误、独立复核及下一步；旧失败回执保留，不静默改写。

## 15 个来源/视图的精确路径矩阵（2026-10-24 05:21 UTC）

`G1` 表示指定冻结范围的原生解析；候选关系不等于全局分子身份。路径栏是 H100 存储域的当前本地路径，未定位项明确保留空缺。

2026-10-24 05:51 UTC 另生成了可机器读取的[90,585项逐文件绝对路径账本](/nas/nas1/shared/wzc-chem-bridge-20261024/legacy-chemical-15-absolute-paths.jsonl)和[逐来源分母/缺口摘要](/nas/nas1/shared/wzc-chem-bridge-20261024/legacy-chemical-15-absolute-paths-summary.json)：由下列冻结 G0 清单及当前目录元数据汇成，仅做路径/stat，不重复读取 TB 级内容；纳入 PubChem 3D 恢复尾部284项、CID-PMID 单列、PubChemQC 提取 PG 目录1,432文件与 caiqingran complex 22,949文件。当前账本所列路径 90,585/90,585 可见；这只是**路径差集0**，不代表 PubChemQC 历史原包同一性或 CrossDocked `.types` 所引用的全部坐标文件已逐条列入。jglaser/Open-AlphaSeq 是新固定 revision 快照，caiqingran 是项目派生视图；这些边界在摘要 `known_scope_gaps` 保留。

**PubChemQC 原包路径补录（06:50 UTC）。** NAS6接收的24,986,729,272 B tar.xz 已与传输SHA、历史登记和[全成员独立终审](/nas/nas1/shared/wzc-pubchemqc-archive-audit-20261024/member-full-a2/independent-finalizer.json)核对；原包1,432个常规文件与NAS5解包视图逐字节映射PASS。上述逐文件账本另增1条 `received-original-archive`，现为**90,586/90,586路径可见**；PubChemQC 项从原先1,432个解包视图变为1个接收原包+1,432个视图路径，独立重读账本确认无重复绝对路径。此补录只关闭原包位置和成员映射缺口，官方发布方校验值未知，PostgreSQL表内3,982,415条历史记录与化学语义仍待G1。原05:51数字保留为当时快照，不代表更新后的分母。

| 来源/视图 | 当前本地原件或源视图路径 | 路径与内容验收边界 | 关联下一步 |
|---|---|---|---|
| PubChem 全量 2D SDF | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-2d` | 359 包的 v10 候选登记与只读审计闭合；原包/展开视图须按现有回执分辨 | CID 与 3D/属性表按版本候选关联，保留记录定位 |
| PubChem 3D 单构象 | `/nas/nas4/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-3d-installed` | 7,127 个 SDF、101,868,439 行的两次互斥 attempt G1 独立审计通过 | 与 2D 的 CID/结构断言对照，冲突隔离 |
| PubChem 月度 SDF | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-monthly` | 242 文件 G1 审计通过，159,145 接受/119 隔离 | 与全量版按快照时间分层，不覆盖旧值 |
| PubChem CID 辅助表 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-cid-current`；CID-PMID 为 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-cid-pmid-retained/CID-PMID` | CID-Date/IUPAC/Title 已 EOF；CID-SMILES 仍在读；CID-PMID 独立 G1 审计通过 | 四表全部闭合后按 CID 保留来源字段候选边 |
| PCQM4Mv2 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pcqm4mv2/pcqm4m-v2-train.sdf` | 3,378,606 行 G1 审计通过，56 隔离 | 原生 ID 与结构键分立，核 PubChem 候选冲突 |
| PubChemQC JCIM2017 B3LYP | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchemqc` | 提取 PG 目录可读，历史原始归档身份待证；隔离 PG12 克隆仅 1,000 行 pilot，`strip` 后 927/968 计算键相符、41 真冲突、32 无计算键 | 比较时去尾随空白，保留原值；41 冲突另查表示，不启动全库实体合并 |
| ZINC20 2D | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/2D` | 8,550/8,550 原文件 G1 与正式输出哈希审计通过 | 4,275 组 `.smi`/`.txt` 行级候选桥，再查 3D |
| ZINC20 3D | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/3D` | 49,799/49,799 原包 G1 与正式输出哈希审计通过；NAS5 展开目录仅为视图 | ZINC ID 与 InChIKey 组合候选，不按构象数合并 |
| BindingDB | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/bindingdb` | 原始记录及来源内候选证据已审计；多链分指仍有冲突 | 本轮只核配体端，不做蛋白身份 |
| STITCH v5.0 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/stitch` | 四表 G1 与精确化学来源键候选统计审计通过 | flat/stereo、alias、CID 后缀保留独立角色 |
| jglaser/binding_affinity | `/nas/nas1/shared/wzc-missing-hf-raw-20261024/jglaser__binding_affinity/11e49b7ece33d62afd7f65bc05ce60ad37f9ba7b/data/all.parquet` | **本轮新建**固定官方快照，227,593,647 B、1,836,729行，G0+Parquet EOF独立审计通过；不证明D0旧版同源 | 配体侧规则 G1，蛋白端不处理 |
| Open-AlphaSeq | `/nas/nas1/shared/wzc-missing-hf-raw-20261024/aalphabio__open-alphaseq/3fb6b28b3ee758a7dfeaca5f14949dc505e90fda/data/YM_*/data.parquet` | **本轮新建**九配置固定官方快照，44,292,448 B、1,705,908行，G0+Parquet EOF独立审计通过；不证明D0旧版同源 | 仅路径/内容验收；PPI 蛋白身份不在本轮 |
| CrossDocked2020 v1.3 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked`；结构补充根在 NAS2 | 42 个 `.types` 和双端路径 G1 审计通过；坐标可读性未验 | 本轮只核配体侧结构定位 |
| caiqingran `lig_labels` | `/nas/nas4/caiqingran/data/lig_labels` | 64 JSONL、22,948 行项目预测标签 G1 审计通过；不是外部实验真值 | 依据 `idx` 回连项目 manifest，保留模型来源 |
| caiqingran `complex` | `/nas/nas4/caiqingran/data/complex/manifest.json`；相邻 22,948 PDB | 22,948 manifest 键与 `lig_labels` 全匹配；PDB 坐标未全量验收 | 配体路径只作项目内候选，不处理受体身份 |

逐文件路径清单与分母证据（均在 H100 存储域）：PubChem 2D 的 359 项以 [v10 来源登记回执](/nas/nas7/AI4AI/experiments/data/20261023_pubchem_remaining_v1/registration-v10/registration-receipt.json)及其 `query-manifests.json`、旧登记共同界定，不能把后五份续接当额外来源；3D 的 [前 6,843 项](/nas/nas7/AI4AI/experiments/data/20261023_pubchem3d_rules/source-manifest.json)和[尾部 284 项](/nas/nas7/AI4AI/experiments/data/20261023_pubchem3d_rules/recovered-tail-source-manifest-20261023-a1.json)互斥；月度 [242 项清单](/nas/nas7/AI4AI/experiments/data/20261023_pubchem_monthly_rules/source-manifest.json)；CID 四表 [stat/SHA 清单](/nas/nas7/AI4AI/experiments/data/20261023_pubchem_cid_rules/source-manifest.json)，另有 CID-PMID 的独立回执；PCQM4Mv2 单源 [生产回执](/nas/nas7/AI4AI/experiments/data/20261023_pcqm4mv2_rules/production/pcqm4mv2.receipt.json)；ZINC 2D [8,550 项清单](/nas/nas7/AI4AI/experiments/data/20261023_zinc20_2d_rules/source-manifest.json)和 3D [49,799 项清单](/nas/nas7/AI4AI/experiments/data/20261023_zinc20_3d_rules/archive-manifest.jsonl)及[并集审计](../../../experiments/20261024-zinc20-final-coverage/report.json)；BindingDB [单源输入冻结](/nas/nas7/AI4AI/experiments/data/20261022_bindingdb_relations/production/inputs.json)；STITCH [四表清单](/nas/nas7/AI4AI/experiments/data/20261023_stitch_relations/receipts/source-inventory.json)；CrossDocked [42 项 `.types` 清单](/nas/nas7/AI4AI/experiments/data/20261023_crossdocked_relations/scope-manifest.json)；项目标签 [64 项 JSONL 清单](/nas/nas7/AI4AI/experiments/data/20261023_nas4_discovered_project_data/lig-labels-manifest.json)和[complex 文件清点](/nas/nas7/AI4AI/experiments/data/20261023_nas4_discovered_project_data/complex-inventory.json)。

**开工时** jglaser/binding_affinity 与 Open-AlphaSeq 没有逐文件本地清单，缺口为 **2/15 项**；仅有历史来源计数，不能据此填入物理文件数或 G0 通过。2026-10-24 05:00 UTC 对维护的原始数据根、`/nas/nas8/users/wzc/.cache`、NAS1 共享区和 NAS7 AI4AI 作限定深度文件名搜索，没有命中这两个来源的原件名；该搜索非全盘内容扫描，不能证明原件不存在。下文记录固定官方 revision 新快照落地后，这两项新快照的物理路径差集已变为 0；历史实际消费文件同一性仍未确认。

**新原始快照方案（开工前冻结）。** 对缺路径的两项从发布者 Hugging Face 仓库按确切 commit 建 NAS1 新快照，明确不冒充旧历史副本：jglaser `jglaser/binding_affinity@11e49b7ece33d62afd7f65bc05ce60ad37f9ba7b` 的 `data/all.parquet` 一项；A-Alpha Bio `aalphabio/open-alphaseq@3fb6b28b3ee758a7dfeaca5f14949dc505e90fda` 的九个 `YM_*/data.parquet`。官方 API 与固定 revision 的 README/许可、逐文件 HEAD 的 LFS SHA-256/大小冻结为 [10 项下载清单](/nas/nas1/shared/wzc-chem-bridge-20261024/missing-hf-source-manifest.json)，合计 271,886,095 B；NAS1 05:02 UTC 可用约 3,268 GiB，预留线 3,000 GiB，预算足够。下载使用断点续传到 `.partial`，逐文件完整大小/SHA与上游 LFS 对照后原子命名；对 Parquet 再验 footer、行数、schema，独立重算落地 SHA。失败保留 partial 和错误回执。jglaser 仓库脚本声明 BSD two-clause，但数据卡未给明确 license 字段；Open-AlphaSeq 仓库 `LICENSE` 为 MIT、数据卡同样未给 license 字段，后续训练准入还需单独确认来源及派生数据权利。Open-AlphaSeq 只补原始路径和文件内容，不做本轮蛋白实验身份关联。

**新快照完成（2026-10-24 05:08 UTC）。** [下载回执](/nas/nas1/shared/wzc-chem-bridge-20261024/missing-hf-download-complete.json)记录10/10文件、271,886,095 B逐文件本地 SHA 与固定 revision 的 LFS SHA 一致；[独立审计](/nas/nas1/shared/wzc-chem-bridge-20261024/missing-hf-independent-audit.json)重新哈希全部文件、逐批读 Parquet 至 EOF，10/10 PASS，合计3,542,637行。其中 [jglaser 原件](/nas/nas1/shared/wzc-missing-hf-raw-20261024/jglaser__binding_affinity/11e49b7ece33d62afd7f65bc05ce60ad37f9ba7b/data/all.parquet) 为1,836,729行；[Open-AlphaSeq 根](/nas/nas1/shared/wzc-missing-hf-raw-20261024/aalphabio__open-alphaseq/3fb6b28b3ee758a7dfeaca5f14949dc505e90fda/data) 九文件合计1,705,908行，均与历史行数吻合。现在“本地原件未定位”差集从2项降为0项，前提是这些是**新建的官方快照**，并没有证明历史 D0 实际消费的是同一 commit/内容。Open-AlphaSeq 的两个蛋白序列字段空值保持原值，不纳入本轮蛋白关系验收。此处旧记的 7,539 仅是 `YM_0005` 单配置的空角色数；2026-10-25 第 04 层[全 9 配置独立扫描](/nas/nas8/users/wzc/audits/d1-topology-protein-structure-20261025/verification.json)核得全源 786,408 个空序列角色（`mata_sequence` 7,479、`matalpha_sequence` 778,929）。

## Attempt 4 方案：jglaser 配体侧规则关系

对已独立读到 EOF 的固定 `data/all.parquet` 按物理行号提取 `smiles`，用 RDKit 2026.09.1 生成 canonical isomeric SMILES/InChIKey；输出原始字符串 SHA、行号、来源键和原数值字段的候选索引，解析失败或无键保留 review。源 `seq` 是实验参与者但本轮不建立蛋白身份。该文件是上游**已经预处理的多来源汇编表**，同一蛋白—配体可能有重复或来源重叠；行级关系不解释为独立实验，也不把 `smiles_can` 与当前 RDKit 不同直接判作源错误。

先固定前10,000行做效率/结构 pilot：9,999行 RDKit parse 通过、9,996行可得 InChIKey，1条 parse 失败、3条无 InChIKey；计算 canonical SMILES 与源 `smiles_can` 存在差异，需在产物中保留显式标记。单进程实际计算耗时8.34秒，不包含全量来源读/输出；正式并发需以同一固定样本的独立输出核验后再定。全量门槛为1,836,729行恰好覆盖，accepted+review守恒，每批 Parquet/receipt SHA闭合、抽样原始行值可复读；后续与 PubChem/ZINC 按结构键建立的仍仅是候选边，并单列异构体/盐、重复和冲突。

**分层 pilot 与生产。** 从源固定批序号0、46、92、138、183取5批，合计46,729行；4个 RDKit worker 实测12.50秒，46,723个可得 InChIKey 的配体候选、6个 review（3条解析失败、3条无键），2,144条来源 `smiles_can` 与当前 canonical 表示不同，单列标记而不改原值。[5批输出独立审计](/nas/nas1/shared/wzc-chem-bridge-20261024/jglaser-ligand-pilot-5/independent-audit.json)复核来源行号、原 SMILES SHA、亲和力数值、输出 SHA/行数与每批3个 RDKit 抽核，5/5批通过、0错误。2026-10-24 05:12:27 UTC 在 node-3 启动 enabled/active `jglaser-ligand-g1-audit.service`，16 worker；先覆盖184批全源，随后服务自动执行同一独立审计，失败会保留批回执并在60秒后恢复。阶段状态在 `/nas/nas1/shared/wzc-chem-bridge-20261024/jglaser-ligand-production-stage.json`，正式独立回执预计写 `jglaser-ligand-production/independent-audit.json`。**截至启动时只是运行中，不能宣称全量 G1 通过。**

**正式闭合（2026-10-24 05:14 UTC）。** [184批独立审计](/nas/nas1/shared/wzc-chem-bridge-20261024/jglaser-ligand-production/independent-audit.json) `pass=true`：原始1,836,729行全部来源行号闭合，1,836,713行有计算 InChIKey 候选，16行 review（6行 RDKit 解析失败、10行无键）；37,920行源 `smiles_can` 与当前计算 canonical 表示不同，均保留源值/差异标志，不静默排除。每批输出 SHA、来源 SMILES SHA 与数值重读、每批3个 RDKit 固定抽核通过，0审计错误。范围仅是该上游汇编 Parquet 的**配体字段规则解析**，不等于实验独立性或蛋白—配体关系验收。

## Attempt 5 方案：jglaser 配体键与 STITCH 化学键候选桥

只有 jglaser 全184批独立审计通过，才使用其 `accepted` 的计算 InChIKey；STITCH 仅使用已完成四表审计中的 `chemicals.inchikeys.v5.0` 68,373,241行原生表。先在 jglaser 键集合内按哈希排序冻结1,000个不同键，以**完整 STITCH 表**做等值连接 pilot，记录命中/未命中、一个键对应多个STITCH化学ID的歧义与输出/来源定位。通过后用全部不同 jglaser 键做全表连接，输出 `jglaser_key`、STITCH `flat_chemical_id`、`stereo_chemical_id`、`source_cid`、STITCH来源字节范围；每条 jglaser 来源行可按其原行号和键回连。只报告字符串结构键候选：不能据同一InChIKey把不同构象、盐形式、立体化学版本或实验观测合并。全量门槛为两侧原生分母和来源哈希已验、输出Parquet哈希/行数独立复核、未命中和多目标数可复算、固定原TSV字节跨度抽核一致。pilot 不拿来当全量覆盖结论。

**pilot 与执行。** jglaser G1 有977,540个不同计算键；按键哈希冻结1,000个不同键，完整扫描已审计 STITCH InChIKey 68,373,241行，638条精确字符串候选边涉及636个 jglaser 键，364键未命中，2键对应多个 STITCH ID 元组。[pilot独立审计](/nas/nas1/shared/wzc-chem-bridge-20261024/jglaser-stitch-pilot-1000/independent-audit.json)重算输出 SHA、全部键等值与分母、16条 STITCH 原始 TSV byte span，0错误。2026-10-24 05:15:32 UTC 在 node-3 启动 `jglaser-stitch-full-bridge.service`（16 DuckDB 线程）；范围为全部977,540个不同 jglaser 键与完整 STITCH 表，服务完成连接后自动执行同样的独立审计。正式回执预期 `/nas/nas1/shared/wzc-chem-bridge-20261024/jglaser-stitch-full/receipt.json` 与 `independent-audit.json`；启动时全量仍未通过。

**全量候选闭合（2026-10-24 05:15 UTC）。** [正式回执](/nas/nas1/shared/wzc-chem-bridge-20261024/jglaser-stitch-full/receipt.json) 和[独立审计](/nas/nas1/shared/wzc-chem-bridge-20261024/jglaser-stitch-full/independent-audit.json)均通过：jglaser 977,540个不同计算键中613,675键在 STITCH 完整 InChIKey 表命中、363,865键未命中；输出617,366条精确字符串候选行。3,096键指向多个 STITCH ID 元组，保留全部 flat/stereo/source CID 原值。审计重算正式输出 SHA、全部边的两侧键相等、命中计数与16条原始TSV字节范围，0错误。该结果只覆盖**结构键字面关系**；同键多条实验、上游样本重叠、立体/盐/互变异构差异及D1准入仍未验收，不能说617,366个分子实体已经合并。

## Attempt 6 方案：jglaser 配体与 PCQM4Mv2 的重原子键候选桥

PCQM4Mv2 原生 SDF 的 3,378,606 条记录已独立验收，规则解析产物含 3,378,550 条 accepted 与 56 条 review；其中 `inchikey_heavy_atoms` 来自 RDKit 2025.03.5 的重原子图。jglaser 配体解析用 RDKit 2026.09.1 生成原始 SMILES 对应的计算 InChIKey。两种制备口径并不完全相同，因此仅把**完全相同的字符串**报告为跨源候选键，不能把不命中判作不同实体，亦不能把命中判作相同实验或相同构象。

先冻结两侧独立审计回执和输出 SHA，按 jglaser 键哈希固定 1,000 键 pilot，并扫描 PCQM4Mv2 **全量** accepted JSONL；核每个候选的 PCQM 原记录 ID、物理行号、SDF 字节范围与两侧键。pilot 的输出 SHA/行数及固定抽样源行由独立脚本复算，才能升级到 jglaser 全键范围。正式产物需保留全部未命中与多值候选统计，独立审计重算两侧输入身份、输出全部等值关系、原始 PCQM 来源行与固定抽样 SDF byte span；仅候选桥验收，不涉及源 `source_title` 指向的旧 PubChemQC 文件身份。

**pilot 与生产启动（2026-10-24 05:20 UTC）。** 1,000 个冻结 jglaser 计算键与 PCQM4Mv2 全部 3,378,550 条 accepted JSONL 对照，产生15条精确字符串候选，涉及6个 jglaser 键；2个键命中多条 PCQM 记录。[pilot 独立审计](/nas/nas1/shared/wzc-chem-bridge-20261024/jglaser-pcqm-pilot-1000/independent-audit.json)重算键集合来源、输出SHA、PCQM全量输入SHA、每条候选的原 JSONL 字段及15条原 SDF byte span，0错误；同时检查源中每个入选键恰有一条输出，防止漏边。`jglaser-pcqm-full-bridge.service` 于05:20:01 UTC在node-3启动，先跑977,540个 jglaser 不同键的正式连接，随后自动独立全量复核；[运行身份](/nas/nas1/shared/wzc-chem-bridge-20261024/jglaser-pcqm-full/execution-identity.json)冻结代码SHA及pilot审计SHA，[进度](/nas/nas1/shared/wzc-chem-bridge-20261024/jglaser-pcqm-full/state.json)按100,000行写入。正式全量尚未验收。

**正式闭合（2026-10-24 05:21 UTC）。** [全量回执](/nas/nas1/shared/wzc-chem-bridge-20261024/jglaser-pcqm-full/receipt.json)与[独立审计](/nas/nas1/shared/wzc-chem-bridge-20261024/jglaser-pcqm-full/independent-audit.json)均通过：977,540 个 jglaser 计算键中 9,180 键命中 PCQM 的重原子 InChIKey，968,360 键未命中；有 13,611 条来源可追溯候选边，1,412 个键对应多条 PCQM 记录。审计复核全部3,378,550条 PCQM accepted 输入的SHA与 EOF、每个命中和应命中键的边守恒、输出SHA、16条源SDF字节区间与原记录SHA，0错误。此处低命中率不能解释成实体差异，因为两侧计算口径及样本域不同；13,611 条也不代表独立实验或分子实体数量。

## Attempt 1：ZINC20 2D 双视图候选桥

固定 4,275 组同 tranche 的 `.smi`/`.txt`，每条来源记录按源 ordinal 与 native ZINC ID、RDKit 计算 InChIKey 对照。accepted/review 两路按 ordinal 重新归并，输出每组可回指的 `[ZINC ID, ordinal, InChIKey]` 候选边及不一致账本；记录级来源位置仍在已审计的两份原始投影中。候选边只说明两份 2D 来源视图逐行一致，不将其强并为全局化合物，也不涉及 3D 结构身份。

分层 pilot 8 组（范围含 1 行至 7,874,853 行的文件对）已完成：8,784,004 行双侧 accepted 精确对应，14,647 行任一侧 review，ordinal 单侧缺失、同 ordinal ZINC ID 不同、ID 相同但计算 InChIKey 不同均为 0。原输入四类压缩输出逐文件 SHA 与既有正式回执一致；[独立复核](/nas/nas1/shared/wzc-chem-bridge-20261024/pilot-stratified-8/independent-audit.json)再读输出 gzip、重算 SHA 与行数及双侧计数，8/8 通过、0 审计错误。修改仅为 NAS1 3,000 GiB 空间保护后，1 组 smoke 同样通过独立审计。

正式任务 2026-10-24 05:02:14 UTC 在本机 node-3 启动两个 enabled 的用户服务：`zinc2d-pair-bridge-shard0.service` 与 `zinc2d-pair-bridge-shard1.service`，启动检查均 active/running、重启次数 0；各 24 CPU worker，按名称哈希分片 2,182/2,093 组，交集 0、并集 4,275。每组完成写独立回执与压缩输出 SHA，异常写 `state.json`；进程失败后服务 60 秒再试，已完成组需先复核输出 SHA 才会跳过，未闭合 partial 改名保留。空间保护线 3,000 GiB，低于门槛则停止写入并保留失败证据。代码 SHA-256 `0dd97fdda292ffe6922b504bacd7431d7396c1eaaf526e5c5005b8f713dca5a6`；[shard0 scope](/nas/nas1/shared/wzc-chem-bridge-20261024/production-shard0/scope.json)、[shard1 scope](/nas/nas1/shared/wzc-chem-bridge-20261024/production-shard1/scope.json)。**生产启动并不等于完成**；两片 EOF 后必须运行独立全量输出哈希、行数和互斥/并集审计，并处理 review 与冲突，才可提升候选桥状态。

`zinc2d-pair-bridge-finalize.timer` 已 enabled/active，每五分钟核两片完成状态；只有 4,275 组分片并集/交集满足门槛时才运行独立全量审计，最终机器回执将写 `/nas/nas1/shared/wzc-chem-bridge-20261024/final-audit.json` 或 `final-audit-failed.json`。当分片有错误或未闭合时不把计时器活动视为审计完成。

**全量来源桥生成完毕，独立复核中（2026-10-24 05:22 UTC）。** shard0 2,182/2,182 与 shard1 2,093/2,093 对均写出回执，错误 0；最后完成的是 shard1 的 `2D/CD/CDAE` 大组。05:21:25 UTC 自动触发审计，发现最终验证原本顺序扫描两个分片、共约18亿行 JSON 会长时间占用单核，于05:22 UTC 停止该次未完成扫描并改为两片**并行独立扫描**、每100组写原子进度回执，然后重启同一全量审计。审计脚本 SHA-256 为 `1b045f3bc14d22921c705b56add2c4294b29c679344ebb989dce99294face949`，finalizer 为 `2d04a47479bdf106a7cb166054b510a6878e24a59b8ba9b10efe80030f8b0b85`。候选产物和输入身份均未改，已完成的正式组回执未重写；审计仍需最终 `final-audit.json` PASS 才能验收。[shard0进度](/nas/nas1/shared/wzc-chem-bridge-20261024/production-shard0/independent-audit-progress.json)和[shard1进度](/nas/nas1/shared/wzc-chem-bridge-20261024/production-shard1/independent-audit-progress.json)可查。

## Attempt 2：PubChem CID 已闭合三表独立复读

`CID-Date`、`CID-IUPAC`、`CID-Title` 已有正式 gzip 输出而全任务 `CID-SMILES` 仍运行。2026-10-24 05:03:15 UTC 在本机 node-3 启动 `pubchem-cid-three-independent-audit.service`（启动检查 active/running、PID 2326724，3 个读流线程），仅对前三表重算原始文件 SHA/字节、读源至 EOF 计行、读压缩输出至 EOF 验 CRC 和行数；每表需 `source_rows = accepted_rows + review_rows`。结果路径 `/nas/nas1/shared/wzc-chem-bridge-20261024/pubchem-cid-three-audit/report.json`。这不检验每行语义，也不替代四表生产最终回执；不读取正在写入的 `CID-SMILES.partial`。

**独立复读结果。** [三表报告](/nas/nas1/shared/wzc-chem-bridge-20261024/pubchem-cid-three-audit/report.json) `pass=true`：CID-Date 124,664,206行、CID-IUPAC 123,762,515行、CID-Title 124,664,206行，三表各自原件 SHA/大小与冻结清单一致，压缩输出完整解压至 EOF、gzip CRC 及 accepted+review 行数守恒，review 均为0。审核范围不包括正在写入的 CID-SMILES，亦未逐行独立重算化学字段语义。

**CID-SMILES 延迟审计托管（2026-10-24 05:23 UTC）。** 生产仍处理源文件，不能读取 `.partial` 当正式产物。已启用 `pubchem-cid-smiles-independent-audit.timer`，每10分钟检查正式 `production/receipt.json`、`CID-SMILES.jsonl.gz`、review gzip 三者全部存在后才启动只读审计；独立重算源文件冻结 SHA/字节与 EOF 行数、完整解压两份 gzip 验 CRC/行数/压缩文件 SHA，再与生产回执的 per-table 行数/哈希交叉核对。未闭合时仅写[等待状态](/nas/nas1/shared/wzc-chem-bridge-20261024/pubchem-cid-smiles-independent-audit/state.json)，完成后生成 `report.json`。这只闭合 G1 物理与记录守恒，不代表化学语义独立复算或四表 CID 实体合并。

**CID 四表/保留表对账（06:35 UTC）。** 独立回执确认 CID-Date 124,664,206行、CID-IUPAC 123,762,515行、CID-Title 124,664,206行均通过来源SHA、源/产物EOF和gzip CRC/行数核对；保留的 CID-PMID 是另一独立 attempt，51,878,601行、519个Parquet分片与独立输出审计已PASS。唯一仍未闭合的是 CID-SMILES：06:35 UTC 的生产指标为108,850,000行，accepted 108,820,960、review 29,040，约1,396行/秒，正式 `receipt.json` 尚无。NAS7剩余152GB，`.partial` 持续增长；只在完整源读完后触发上述独立审计。因此工作队列状态修为 `partial_cid_smiles_running`，不能以其他四个已验视图替代它。

## Attempt 3：PubChemQC 键比较假阴性诊断

对此前隔离 PG12 克隆的 **同一冻结 1,000 行 pilot** 产物作只读复核；没有重启原库或扩大来源范围。旧 pilot 的源 InChIKey 原样字符串与计算值比较为 0/1,000，但 [独立诊断回执](/nas/nas1/shared/wzc-chem-bridge-20261024/pubchemqc-whitespace-diagnostic.json) 发现源 `source_inchikey` **1,000/1,000 都带尾随换行**，源 SMILES 也 1,000/1,000 带尾随空白。保留这些源原值，仅在比较时 `strip`：968 行有计算键，其中 **927/968 匹配、41/968 冲突**；32 行没有计算键。对 SMILES `strip` 后用同版 RDKit 2026.09.1 重算，仍是 968 可解析、32 不可解析，927 匹配与 41 冲突不变。因此旧 0/1,000 是未规范比较字符串造成的假阴性，不能将剩余 41 个冲突或 32 个无法计算键改写成匹配。该分析只解释 pilot，**PubChemQC 全量 G1 和跨源身份仍未验收**；下一步在独立冻结的其他 CID 范围复测，并检查 41 个冲突的结构表示/立体信息。

**ZINC20 2D 双视图候选桥最终独立验收（2026-10-24 06:09 UTC）。** [最终审计回执](/nas/nas1/shared/wzc-chem-bridge-20261024/final-audit.json) `pass=true`：两片2,182+2,093=4,275组来源文件对互斥并集完整，独立逐组复读输出 SHA、gzip EOF、行数与双视图候选守恒，审计错误0。累计 `paired_exact` 1,929,353,974行，任一侧 review 956,052行；单侧缺失、同 ordinal ZINC ID 不同、相同 ID 计算 InChIKey 不同均为0。review 保持隔离，且这里只建立同一 ZINC 2D `.smi`/`.txt` 的来源视图候选，不提升为全局化学实体等价或 ZINC 3D 验收。两片详细回执分别见[shard0](/nas/nas1/shared/wzc-chem-bridge-20261024/production-shard0/independent-audit.json)与[shard1](/nas/nas1/shared/wzc-chem-bridge-20261024/production-shard1/independent-audit.json)。
