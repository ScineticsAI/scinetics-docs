# v23 FP8 训练优化报告：node16

状态：2026-10-25，按用户要求收敛并交付本版。逐项对照、组合的双工具剖析与通信重叠筛选已完成；冻结组合已完成全部 8 rank × 100 步有界验证，本版代码与报告交付完成。v23 正式训练已闭环停止。本实验承接 [完整 optimizer step 剖析](20261025-v23-fullstep-profile.md)，代码起点 `af753d4`，独立分支 `codex/fp8-perf-node16-20261025`。

**后续简化已完成：**当前 v1 方案采用缓存 64 + 预取 8 + 原整文复制，并使用 TE 原生 amax 同步。两组八卡 20 步对照见文末；下文 100 步性能数字属于初版配置，不转移为简化版的长程验收。

## 初版结论与采用决定（保留原验收身份）

原始 v23 FP8 同节点重复基线为 **11.44–11.57 s/step**。收敛组合短测为 **7.1261 s/step**；最终 100 步验证去掉前 5 步后，全部 95 步平均 **7.2033 s/step**，相对基线耗时减少 **37.0%–37.7%**、吞吐提高 **58.8%–60.6%**。保留相同 microbatch、GA、序列长度和每步名义 token 数；这是计算步骤的性能证据，不是长程科学质量或包含保存/评估的端到端承诺。100 步检查的稳定窗口比短测略慢，最终结论采用完整窗口；基线仅有两次 15 步回放，未对新组合第 16–100 步做原始配置的逐步配对。

| 配置 | 秒/完整 optimizer step | 采用决定 |
|---|---:|---|
| 原始 v23 FP8 两次基线 | 11.5685 / 11.4407 | 参照 |
| 读取器缓存 64 + token 切片 | 9.9942 | 采用 |
| 上项 + 重计算零值 amax MAX 省略 | 9.9105 | 保留断言；单项收益接近计时波动 |
| 上项 + Liger fused CE（chunk 16） | 9.0596 | 采用 fused CE，后续形状扫描选 chunk 64 |
| 上项 + MLP 局部 checkpoint | 7.9083 | 采用 |
| Liger64 + 上述组合 + prefetch 8（短测） | 7.1261 | 本版冻结组合 |
| 冻结组合 100 步，取 step 6–100 | **7.2033** | 全 8 rank 完成，作为本版主要持续吞吐结果 |
| 再打开 overlap_comm | 7.1276 | 无明确收益，不采用 |
| 关闭全部 checkpoint（早期 prefetch 2） | 7.4291 | 改变 FP8 history 推进，不采用；并非同一预取条件的比较 |

表内短测均为预热 5 步后的 10 步完整更新；分阶段收益不可直接相加。组合预取组相对 baseline-b 的 15 步最大 loss 绝对差 0.00219、最大裁剪前梯度范数相对差 2.55%；两次基线自身分别为 0.00193、1.89%。数值检查通过不等于差异不存在，全部有限也不等于长期质量相同。

**代码交付：** `eb63da34b7f5ace90aa1f0dd60a391f6db51bcfb`，分支 `codex/fp8-perf-node16-20261025`，起点 `af753d4`。本地独立提交，默认训练路径不启用性能选项。保存格式没有新增模型参数；runtime 与源码合同变化仍禁止跨配置直接恢复旧 optimizer checkpoint。代码、CPU 测试、领域文档与 changelog 在同一提交内；100 步验证源码快照与该提交 src 完全一致，见 [交付身份](/nas/nas8/users/wzc/experiments/fp8-performance-node16-20261025/control/release-identity.json)。

**交接：** [v23 闭环记录](20261023-v23-cpt.md)保留训练与 v22 比较的最终结论；[v1 训练 TR-007](../../../models/v1/training.md#tr-007fp8-完整训练步优化组合)记录复用配置和正式准入范围。新组合的完整保存/恢复、v1 数据与起点上的质量评测没有在本轮完成，不转移原配置的验收身份。

## 问题与协议

在同一八卡、microbatch 8、序列 2048、GA16、ZeRO-1、TE 2.8 delayed FP8 的配方中，分别优化数据读取、输出头交叉熵、checkpoint 重计算和 FP8 amax 同步，判断每项改动能否缩短完整 optimizer step，同时保留所声明的数值语义。

每个短程 attempt 从同一 v22 预热导出权重、新优化器、seed 42 和初始 pack 顺序开始，先预热 5 步，再记录至少 10 步。保持原始调度总步数；callback 有界停止，性能回放跳过最后权重导出。先做单项对照，再组合合格候选；确认组合收益时交错重跑基线。对不稳定、OOM、loss/梯度非有限或数据一致性失败的候选立即停止并保留失败证据。

测量完整 step 的墙钟时间、各 rank 峰值显存、loss/裁剪前梯度范数、FP8 归约次数、reader 分区命中/校验/组 pack 耗时。吞吐使用每步 2,097,152 个名义 token；数据比较另外核对有效 token 与 padding。DataLoader 以逐 pack 张量及游标一致为准；fused CE 比较 loss、输入与绑定权重梯度及短程更新；FP8 同步改动比较缩放/amax 状态和更新结果，改变缩放语义的候选不称作无损。重计算需同时验证显存和 FP8 状态恢复。

原始 attempt、源码快照、命令、配置及回执保存在 `/nas/nas8/users/wzc/experiments/fp8-performance-node16-20261025/`。这些短程结果只能支持工程性能与数值验收，不能替代长期质量实验。

## 执行记录

截至 2026-10-25 08:21 UTC，短测协议未更改；下表均为 rank 0 的 step 6–15，8 rank 均完成 15 步。

| attempt | 变体 | 平均秒/步 | 相对 baseline-b 耗时 |
| --- | --- | ---: | ---: |
| baseline-b | 原读取器、整层 checkpoint、原 CE | 11.5685 | 基线 |
| data-a | 分区缓存 8→64、只复制所需 token 切片 | 9.9942 | −13.61% |
| data-amax-a | 上项 + 重计算零值 MAX 归约省略，逐次 CUDA 断言 | 9.9105 | −14.33% |

`baseline-a` 在模型加载前失败：TE import 早于 FA3 兼容别名安装；修正 harness 后使用新 attempt，失败记录保留。后续 CE 与组合结果见下文；各 attempt 保留独立源码快照和配置。

### 数据与 FP8 状态

- `control/reader-exact-parity.json`：真实 1,153 pack × 3 张量（input_ids、attention_mask、labels）逐位一致，涵盖第一完整 optimizer step 的全部 rank、step 8000 附近 128 pack 和最后一 pack。17 项原有及新增 reader 测试通过，包含 overlay、padding、pickle、游标和切片边界。
- 原每 step 416 次小 amax MAX：正常前向 16 次 × 342 float、重计算 384 次 × 342 float、正常反向 16 次 × 228 float。`data-a/amax-values-rank-*.pt` 共 8×48 次采样的归约前/后输入全零。`data-amax-a` 的所有 8×15×384 次重计算调用均保留零值断言，省略 MAX 后仍执行 TE 原来的 scale/amax_history 更新；并未关闭正常前后向 amax 同步。
- 相对 data-a 的额外收益仅 0.84%，需复测后判断是否超过计时噪声；不能将归约数量减少等同于整体加速。
- 数据变体训练 loss 非逐位一致，15 步中最大绝对差约 0.00368；抽样权重最大绝对差 7.63e-6，FP8 scale/history 有差异。真实 reader 内容已证明一致，训练非确定性仍待同基线重复测量；不宣称训练位级无损。

### 输出头候选筛选

独立依赖目录 `deps/` 中安装 Liger 0.8.5 和 cut-cross-entropy 25.1.1，原训练环境未改。单 H100 使用隐藏宽度 2048、词表 264472、FP32 绑定参数、BF16 autocast，以及 causal shift / ignore_index=-100 / 有效 token mean；比较 dHidden 和 dWeight。预设门槛为 loss 相对误差 ≤1e-4、两种梯度相对 L2 ≤1e-2、cosine ≥0.9999。

`head-unit-a` 的 541M 参数 FP32 cosine 累加出现 >1 的统计误差，不能作为验收依据；改用分块 FP64 归约，`head-unit-b` 重新确认 Liger。完整 [8,2048,2048] 输入下，参考/Liger chunk_memory=16 的稳态中位数为 148.48/96.25 ms，峰值 allocated 为 59.65/7.25 GiB（仅输出头微基准，不是整模型峰值）。loss 相同；dHidden/dWeight 相对 L2 为 9.83e-6/0.001656，cosine 为 0.99999999995/0.99999863。绑定权重 dW 使用 FP32 累加，属于浮点舍入差异，并非位级一致。

CCE 关闭梯度过滤后完整形状约 279 ms，且 dHidden 相对 L2 约 1.2%，没有进入八卡候选。Liger chunk_memory=8 约 117 ms；选择更快的 16。CPU 真正 Qwen3.5 小模型适配测试 3 项通过，验证了绑定参数梯度、eval logits 保留及不支持输入显式报错。


### 交错基线与 checkpoint 范围

`baseline-c` 再次完成 15 步，step 6–15 为 11.4407 s（逐步标准差 0.2229 s）；baseline-b 为 11.5685 s（0.1571 s）。两次基线计时相差约 1.1%，原始 loss 最大差 0.00193、裁剪前梯度范数最大相对差 1.89%。这证明完整训练存在非确定性，但不能据此将任意候选差异都归因于噪声。

`data-head-a`（Liger 16、整层 checkpoint）为 9.0596 s，峰值 allocated 15.78 GiB；`data-head-mlp-a` 为 7.9083 s（0.1707 s），峰值 39.18 GiB，保留每 step 384 次重计算 scale/history 更新，去掉 GDN/attention 的额外前向。相对两次基线，耗时减少 30.9%–31.6%。15 步 loss 最大绝对差分别为 0.00128/0.00513，梯度范数最大相对差 1.60%/1.93%；没有非有限值。尚不能用这 15 步宣称长期质量等价。

`head-tune-a` 同时在 5 张 H100 做每卡自己的 reference 配对，完整形状下 chunk_memory=16/32/64/128/256 分别为 96.12/90.18/86.69/87.48/87.29 ms，所有梯度与 loss 门槛通过；64 和 128 实际同为两个 token chunk，因此选择 64。该轮权重为 FP32 参数；另测 BF16 参数以覆盖 DeepSpeed 转换后的实际路径，最终整模型 dtype 由 on_train_begin 直接留档。


### 去掉全部 checkpoint 的独立候选

`data-head-none-a` 完成 15 步，step 6–15 平均 7.4291 s，峰值 allocated 53.62 GiB，loss/梯度均有限。其每 step 只有正常前向/反向各 16 次 amax 归约，删除了 384 次重计算 scale/history 更新；这会改变 delayed-scaling 历史推进，作为单独训练配方候选保留，不作为语义不变的替换。该 trial 的 on_train_begin 证实 DeepSpeed 后全部模型参数为 BF16（2,246,320,960 元素，含冻结视觉模块）。

对应 `head-bf16-a` 用完整尺寸、BF16 参数验证 Liger 64：reference/fused 为 144.99/84.56 ms；loss 相对差 7.40e-8，dHidden/dWeight 相对 L2 为 1.02e-5/2.19e-4，cosine 为 0.99999999995/0.999999976，均通过。FP32 参数微基准另存，不再将它误称为 DeepSpeed 的实际参数 dtype。

后续已使用 runtime 原生显式开关验证 Liger 64 + MLP checkpoint + reader64/slices + 零值 MAX 省略，完成 8 rank 的 step 6–7 profiler；100 步有界稳定性检查也已完成，见后文。所有时间结论使用自定义完整 step 墙钟；HF 提前停止后的 train_samples_per_second 使用计划总步数，不作为本实验吞吐。


### 原生组合、预取与剩余瓶颈

2026-10-25 的 `combined-prefetch-a` 使用上述原生配置，并将每 worker 的 DataLoader prefetch_factor 从 2 增至 8（worker 数仍为 2）。8 rank 均完成 15 步；step 6–15 为 **7.1261 s/step**，峰值 allocated 42.21 GiB。相对 baseline-b/c 的 11.5685/11.4407 s，耗时减少 **37.71%–38.40%**，名义吞吐提高 **60.55%–62.34%**。这是完整 optimizer step 的短程实测；原需 12 小时的相同计算量可外推至约 7 小时 25 分钟，不含启动、保存、评估，也不代表长程端到端已验证。此轮同时采用先前微基准选出的 Liger chunk_memory=64，不能将相对 7.9083 s 的全部改善单独归因于预取。

依据：[原始逐步计时](/nas/nas8/users/wzc/experiments/fp8-performance-node16-20261025/combined-prefetch-a/timing-rank-0.jsonl)、[rank 0 完成回执](/nas/nas8/users/wzc/experiments/fp8-performance-node16-20261025/combined-prefetch-a/complete-rank-0.json)。比较对象是同节点原始 v23 FP8 配置，不是历史 v22 BF16 运行。

此前 prefetch_factor=2 的 `combined-torch-a` 与 `combined-nsys-a` 均完整捕获 step 6–7、每步全部 GA16、全部 8 rank：

- PyTorch Profiler：rank 0 DataLoader 等待从原来的约 1.4 s/step 降至 0.329–0.381 s/step；MLP 仍重计算，GDN 前向调用从两步 1,152 次降至 576 次，与反向次数一致。输出头 GEMM 与 fused CE 合计约 1.34 s/step。TE fused amax/scale 更新两步 832 次共约 0.006 s，更新 kernel 自身已不是主要瓶颈。
- Nsight Systems：两步窗口 15.6086 s，各 GPU 计算并集 13.432–13.596 s、仅通信 0.579–1.084 s、空闲 1.052–1.529 s，尚未观察到计算/通信重叠。GPU 间拓扑均为 NV18。归约 payload 核验发现大量 FP32 NCCL 活动对应微小 amax；不能据其 kernel 时长推断大梯度传输带宽不足。
- 仍有大量短逐元素、转换与归约 kernel。按用户收敛版本的要求，RMSNorm 编译、CUDA Graph 与新 GDN kernel 留作后继研究；仅准备但未启动的 compile attempt 不作为正负结果。不把 profiler 本身扰动后的时长作为吞吐数据。

原始证据：[Torch 分析](/nas/nas8/users/wzc/experiments/fp8-performance-node16-20261025/combined-torch-a/profile/timeline-summary.json)、[Nsight 分析](/nas/nas8/users/wzc/experiments/fp8-performance-node16-20261025/combined-nsys-a/profile/timeline-summary.json)。全部 trace/report 保留在各 attempt/profile 下。当前仓库检查为 89 项单元测试通过、2 项跳过；格式基线 221 文件、上下文校验均通过，测试不能替代组合的保存/恢复与长期质量验证。


### 通信候选与本版收敛

`combined-prefetch-overlap-a` 全部 8 rank 完成 15 步，step 6–15 为 7.1276 s（标准差 0.0100 s），对照关闭 overlap 的 7.1261 s（0.0072 s）；相差约 +0.02%，本轮无可辨收益，保留原 `overlap_comm=false`。loss/梯度均有限。没有继续搜索 bucket 或更改节点拓扑，避免把未测方案混入本次交付。

`combined-prefetch-100-a` 冻结上述 native runtime 组合，延长至 100 步；仍用原始 32,201 步 scheduler、新优化器、同一权重和 seed，不重启正式 v23。预热仍为 5 步，后续 95 步全部进入汇总，不挑选最快窗口。此次有界运行用于检查持续吞吐与有限值，不写正式权重，也不覆盖保存/恢复或长期收敛问题。


## 解释与后继边界

- **为何原 FP8 没有快到预期：**原实现的整步还包含 FP8 不加速的数据等待、264,472 行输出头、FP32 softmax/CE、GDN/attention 重计算、CPU 发射与通信等待。只提高 Linear GEMM 吞吐不会按相同比例缩短整个 optimizer step。本轮保持训练批量，直接减少了这些成本。
- **哪些可按相同数据语义复用：**读取缓存、切片复制和预取未改变输入序列、监督和排序；实测 pack 比对有确切分母。缩放优化只省略被逐次验证为零的 MAX，不省略历史更新。后者额外收益不足以独立作强结论。
- **哪些属于数值近似：**fused CE 的权重梯度累加顺序改变；缩小 checkpoint 范围改变执行时序。实际形状的 loss/梯度容差已测，短程轨迹也留档；不宣称整体 bitwise 相同或已经证明长期非劣。
- **哪些没有在本版解决：**长程保存/评估开销、新配置完整恢复、科学质量、其他模型/词表/序列形状。日志/保存默认行为未更改；回放跳过最终权重导出，性能百分比不包含它们。未对新 GDN kernel、CUDA Graph、编译、bucket 和拓扑作未经验证的采用决定。

本次闭环允许后继任务继续研究这些问题；它不把未完成项写成失败，也不通过延长原 v23 正式训练来替代独立准入。


## 最终 100 步验收与闭环（2026-10-25 09:18 UTC）

`combined-prefetch-100-a` 已正常退出，监督器状态 COMPLETE，8/8 rank 均保存 step 100 完成回执。step 6–100 的 rank 0 平均 **7.2033 s/step**、中位数 **7.1512 s**、标准差 **0.2010 s**，范围 **7.1079–8.1662 s**；全部 8 rank 稳态均值范围为 7.2033–7.2033 s。偶发较慢步仍保留在均值中。

名义吞吐 **291,139 token/s**，峰值 allocated **42.21 GiB/卡**。100 步 loss 与裁剪前梯度范数均有限；最后 loss **1.566280**、grad_norm **13.596270**。此回放从预热权重和新优化器开始，梯度范数处于训练早期，不能与正式 v23 step 8347 的后期范数直接比较。

最终采用：reader64/slice、workers2/prefetch8、Liger64、MLP checkpoint、零值 recompute amax MAX 省略；保持 overlap_comm=false。原始 v23 以最终 8347 步记录闭环，所有性能回放均独立结束；未启动编译候选或新的正式训练。

[完整验收数据](/nas/nas8/users/wzc/experiments/fp8-performance-node16-20261025/control/release-100step-audit.json) · [全部短测汇总](/nas/nas8/users/wzc/experiments/fp8-performance-node16-20261025/control/summary.json) · [逐步计时](/nas/nas8/users/wzc/experiments/fp8-performance-node16-20261025/combined-prefetch-100-a/timing-rank-0.jsonl)。代码检查为 89 项测试通过（2 跳过）、221 文件冻结身份通过、上下文与 diff 校验通过。交付为显式启用的工程版本；新配置保存/恢复和 v1 质量评测是后继准入，不在本轮完成范围内。


## 配置简化补充验证（2026-10-25，协议修订）

用户明确选择简化 DataLoader，并询问零值 amax 省略的额外收益。本轮保持 v23 正式实验闭环，仅对交付方案做独立短测：采用原来的整文复制，只保留每 worker 分区缓存 64、workers 2 / prefetch 8；Liger64、MLP checkpoint 和其他数值配置不变。

预先固定两个 attempt：`simple-reader-amax-a` 开启零值 amax 省略，`simple-reader-native-amax-a` 关闭该补丁、沿用 TE 原生 MAX；均从相同初始权重、seed、pack 顺序和原调度出发，完整 20 步，前 5 步预热，step 6–20 全部计入时间及数值对照。分别判断关闭切片是否明显退化、在简化 reader 中 MAX 补丁收益是否值得保留。历史 0.84% 仅是早期整层 checkpoint 配方的单次观测，不预设它适用于当前组合。不覆盖既有 100 步结果或其配置身份。


### 简化验证结果与最终采用

2026-10-25 09:46 UTC，两组均完成 8/8 rank × 20 步，正常退出。计时窗口统一为 step 6–20；原切片配置从既有 100 步回放中取相同窗口，所有慢步均保留：

| 配置 | 平均秒/步 | 中位数秒/步 | 每步 amax MAX 次数 |
|---|---:|---:|---:|
| 原切片读取 + 缓存/预取 + 零值补丁 | 7.1954 | 7.1291 | 32 |
| 简化整文读取 + 缓存/预取 + 零值补丁 | 7.1780 | 7.1275 | 32 |
| 简化整文读取 + 缓存/预取 + TE 原生同步 | **7.2875** | **7.2068** | **416** |

**DataLoader：**关闭切片后，同窗口均值低 0.24%，中位数基本相同，本轮没有看到速度损失；实际 16 份 reader 回执记录整文读取 148,795 次，确认运行了原读取路径。采用 cache 64、workers 2 / prefetch 8、`read_document_slices=false`。

**零值 amax：**当前简化组合的单次配对中，省略 MAX 平均节省 0.1095 s/step，即 1.50% 耗时；中位数差约 0.0793 s（1.10%）。两组最慢步均为 step 16，均值受输入等待差异影响，不能把 1.50% 写成多次重复确认的恒定收益。此前 0.84% 来自不同的整层 checkpoint 配方，保留为历史观测。归约数量从 416 降到 32，并不对应相同比例的整步时间节省。

**采用决定：**按简化和维护成本的取舍，当前 v1 方案设 `skip_zero_recompute_amax=false`，使用 TE 原生归约；补丁仍可显式选择。保留 Liger64 与 MLP checkpoint。简化版短测为 7.2875 s/step，相对原始两次基线的 11.44–11.57 s，耗时仍减少约 36.3%–37.0%；未为简化版重跑 100 步，不能沿用初版的 100 步验收名义。

两组 loss/梯度均有限，峰值 allocated 同为 42.21 GiB/卡；相同 20 步的组间 loss 平均绝对差 0.001697、最大绝对差 0.009591，梯度范数最大相对差 4.95%。本轮用于性能取舍，不据此宣称长期质量或逐位一致。原正式 v23 继续保持闭环停止。

[简化配对验收](/nas/nas8/users/wzc/experiments/fp8-performance-node16-20261025/control/simplification-audit.json) · [当前完整配置与回执](/nas/nas8/users/wzc/experiments/fp8-performance-node16-20261025/simple-reader-native-amax-a/)。源码仍为 `eb63da3`；本次修改的是采用配置和文档，未改计算实现。89 项测试通过（2 跳过），冻结文件校验通过。

## 工程交付完成（2026-10-25）

用户已接受最终简化方案，并在后续明确取消 PR，改为合入本地主线。FP8 核心、简化 reader 配置、Liger64 和 MLP checkpoint 已合入 `scinetics/main`，提交 `294215578a7e265ea5ef2e977a568fa8fcd33fdd`；默认方案采用 TE 原生 amax 同步。统一 YAML 入口同时增加0.8B支持，具体训练/恢复/导出验收见[0.8B记录](20261025-qwen35-08b.md)。

v23 正式服务与监控 timer 再次核实均 inactive，进度仍为8347，未重启训练。历史日志、checkpoint8000与原性能实验身份继续保留；本次代码合并不补作 v22/v23 科学质量等价结论。后续采用位置为 [v1 训练 TR-007 / TR-008](../../../models/v1/training.md)。
