# 数据资产档案

跨领域职责和层间接口先看[框架概览](../development/framework.md)。本目录维护 L1–L4 的字段、版本、交付和验收正本。

这里按来源、训练条目和交付版本查找 D1 数据资产。资产从 L1 来源记录出发，按需要补充 L2 科学语义与证据，组织为 L3 训练条目，再由 L4 形成模型可读取的阶段交付；原文和原生字段可以由 L1 直达 L3。

[2026-11-18数据总览与图表快照](reports/20261118-data-overview.md)记录当时的九路文本 SFT 交付、四层登记规模和文档缺口，不代表当前库存或模型tokenizer政策；[机器登记表](registry/README.md)提供 CSV 下载。

[CPT 基线与重构目标](pools.md#cpt-基线与重构目标)固定 v0 CPT 为唯一 baseline，首要交付是在 L1→L4 框架中重构 v0。

阶段目标的数据侧索引见 [milestone](milestone/20261204-9b.md)。

## 按对象查档案

| 想查什么 | 档案入口 |
|---|---|
| 某个数据来源的身份、位置、规模与保留约束 | [来源档案](datasets.md) |
| 蛋白、分子、核酸、材料、文本等模态的内容与上下游资产 | [模态档案](by-modality/README.md) |
| L2 科学语义、证据产物与覆盖边界 | [L2 入口](l2.md) |
| 已有 L3 训练条目、任务与构造方式 | [L3 资产档案](l3.md) |
| L3 按哪些能力构造、与 BioMatrix 怎样对齐 | [L3 能力覆盖](l3.md#l3-能力覆盖与构造目标) |
| 当前文本 SFT 与历史 p2 / p3 的规模、位置与消费验收 | [L4 交付档案](l4.md) |
| 历史发布物的真实文本、token 和监督范围 | [编码样例档案](l4.md#l4-编码样例档案) |
| 已用 v0 训练数据 | [v0 档案](../archive/data/training-history/v0/README.md) |

## 使用与验收

按来源查[L1](l1.md)，按科学主张回查[L2](l2.md)，按条目身份读取[L3](l3.md#l3--训练条目档案入口)，按冻结版本绑定[L4](l4.md#l4--训练交付档案入口)。库存、构建、准入、选取与实际消费分别计量；日期和验证范围由各档案的来源说明给出。

数据仅供内部非商业研究。登记、路径存在、内容完整、训练准入、数据交付、模型训练与能力收益分别验收，具体限制见相应资产档案。

## 采样与数据回流

[L4 阶段视图](pools.md)提供可消费版本；目标配比与实际曝光由[训练框架](../development/framework.md#训练框架)及具体运行配方记录。回流数据按来源、条目与新交付版本登记。

## 设计与记录

[11月17日成果复盘与工作清单](../archive/data/data-lake-20261115/reports/20261117-closeout.md)汇总今日交付、实际活跃工作、待办与map收口；下一日行动见[1118执行计划](../experiments/20261118-sft-validation.md)。

[设计与契约](#跨层设计)解释资产之间的关系、字段和规则，保留知识页用途。[历史盘点](../archive/data/data-lake-20261115/reports/20261115-asset-inventory.md)保存时点数字、操作过程和旧集合比较；[其他历史报告](../archive/data/data-lake-20261115/reports/README.md)保留各自观察边界。当前任务进展查[研究状态](../STATUS.md)，实际运行与训练结论查所属票和实验。

## 跨层设计

这里维护知识与契约：解释各层职责、对象关系、字段和发布规则。具体资产身份、位置、规模与验收从[资产档案入口](README.md)查询；设计要求不作为已建成的证明。

跨领域边界由[框架概览](../development/framework.md)维护；本目录维护数据层内部契约。设计变更同时核对训练端的消费接口。

- [四层数据基建](design/layers.md)
- [数据分级契约](design/tiering-contract.md)
- [设计理念](design/design.md)
- [术语](design/glossary.md)
- [需求倒推流程](design/demand-driven-flow.md)
- [科学理解目标与数据映射](design/design.md#科学理解目标与数据映射)
- [数据版本与发布契约](design/data-versions.md)
- [存储布局规范](design/storage-layout.md)
- [设计配图](reports/assets/)

[返回数据湖](README.md) · [按模态查看状态](by-modality/README.md)
