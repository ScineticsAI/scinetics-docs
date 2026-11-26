# Scinetics D1 数据底座

> **本页在框架中的位置** · 全局 / 解释+参考 · 上游：[L1 来源记录](01-source-records/README.md) · 下游：[L4 训练交付](04-training-delivery/README.md) · 相邻：[四层契约](layers.md)、[术语](glossary.md)

**以可回源的证据为基础，把异构数据持续转化为可复用、可验证、可控消费的训练资产。** 科学数据与通用能力保留数据共用这一锚点和同一条 L1→L4 链路。设计自顶向下（目标 → 科学问题 → 基础能力 → 任务 → 数据与验收），执行按真实库存自底向上。

## 四层

| 层 | 回答的问题 | 交付 | 入口 |
|---|---|---|---|
| L1 来源记录 | 数据从哪里来，保存的是否与来源一致 | 可统一读取、可核对内容的记录、索引、manifest 与 verification | [01-source-records](01-source-records/README.md) |
| L2 科学语义与证据 | 字段表示什么，关系和判断的依据在哪里 | 有版本的对象、表示、关系、观测、证据定位与状态 | [02-scientific-evidence](02-scientific-evidence/README.md) |
| L3 训练条目 | 哪些内容适合什么目标，如何准入和隔离 | 条目表、内容库、选择表与冻结发布 | [03-tasks-samples](03-tasks-samples/README.md) |
| L4 训练交付 | 模型实际看到什么，哪些位置参与学习 | NTP、SFT、RL 各自的编码或 rollout 合同、配方与读取凭证 | [04-training-delivery](04-training-delivery/README.md) |

## 跨层规则

- 层级按稳定交付对象划分；逻辑节点（目标、任务、池）不增加存储层级。
- L3 按训练条目组织；L4 阶段池是按条目名片条件选出的视图，配比在 L4 决定。
- 来源记录、未编码资产、目标配比、编码产物分别交付和计量；同名来源或文件存在不等于通过训练准入。
- 每份入选资产须能回查 L1 来源与适用的 L2 证据；知识文档无需任务 ID，任务样本另绑定任务与答案依据。
- 来源内已验子集可独立交付，不等待全部来源或全局关系闭合。
- 删除数据前核对[保护规则](../../../../../server/storage/protected-data.md)与[机器可读清单](../../../../../server/storage/protected-paths.json)。
- 来源范围与路径以 [raw 总表](../../../raw-20261115/raw.md)和[数据集专页](../../../raw-20261115/datasets/README.md)为准；发布按[数据版本契约](../data-versions.md)冻结。

## 采样与数据回流

跨领域数据回流是独立的采样配方：在后续课程窗口按显式配额重新纳入先前领域。它改变曝光分布，须与仅混排的方案在同预算下对照后才采用。发布 manifest 记录各阶段与窗口的来源配额、实际更新级来源份额、回流池及样本身份、重复曝光、pack 顺序和随机种子；训练与验证划分沿用同一污染隔离规则。

## 本目录的页面

| 页面 | 内容 |
|---|---|
| [design.md](design.md) | 设计理念：六项特性、四层各回答的问题、改动评审标准 |
| [layers.md](layers.md) | 四层数据基建：各层输入、交付与验收边界 |
| [tiering-contract.md](tiering-contract.md) | 数据分级契约：路由决策流、管控规则、Agent 复审检查表 |
| [training-map.md](training-map.md) | 科学目标、任务与验收架构：目标 → 任务 → 数据的映射 |
| [glossary.md](glossary.md) | 术语说明：数据对象、状态与范围的读法 |
| [reports/](../../../data-lake-20261115/reports/README.md) | 跨层时点报告 |

事实记录：[存储盘点](../../../data-lake-20261115/reports/20261107-storage-inventory.md) · [训练数据底座草案](20261105-infra-draft.md)
