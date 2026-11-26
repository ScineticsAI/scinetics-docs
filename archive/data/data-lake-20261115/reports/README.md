# D1 跨层报告

存放跨多个层的方案与时点报告；单层内容放对应层目录。文件以 `<YYYYMMDD>-<topic>.md` 命名并写明观察时间。

| 报告 | 内容 |
|---|---|
| [数据湖资产盘点记录](20261115-asset-inventory.md) | 来源总表、逐模态和各层入口整理前的时点记录，保留历史数量、路径观察、删除门控与任务背景；当前内容见数据资产档案。 |
| [20261111-ai4s-architecture-plan.md](20261111-ai4s-architecture-plan.md) | 本轮综合执行入口：目标与评测贯穿 L1–L4 的完整框架、版本接口、P0–P2 整改工作包、依赖与验收反例。 |
| [20261111-evaluation-remediation.md](20261111-evaluation-remediation.md) | AI4S 数据基建与评测闭环整改建议：优先级、评测隔离、开发集、FoldBench 回归、异步评测及分阶段验收。 |
| [20261107-storage-inventory.md](20261107-storage-inventory.md) | 固定 55 个处理组按 L1–L4 盘点存储：53 个保留组、L2 正本/查询副本/近邻关系、L3 候选与试点、L4 实验包；附精确路径、格式和版本缺口。 |

## 自动状态视图

[旧生产任务回执](legacy-pipeline-status.md)由 `scripts/update_data_pipeline_md.py` 生成，只解释旧任务回执；当前研究进展看 [STATUS](../../../../STATUS.md)。

## 分层草案与专项观察

- [底座草案入口](20261105-infra-draft.md)：旧方案的存档指向。
- [L2 修订草案](20261105-l2-revision-draft.md)：尚需按当前 L2 契约确认的建议。
- [跨源连接观察](20261108-bridge-expansion.md)：带快照边界的实施记录。
