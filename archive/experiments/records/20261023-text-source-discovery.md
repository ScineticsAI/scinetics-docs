# PubChem 描述、MolTextNet 与 S2AG 原始来源定位

**当前结论（2026-10-24 05:10 UTC）**：PubChem 描述与 MolTextNet 的 G0/G1 全量审计通过。peS2o 此前记为“S2AG 原始路径未定位”是目录层级误判：S2AG 与 S2ORC 原始记录混用同一 `/nas/nas3/jiaxianyan/RSI-BioMatrix-data/pes2o-v3` 下 196 个 ZST 分片，逐条 `source` 标记区分；两类历史分母与全量 G1 记录精确闭合。没有语义清洗或 LLM/API 调用。

## G0 冻结证据

文件级清单为 `/nas/nas7/AI4AI/experiments/data/20261023_text-source-discovery/g0-manifest.json`，记录每个输入文件的路径、字节数、mtime、inode 和 SHA-256。它是本次发现的冻结清单，不把 D0 或加工输出计入来源。

PubChem 描述文本位于 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pubchem-descriptions-v1/raw`，包含 431 个由 `https://pubchem.ncbi.nlm.nih.gov/rest/pug_view/annotations/heading/JSON` 直接返回的 `Record Description` JSON 响应页，合计 833,034,315 B。已有逐页接收回执与审计中的 SHA/字节数和本次对原始页重新计算的值全部匹配；范围为 430,202 annotations、430,588 description strings、335,951 个 unique linked CID。该源是 2026-09-11 的本地 live API 采集快照，不是 PubChem 提供的不可变发行包；上游内容哈希不可得，不能把本地一致性说成发布方快照认证。旧采集 manifest、逐页 receipt 和 audit 保留在其来源目录。

MolTextNet 位于 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/moltextnet`。本地 Hugging Face 元数据和既有全行审计将其绑定到仓库 commit `7034d3bdeb2566b9219cf718de55b0ef1e721572`；`moltextnet.jsonl` 为 5,415,147,110 B，SHA-256 `182332bd0b8e660068d8ae72c768a6fa7310250c48ef44ff465ece321d2bf68e`，与仓库 LFS SHA 相同。已有全行审计读完 2,474,584 行，字段为 `id, canonical_smiles, description`，三字段均无 null。README 与本地仓库元数据也纳入 G0 manifest；来源提交时间和内容 hash 可追溯。已定位并冻结来源不等同于训练准入或描述质量验收。

## 规则 G1 方案（执行前冻结）

PubChem：先以 page 1、216、431 做结构试跑，确认 `Annotations.Page`、`TotalPages`、`Annotation[]` 及页码与冻结清单一致。全量输出每条 annotation 的原始 `ANID`、页码、annotation 数组序号、JSON Pointer、页文件 SHA、`SourceName/SourceID/Name/URL/LicenseNote/LicenseURL` 元数据、`LinkedRecords` 中有类型的 CID/RefChemID，以及 `Data[].Value.StringWithMarkup` 的文本与 markup span 定位。文本按原值保存或以 JSON Pointer 回指，不推断化学事实、不把提供方的文字陈述转换成已验证属性。验收检查为 431/431 页、430,202 annotations、430,588 description strings、CID/ANID 分母、跨页重复 ID 统计、EOF/哈希、首中末样例回环及每页样例 locator 回读；重复值保留并单独统计。

MolTextNet：先试读第 1、约 1/2、末行及固定随机种子抽样，冻结 UTF-8 JSONL schema。全量逐行输出来源 `id`、物理行序号、半开字节范围、原始行 SHA、原始 `canonical_smiles`、description UTF-8 SHA/长度和来源文件 SHA；显式建立来源行中的 SMILES—description 配对边。确定性 RDKit 解析状态可作为并列字段，必须保留源 SMILES 原值，不覆盖或规范化来源字段。坏行保留原始字节、偏移及隔离原因；重复 ID/结构/描述只统计，不删除、不合并。验收为冻结 SHA、物理 EOF/行数、schema/null 分母、索引行数、首中末和独立随机 locator 回环一致。此处不评估描述正确性或语义忠实度，也不调用 LLM。

## peS2o S2AG 路径误判与修正

2026-10-23 的查找以是否存在单独命名的 S2AG 文件/manifest 为判据，只检查目录与文件名，未对已定位的 196 个 ZST 中逐条 `source` 分组。由此将整个 peS2o 目录错记为“S2ORC 全文分片”，并把 34,137,540 条 S2AG 标题摘要误记为缺原件。原查找范围与失败判断保留在此，作为误判原因；NAS5/NAS6 的其他目录搜索没有改变结论，也没有证明 S2AG 必须存放在独立目录。

2026-10-24 修正：对已独立审计的 196 个 G1 分片的全部 45,200,821 行按原生 `source` 分组。`pes2o/s2ag` 恰为 **34,137,540** 行（train 33,858,910/30 文件，valid 278,630/30）；`pes2o/s2orc` 恰为 **11,063,281** 行（train 10,996,485/106，valid 66,796/30）。196 文件全部为单一 `source`，两类文件数 60+136=196、记录数 34,137,540+11,063,281=45,200,821。再对两类与 train/valid 的首、中、末文件共 12 个原始 ZST 独立读到 EOF，36 个首/中/尾行的 `id/source/version` 与原始行 SHA 和 G1 精确一致；[原始分层抽核回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-source-audit-v1.json)。原 G1 全源独立审计仍提供 196 文件的 SHA/EOF/locator 验收。

故 S2AG 原始路径已定位，正是与 S2ORC 共享的 peS2o 原始目录；历史两项分母不再是待对账缺口。两类 `document_id` 仍按 `source` 分开命名空间，不自动判为同一论文或将标题摘要当全文。G2 的跨来源身份和语义质量另行验收。

## G1 执行与审计结果

解析器与独立审计器保存在 `/nas/nas7/AI4AI/experiments/data/20261023_text-source-discovery/g1/src/{worker.py,audit.py}`；输入冻结清单 SHA-256 为 `0d96d5028776bcdca2276669b08def1f9c25edf076de215beab100d1012b20fd`。先在真实源上做小样基准：PubChem 3页/3,000 annotations、2核配额，14,342 annotations/s；MolTextNet 100,000行/205,917,566 B、4核配额，65,696 records/s，独立pilot回环均通过。生产任务按测得的单进程解析能力各分配1核，未空占其余核；无需GPU。

| 来源 | 全量规则G1 | 独立审计 | 输出与运行证据 |
|---|---|---|---|
| PubChem descriptions | 431/431页；430,202 annotations；0隔离；20,224 annotations/s。每条保存原annotation JSON、ANID、来源名/ID、LinkedRecords、源页SHA与页内JSON Pointer。 | 逐annotation对照原页、431页源/输出SHA、页内计数；`bad_count=0`，通过。 | `/nas/nas7/AI4AI/experiments/data/20261023_pubchem_description_native_g1/full-v1/run0`；run `pubchem-desc-g1-full-20261023`，audit `pubchem-desc-g1-audit-20261023`。 |
| MolTextNet | 2,474,584/2,474,584行；5,415,147,110源字节；0隔离；57,563 records/s。保留原始ID、SMILES字面值、行号、半开字节范围、行SHA、描述SHA/长度及文件SHA。源SHA `182332bd0b8e660068d8ae72c768a6fa7310250c48ef44ff465ece321d2bf68e` 与HF LFS SHA一致。 | 独立逐行回读2,474,584行，核对每条source ID/SMILES、offset、raw-line SHA和description SHA；全源 EOF/SHA 一致，`bad_count=0`，通过。 | `/nas/nas7/AI4AI/experiments/data/20261023_moltextnet_native_g1/full-v1/run0`；run `moltextnet-g1-full-20261023`，audit `moltextnet-g1-audit-20261023`。 |

两项全量均为原生来源定位和字段/locator 投影；未抽取推断性化学属性、未删重或合并实体，也未评估描述语义质量和训练准入。脚本、G0清单、运行日志、metrics、逐页receipt及独立审计报告均保留在上述目录。

## Attempt 与下一步

- **G0-01，2026-10-23**：完成上述两个来源的文件级 stat/SHA 冻结，PubChem 逐页 SHA 与既有接收回执复核一致，MolTextNet payload 与固定 commit/LFS SHA 及既有全行审计一致。
- **G1-PUBCHEM-01**：真实小样与全量解析完成，逐条独立审计通过；全量0隔离。
- **G1-MOLTEXTNET-01**：真实小样、全量解析和逐行独立审计均完成，2,474,584行/0隔离，EOF/SHA闭合。
- **S2AG-DISCOVERY-01（原判断，已纠正）**：只按文件/目录名搜索，未识别同一 ZST 内的 `source` 分组，曾误记为“未定位”。
- **S2AG-SOURCE-AUDIT-02，2026-10-24**：全量 G1 分组和 12 个原始 ZST/36 行分层回读通过；两个历史分母闭合，S2AG 路径阻塞移除。
