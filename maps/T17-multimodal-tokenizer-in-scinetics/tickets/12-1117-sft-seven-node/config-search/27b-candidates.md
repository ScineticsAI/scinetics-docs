# 27B配置候选：CPU准备回执

最小B候选为现有BF16/ZeRO3恢复入口，仅将独立候选的`zero_optimization.overlap_comm`从false改为true；保持48rank、micro4/GA1/global192、GC=true及原始真实SFT数据/labels/cursor。它是配置入口支持、尚未GPU验证的候选，不是已测配置。完整字段、支持矩阵和预算见[27b-candidates.json](27b-candidates.json)。本worker未启动GPU、未改A/live代码。

读取了现有`migration-cpu-r1/migration_entry.py`、`migration_adapter.py`、`recipe48.candidate.json`、`config48.candidate.json`，以及实际H源workflow的只读挂载。入口为：

```bash
# 仅表示RESOURCE互斥分配之后的每rank入口；本次未执行。
MIGRATION_STOP_STEP=<start_step+12> MIGRATION_SAVE_BY_MONOTONIC=<allocated-save-trigger> \
<existing-H-python> <existing-packet>/migration_entry.py \
  --config <B-independent-config.json> --recipe <B-independent-recipe.json>
```

B独立config保持world48、source_src、binary_sft、expected_rows/budgets等原值，仅run_root/output换新目录；独立recipe保持原model/tokenizer/数据语义、resume到**具有48分区expectations和合法cursor的同一起点**，output_dir及deepspeed路径指向B目录。独立zero3 JSON完整复制原设置（stage3、contiguous gradients、reduce/prefetch buckets20000000、persistence10000、save gather true），只改overlap_comm=true。禁止原地编辑A或checkpoint。env/deps复用原27B fastpath/Liger环境，不移植9B benchmark wrapper。

这个通信开关无需改adapter代码；需真实48rank加载确认其与native ZeRO3状态兼容。当前adapter只允许48×4×1，要求ZeRO3 fp32 master/`ds_tensor`状态、恢复样本、初始next_rows48和保存cursor；它不是通用参数搜索框架。用于A/B吞吐比较时，两臂必须从相同checkpoint和192行块开始。若A只完成恢复门禁、没有同数据足量基线，B即使跑完也只报告单配置实测，不宣布加速。

| 互斥顺序 | 候选 | 当前状态与进入条件 |
|---|---|---|
| A | BF16/ZeRO3/micro4/GA1/GCtrue | 原门禁先执行，B只CPU；必须先完成恢复/保存/再次恢复与释放 |
| B1 | 上述配置，overlap_comm=true | 最小可执行配置候选；A结束且余账足够、RESOURCE给独立互斥allocation后才可测试 |
| B2 | ZeRO3 micro2/GA2，global192 | 当前adapter明确拒绝。先改首批两次2行映射、microstep计数及192/optimizer-step cursor；验证不同监督长度下accumulation loss权重，不能只改recipe |
| 后继 | BF16 ZeRO2 或 FP8 ZeRO2/3 | 当前27B migration不可直接执行，不纳本轮ready集合；见下述最短缺项 |

ZeRO2需要原ZeRO3 master/moments/frozen状态到ZeRO2的真实转换和restore expectations适配，不得reset optimizer或把旧partition喂新engine。27B FP8需要在现有SFT模型加载与DeepSpeed初始化之间接入已有`fp8_native.apply_precision`，记录实际转换coverage、FP32 rotary buffer恢复，并验收TorchAO/compile与ZeRO3 hook及native checkpoint兼容。当前SFT入口没有调用该helper；随意加`fp8=true`字段不会启用FP8。9B a2已测TorchAO tensorwise large＋selected compile/compiled norms＋ZeRO2，不构成27B支持证据。TE/FA3/INT8 moments不在当前记录环境中。以上需后续有界代码/CPU兼容准备及明确GPU余账，不能借A占卡时启动。

真实历史27B对照为`night-sequence/recovery-r2/ten-update-throughput.json`：56rank、global224、更新4–13，469.547073秒；436481 input/171869 supervised tokens，即929.578790 input tok/s、366.031459 supervised tok/s，峰值allocated31745388544B（29.57GiB）。它不是48rank/global192基线。旧step104 loss0.9165、grad_norm约4.42e7，有限但不能描述为稳定。历史9B的约80k是fixed2048热工作集packed计时，末记录截断且跨记录attention，不可替换本次真实SFT。

容量仅估计：按名义27B参数，ZeRO2 BF16参数副本约50.3GiB；再加理想分区grad/master/moments约57.6GiB/卡（48rank），尚未含activation、gather、buffer和碎片。ZeRO3理想16byte总状态/48约8.38GiB，但历史实际allocated29.57GiB说明不能用理想算式证明容量。32768是hard cutoff、不是所有实测batch长度，也不能据此许诺最长样本可放下。GC=false虽有recipe开关，本轮不额外选它改变第二个变量。

B1/B2停止条件：OOM、非有限loss/norm、NCCL/restore/cursor不符即记失败并按本次allocation处理自有进程；不静默降batch、改labels或延deadline。成功至少需要2次warmup＋10次稳定optimizer更新；全rank实际未padding input和shifted supervised tokens各自除以同步计时，GA每个microstep只计一次；记录各步loss/norm、实际长度、max-rank peak allocated和reserved，并保留完整save/cursor。大有限梯度尖峰必须列出；速度不代替恢复正确性。候选入口已有consumption记录，若独立输出尚无同步timing/peak instrumentation，driver须复用既有metrics callback补自己的最小计时记录，不能以rank0日志间隔伪称最大rank步时。不得改A采集器。

总预算仍为同一24GPUh。A若占48卡1800秒，正好24GPUh，B剩0。余账`R=24−Σ本轮实际卡数×含初始化/失败/保存/清理秒数÷3600`；A若1500秒，B最多4GPUh＝48卡300秒；A1200秒，最多8GPUh＝48卡600秒，这都未必够启动/12更新/保存。具体A耗时本worker没有新测，须由driver用真实回执填，不能预支估计。A原请求600秒保存＋30秒清理预留不可拿来当B计算时间。

B仅在A确认释放且RESOURCE另给同预算互斥allocation后进入；若余下时长不足“实际初始化＋2warmup＋10测量＋保存＋清理”，停止于CPU准备。若需小拓扑，必须独立RESOURCE分配并明确重设micro/GA以保持192，且当前48rank adapter尚不支持；它永远不是48rank恢复证明。预算不足时回报实耗余账、A正确性、精确下一候选和已测启动/更新/保存时间，另请后继明确预算；本文件不增加任何GPU预算。

成对吞吐比较必须另设B0（overlap_comm=false）与B1（true），两臂从同一checkpoint、同一数据/cursor起点开始，使用同一measurement，各跑2次warmup＋10次测量更新。A只有4步的保存/恢复门禁，不可作为B1吞吐baseline。两臂的初始化、warmup、测量、保存与清理成本都占同一24GPUh剩余额度；若余额不足完整跑两臂，只报告已执行单配置数据或CPU准备，不给提速结论。此处仅补比较条件，不执行新测试或GPU。
