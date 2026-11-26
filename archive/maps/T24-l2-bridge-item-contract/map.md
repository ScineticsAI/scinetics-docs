---
id: T24
title: L2跨源桥与训练条目共享契约：benchmark反推训练条目任务书
status: closed (用户批准按盘点建议关闭, 2026-11-15)
outcome: "核心 benchmark 表 51 行、覆盖矩阵、逐缺口补法与六模态 CPT/SFT 小样（666+666）已交付，7/7 票 resolved、独立审阅通过；精确任务缺口转 T26-01，数据构造转 T29。"
updated: 2026-11-15T10:00:00+00:00
---

> 现行泄漏规则（bus #56/#57，取代本文旧隔离/登记要求）：不直接使用benchmark测试集(题/答案/rubric及改写)；原生train与独立构造均可，不要求隔离清单。历史回执和审阅记录仅保留观察事实，不再作为额外泄漏准入门。


## Destination

交付[核心 benchmark 表](../../benchmark/scientific/core-benchmark-v1.md) + [覆盖矩阵](../../archive/experiments/maps/T24-l2-bridge-item-contract/tickets/04-coverage-matrix/coverage-matrix.csv) + 每个缺口的补法，并逐项指向 [下载登记表](../../archive/experiments/maps/T14-sci-fm-survey/tickets/10-download/registry.csv)对应行。保留从可核验 benchmark 定义科学理解能力、反推多源训练条目与跨源桥依赖的共享契约、泄漏边界和验收标准；不宣称已提升 benchmark。

## Notes
- 各模态简报（T18–T23）索引：[briefs-index.md](briefs-index.md)。
- 阶段2：[能力→benchmark→item任务书](../../archive/experiments/maps/T24-l2-bridge-item-contract/tickets/02-capability-item-brief/ticket.md)，15行能力及统一桥契约。
- [benchmark与条目契约研究](../../archive/experiments/maps/T24-l2-bridge-item-contract/tickets/01-benchmark-contract/ticket.md)。
- 复用T14文献、T9条目和L1库存；不修改其产物。
- 人类执行负责人未指定，不借用why/xux身份或伪造assigned状态。

## Contract
- 快速迭代：每轨先核2–3个benchmark，立即形成方案并从已有训练来源构造小样；不等待全面综述、全库L2或全库审查。
- 研究小样与生产准入分开；小样仅保留来源追溯、不直接使用benchmark测试集(题/答案/rubric及改写)和基本字段/连接正确性检查，未知项标注不阻塞其他条目。
- 顺序：benchmark原始协议 → 科学任务输入/输出 → 所需证据 → L1/L2整合 → L3条目 → 验收。
- 可做：论文与官方代码只读调研、元数据盘点、此map独立ticket内文档与小型校验。
- 用户bus #85/#86授权六模态并行下载与CPT/SFT小样处理；大作业走executor。冻结L3与已有数据不改，实际训练和发布不在本票范围。
- 基准必须记录版本、split、metric、scorer、输入模态、监督/零样本设置及未核项。
- 不直接使用benchmark测试集(题/答案/rubric及改写)；原生train与独立构造均可，不要求隔离清单。

## Decisions so far
- 2026-11-15 用户批准关闭本 map：终点（核心 benchmark 表、覆盖矩阵、逐缺口补法）已达成，7/7 票 resolved；后续缺口在 T26-01、数据构造在 T29。
- 2026-11-14 [缺口补全](../../archive/experiments/maps/T24-l2-bridge-item-contract/tickets/05-gap-fill/ticket.md)：50 行缺口（3 无来源、47 大缺口）各有 recipe 与接口，交接已发出但无回执，不称缺口闭合；独立复核 Fair PASS。
- 2026-11-14 [六模态小样首版](../../archive/experiments/maps/T24-l2-bridge-item-contract/tickets/07-modality-samples/ticket.md)已交付666 CPT+666 SFT/3,137,767样本字节，独立审阅三轴PASS；十二来源级、三辅助/代理，精确任务缺口继续在T26-01。
- 2026-11-14 [泄漏规则统一](../../archive/experiments/maps/T24-l2-bridge-item-contract/tickets/06-leakage-rule/ticket.md)：T24/T26仅禁止直接使用benchmark测试集，取消其他泄漏隔离及登记门。
- 2026-11-13 用户批准终点落到核心 benchmark 表、覆盖矩阵及逐缺口补法（关联下载 registry 行）；原共享契约、泄漏边界与验收标准保留。
- 2026-11-13 [训练条目覆盖矩阵](../../archive/experiments/maps/T24-l2-bridge-item-contract/tickets/04-coverage-matrix/ticket.md)覆盖51项CPT/SFT条件，15个既有recipe草案、36个待补契约；空间覆盖与messages数量未知，三层验证只设计，独立审阅通过。
- 2026-11-13 [核心benchmark清单](../../archive/experiments/maps/T24-l2-bridge-item-contract/tickets/03-core-benchmark-list/ticket.md)已交付51行、来源分类和测试集直接使用规则；官方/本地分母分列，独立审阅三轴通过。
- 2026-11-13 [能力→benchmark→item任务书](../../archive/experiments/maps/T24-l2-bridge-item-contract/tickets/02-capability-item-brief/brief-draft.md)已交付：15行能力、9条统一桥规则，独立审阅Fair/Spec/Code通过；未知协议继续保留，未构造数据或评分。
- 2026-11-13 用户已验收[benchmark与条目契约研究](../../archive/experiments/maps/T24-l2-bridge-item-contract/tickets/01-benchmark-contract/ticket.md)，批准共同核心列及三段join_key；阶段2任务书见上方入口。
- 2026-11-13T08:52:54.526156+00:00 首轮[任务书草案](../../archive/experiments/maps/T24-l2-bridge-item-contract/tickets/01-benchmark-contract/brief-draft.md)与[报告](../../archive/experiments/maps/T24-l2-bridge-item-contract/tickets/01-benchmark-contract/report.md)已交付；实际JSONL 0行，非生产准入或benchmark提升，具体缺口见报告。
- 2026-11-13T08:32:25.116240+00:00 用户要求独立模态map，先benchmark与科学理解定义，再反推训练条目。

## Fog
- 协议版本、scorer、split与训练来源未核项逐行见ticket-02的capability-items.csv open_gap；任务书交付不等同闭合这些缺口。
- L2桥只对有实际跨源身份/关系依赖的条目要求，不强制所有L1先过L2。

## Out of scope
- 已有打标任务、L4配比、实际训练和发布。
