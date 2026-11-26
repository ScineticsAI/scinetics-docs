# 05 · 未编码 SFT 训练数据构造

2026-11-02：当前职责以[四层数据基建](../../../../data_lake/design/layers.md)为准。本目录保留旧阶段编号与历史证据；旧 READY 不自动转为新层级验收通过。

未编码样本的拟定持久化格式及后续token布局见[存储方案](../../retired-pages/data/v1/04-training-delivery/storage.md)；当前仅记录设计，未执行格式转换，也不改变候选准入状态。

本阶段只为 `D1-SFT` 构造未编码监督记录。从已验来源与科学拓扑选择有可靠答案的对象，冻结任务、证据、划分、拒绝账本和候选配比；没有可靠答案的来源留在拓扑层。

## 当前结论

**2026-11-02 核对补充：** [最终回执](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/final-receipt.json)于 2026-10-30 00:44 UTC 记录七段 **21,910,733 条未编码候选、训练 READY 0**，状态为 `PASS_CANDIDATE_CONSTRUCTION`；[独立审计](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/independent-audit.json)为 `PASS_SCOPED`。此前下文的 14,088,278 条及“持续构造”描述保留为 10 月 29 日过程快照，不是当前终态。最终通过范围是候选构造、分片和限定原件回放；许可、科学审阅、父对象划分和训练准入仍待完成。


**更新至 2026-10-29 12:58 UTC。状态：18 条早期试样之外，已完成六段构造，共 14,088,278 条未编码候选；新增 ChEMBL 原始报告值观测数据流持续生成。12 小时监控与完整独立审计仍在进行，训练 READY 仍为 0。** 新候选逐条标记未完成准入项，缺字段或不合适的原记录进入问题账本；ChEMBL 观测覆盖了本地原表 24,527,044 行。详见[实验记录](../../../experiments/records/20261029-d1-sft-construction.md)和下方逐来源进度；不能把生成数量当作训练准入。v1 只构建 `D1-SFT`；不再制作 `D1-CPT-SFT`，也不安排 CPT→SFT 数据路线。已有 D1 CPT 父版及旧 SFT 库存是历史资产和可追溯输入，不因为已经发布就自动进入本版。2026-10-24 的[双路线来源范围建议](../20261024-training-scope.md)保留当时的来源、数量和判断，**其中 CPT 构造及双变种交付要求已失效**。

[纯科学模态信息卡试验](../../../experiments/records/20261028-d1-sft-topology-cards.md)从第 04 层冻结输入生成了 9 个父对象的 18 条详细/简短卡；[样例](</nas/nas8/users/wzc/code/d1-sft-data-survey/prototypes/topology-cards-v1/preview.md>)可直接阅读。它们通过来源内字段与格式的试验检查，但全部 `PILOT_HOLD`，因此不改变本阶段 READY 数。

| 试样范围 | 父对象 | 未编码候选 | READY | HOLD 的原因 |
|---|---:|---:|---:|---|
| PubChem 分子结构卡 | 4 | 8 | 0 | 许可、去重/划分、独立答案复核未完成。 |
| Swiss-Prot 蛋白卡 | 4 | 8 | 0 | 原 DAT 逐字段答案回读、许可/划分未完成。 |
| ChEMBL 来源内机制与实验卡 | 1 | 2 | 0 | 机制是来源注释；许可、划分和独立复核未完成。 |
| **合计** | **9** | **18** | **0** | **18 条均为 `PILOT_HOLD`。** |

### 2026-10-29 批量候选状态

下表的 `CONSTRUCTED_WITH_FLAGS` 表示样本已落盘、可阅读且带来源定位及问题码；它不是训练准入状态。每行的实际输入、候选、跳过与字节数由链接的实时 `progress.json` 给出，避免把不同观察时点的计数相加。

| 来源与任务 | 运行状态与分母 | 样本状态 | READY | 待审问题 |
|---|---|---|---:|---|
| ChEMBL 37 分子结构与属性卡 | [逐批进度](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/progress.json) | `CONSTRUCTED_WITH_FLAGS` | 0 | 使用范围、独立答案复核、去重与划分。 |
| Swiss-Prot 蛋白名称与序列卡 | [逐批进度](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/swissprot/progress.json) | `CONSTRUCTED_WITH_FLAGS` | 0 | 使用范围、独立答案复核、同源隔离与划分。 |
| Rhea 来源反应表示卡 | [逐批进度](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/rhea/progress.json) | `CONSTRUCTED_WITH_FLAGS` | 0 | 反应去重、使用范围和答案审核；不推断配平。 |
| MassBank 来源谱图摘要卡 | [逐批进度](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/massbank/progress.json) | `CONSTRUCTED_WITH_FLAGS` | 0 | 谱图去重、使用范围和峰表答案审核。 |
| ChEMBL 37 实验观测卡 | [NAS8 首段](/nas/nas8/users/wzc/audits/d1-sft-construction-20261029/activities/progress.json)；[NAS1 续段](/nas/nas8/users/wzc/../../../nas1/shared/wzc-d1-sft-activities-20261029/progress.json) | `CONSTRUCTED_WITH_FLAGS` | 0 | 比较符/单位/条件复核、同分子划分、使用范围。首段容量停止后按 `activity_id` 无重叠续建。 |
| ChEMBL 37 原始报告值观测卡 | [NAS1 新段](/nas/nas8/users/wzc/../../../nas1/shared/wzc-d1-sft-raw-activities-20261029/progress.json) | `CONSTRUCTED_WITH_FLAGS` | 0 | 仅纳入标准字段观测未准入且原始类型/值/单位俱在的记录；逐条标注缺口，原值不得误读为已准入标准值。 |

## 本版要交付什么

第 01–04 层仍负责来源原件、标准化和科学数据拓扑。第 05 层从通过验收的来源与拓扑中选择能明确给出监督目标的记录，生成未编码 SFT 样本：`sample_id、task_id、instruction/input/output、答案证据、source_record、父对象或关系、split、构造规则版本和质量状态`。同时冻结入选、待复核、拒绝账本及来源/模态/任务候选配比。第 06 层再绑定模型模板、tokenizer、loss mask、截断与 packing，按真实 token 和监督 token 校准配比并验收训练读取；这些步骤均尚未完成。

构造顺序优先**源内且答案可直接复核**的任务，然后才考虑已经核实的跨源关系。原始记录只有序列、坐标或正文而没有可靠目标时，可保留在拓扑，不为覆盖模态而编造问答。一个任务是否可纳入，按下表的答案证据与隔离条件逐项判断；[历史来源池](../20261024-training-scope.md#首版纳入池)的规模是候选输入，不是 SFT 样本数。

| 模态/对象 | 优先构造的 SFT 任务 | 入选前必须核对 |
|---|---|---|
| 科学文本与文献 | 有来源跨度的字段抽取、基于原文的问答、同文献版本识别 | 文献身份、原文位置、答案可定位、撤稿/版本状态；网页噪声和跨库重复不得泄漏到验证集。 |
| 蛋白与三维结构 | accession/序列/链/结构元数据抽取，来源支持的注释或条件任务 | 主次 accession、序列与结构覆盖、实验/预测来源、答案是否唯一；预测结构不当作实验事实。 |
| DNA、RNA 与调控 | 序列/区间/转录本字段转换，有明确实验标签的来源内任务 | assembly、物种、方向、母体和片段、标签与实验条件；无标签序列不自动成为功能题。 |
| 分子、属性与构象 | 有效表示转换、来源属性抽取、带条件的计算/实测值问答 | 立体/电荷/同位素、构象映射、单位、计算或实测性质及原始记录位置；不同状态不凭 CID 强并。 |
| 谱图与反应 | 峰表和来源声明抽取、反应参与方/角色/条件提取 | 同源谱图去重、峰数异常、反应方向、计量、角色及原始证据；不补造结构匹配或产率。 |
| 实验观测与跨源关系 | 端点、数值、单位、比较符和条件抽取；已核实关系的证据问答 | 参与方身份、真实测量端点、条件和引用逐边通过；共现、对接分数或预测关联不能替代实测标签。 |

## 验收口径

1. **输入范围**：每个纳入任务绑定固定来源版本、已交付文件/记录清单及 G0/G1 状态。第 01 层 READY 只准许读取指定范围，不自动准许生成监督答案。
2. **答案与守恒**：每个答案可回查原字段、跨度、结构变换或已核观测；按任务核对候选输入＝入选＋待复核＋拒绝，拒绝原因不可丢失。
3. **划分与污染**：按父对象及跨视图候选簇分组；同一论文、分子、蛋白或观测的不同表示不得跨 train/eval。先排除 benchmark 及旧 SFT 重叠，再冻结 split。
4. **配比与发布**：编码前只报告记录级库存、入选量和目标权重。实际 token、监督 token、重复曝光和训练 `READY` 留到第 06 层核验。不同模态可以有不同任务量，不能为凑均匀配比扩大未经验证的答案。

这份范围表是当前**工作定义**，不是通过验收的样本清单。每种任务落盘后须附 manifest、规则版本、样例与反查回执，再更新其实际通过数量。来源的数值和未解决缺口仍回查[原始数据登记](../../raw-20261115/raw.md)、[第 01 层状态](../../d1-source-archive-20261025/stage01-status-20261025.md#逐数据集状态表)及[数据版本契约](../../../../data_lake/design/data-versions.md)。

## 当前状态与后续

截至 2026-10-29 UTC，早期 18 条试样及新启动的批量构造均为**未编码候选**，尚无通过 H1–H6 全部门槛的训练样本。新构造采用 `CONSTRUCTED_WITH_FLAGS`，把待审项留在每条样本的 `issue_codes`，不因许可、划分和独立审阅待办而停止生成；它不等于 `READY`。不能把第 01–04 层通过数或批量候选数当作训练准入数。第 04 层现已提供[逐来源字段准入门槛](../04-scientific-topology/README.md#到-sft-构造的任务准入门槛)及[机器可读交接契约](/nas/nas8/users/wzc/audits/d1-topology-handoff-20261025/contract.json)，训练样本准入数仍为 0。下一步对已落盘候选完成分层原件答案复核、许可、重复父对象分组及 split/污染检查，再形成真实逐数据集 READY 清单。编码与实际 token 配比由[第 06 层](../06-encoding-release/README.md)验收。

[2026-10-25 当前方案时点原文](../20261025-sft-scope.md)与[2026-10-24 已取消的双路线方案](../20261024-training-scope.md)供追溯；数据身份和发布契约见[数据版本契约](../../../../data_lake/design/data-versions.md)。
