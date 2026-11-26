# 历史9B已测高吞吐配置

指定证据中可复用的工程候选是11月17日a2：单节点8 H100、当前264472词表9B、micro16/GA1/seq2048、全局128序列，远程79,775–81,169 **input token/s**。这是热小工作集短窗计时负载下成功更新的配置；没有穷尽搜索，也没有证明真实生产SFT质量最优。精确机器记录见[historical-9b.json](historical-9b.json)。本次只读提取，不跑GPU、不改live源码。

| 项目 | 实际设置与证据 |
|---|---|
| 代码 | 本地`scratch/desk/streaming-fast-20261117/attempt-a2/train.py`；执行`/mnt/h100t-30t/users/wzc/streaming-fast-20261117/attempt-a2/train.py`，该目录`source/src`；ready/launch记录source commit `8fcc863`（未做新的hash扫描） |
| 权重 | `/mnt/h100t-30t/users/wzc/models/t28-20261114-v3/9b-cpt-reserved-init-20261116-r1`，Qwen3_5ForConditionalGeneration，BF16加载；visual冻结，其余参数训练 |
| 环境 | `/mnt/h100t-30t/users/wzc/envs/t17-fp8-20261116-r1/bin/python`，attempt-a2独立deps；causal-conv1d1.6.2.post1、Liger0.8.5为实验文档记录；FLA沿原环境，所读回执未固定版本 |
| batch | world8、micro16、GA1、global128、seq2048，每更新262144输入tokens；seed42 |
| optimizer | fused torch AdamW，FP32状态，lr5e-6、beta(.9,.95)、eps1e-8、wd.1、clip1；前20个全局更新线性warmup；`bounded_parameter_groups(...,world*2**30)` |
| FP8/compile | TorchAO tensorwise、scope large、selected compile/default mode、compile norms true；ready实记184 converted linears、81 compiled norms、201 compiled regions、fullgraph required；未用TE/FA3 |
| 并行 | DeepSpeed ZeRO2、BF16梯度累积/通信、overlap_comm/reduce_scatter/contiguous_gradients，reduce/allgather buckets均50000000；不是早期64rank FSDP配方 |
| 内核/激活 | SDPA；Qwen线性注意力fastpath在预检和训练入口断言；nonreentrant gradient checkpointing、use_cache=false；Liger fused linear CE mean/FP32 accumulation；DeepSpeed后恢复FP32 rotary buffers |

reader复用`batch_reader.py`：每rank一条持久HTTP连接、单线程预取2批、每次最多64段range；本地对照为H共享盘`streaming-reliability-20261117/data/<index>`，远程为n03 N池NAS经SSH隧道。DNA为2048固定块，保留原all-N排除；SFT按offset取真实input/labels，逐记录首label=-100后拼接，**末记录会截断以塞满2048，未传入跨记录阻断attention或position reset**。mixed每rank8条DNA＋8条packed SFT。这是计时reader，不能直接注册成生产语义准入。

数字来自`attempt-a2/latest-summary.json`、`summarize.py`及`results/rank-0.jsonl`：DNA/mixed/SFT各3次、远程/本地成对，每窗15更新，前5预热，测10更新；18窗共180个测量更新、47,185,920个输入tokens。吞吐公式为`n*262144/sum(max_rank_step_seconds)`，包括供数等待、H2D、forward/backward/optimizer与CUDA synchronize，不含初始化/phase barrier。不是监督token吞吐、unique数据吞吐或完整wall吞吐。九组remote/local为98.7819%–101.1777%，remote供数占步时最大0.010507%。8rank各270更新、全部complete，rc0/无超时/进程组清理；wall979.597498秒、2.176883 GPU小时。

失败证据保留：a1缺causal-conv1d，Qwen fastpath不可用，更新前主动停止；289.357805秒/0.643017 GPU小时，不能当吞吐结果。早期64rank可靠性首SFT对照远程9.08k vs本地17.78k、29.12秒单步长尾，也不能被a2覆盖成“所有场景都通过”。上述失败说明来自`experiments/20261117-streaming-reliability.md`与`experiments/20261117-training-conclusions.md`，不是本次新运行。

可固定复用的范围是这个精确9B工程候选。迁移h02、7节点56rank或新架构时，global batch/内存/通信、实际fastpath与FP8依赖、模型词表和hidden形状都需对应；不能只复制micro16后宣称同配置。尚未验收冷盘全库/长期运行、完整FP8模型和optimizer恢复、ADT＋SaProt双3D GPU消费及真实SFT质量。更早248320词表TE/FA3/INT8 moments实验与本次不同，不混入此注册项。
