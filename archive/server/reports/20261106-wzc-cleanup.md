# wzc 本地存储瘦身评估（2026-11-06）

用户确认旧恢复点不再需要后，已于 **2026-11-06 09:39 UTC** 删除四处旧 v23 优化器目录内的 **68 个文件，109,888,602,112 B（102.34 GiB）**。执行前重新核对完整文件集合、inode、大小、mtime、链接数和保护规则；执行后 **286 个保留文件身份不变**，四处目标目录均已移除。模型权重、最新完整恢复点、实验配置和结果继续保留。

共享 nas8 卷可用空间从 409,316,884,480 B 增至 519,205,552,128 B，净增 **102.34 GiB**；使用率由约 95% 降到 93%。共享卷同期写入可能影响净变化。远端 SSH 本轮仍不可达，本次执行依据用户明确确认；没有声称重新核验了远端进程。[执行回执](/nas/nas8/users/wzc/audits/storage-cleanup-20261106/deletion-receipt.json)。

## 实测范围与占用

清理前全目录合计 **1,406,377,369,600 B（约 1.28 TiB / 1.41 TB）**。2026-11-06 UTC 在 `host-10-200-1-3` 挂载的 `/nas/nas8/users/wzc` 上使用 `du -x -B1`，不跟随软链接。nas8 挂载来源为 `10.10.10.16:/data`，初查整卷使用率 95%、可用约 382 GiB。不同目录间存在硬链接，分项统计受遍历顺序影响，不能简单相加得到删除收益；运行中目录也可能增长。这里不包含 Pro5000 同名存储。

| 目录 | 分配占用（GiB） | 评估 |
|---|---:|---|
| `experiments` | 811.17 | 主要收缩方向；逐实验核对恢复与评测依赖 |
| `audits` | 246.44 | 大量来源映射、删除和验收回执；优先考虑无损归档，不能整体删除 |
| `code` | 137.40 | 代码目录含运行资产，本轮未逐项核验删除资格 |
| `models` | 53.42 | 本轮保留 |
| `envs` | 32.17 | 本轮保留 |

原始目录统计和逐文件候选保存在 [本次审计目录](/nas/nas8/users/wzc/audits/storage-cleanup-20261106/)。这些值是目录分配字节，不是共享卷的释放承诺。

## 第一批：只收缩四处旧优化器状态

以下路径均相对于 `/nas/nas8/users/wzc/experiments/`，仅列出的 `global_step*` 子目录已删除，父 checkpoint 保留。

| 已删目录 | 文件数 | 分配占用（GiB） |
|---|---:|---:|
| `v23-v22reuse-node16-20261024/attempt01/model/checkpoint-7000/global_step7000` | 9 | 25.5854 |
| `v23-v22reuse-node16-20261024/attempt01/model/checkpoint-7500/global_step7500` | 9 | 25.5854 |
| `v23-resume-24gpu-20261025/model/checkpoint-2500/global_step2500` | 25 | 25.5855 |
| `v23-resume-24gpu-20261025/model/checkpoint-3000/global_step3000` | 25 | 25.5855 |
| 合计 | 68 | **102.3417** |

逐文件 `lstat` 已确认候选为普通文件、无软链接、硬链接计数均为 1；真实路径未落入保护规则前缀。清单记录 inode、device、大小、分配块、mtime，见 [optimizer-candidates.json](/nas/nas8/users/wzc/audits/storage-cleanup-20261106/optimizer-candidates.json)。执行前已重新比对文件身份及保护规则，旧恢复点用途由用户确认；该清单保留为删除前快照，执行结果以删除回执为准。

保留这四个 checkpoint 的 `model.safetensors`、tokenizer、trainer state、RNG、scheduler、配置和日志；已实查各自权重文件存在且约 5.58 GB。完整保留旧训练 `checkpoint-8000` 和续训 `checkpoint-3500`，其 `global_step*` 分别有 9/25 个文件；本轮未重新加载数十 GB 状态验证恢复。8000 的优化器文件已有三个硬链接，不能将重复目录占用算成多份可释放量。

代价：上述四个旧点失去包含 optimizer 的精确续训能力；已有模型仍可用于推理和重新初始化优化器的训练。依据是[旧 v23 闭环记录](../../experiments/records/20261023-v23-cpt.md)和[三节点续训记录](../../experiments/records/20261025-v23-resume.md)。续训仍有空解码及终止原因未明的问题，因此保留各点权重用于诊断，不把整项研究称为全部结论完成。

## 后续候选和保留边界

| 对象 | 当前占用（GiB） | 判断及下一步 |
|---|---:|---|
| `experiments/adt-dpo-million-20261029` | 312.28 | **保留**。references 占 293.48 GiB，source-batches 16.82 GiB；controller-state、pool、production-settings 在本轮观察时仍更新，不能视为已结束实验。后继 AFDB 选池还引用 source-batches。 |
| `experiments/h100-perf-20261103` | 57.15 | 四次训练有 `COMPLETE.json`，主要是十步测试权重及优化器。可继续核验同臂 final/checkpoint 权重是否逐字节相等，再考虑去重；8 份同大小权重不等于已证实重复。 |
| `experiments/adt-efficiency-node16-20261026` | 54.25 | 两臂 7000/7500 保存点各约 8.88 GiB；优先评估较早 7000 两点，保留输入、恢复验收点和 7500 端点。尚未完成消费者与文件级核验，不计入首批收益。 |
| `experiments/fp8-qwen35-08b-20261025` | 31.49 | 可进一步审查三臂 checkpoint-8；保留 step2 恢复证据、step10 端点和原生导出。尚未计入首批收益。 |
| `audits/raw-48h-20261030` | 53.54 | 其中 delete 占 53.12 GiB，保存原始数据处理/删除回执；status 为 `PASS_FINISHED_WITH_HOLDS`。应做全量可恢复归档并更新读取入口，不能仅因处理结束删除。压缩收益尚未实测。 |
| `audits/l1-crossdocked-archive-coverage-20261103` | 27.44 | 包含大规模 archive→batch→L1 映射与来源索引；属于原件与当前数据的追溯依据，保留。 |
| `audits/d1-sft-construction-20261029` | 26.72 | 候选数据与构建证据，尚未证明可丢弃。 |
| `audits/l1-v3-20261104` | 17.71 | compat 占约 16.39 GiB，关联 v2 删除后的兼容回读与等价性证据，保留。 |

[保护清单](../../../reference/server/storage/protected-data.md)及[机器可读规则](../../../server/storage/protected-paths.json)继续生效。本轮没有移动、删除、chmod 受保护资产，没有停止训练或改写其他会话的文档。本次删除文件分配量为 **102.34 GiB**；其余候选未执行。

## code 为什么占约 137 GiB

2026-11-06 09:39 UTC 补充只读盘点，`code` 独立遍历为 147,530,702,848 B（137.40 GiB）。主要是仓库内的模型、实验产物和 Python 环境，并非源码正文。独立扫描与前次全根扫描存在微小差异，可能来自同期写入或硬链接计数归属。

| 位置（相对 code） | 占用（GiB） | 内容 |
|---|---:|---|
| `AI4AI/runs` | 118.64 | 历史训练产物；其中 14 个 `model.safetensors` 各 8,322,468,560 B，合计约 108.51 GiB 逻辑大小，链接计数均为 1。尚未验证内容相同，不能直接去重。 |
| `TechRound/verl/.venv` | 8.58 | Python 运行环境及依赖 |
| `TechRound/artifacts` | 4.27 | 主要是 Qwen3.5-2B 权重 |
| `AI4AI/data_versions` | 3.96 | 数据版本资产 |
| 其余 | 约 1.95 | 源码、Git、其他环境与工具等 |

`AI4AI/runs` 内主要六组为 NC-L1（41.57 GiB）、PP-PR-v2（23.63 GiB）、NC-SEMANTIC（16.74 GiB）、NC-COVERAGE（16.71 GiB）、PP-D0-CPT18000（7.91 GiB）、ME-2B-SFT（7.89 GiB）。后续最有价值的是逐实验核对这 14 份权重的结论、端点与消费者；本轮只解释 code 占用，没有删除 code 下文件。单纯搬到同一 nas8 的 experiments 不会释放空间。

目录明细见 [code 一级/二级盘点](/nas/nas8/users/wzc/audits/storage-cleanup-20261106/wzc-code-du-20261106.tsv)及[实验与环境明细](/nas/nas8/users/wzc/audits/storage-cleanup-20261106/wzc-code-details-20261106.tsv)。
