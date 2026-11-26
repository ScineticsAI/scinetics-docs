# PubChem 原生 Parquet 后缀与合并清单验证

状态：**2026-10-22 20:32 UTC，v4 固定范围验证通过，生产未恢复**。166 个旧分片的 1,660,000 条序号、字节范围和状态分母闭合；28 条原生 Parquet 后缀经过两种中断后与对照及 v3.1 结果一致，12 项合成测试通过。承接[断点接续验证](20261022-pubchem-checkpoint.md)，仅验证独立目录中的接续和合并清单。所有产物均为 candidate，不确认化学有效性或生物身份。

## 问题与执行前方案

问题：保持原生产 Parquet schema、严格 RDKit 规则和 5 秒记录期限，能否在两种写入中断后恢复出相同后缀，并构造无重复、无缺口、通过/隔离分母闭合的旧前缀加新后缀清单？

固定输入为 v3.1 冻结的 7 个 checkpoint 及其后各 4 条，共 28 条。沿用其源文件完整 SHA、stat、原文 SHA 和解析器 SHA。本轮不重复读取 32.39 GB 全源；启动和恢复核对源 stat，固定记录再次核对原始对应字节，完整 SHA 的证据来自前一轮。既有 166 个 Parquet 分片约 193 MB 全文件计算 SHA，读取全部 1,660,000 条的 ordinal、字节范围和状态列，核对连续性、分母和 schema；不重做其科学解析。

每个文件分别生成不中断对照和中断恢复后缀。新提交目录原子落地，包含生产 schema 的 Parquet、guard 状态账本、原文和摘要；progress 仅为派生视图。中断分两次：Parquet 暂存落盘后退出（未提交暂存保留），提交目录落地后、progress 更新前退出；最后恢复。预期 28 条对照与 28 条恢复结果逐字段一致。中断前的重复计算最多增加 14 次解析，合计最多 70 次 RDKit 调用，不增加输入范围。旧前缀只以绑定哈希的引用纳入合并清单，试验输出不写入生产目录，不把部分后缀标为全文件完成。

另将 v2 已保存的固定 14 条结果离线写读原生 schema，核对 7 条超时仍为 needs_review、原文/SHA和拒绝分母保持。此项仅验证序列化，不重新调用解析器，不将其作为连续后缀或新的超时试验。合成测试覆盖缺列/多列/类型损坏、Parquet 和账本损坏拒绝、中断暂存与提交恢复、ordinal/字节缺口、timeout 不得计为通过以及源身份变更。

成功条件：7/7 前缀审计及合并清单通过；28/28 恢复结果与对照相同；7 次未提交退出和 7 次提交后退出均按预期恢复；14 条历史结果序列化一致；所有试验进程退出；359 个生产 state/progress 哈希、分片数、解析代码和旧 worker 身份不变。失败立即保留证据，不恢复生产、不扩量、不放宽规则。

## 资源、版本与边界

独立产物目录：`/nas/nas7/AI4AI/experiments/data/20261022_pubchem_parquet_v4/`。准备时确认目录不存在、无 worker 使用该新代码路径；生产代码仍被旧 worker 使用，保持冻结。新代码和方案执行前绑定哈希。使用 cluster-resource-executor probe/plan/launch，在 node-3 / h100-nas 运行一个 worker，2 逻辑 CPU、0 GPU、2 GiB规划内存、50 GiB磁盘预留，托管上限 420 秒。合成测试上限 60 秒，实际固定输入验证另设总期限；资源不足或任何门槛失败即停止。

该固定集用于工程恢复验证，重用了先前诊断数据，不是独立语义评估或吞吐基准。PMC 两支路维持暂停，数据模型调用 0；不涉及 D0、凭据、open_docs、发布、其他人的进程、GPU5/6 分配或监督器配置。生产锁交接及完整剩余后缀仍为后续独立动作。

## Attempt 01：实际结果

任务 `pubchem-parquet-20261022-r05-v4` 经 8 节点 probe 和 node-3 启动前复查，在 h100-nas 使用 CPU 0、1，0 GPU。运行于 20:30:53–20:31:14 UTC，资源状态 COMPLETE / exit 0，20.24 秒；应用回执 18.89 秒。2 GiB 为规划预算，未测整个进程树内存峰值。

| 检查 | 实际结果与分母 |
|---|---|
| 旧前缀 | 166/166 分片，193,003,317 字节完成 SHA；1,660,000 条的序号、字节边界、状态、schema 与 checkpoint 一致，其中 1,034 条 needs_review。全分片 SHA 建立本轮绑定，不是全部旧分片历史摘要对比；没有重做科学解析。 |
| 原生后缀 | 7 文件各 4 条，共 28 条。对照和恢复结果逐字段相同，并与 v3.1 的固定结果一致；全部为 source_graph_parsed 候选。本次没有新增真实超时。 |
| 中断与恢复 | 7 次暂存 Parquet 落盘后 exit 78、7 次提交完成后 exit 77，最后恢复成功。7 个未提交暂存目录保留，不计入有效清单；合计 70 次 RDKit 调用，输入范围仍是 28 条。 |
| 合并清单 | 对照/恢复各 7 份，原前缀 166 分片加新后缀 14 分片；每个分支共 1,660,028 条，其中 1,034 条 needs_review。逻辑分片名、序号和字节范围无重复/缺口。全部清单明确 PARTIAL_CANDIDATE / complete_source=false。 |
| 历史拒绝兼容性 | v2 已保存的 14 条结果原生 Parquet 写读完全一致，7 条 timeout 仍为 needs_review，7 份隔离原文 SHA 匹配。本项没有重新解析、没有新的超时测量。 |
| 合成测试 | 12 项通过，包括 schema 缺列/多列/错误类型、Parquet/账本不一致、损坏摘要、源变化、重复与缺口、进度非提交权威、未提交暂存保留、timeout 不得计通过。 |
| 生产与关闭 | 359 文件 state/progress 摘要及分片数、生产代码和旧 worker 身份不变；7 个生产锁仍冲突。独立复核 28 个提交目录、56 条双分支原生行及 56 份提交原文；35 个解析子进程、28 次 writer 和入口/监督共 65 个 PID 均已退出。 |

证据：[试验回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_parquet_v4/attempt01/receipt.json)、[7 文件对照](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_parquet_v4/attempt01/comparisons.json)、[历史结果写读](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_parquet_v4/attempt01/historical-roundtrip.json)、[12 项测试](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_parquet_v4/tests.log)、[独立产物与关闭检查](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_parquet_v4/closure-checks.json)、[资源结束回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_parquet_v4/resource-status.json)。

执行前[代码、方案和输入绑定](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_parquet_v4/release-manifest.json)包含 103 个文件，SHA256 为 `d7d81a3e05f9ef5e9f1d8d253a2b59ffba0f018d245f38d5cf68b98c8b39cf19`，关闭时全部未变。[产物清单](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_parquet_v4/artifact-manifest.json)登记 474 文件，SHA256 为 `83d6f1dd67fc6345ae7e78a288565f84e32442d6cec1de40662a4dae6b75f05e`。执行前方案快照及所有有意中断证据保留。

## 判断、限制与下一步

本轮支持固定范围的“原生 schema 兼容、提交恢复一致、合并清单分母闭合”。生产没有增加行数；这不是全剩余后缀处理、吞吐最优配置或生物身份验收。旧前缀仅核对溯源/状态列，本轮完整源 SHA 继承 v3.1 回执并检查 stat 与固定区间，未再次全源扫描。

当前入口只消费固定 manifest，以 2 条为一批反复校验完整账本，尚不适合百万条生产后缀。下一轮最小动作是形成一个文件的有界流式接续入口，沿用生产 10,000 条分片尺度和本轮 schema/提交协议，再制定锁交接。原生产父进程使用共享 ProcessPoolExecutor，需先核对 worker 归属及整池退出影响，不能将单杀一个 worker 当作安全的单文件交接；不得重跑 352 个已完成文件或在旧锁持有时写入同一生产目录。

20:32:43 UTC[交接快照](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_parquet_v4/handoff-status.json)：生产仍 352 COMPLETE / 7 BUILDING，123,190,624 条落盘、41,676 条 needs_review；PMC 本地 13 done / 19 failed / 1,033 pending，API 335 done / 249 partial / 56 failed，均维持暂停。API 累计 640 请求、5,774,633 已记账 token，本轮数据模型调用 0。GPU5 不分配，GPU6 继续排除且未 reset。本轮试验已结束，下一轮由外部调度器启动。

后继[单文件流式验证](20261022-pubchem-stream.md)已完成固定10,004条的生产分片尺度与提交恢复比较；正式生产入口和整池锁交接仍待完成。
