# ADT 0.8B 在 node16 的训练效率优化

状态：**夜间测试与诊断全部完成，性能收益已确认，正式代码尚未吸收**。2026-10-27 02:18 UTC（北京时间 10:18）结束，累计约 11 小时 41 分钟，实查 node16 八卡已释放。两臂各 7500 步，优化组合吞吐 **+9.05%**、每步时间 **−8.30%**；训练 loss 趋势接近，严格数值等价与下游折叠质量尚未成立为结论。

## 分析结论与下一步

1. **相对昨日版本新增约 9% 吞吐。** 对照基线包含昨日 README 要求的 `--te mlp`、FA3、FLA、8192 类结构输出头，双方均使用 8 张 H100、global batch 2048、pack 上限 16384、相同完整优化器初态和数据。稳定计时覆盖每次重启后的第 11–500 步，共每臂 7350 步；15 个 500 步区间全部获得正收益，范围 6.75%–11.86%，中位步耗时之比改善 8.90%。首组约 12% 的估计由完整长测的 **9.05%** 取代。含保存、不含模型加载的 7500 步训练循环耗时，基线 18730.38 秒、候选 17175.72 秒，少约 **25.91 分钟**。
2. **有效改动为元数据/监督索引预计算与复用，加 TE large BF16 和 16-token 对齐。** 每个 pack 在 CPU 一次生成序列边界、长度、序列编号及监督位置，供各层与输出头复用；扩展 TE BF16 到较大投影层；补齐 token 独立成段且不计损失或有效 token 数。原有 TE MLP 属于基线。融合 CE、额外预取、门控融合和 bucket 调整未提供额外收益；FP8 未通过本次短测门槛。
3. **未观察到训练 loss 劣化或非有限数值。** 两臂各消费 9,180,167,006 输入 token 和 4,520,963,503 监督 token。全部 7500 步平均 CE 为 2.205594 / 2.205663；首 500 步至末 500 步平均 CE：基线 2.247524→2.169369，候选 2.244640→2.171165。两臂均 7500/7500 步触发阈值 1 的梯度裁剪；均值梯度范数 3.4158 / 3.4283，最大值 7.4461 / 7.0776。训练前缀回放无法替代未见数据的折叠质量评估。
4. **长轨迹差异与基线重复波动同量级，但完整组合存在额外单步数值差异。** 对齐首 500 步，基线自身重复的梯度范数平均相对差 20.91%，候选相对基线为 21.63%；CE 对应为 0.403% / 0.386%。这支持将独立更新轨迹的累积波动纳入解释，不能据此宣称优化无损。同状态完整梯度相对 L2 差：基线重复 0.2243%，metadata-only 0.2449%，完整组合 1.1947%。TE large 与 padding 尚未分别拆分验证，不能独立归因到其中一项。
5. **优先整理元数据预计算及监督索引复用的集成。** 完整组合可保留显式开关，继续核对 TE large 与 padding 的单独影响，并做未参与优化选择的质量检查。当前 `train_fold.py` 正式入口尚未接入这些选项；本轮验证使用独立基准入口与实际修改后的模型路径。保存恢复检查已通过，但不据此宣称整套正式训练入口已验收。

本次复核确认冻结基线 62 文件及训练实现未改变；执行清单仅 guard 有已记录的子进程清理修订，未改变训练设置。[晨间复核](../../../../experiments/adt-efficiency-node16-20261026/control/morning-review.json)、[guard 修订回执](../../../../experiments/adt-efficiency-node16-20261026/control/guard-revision.json)、[最终执行状态](../../../../experiments/adt-efficiency-node16-20261026/control/tail-status.json)。

<!-- OVERNIGHT_ANALYSIS_START -->
## 夜间汇总（2026-10-27T02:17:55.448469+00:00）

已核对两臂各 **7500 步**、所有 8 个 rank 的对齐输入及完成回执。完整配对窗口平均吞吐提升 **9.05%**；结果仍需数值审查。

| 指标 | 基线 | 候选 |
|---|---:|---:|
| 平均秒/update | 2.4701 | 2.2651 |
| 输入 token/s | 495,547 | 540,400 |
| 平均 CE | 2.205594 | 2.205663 |
| 最大裁剪前梯度范数 | 7.4461 | 7.0776 |

对齐逐步 CE 平均相对差 0.360%；梯度范数平均相对差 23.01%。该长测差异包含独立更新轨迹的累积影响。

同状态、同一完整 global batch 的未裁剪全参数梯度诊断：

| 比较对象（相对 reference-a） | 梯度相对 L2 差 | 梯度余弦 | CE 绝对差 |
|---|---:|---:|---:|
| tail-fixed-reference-b | 0.2243% | 0.99999749 | 0.000000 |
| tail-fixed-metadata | 0.2449% | 0.99999700 | 0.000000 |
| tail-fixed-winner | 1.1947% | 0.99992867 | 0.000013 |

基线自身 500 步重复：对齐 CE 平均相对差 **0.403%**，梯度范数平均相对差 **20.91%**。用于估计同实现波动，不自动认定候选无损。

[逐区间完整统计及梯度贡献](../../../../experiments/adt-efficiency-node16-20261026/control/overnight-analysis.json)、[尾部诊断状态](../../../../experiments/adt-efficiency-node16-20261026/control/tail-status.json)。正式训练代码仍需人工审查后决定是否吸收。
<!-- OVERNIGHT_ANALYSIS_END -->

## 要回答的问题

在固定 ADT 蛋白数据、8192 类结构 token 损失、全局 batch 2048 和 FP32 主权重的条件下，能否迁移 2B 实验的成功经验，提高完整 optimizer update 的有效吞吐，并保持训练数值、序列隔离及保存恢复正确。

当前代码已使用 TE BF16 融合 MLP，未启用重计算，输出头也已缩减，不能直接套用 2B 的收益百分比。相关依据见 [ADT 源码核查](20261026-adt-fp8-audit.md)、[0.8B 文本对照](20261026-qwen08-fp8-speed.md)与 [2B 优化报告](20261025-fp8-performance.md)。

## 固定协议

- 原始代码：[yjx 提供的 README](../../../../../yjx/repro-adt-fold-v1-stage/code/README.md)。62 份文件冻结于 [baseline](../../../../experiments/adt-efficiency-node16-20261026/baseline)，修改仅在独立 [code](../../../../experiments/adt-efficiency-node16-20261026/code) 中。
- 单节点 8 卡，global batch 2048 条，pack 上限 16384；保留长度蛇形分卡、first-fit packing、FA3、FLA、结构 token 权重与同源排除。
- 同一冻结完整 checkpoint，恢复相同 FP32 主权重和 AdamW 状态，固定 lr=1e-4；共同回放原训练流前缀。**这是性能和数值对照，不是正式训练续训，也不是未见数据的质量评测**。初始单卡冒烟曾用 u30000 权重快照与新优化器，首步后 CE 明显跳变，故在任何八卡对照前修订协议为完整状态；该冒烟不纳入对照。
- 每臂使用相同数据前缀；长测臂内不重复数据。CAMEO 不参与参数选择。
- 首先验证完整训练步的 PyTorch Profiler / Nsight Systems 轨迹，再分别测试 CPU 预计算边界与监督索引、融合 CE、TE large BF16/FP8、门控小算子融合、输入预取和 DDP bucket。候选未经测试不称收益。
- 短测预先排除前 10 个 update，计入剩余全部步；计时覆盖数据、所有 microbatch、反向、通信、裁剪和 optimizer。报告输入与监督 token/s，单列启动编译、保存和 profiler 开销。
- 候选初筛：输入与监督量一致、loss/梯度有限；对齐平均 CE 相对差不超过 0.5%，梯度范数平均相对差不超过 5%。边界/索引优化另验梯度与序列隔离。重复速度提升至少 3% 才进入候选长测。此门槛不等于下游质量等价。
- FP8 原生 amax 同步保留；所有 rank 对齐 microbatch 次数，不足者执行零损失补齐，额外成本计入耗时，有效 token 分母不计补齐。
- 长测比较当前 TE MLP 基线与最快合格候选，检查训练稳定性及保存恢复；运行总预算从队列启动起 12 小时，到期或出现资源冲突、非有限梯度、显存余量不足时停止自身任务。

详细冻结协议：[protocol.json](../../../../experiments/adt-efficiency-node16-20261026/control/protocol.json)。

## 执行记录与偏差

1. node16 原 lsz 八卡作业及 305 个训练/编译子进程已按明确授权发送 SIGTERM，实查全部 GPU 退出。当前未发现 Claude Code 进程。[停止回执](../../../../experiments/adt-efficiency-node16-20261026/control/authorized-stop-node16.json)。
2. 释放后出现 lsz 的新单卡评测及后继生成作业，首次准入失败，没有混合负载测量。停止启动 shell 和其余同组 34 个子进程后重新探测。[后继停止回执](../../../../experiments/adt-efficiency-node16-20261026/control/authorized-stop-followup.json)。
3. 原代码 FA3 路径断言在 node16 失败：该节点 `/nas/nas8` 解析为 `/data`，断言比较规范化路径与未解析字符串。基准入口统一解析 overlay 路径；模型与算子代码不因此改变。保留失败 attempt。

## 初步正确性检查

2026-10-26 14:35 UTC，8 条真实训练记录、7514 个输入 token、3721 个监督 token：CPU 预计算边界与索引后的 loss_sum 与原路径同为 40973.8359375，命中数相同；修改后续序列时，首条序列输出最大差为 0。全参数梯度相对 L2 差 0.2242%，原路径自身重复差 0.2179%。原先的逐位式梯度门槛未通过，追加相同实现重复对照后，按重复波动评估为可进入八卡试验，**不声称梯度逐位一致**。这是根据观察增加的诊断，不是事先独立确认的质量结论。

[检查回执](../../../../experiments/adt-efficiency-node16-20261026/control/metadata-gate.json)、[逐层梯度诊断](../../../../experiments/adt-efficiency-node16-20261026/control/metadata-gradient-diagnostic.json)。完整 checkpoint 固定为 **u36059**，含 320 项 Adam 状态，SHA256 `dcfa4139ff6975303f2b0a87945fac57d7d60fc226b6292b65e90720c90cdf72`；原训练最终保存期间的一次远端复制出现 stale file handle，已弃用，成功副本由 node16 就地读写并核验稳定文件身份。

八卡基线首步 CE **2.259155**，裁剪前梯度范数 **2.8120**；首步含初始化，不计入正式速度窗口。[窗口与截止时间](../../../../experiments/adt-efficiency-node16-20261026/control/window.json)。

## 首组 500 步对照复核

2026-10-26 16:10 UTC，独立解析全部 8 个 rank 的日志、完成回执和 GPU 遥测：共 4000 对 rank/update 的输入 hash、输入与监督 token 数、pack 数和学习率一致；两臂全部完成，无非有限 loss/梯度，采样期间未见外部 GPU 作业。16:09 UTC 核查 node16 只有本实验的八个 GPU worker，队列继续执行优化版 501–1000 步，随后执行对应基线区间，截止时间保持不变。

候选为 **CPU 预计算 packed 边界及监督索引 + TE large BF16 投影 + 16-token 对齐填充**，保持 FP32 主权重与 AdamW 状态。这一轮胜出组合使用 BF16。

| 指标 | 原始 TE MLP BF16 基线 | 候选 |
|---|---:|---:|
| 稳定窗口平均秒/update（11–500 步） | 2.5284 | 2.2604 |
| 同窗口中位数秒/update | 2.4462 | 2.2521 |
| 同窗口 p95 秒/update | 2.6751 | 2.2993 |
| 输入 token/s | 484,262 | 541,691 |
| 监督 token/s | 238,486 | 266,768 |
| 全部 500 步平均 CE | 2.247524 | 2.244640 |
| 第 500 步 CE | 2.227586 | 2.243546 |
| 最大裁剪前梯度范数 | 6.3489 | 6.1902 |
| 梯度范数超过裁剪阈值 1 的步数 | 500/500 | 500/500 |
| 峰值 allocated 显存 GiB | 46.580 | 46.575 |

- 平均吞吐 **+11.86%**，平均每步时间 **−10.60%**；计入末尾保存的训练循环总墙钟为 1277.35 / 1142.00 秒，吞吐比改善 11.85%，不包含模型加载。
- 基线第 47 步有一次 **31.57 秒**停顿，主要记录在前反向区间，原因尚未定位，按原协议保留。中位数速度比改善 **8.62%**；重复短测基线 2.4645 秒、候选 2.2672 秒也支持存在收益，但不能据此把首组 11.86% 当作最终收益。首次短基线更慢，不用其与重测的平均值宣称约 32% 加速。
- 对齐逐步 CE 的平均绝对差 0.00868、平均相对差 **0.386%**，最大绝对差 0.04126；平均 loss 接近不代表质量提高。
- 对齐逐步梯度范数的平均相对差已达 **21.63%**，超过短测的 5% 筛选线。该指标包含 500 步独立更新后的累积轨迹差异；尚缺相同实现的长序列重复对照，不能把差异直接解释为无损或全部归因于随机波动。两臂裁剪频率同为 100%，也不能据此宣称梯度轨迹相同。继续长测期间保留为验收未决项。

复核脚本及原始统计：[analyze_first_pair.py](../../../../experiments/adt-efficiency-node16-20261026/control/analyze_first_pair.py)、[first-pair-audit.json](../../../../experiments/adt-efficiency-node16-20261026/control/first-pair-audit.json)。

## 短测筛选与保存恢复

- metadata-only 为 2.2825 秒/update；加入 large BF16 和对齐后两次为 2.2594 / 2.2672 秒。融合 CE、门控融合、预取、bucket 扩大及已测试组合没有超过当前最简胜出组合。短测不能精确拆分每个改动的独立收益。
- large FP8 为 2.2321 秒/update，但对齐平均 CE 相对差 **0.928%**、梯度范数相对差 **21.34%**，未通过预先设定的短测数值筛选，因此没有进入长测。66 个 TE 区域已逐 rank 确认实际启用 FP8；该结果只适用于这次 ADT 成熟状态、冷启动缩放的 40 步试验，不用于否定此前 2B 的 FP8 结论。[FP8 数值回执](../../../../experiments/adt-efficiency-node16-20261026/metadata-large-fp8-a/quality.json)。
- 候选第 20 步保存、恢复执行 21–40 步，8 个 rank 的权重及 optimizer 状态在加载后逐张量精确核对通过，输入 hash 一致。恢复后最大 CE 差 0.001462，小于基线独立重复最大差 0.012631；不声称恢复后逐位相同。[恢复回执](../../../../experiments/adt-efficiency-node16-20261026/control/resume-gate.json)。

## 完整 optimizer step 的 profile 初读

Nsight Systems 与 PyTorch Profiler 均完成基线和候选采集；预热后抓取 update 11–12，覆盖所有梯度累积 microbatch。Nsight SQLite 分析按每张 GPU 的区间并集去重，以下为 8 卡、2 步共 16 个设备/update 的平均值：

| 观测 | 基线 | 候选 |
|---|---:|---:|
| 带 profile 的 NVTX update 区间 | 2688 ms | 2385 ms |
| 无记录到 kernel/copy/memset 的 GPU 区间 | 353 ms | 145 ms |
| 计算 kernel 的并集时间 | 2166 ms | 2115 ms |
| NCCL 运行、未与本卡计算或 copy 重叠的区间 | 140 ms | 100 ms |
| kernel 数/update/GPU | 46,730 | 39,160 |
| 耗时小于 10 μs 的 kernel 数 | 21,073 | 13,777 |

这些轨迹支持的主要变化是**减少短 kernel 和 GPU 空隙**，计算 kernel 并集时间降幅较小。以 rank0 第 11 步为例，主线程 `cudaStreamSynchronize` 调用从 1080 次降到 40 次，`cudaMemcpyAsync` 从 1300 次降到 130 次；调用次数减少不等于同步等待总时间同比下降。数据准备的非 profile 均值仅约 10–12 ms/update，当前预取短测没有额外收益。

GPU 空隙还可能包含同步及采集开销，不能全部归因于 CPU；NCCL 未重叠区间也不是经干预确认的通信关键路径。这里只用 profile 定位工作，速度结论采用无 profile 的长测。FLA/卷积等算子的进一步融合仍可评估，当前没有实现或宣称额外收益。

[区间分析与方法](../../../../experiments/adt-efficiency-node16-20261026/control/nsys-analysis.json)、[分析脚本](../../../../experiments/adt-efficiency-node16-20261026/control/analyze_nsys.py)、[基线 Nsight](../../../../experiments/adt-efficiency-node16-20261026/profile-reference-nsys/nsys.nsys-rep)、[候选 Nsight](../../../../experiments/adt-efficiency-node16-20261026/profile-winner-nsys/nsys.nsys-rep)。

## 当前观测

### 夜间自动诊断安排

2026-10-26 16:26 UTC，用户同意继续夜间测试。依据已观察到的长测梯度轨迹差异，追加**探索性诊断**，原短测门槛与训练代码保持冻结。普通程序等待原套件正常退出后，重新做 node16 资源准入，再依次执行：

1. 从同一 u36059 完整状态、相同首个 global batch 2048，运行 reference 两次、metadata-only 一次、胜出组合一次；覆盖全部梯度累积，保存裁剪前的完整原生参数布局梯度，不执行 optimizer 更新。比较相对 L2、余弦、CE 与逐参数差异贡献。
2. 剩余时间足够时，基线从相同完整状态重跑 500 步，测量相同实现自身的轨迹波动，并与首组候选对齐。
3. 自动核对全部已完成的配对长测及诊断，把汇总写回本报告。只纳入完整配对窗口，保留停顿与失败；不自动判定数值等价或替换正式代码。

与原套件共用北京时间 **10 月 27 日 10:36** 截止；提前 90 秒留出停止清理余量。预算不足记录跳过，资源冲突、原套件异常或诊断失败则停止后继投递，无自动失败重试。固定梯度导出不参与速度比较。

[诊断协议补充](../../../../experiments/adt-efficiency-node16-20261026/control/protocol-diagnostics.json)、[尾部托管程序](../../../../experiments/adt-efficiency-node16-20261026/control/overnight_tail.py)、[尾部状态](../../../../experiments/adt-efficiency-node16-20261026/control/tail-status.json)、[完整统计](../../../../experiments/adt-efficiency-node16-20261026/control/overnight-analysis.json)。

<!-- AUTO_STATUS_START -->
UTC 2026-10-27T01:51:02.972523+00:00，状态：**执行完成，待分析验收**。队列截止：2026-10-27T02:36:52.690949+00:00。

[当前托管状态](../../../../experiments/adt-efficiency-node16-20261026/control/suite-status.json)；[逐臂汇总](../../../../experiments/adt-efficiency-node16-20261026/control/results.json)。

| 已完成运行 | 平均秒/update | 输入 token/s | 最后 CE |
|---|---:|---:|---:|
| reference-a | 3.4876 | 351,061 | 2.247373 |
| metadata-a | 2.2825 | 536,423 | 2.249067 |
| metadata-ce-a | 2.2920 | 534,186 | 2.230176 |
| metadata-large-pad-a | 2.2594 | 541,899 | 2.235682 |
| metadata-large-fp8-a | 2.2321 | 548,522 | 2.274349 |
| metadata-gate-a | 2.2750 | 538,187 | 2.240558 |
| metadata-prefetch-a | 2.3040 | 531,399 | 2.244799 |
| metadata-bucket100-a | 2.2794 | 537,137 | 2.235918 |
| metadata-ce-gate-prefetch-a | 2.3249 | 526,631 | 2.246846 |
| metadata-gate-prefetch-bucket100-a | 2.3191 | 527,945 | 2.238035 |
| reference-b | 2.4645 | 496,796 | 2.236355 |
| metadata-large-pad-b | 2.2672 | 540,029 | 2.226340 |
| resume-control | 2.2703 | 539,299 | 2.235167 |
| resume-replay | 2.2648 | 540,699 | 2.236456 |
| soak-reference-00500 | 2.5284 | 484,262 | 2.227586 |
| soak-metadata-large-pad-00500 | 2.2604 | 541,691 | 2.243546 |
| soak-metadata-large-pad-01000 | 2.2646 | 540,202 | 2.211544 |
| soak-reference-01000 | 2.4889 | 491,529 | 2.204926 |
| soak-reference-01500 | 2.4499 | 499,694 | 2.219634 |
| soak-metadata-large-pad-01500 | 2.2592 | 541,887 | 2.213988 |
| soak-metadata-large-pad-02000 | 2.2686 | 540,032 | 2.233421 |
| soak-reference-02000 | 2.4614 | 497,730 | 2.227543 |
| soak-reference-02500 | 2.4608 | 496,948 | 2.222851 |
| soak-metadata-large-pad-02500 | 2.2563 | 541,980 | 2.222992 |
| soak-metadata-large-pad-03000 | 2.2624 | 541,395 | 2.235959 |
| soak-reference-03000 | 2.4763 | 494,633 | 2.231778 |
| soak-reference-03500 | 2.4579 | 497,752 | 2.221269 |
| soak-metadata-large-pad-03500 | 2.2618 | 540,916 | 2.182013 |
| soak-metadata-large-pad-04000 | 2.2584 | 542,210 | 2.199098 |
| soak-reference-04000 | 2.4706 | 495,648 | 2.194488 |
| soak-reference-04500 | 2.4714 | 495,472 | 2.169044 |
| soak-metadata-large-pad-04500 | 2.2600 | 541,824 | 2.170767 |
| soak-metadata-large-pad-05000 | 2.3193 | 527,334 | 2.172729 |
| soak-reference-05000 | 2.4759 | 493,985 | 2.161993 |
| soak-reference-05500 | 2.4663 | 496,334 | 2.202863 |
| soak-metadata-large-pad-05500 | 2.2607 | 541,464 | 2.194073 |
| soak-metadata-large-pad-06000 | 2.2617 | 541,170 | 2.175973 |
| soak-reference-06000 | 2.4644 | 496,658 | 2.167603 |
| soak-reference-06500 | 2.4527 | 499,099 | 2.194069 |
| soak-metadata-large-pad-06500 | 2.2608 | 541,472 | 2.184339 |
| soak-metadata-large-pad-07000 | 2.2646 | 540,519 | 2.148481 |
| soak-reference-07000 | 2.4672 | 496,131 | 2.150320 |
| soak-reference-07500 | 2.4589 | 497,725 | 2.175356 |
| soak-metadata-large-pad-07500 | 2.2570 | 542,257 | 2.169597 |
<!-- AUTO_STATUS_END -->

## 证据与验收边界

- [实验目录](../../../../experiments/adt-efficiency-node16-20261026)、[源码身份](../../../../experiments/adt-efficiency-node16-20261026/control/source.json)。
- 原 README 所指 stage 上级 `PROTOCOL.md` 缺失；已只读核查 node3 编辑副本的协议，保留结构损失和 CAMEO 非调参约束。
- 夜间性能及训练数值分析已完成；完整组合的严格数值等价、未见数据质量及正式训练入口集成仍未验收。优化尚未替换正式运行代码。
