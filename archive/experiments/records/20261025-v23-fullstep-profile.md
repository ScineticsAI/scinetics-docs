# v23 完整 optimizer step 性能剖析（node16，2026-10-25）

## 问题与状态

剖析已完成，后续组合优化已形成 [v23 FP8 训练优化报告](20261025-fp8-performance.md)，并纳入 [v1 训练 TR-007](../../../models/v1/training.md#tr-007fp8-完整训练步优化组合)。本页保留优化前的测量与判断，采用结果以优化报告为准。

定位 v23 八卡 TE FP8 正式配方中一个完整 optimizer step 的主要耗时，覆盖 16 个梯度累积 microbatch、前反向和优化器更新。用户要求停止正式训练后，node16 的 `wzc-v23-v22reuse-fp8-node16-20261024.service` 及其恢复监控 timer 已停止；最后逐步进度为 **step 8347/32201**，最近完整 checkpoint 为 **step 8000**。不再自动恢复正式训练。

本次剖析在独立输出目录 `/nas/nas8/users/wzc/experiments/v23-fullstep-profile-node16-20261025/` 运行。正式源码保持冻结；短程 replay 沿用同一模型结构、TE 2.8.0 delayed FP8、8 张 H100、microbatch 8、GA16、ZeRO-1、数据读取入口及训练环境，从 v22 预热导出的原生权重启动**新优化器和初始数据窗口**，预热 5 个 optimizer step，捕获 step 6–7。它是性能定位实验，**不是**生产 step 8000 权重、优化器或数据游标的恢复验证。捕获没有周期性 checkpoint 保存，不能据此量化保存停顿。

## 原始证据

- PyTorch Profiler：`attempt06/profile/torch-rank-0.json` 至 `torch-rank-7.json`，逐 rank 操作表 `torch-ops-rank-*.json`，`torch-capture-complete.json`。每个 trace 均为 2 个完整 optimizer step、共 32 个 microbatch。rank 0 时间线重算见 `attempt06/profile/timeline-summary-rank0.json`，脚本 `analyze_trace.py`。
- Nsight Systems 2025.3.2：`attempt07/profile/nsys.nsys-rep`、`nsys.sqlite`、`nsys-stats_*.csv`、`nsys-capture-complete.json`；8 张 GPU 均有 kernel 数据。8 卡时间线重算见 `attempt07/profile/timeline-summary.json`，脚本 `analyze_nsys.py`。
- 配方、runner 和局限分别见两个 attempt 的 `PROFILE_PLAN.json`、`recipe.yaml`、`runtime.yaml`、`profile_runner.py`。PyTorch 和 Nsight 是两次独立短程 replay；工具开销不同，不能把二者的单步墙钟时间直接相减。

## 观测

| 观察项 | 结果 | 解释边界 |
| --- | --- | --- |
| PyTorch 全步墙钟 | rank 0 第 6、7 步分别 **12.118、11.721 秒**；8 rank 两步均值约 **11.918 秒/步** | Profiler 有明显开销；正式训练 step 1000–8000 为 11.344 秒/步 |
| Nsight 全捕获窗口 | step 6 开始到 step 7 结束约 **21.623 秒**，含两步之间的空档 | 单独 NVTX step 范围会漏掉步间等待，故以捕获窗口分析空隙 |
| Nsight GPU 时间线 | 各卡两步内计算独占 **17.51–17.76 秒**、NCCL 独占 **0.75–1.73 秒**、GPU 空闲 **2.22–3.11 秒**；通信与计算重叠为 0 | Nsight 记录的该配方执行时间线；rank 间 NCCL 等待不相同，不宜将所有 rank 耗时相加 |
| FP8 小归约 | PyTorch 两步/rank 共 **914 次** `nccl:all_reduce`；其中 **800 次**输入为 342 个 FP32 元素，**32 次**为 228 个 FP32 元素，即每个 microbatch 分别 25 次和 1 次 | TE delayed scaling 在源码中设置 `reduce_amax=True`；`fp8.py` 对拼接 amax 执行同步 all-reduce。Nsight 的 ring-LL NCCL kernel 两步每卡 836 次，是通信主体 |
| 输出头与交叉熵 | 每个 microbatch 的 logits 为 `[16384, 264472]`；rank 0 两步的输出头三次 `aten::mm` 共 **2.189 秒**、log-softmax 前反向共 **1.501 秒**、该尺寸的 `copy_` 共 **0.717 秒**，约 **2.20 秒/步** GPU 执行时间 | 三类已识别操作互不重复；不是 fused CE 的已验证收益。单次 log-softmax 输出约 17.33 GB（FP32），logits matmul 约 8.67 GB（BF16） |
| 数据与 GPU 空隙 | PyTorch rank 0 两步 GPU 空闲 **1.687、1.643 秒**；16 次 DataLoader `__next__` 各步累计 **1.417、1.384 秒**，均与 GPU 空闲区间重合，主要集中在步开始约 1.4 秒内 | 说明输入等待是可见瓶颈；DataLoader 调用时间不是纯 I/O 时间，仍需拆分存储读取、pack/collate 与进程调度 |
| 重计算 | 32 个 microbatch 中，`_LayerNormMLP` 前向 **1536** 次、反向 **768** 次；`ChunkGatedDeltaRuleFunction` 前向 **1152** 次、反向 **576** 次 | TE 非重入 checkpoint 使这些前向各重算一次；这是实际执行次数，不等于删除 checkpoint 后的净提速。GPU 使用约 72–74 GiB/卡，显存余量有限 |
| GPU 活动事件数 | Nsight 两步总计约 **139 万**次 GPU 活动事件（kernel、memcpy、memset），约 **8.7 万次/卡/步** | 表明碎 kernel 与 CPU launch 开销值得继续检查；单独数量不能证明 CUDA Graph 会带来净收益 |

Gated DeltaNet 并非本次首先需要更换的内核：PyTorch 中其自定义前向和反向函数分别占 rank 0 两步约 **1.09、0.94 秒**，其内部还有独立 kernel，不能把函数自耗时当成完整模块成本。输出头、输入等待和 FP8 缩放通信的证据更明确。

## 判断与优化顺序

1. **先消除输入等待。** 现有 DataLoader 配置每 rank 2 worker、预取因子 2；在固定权重和数据顺序的短跑中分开计时 token 读取、pack/collate、进程间取 batch，并比较增加 worker/预取或本地缓存。目标是减少与 DataLoader 重合的约 1.4 秒/步 GPU 空闲；实际收益需由端到端 A/B 确认。
2. **减少 FP8 amax 小通信的次数或等待。** 342 元素归约每 microbatch 25 次，且本次轨迹中没有与 GPU 计算重叠。检查 TE autocast 与 checkpoint 边界是否造成重复同步，优先保持 `reduce_amax=True` 的数值语义并批量化或延后归约。若实验 `reduce_amax=False`，必须另做多卡稳定性、loss/梯度及恢复一致性验收，不可把短程提速直接合入。
3. **评估 fused linear cross entropy。** 当前大词表 logits、FP32 log-softmax 和拷贝构成约 2.2 秒/步的直接 GPU 执行时间，并占显存。候选实现先做逐 token loss/梯度数值对齐和显存峰值核对，再在相同 GA16 配方中比较端到端时间。
4. **最后调整 checkpoint 范围和碎 kernel。** MLP、Gated DeltaNet 前向均执行两次；选择性不重算可能更快，但当前显存已约 72–74 GiB/卡，必须先测峰值。CUDA Graph/融合也需先处理输入与通信边界，再看是否真能缩短全步墙钟。

本轮没有针对 v22 同环境抓取相同 trace，故只能解释 v23 内部瓶颈，不能直接把各项耗时当作 v22→v23 速度差的因果分解。正式训练历史比较仍为 v22 13.060、v23 11.344 秒/步，时间减少 13.14%。

## 方案边界：2026-10-25 后续代码核查

以下保留优化实施前的核查状态；后来安装的独立依赖、实际对照及被否定候选见优化报告。

`CurriculumDataset.__getitem__` 每个 pack 都查 chunk/document 索引并拼接 NumPy 数组；父版 `D2Dataset` 有 1,165 个分区，但每个 worker 的打开分区缓存上限为 8。缓存未命中时 `_open` 会重新校验索引文件 SHA、扫描行号和长度，并创建 memmap；固定 pack 置换可能增加切换频率。**这只是待测候选原因**，Profiler 目前只证明 DataLoader 等待与 GPU 空闲重合。可在独立 replay 中记录每个 worker 的分区命中率、`_open`/SHA/读文档/组 batch 耗时，然后尝试增大缓存、只在已验证不可变的索引上复用校验结果、批量 `__getitems__` 与预计算 pack→文档段映射。每个候选均逐 pack 比较 `input_ids`、`attention_mask`、`labels` 和数据游标字节一致；不允许改变顺序。

输出头当前为 BF16 大词表矩阵乘加 FP32 log-softmax；现用 PyTorch 2.8 环境没有内置 `torch.nn.functional.linear_cross_entropy`，也未安装 Liger Kernel 或 Cut Cross-Entropy。可分别试 Liger 的分块 fused linear CE 与 Apple CCE；CCE 应关闭可选的近零梯度过滤，先核对 `ignore_index=-100`、causal shift、权重绑定、梯度累积及数值差，再比显存和完整 step。数学等价不保证浮点逐位一致，也不保证端到端更快。

重计算的保真候选是选择性保存部分昂贵中间结果，在相同前向和反向语义下以显存换计算；TE 2.8 的 FP8 checkpoint 还维护缩放元数据，不能直接把普通 PyTorch checkpoint 策略替换上去。FP8 通信的保真候选只能在证明 amax 值、更新次数和依赖顺序不变的前提下做归约批量化或通信重叠；把 `reduce_amax` 设为 `False` 会使各 rank 独立维护缩放因子，属于配方改变，不算无损优化。

2026-10-25 口径更正：上表事件数量由 `analyze_nsys.py` 合计 kernel/memcpy/memset，原文统称 kernel 不准确；现已明确事件范围。区间并集的 compute/NCCL/idle 时间计算不受该命名更正影响。优化后的回测见[性能实验](20261025-fp8-performance.md)。
