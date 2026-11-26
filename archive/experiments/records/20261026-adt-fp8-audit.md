# ADT 0.8B 训练的 FP8 与性能核查

状态：2026-10-26 03:50 UTC，源码与现有证据核查完成。**用户提供的 stage/code 与 node-3 编辑副本均未接入 FP8；当前是 FP32 参数配合 BF16 autocast。现有材料不能支持“FP8 实测没有加速”，原协议实际上把 FP8 列为未实施候选。** 本轮没有运行 GPU 对照，没有修改 yjx 的代码、配置或训练进程。

## 问题与证据

用户要求排查 ADT 0.8B 代码为何没有获得 FP8 加速，并参考 v22/v23。采用只读源码审计、配置与历史日志重算；属于回顾分析。

- [运行副本](../../../../../yjx/repro-adt-fold-v1-stage/code/README.md)：扫描50份Python/shell文件，`fp8|float8|scaled_mm|transformer_engine|torchao` 零命中；同时核查模型加载、训练上下文及启动链路。
- 编辑副本：`/data0/shared/yjx-unified-ar-eight-task-v1/repro-adt-fold-v1/code/`。七份核心文件与运行副本逐字节一致。编辑副本的 `PROTOCOL.md` §7 第64行明确写FP8没做；README所述stage上级协议文件实际缺失。
- [审计回执](../../../../experiments/adt-fp8-audit-20261026/audit.json)：UTC时间、文件SHA256、两副本比较、扫描结果、配置和100步指标快照。
- [冻结源码与协议](../../../../experiments/adt-fp8-audit-20261026/source)：保留核查版本，避免原文件变化后无法复核。

## 已确认的实现事实

| 位置 | 实际行为 | 对判断的影响 |
|---|---|---|
| `ar08.py:35` | `from_pretrained(..., dtype=torch.float32)` | 参数与普通训练梯度保留FP32，并非全模型BF16存储 |
| `train_fold.py:100` | `torch.autocast('cuda', dtype=torch.bfloat16)` | 使用BF16混合精度，没有启用FP8 |
| `ar08.py:19–29` | 只安装FA3、packed boundaries、FLA调优键补丁 | 未安装TE模块替换或其他FP8后端 |
| 训练参数与启动脚本 | 没有FP8初始化入口 | 已有启动命令不能开启不存在的路径 |
| `ar08.py:63–67` | 仅监督位置参与输出头，softmax为8192类 | v23大词表输出头的优化空间不能直接套用 |
| 当前 `config.json` | `world=8`、`grad_ckpt=false`、`rank_timing=false` | 已关闭重计算，没有v23整层checkpoint的同类节省空间 |

TE路线需要实际替换模块并进入FP8 autocast；BF16 autocast不证明FP8 GEMM已执行。参见 [TE 2.8文档](https://docs.nvidia.com/deeplearning/transformer-engine-releases/release-2.8/user-guide/examples/fp8_primer.html)。

## 与 v22/v23 的有效比较

| 已有实验 | 结果 | 解释边界 |
|---|---|---|
| [v22 BF16 → 初版v23 FP8](20261023-v23-cpt.md) | 13.060 → 11.344秒/update；吞吐1.151倍，耗时减少13.14% | 两次8卡正式运行；节点、数据顺序和保存频率不同，不能全归因于FP8 |
| [v23原FP8 → 最终简化组合](20261025-fp8-performance.md) | 11.4407–11.5685 → 7.28753秒/update；耗时减少36.3%–37.0% | FP8基础上的reader缓存/预取、Liger CE、MLP checkpoint组合收益；最终简化版为20步短测 |
| [0.8B FP8工程验收](20261025-qwen35-08b.md) | 66/66 FP8区域、24个融合MLP；四卡各10步与恢复/导出通过 | 证明0.8B可以接入该工程路径；没有证明本蛋白任务的速度收益 |

本轮复读了 `fp8-performance-node16-20261025/control/simplification-audit.json` 与 `fp8-qwen35-08b-20261025/control/gate-summary.json`，与上述记录一致。v22/v23正式速度引用历史复核记录，本轮未重新读取其完整训练日志。

v23的 [TE适配实现](../../../../code/scinetics-worktrees/v23-resume-24gpu-20261025/src/scinetics/model/fp8_te_native.py) 融合RMSNorm与SwiGLU MLP，替换选定大Linear，使用delayed scaling、history16、`reduce_amax=True`，并检查实际覆盖。ADT入口没有这些实现；差异不只是模型从2B换成0.8B。

## 瓶颈线索与解释修正

原协议§7报告：主体矩阵乘约占CUDA累计时间四分之一、逐元素操作约40%、线性注意力及卷积约15%。本轮没有找到对应逐算子原始表，未独立复现这些占比。[现存单卡日志](../../../../../yjx/repro-adt-fold-v1-stage/out/bench_launch.txt)显示约16k token前反向有5668个CUDA事件，GPU活动并集约占325 ms跨度的77%；它有profiler开销，且不含完整optimizer update。

若暂把25%当作整步可加速比例，假设该部分矩阵乘快两倍且没有新增成本，Amdahl示例仅为 `1/(0.75+0.25/2)=1.143` 倍吞吐、12.5%缩时。**这是条件示例，不是实测收益或严格上限**：原占比的分母是CUDA累计时间，融合还可能减少其他操作。FP8量化、转置和amax归约也会增加成本，不能凭该估算宣布FP8不值得做。

源码提供了更具体的候选：

1. **重复边界构造与同步。** `packed_boundaries.py:14–17` 在每个Gated DeltaNet层执行 `torch.where(p==0)[0]`，再构造 `cu_seqlens` 与 `seq_idx`；模型有18个这样的层。这些边界各层相同，可在CPU打包时生成一次并上传复用。单参数 [torch.where](https://docs.pytorch.org/docs/2.8/generated/torch.where.html) 等价于nonzero；CUDA [nonzero](https://docs.pytorch.org/docs/2.8/generated/torch.nonzero.html) 会触发主机设备同步。同步存在可以确认，关键路径成本尚未量化。
2. **输出头的主机等待。** `ar08.py:65` 的 `bool((y>=0).all())` 每包读取GPU条件；动态长度布尔索引也应检查。候选是将已知监督位置与标签合法性检查前移至CPU打包阶段，再上传索引；须验证loss、位置与边界一致。
3. **FP32残差与转换。** 加载保留FP32 embedding；安装的HF模型从embedding产生hidden states，RMSNorm返回输入dtype，残差逐层相加。由源码推断残差流保留FP32，BF16 GEMM之外仍有类型转换和带宽成本。v23的DeepSpeed运行回执确认参数为BF16，二者不同。直接转BF16还会改变梯度及优化器数值行为，不能作为无损开关；需要实测dtype和转换占比。
4. **旧enqueue计时不足以证明CPU发射受限。** `bench_launch.py` 用Python墙钟计时 `step()`，其中包含上述GPU同步；enqueue接近总耗时也可能是CPU在等GPU。须看CPU/CUDA关联轨迹及同步调用，不能直接承诺compile或CUDA Graph收益。

复读当时最后100条完整日志（update12145–12244，03:44:12–03:49:14 UTC；配置记录8卡）：

| rank0日志口径 | 100步均值 |
|---|---:|
| `seconds` | 3.04552秒/update |
| `data_s` | 0.01428秒/update |
| `fwd_bwd_s` | 3.01185秒/update |
| `clip_opt_s` | 0.01793秒/update |
| 输入token吞吐：sum(tokens)/sum(seconds) | 402,172 token/s |

`fwd_bwd_s`包含前反向、DDP和同步等待，不能当纯GPU计算。`seconds`在验证、保存和末尾barrier之前截断，非完整墙钟口径。当前取数约占0.47%，没有证据把v23曾经约1.4秒的reader瓶颈迁移到这里。

## 决定与最小后续对照

当前结论是“FP8尚未接入，没有该任务的配对结果”。原协议的“矩阵乘占比低所以收益小”是待验证假设。

建议在独立副本中先消除重复边界构造与同步，再参考v23融合MLP与大Linear适配。采用三臂：原生BF16、相同融合结构的TE BF16、同结构TE FP8，以区分融合收益与格式收益。固定真实蛋白pack、起始权重、有效输入/监督token数、global batch、优化器和checkpoint策略，交错重复基线；预热后计时完整update，覆盖全部pack、通信、clip和optimizer，单列保存/验证。记录实际FP8覆盖、量化与amax成本、峰值显存、loss/梯度及恢复结果。

`pack()`只限制长度不超过16384，并不保证实际token数满足FP8 GEMM对齐。接入时需按安装版本约束处理；[TE 2.8文档](https://docs.nvidia.com/deeplearning/transformer-engine-releases/release-2.8/user-guide/examples/fp8_primer.html)给出Linear的16倍数约束。padding还须保持FA3/FLA独立序列边界。输出头可保留8192类BF16路径；无需为迁移v23恢复全词表CE或增加已关闭的checkpoint。

上述方案本轮未执行，不给预计加速百分比。核查只覆盖找到的两份副本；若另有FP8试验脚本或未同步分支，需要以其源码和日志追加分析。
