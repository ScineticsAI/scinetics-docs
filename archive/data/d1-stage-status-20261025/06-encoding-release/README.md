# 06 · 编码与训练发布

2026-11-02：当前职责以[四层数据基建](../../../../data_lake/design/layers.md)为准。本目录保留旧阶段编号与历史证据；旧 READY 不自动转为新层级验收通过。

本阶段绑定具体模型的模板、tokenizer、loss mask、截断、packing 和真实 token/监督 token 配比，再做读取验证并发布 `READY`。其输入是上一阶段已冻结的未编码数据，不能凭来源原件或拓扑完成直接宣称训练可用。

## 当前结论与状态

2026-10-31新增[样本与token存储方案](../../retired-pages/data/v1/04-training-delivery/storage.md)：建议未编码正本采用Parquet + Zstd，训练token采用分片uint32数组、uint64索引与SFT监督范围。**当前仅记录方案，待评审、未执行**；不改变本阶段HOLD或发布状态。

截至 2026-10-25 UTC，v1 只计划发布 `D1-SFT`，而第 05 层尚无冻结通过的未编码 SFT 样本清单，因此本层尚无可验收的编码输入、训练读取回执或 `D1-SFT READY`。这里的 `HOLD` 是**上游样本与本层证据尚未交付**，不代表已发现 tokenizer 或训练读取故障。当前没有可诚实填写的逐数据集编码状态表；第 05 层产出 manifest 后，应逐来源/任务登记输入、编码数量、监督 token、拒绝和读取结果。

| 交付对象 | 当前状态 | 解除 HOLD 的依据 |
|---|---|---|
| D1-SFT 未编码输入 | HOLD：第 05 层尚未冻结样本清单 | 每条样本有来源、任务、答案证据、split 与构造规则；候选、入选、拒绝分母闭合。 |
| 模型专属编码视图 | HOLD：尚无本版编码回执 | 固定 tokenizer、模板、loss mask、截断和 packing；逐样本可反查未编码记录。 |
| 训练配比与发布 | HOLD：无真实 token 曝光和训练读取回执 | 核真实 token 与监督 token、截断损失、实际抽样及读取；冻结 manifest、哈希和发布回执。 |

发布字段、血缘、验证与版本变更规则以[数据版本契约](../../../../data_lake/design/data-versions.md)为正本；模型配方和训练判断由[模型 v1](../../../../models/v1/README.md)维护。第 05 层的当前输入边界见[未编码 SFT 构造](../05-training-construction/README.md)。
