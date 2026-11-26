# N池流式加载的两小时训练可靠性实验

## 问题与决定

状态：执行中；用户已授权写完即启动。类型：实验计划；同一页后续追加执行记录与结果。负责人TRAIN。自首次实验探测T0起120分钟，包含准备、改动、测试、故障恢复及清理，不沿用昨夜授权。目标是决定：H集群能否可靠消费N池现成L4用于正式混合训练，以及应采用哪种读取拓扑、缓存和物理格式。

“从n01读取”指N池提供的数据服务路径，实际NAS后端可能由n03提供；执行时记录服务端、挂载与路由，不把路径别名当物理位置。h01单入口只是基线，可以替换成每节点读取器或每rank直接读取。

## 依据与假设

[已有短测](20261116-n01-streaming.md)：2B、64rank、10个测量步，原同步远程119360 token/s、供数占22.65%；H共享盘同步156176 token/s；远程持久句柄＋有界预取191585 token/s、供数占1.11%。优化版是暖缓存顺序单次短测，原远程曾收尾失败，不能外推冷盘、长文本、混合采样或双3D。

假设：瓶颈可能来自小读往返、重复开文件、单入口分发、源盘并发、特征字节量及CPU解码，而非必然网络总带宽不足。先分层测量再选择改动，不预设共享挂载或某种L4格式必胜。

## 对象、输入和不变量

模型首选当前已运行的9B vocab264472、FP8及生产优化器配置；具体source/checkpoint/config路径在首轮探测后写入attempt，所有性能对照保持一致。若当前入口不支持某物理格式，先做CPU消费验证，不能以文件能读宣称GPU消费通过。已有2B入口只可作工程诊断，不能冒充9B验收。

数据由TRAIN选择现存发布批次，不等待重新构造全库：

| 场景 | 首选现成输入 | 目的 |
|---|---|---|
| 文本/DNA CPT | 已交付full-a1 DNA u32及现有非旧p2文本桶 | 顺序读、跨片、预取吞吐 |
| 变长SFT | 现有264472已发布SFT批次：u32 input_ids、i32 labels、u64 offsets，或现成prepared | 多文件定位、labels、packing与长短样本混合 |
| 分子3D | 已运行的分子配对/连续训练ADT离线特征及token索引 | 原子特征与token对齐、特征字节吞吐 |
| 蛋白3D | 已运行的EC SaProt逐残基离线特征及token索引 | 大记录、长尾和残基特征吞吐 |

实际使用路径、格式、样本长度范围、可用字节量在首次读取时按已有manifest记录。不使用用户已要求删除的旧p2/p3作为新依赖。源数据只读，不新增清洗、去重、split、全库hash扫描或内容审计。已有测试集不参与优化，选现有训练输入。SFT沿[生产契约](../../../scratch/desk/sft-12h-20261116/l4-streaming-contract.md)：最终assistant监督、labels未移位、忽略值−100、模板EOS248046；CPT规则独立，不混用EOS。

正式式混合初始目标按实际input token份额为文本/DNA40%、SFT20%、分子20%、蛋白20%；这是负载配方，不是质量最优配方。3D场景分别报告token数、原子/残基数和特征字节，不能仅用token/s解释网络负荷。采用已有采样器；若只能按样本概率采样，明确记录该口径及实得token比例，不伪称精确token配比。短记录、长记录与跨shard采样均从现有训练样本索引选择；不制造新split。

对照冻结同一逻辑消费序列、seed、batch/packing、总监督tokens、模型及优化器。记录已消费ID/offset、特征位置与采样cursor用于本次加载语义验证；预取队列进度不得替代已消费cursor。缺少任一模态则标为未覆盖，不能用占位零特征或纯文本替代双3D通过。

## 拓扑与优化候选

| 方案 | 数据路径 | 优先验证的风险 |
|---|---|---|
| A现有入口 | N→h01有界预取→64rank分发 | feeder CPU、通信序列化和单点故障 |
| B节点读取 | N→每个H节点一个有界读取器→本节点8rank | 8连接聚合吞吐、源盘压力、跨节点负载平衡 |
| C rank读取 | N→64rank独立读取，有限并发 | 请求放大、句柄数、小读延迟及公平性 |
| L本地对照 | 同一选定数据的H共享盘副本，匹配读取器 | 分离远程I/O影响；不是NVMe对照 |

先零GPU筛选A/B/C；未安装直接挂载的节点可用已授权SSH持久连接/有界服务读取，不以新增全局挂载为前提。新连接使用已有认证和私有/回环路径，不开放公网服务。按需测试私网可达路线与当前路线，记录RTT/重传/有效字节；无法直达就报告，不能绕过隔离。系统级改动只限实验需要的隔离入口，不改共享挂载选项、全机缓存或其他任务网络。

迭代顺序：持久句柄与1/2/4批有界预取 → 合并相邻range读取与节点分片 → 有证据时优化网络路由 → 仍被小文件/随机读限制时，以独立小规模L4派生目录测试连续token/labels、offset索引及特征连续数组。每轮只改一个主要因素；格式改动保留原记录、dtype、labels和特征映射，不覆盖发布数据。应用内读取记录检查所选输入与恢复位置，不扩大成全库数据审计。

## 两小时流程与资源上限

执行范围建议并获本轮“写完即启动”授权：h01–h08最多64卡，整个墙钟120分钟，GPU预约含初始化/失败/清理合计不超过128 GPU小时；实际只在有就绪训练任务时占卡。N侧仅必要CPU数据服务/小规模转换，优先靠近数据；n01只做轻量控制，重处理放N池空闲executor。每H节点host缓存最多8GiB、数据读取线程最多8（rank拓扑为每rank1）；N侧最多16CPU/64GiB，实验派生与H对照数据总量上限20GiB，容量不足降低工作集并标明限制。

| 相对时间 | 工作 | 必须留下的产物 |
|---|---|---|
| 0–15分 | 实时资源/访问/输入接口核实，确定实际数据和拓扑；CPU最小消费与有界探测 | source/topology/config，真实可用场景与阻塞 |
| 15–30分 | A/B/C在相同读序列上的CPU扩展读：8/32/64消费者，顺序/随机/变长/特征 | 每节点字节、延迟、CPU/RSS、源端压力；筛选候选 |
| 30–55分 | 最优远程候选与H共享盘同实现GPU对照，初始化计入窗口 | 尽量3组成对测量，每窗口至少60秒且30更新；不足则仅诊断 |
| 55–80分 | 对已测瓶颈最多两次最小改动及回测，保持全部失败结果 | 改动差异、同序列改善与退化；无瓶颈则延长稳定运行 |
| 80–108分 | 冻结候选，正式式混合连续训练；独立后续读序列不回调参数 | 至少20分钟连续窗口，所有rank进度、尾延迟和内存趋势 |
| 108–115分 | 专属读取客户端故障/恢复、checkpoint游标恢复验证 | 注入时刻、错误传播、恢复耗时、消费序列；不影响共享服务 |
| 115–120分 | 停止计算、保存与清理、生成报告 | 真实退出码/PID清理、checkpoint、未完成列表 |

这是一条总时限流程，不是每阶段保证完成：若初始化/修复超时，删去后续优化候选，不压缩关键验收分母后假称通过。最迟T0+115分停止新计算；监督在+118分TERM、+119分KILL本任务已知进程组，+120分记录清理状态。D状态或无法证明清理则明确FAIL/UNKNOWN，不伪造硬截止成功。未就绪的9B/双3D入口会形成具体阻塞，仍完成可执行读取诊断但不宣称正式训练可靠。

## 测量、接受与停止标准

每步保存input/监督tokens、原子/残基数、应用读取字节、所有rank步时与data wait；全局吞吐=总有效消费量÷逐步最慢rank步时总和，不能多乘卡数。分开记录前台队列等待、后台服务时间、解码/packing、H2D、节点内/跨节点分发及模型计算；记录p50/p95/p99、队列占用、RSS、打开句柄、重试/超时、GPU利用率、网络字节和源端磁盘/CPU。网卡父子接口不叠加，其他任务流量与本任务字节区分。

不清全机缓存：区分首触与重复访问，首触不能称冷盘。工作集小于缓存时只报告相应热缓存可靠性。A/B交替次序；每组成对窗口使用同一逻辑序列、同样预热，分别报告全单wall和稳定区间，汇报3组差异及范围。工程优化基于筛选段，冻结候选后稳定段不再调参。

建议的预先接受线（不是已观测事实）：

1. **训练与消费正确性**：64rank均有实际前后向更新、loss/梯度有限；无静默跳样本、重复消费或标签/特征错配。用本次消费日志及小型既有样本验证读取器变更/恢复，数值允许既有训练精度误差，不要求跨GPU位级相同权重。
2. **性能**：每个已覆盖场景远程有效吞吐≥匹配H共享盘的90%；完整供数占关键路径≤5%，最慢rank累计前台等待≤5%；3组成对窗口均报告，未达重复数不声称确认性提速。p99步时≤本地同场景1.5倍；切换场景的启动开销单列。
3. **稳态**：冻结配置至少20分钟、全部rank持续推进，无OOM/不可解释卡死；队列不超过声明界限，RSS不超过host预算，后10分钟RSS无超过预算10%的持续净增长。64路读压通过不能替代64卡训练通过。
4. **恢复**：一次隔离reader连接中断10秒、一次worker读取异常/短读控制；错误必须传递到训练协调者，最多3次有界重试、总重试≤60秒，不能无限等待。恢复成功须从已消费cursor续接，预取取消不跳数据；若当前框架不支持在线恢复，可受控失败后从checkpoint恢复，但分别报告重放量和≤120秒恢复目标是否达到。
5. **无干扰及清理**：不停止其他用户作业；出现源服务过载或其他运行冲突则降低本任务并发，记录不满足目标；所有已知子进程有退出证据。

故障只注入本实验reader/连接，不关闭NFS/SSH系统服务、不改n01全机网络、不破坏文件。直接hard-NFS若无法界定中断/清理，不以破坏挂载做故障测试，改为应用reader受控异常并说明覆盖缺口。任何静默数据错配立即停止该候选，不用错误训练吞吐评优。

## 交付与结论范围

本页追加每个attempt的实际模型/数据/拓扑/代码版本、资源、PID、开始结束、偏离和错误。原件放`scratch/desk/streaming-reliability-20261117/`；交付scenario-results.csv、timing/reader日志、recovery结果、per-node用量和最终报告。最终按场景给PASS/FAIL/未覆盖，回答“哪种路径在什么负载下可用、剩余瓶颈、是否值得改L4或挂载”。两小时即使全部通过也只是短期可靠性证据，不证明数天持续训练故障率。

## 执行记录

首次探测T0=2026-11-17 04:55:29 UTC，绝对截止06:55:29 UTC。n01控制探针PID150773已完成，8节点64卡均0MiB/0%且无计算进程；只有h01存在N池挂载，h02–h08未挂载。原件：[window](../../../scratch/desk/streaming-reliability-20261117/window.json)、[探针日志](../../../scratch/desk/streaming-reliability-20261117/probe.log)。GPU训练尚未启动。用户最初要求评估后执行，后续明确授权计划写完即启动；不再等待二次批准。

### 已就绪实施（05:10 UTC，GPU结果产生前）

CPU筛选实际使用21文件，约1.20GiB工作集，四种8KiB/512KiB/混合64KiB/ADT256KiB范围负载；A为h01八个读取线程，B为每节点一线程合并8rank请求，C为每节点8线程。每rank128个固定请求、两轮反向次序。N服务在n03回环，经8条独立SSH反向转发到H回环。控制器PID2449100；[原件](../../../scratch/desk/streaming-reliability-20261117/cpu-controller.log)。目前属于字节读取压测，不代表标签或3D模型消费通过。

GPU队列复用已运行9B初始化权重和DNA生产source（FSDP、FP8 tensorwise、fused AdamW beta0.9/0.95、eps1e-8、lr5e-6、梯度裁剪1），新输出目录`/mnt/h100t-30t/users/wzc/streaming-reliability-20261117/`。CPU筛选完成后复制所选小工作集到H共享盘，并执行N/H同样24个逻辑记录、labels及预取cursor的应用内检查；通过才起8节点64rank。读取器标准库测试已通过，拒绝越界/短读与预取恢复已覆盖。

具体GPU对照为DNA2048、变长promoter SFT、两者交替，各3组成对远程/H共享盘窗口（每窗至少120秒且目标30更新，240秒上限）；随后20分钟混合稳态。实际混合是样本交替，不声称40/20/20/20 token配比。各对照使用相同起始消费cursor；只比较共同消费前缀，前5更新单列，不用loss比较模型质量。权重与优化器在各窗间连续更新、不重初始化，因此这是工程性能比较，并非数值训练等价试验。

当前GPU入口覆盖DNA/SFT；ADT、SaProt暂在CPU字节场景覆盖，不能称双3D GPU训练通过。当前新增基准不发布完整权重checkpoint；仅能验证已消费cursor恢复，生产FP8模型/优化器恢复仍为未覆盖。保留原计划目标，最终按实际覆盖判定，不以这些缩小范围的检查冒充原全部准入。SaProt首选误取index元数据，已在GPU排队脚本中纠正为真实features.f32的64MiB前缀，元数据不计特征吞吐。

第一项网络改动候选仅给专属HTTP服务设置TCP_NODELAY；新服务用同一小读序列与旧服务比较，原始基线保留。共享挂载与全局缓存不改。初始化、复制和失败全部计入06:55:29 UTC硬截止。

9B队列控制器n03 PID2453908已实际运行，当前等待CPU筛选及H对照复制；[状态原件](../../../scratch/desk/streaming-reliability-20261117/gpu-controller-state.json)。逐分钟只读资源记录写入[usage.jsonl](../../../scratch/desk/streaming-reliability-20261117/usage.jsonl)，不能据队列PID宣称GPU已开跑。

### 06:24 UTC阶段结果（尚未最终验收）

9B FP8/FSDP已在8节点64rank实际更新，逐rank日志均至少2112步；逐分钟快照64卡均100%利用率。三场景各3组远程/H共享盘对照已完成，64rank共同消费前缀sample_id逐一一致，去掉预先规定的前5步后统计。原件：[阶段汇总](../../../scratch/desk/streaming-reliability-20261117/progress-summary.json)。GPU训练使用每rank持久连接和两条记录预取，各节点独立SSH通道，数据源为n03上的N池NAS。

- DNA：远程82.2–92.0k token/s；与H共享盘同组成对比−1.27%至+1.42%。首组共同测量仅25步，后两组各78步。
- SFT：首组远程9.08k、H共享盘17.78k token/s，远程出现29.12秒单步长尾，不能删除该失败配对；该窗口供数仅0.062%，尚不能归因网络，具体计算/初始化原因待定位。后两组远程17.50/18.01k，对照17.60/18.00k，差−0.58%/+0.10%。
- 混合：远程48.97/51.45/54.57k，对照48.94/51.78/52.57k token/s，差+0.05%/−0.64%/+3.80%。远程完整供数占最慢rank关键路径约0.12–0.13%。
- 当前混合远程稳态已676步、1063秒、51,705,612输入tokens；全局48,628 token/s，供数0.239%，前台队列等待0.110%。20分钟稳态尚未完成。

仅支持当前约1.2GiB已复用工作集上的DNA/SFT供数已基本隐藏；不是冷盘或长时间故障率结论，双3D GPU消费及完整训练checkpoint恢复仍未验收。首组SFT长尾使“所有场景所有配对通过”的结论尚不成立。保留06:55:29截止。

### H100训练吞吐参照与配置排查（2026-11-17 06:30 UTC）

本轮输入是已编码的DNA/SFT离散token：DNA为u32，SFT为u32 input_ids、i32 labels和u64 offsets；GPU active_heads为空，不在线运行ADT/SaProt，也不是MolStructTok/GCP结构码对照。实际模型是Qwen3.5 9B初始化候选，32层中24层线性注意力、8层全注意力，词表264472。硬件和生产FSDP实现摘录见[原件](../../../scratch/desk/streaming-reliability-20261117/model-hardware.txt)。

本轮DNA有效输入吞吐82.2–92.0k token/s除以64卡，为每卡约1284–1437 token/s；混合每卡765–853；SFT后两组每卡273–281，首组异常仍保留。这是去掉预定预热后、逐步最慢rank时长口径，不含初始化及全部步外日志开销，也不是只计assistant监督tokens。

[NVIDIA NeMo 25.07官方结果](https://docs.nvidia.com/nemo-framework/user-guide/25.07/performance/performance-summary.html)中，8卡DGX-H100的Llama3-8B FP8预训练在seq8192、GBS128、MBS1、CP2、GA32下为14340 token/s/GPU；全参SFT在packed seq4096、GBS32、MBS1、GA4下为18618 token/s/GPU。这些是优化配方参照，不是当前9B在64卡的吞吐承诺：模型架构、词表、序列长度、并行和计时边界均不同，不能直接认定可提速十倍或线性扩展到64卡。

[PyTorch torchao官方训练文档](https://docs.pytorch.org/ao/stable/workflows/training.html)另报告8卡H100、Llama3-8B、seq8192、FSDP2、compile和选择性重计算的BF16 median tokens/s为6150，FP8 tensorwise加FP8 all-gather为7689.5（+25.03%）。该表没有明确每卡分母，因此不纳入严格per-GPU比较；其结果也不支持“单开FP8即数倍加速”。

已核实的配置事实及待验证方向：

1. [实际训练循环](../../../scratch/desk/streaming-reliability-20261117/train_bench.py)每rank每次一条记录且每次opt.step，实际梯度累积为1；继承配置里的4未被此基准消费。短SFT没有packing，通信与优化器固定开销难以摊薄。
2. 参数以FP32加载，FSDP FULL_SHARD跨64rank且没有mixed_precision配置；BF16 autocast不改变默认FP32参数通信。应优先测量通信耗时，再对比BF16通信及节点内分片/跨节点复制布局。
3. FP8路径未启用torch.compile，decoder采用整层重计算；官方高吞吐配方使用融合/编译和更有选择性的重计算。264472词表的输出与交叉熵也应纳入profile。

结论：本轮读取对照说明该工作集下远程供数大多已被隐藏，不能证明训练端算力效率良好。当前吞吐偏低，应优先排查训练计算与通信；GPU利用率100%不等于有效算力利用率高。上述原因尚无profiler耗时分解，不能声称各自贡献已测得。此次调研不修改运行作业或延长原两小时窗口。


### 本项目既有9B吞吐记录对照

已重新读取[2026-10-23 FP8存储与通信实验](2026-10-23-fp8-memory.md)及其[长程原始JSON](/nas/nas8/users/wzc/experiments/fp8-memory-20261023T0636Z/long-9b-results.json)。031/032均为4张H100、原生Qwen3.5-9B、seq2048、每卡batch24、GA1、512步；每步196608输入token。BF16步时5.811425s，FP8组合4.260030s，折算输入吞吐分别33831/46152 token/s全局、8458/11538 token/s/GPU。JSON原列target_tokens_per_second_per_gpu为8453.69/11532.31，分母为shifted targets，不能与输入tokens混用。

这比外部Llama更接近当前模型：相同2048长度下，历史FP8每卡输入吞吐约为当前DNA的8.0–9.0倍。但历史是单节点4卡、大microbatch24、248320词表、自然文本；当前跨8节点64卡、microbatch1、264472词表、DNA，仍不是严格性能回归对照。

旧方案明确使用ZeRO-2、BF16梯度通信、TE delayed FP8、FA3/FLA和Liger loss；032还用了INT8 moments及FP8重计算输入。旧compile_scope同样为none，但compile_norms=true，因此不能把当前差距简单归因于“没开整模型compile”。历史质量只通过诊断NLL工程门槛，科学生成验收未通过，不能直接将全部低精度优化当成生产无损方案。后续应先移植大batch/packing、通信布局和既有高效内核做匹配短测，低精度优化器/激活存储另行验收。


### 用户授权的高吞吐配置复测（独立attempt，原窗口不延长）

2026-11-17用户要求测试最新训练配置下的供数瓶颈。读取主线实际HEAD为8fcc863；现有H环境不含历史TE/FA3，旧node7别名不可解析，不冒称恢复全部历史配置。复用主线TorchAO FP8 large+selected compile+compiled norms、Liger 0.8.5融合loss、ZeRO-2及BF16通信，保留FP32 AdamW状态；模型仍是当前264472词表9B。attention为SDPA，FLA沿既有环境，TE/FA3不在本次候选内。Liger安装到独立attempt deps，不改生产环境。

新增复测限h01八卡，计算硬限1750秒、清理另留55秒，最多约4.02GPU小时；依当前实时空闲和协作锁执行。原两小时实验已2194步正常完成，原截止不被悄悄延长。新目录scratch/desk/streaming-fast-20261117、H同名目录，控制器部署N池n03。

microbatch16、GA1、seq2048；DNA、packed SFT、每batch一半DNA一半SFT三个场景，各3组成对远程/H共享盘。顺序R/L、L/R、R/L；每窗15更新，前5更新排除、余10步为短窗诊断，不称长时间可靠性通过。每次重置相同读取游标，权重持续更新，不以loss比较模型质量。SFT保留原label mask，文档起始label屏蔽；凑满固定容量后末记录截断，因此本packing为计时负载，非生产语义/恢复准入。每batch合并range请求、两batch预取，输入仍为前轮小型热工作集。

记录每卡实际样本ID、labels/input分母、全rank最大步时、供数/队列等待、有限loss/grad及显存。主判据远程吞吐至少本地90%、供数占步时小于5%；任何OOM/非有限保留失败，不静默降batch后混算。启动前已有读取器远近输入/labels/次序小样本对照，以及Liger既有梯度检查。原件和实际PID见新attempt目录；写计划不代表已启动。

复测a1已实际启动：n03 controller PID2499375，h01 supervisor3472932、torchrun3472938；启动前12个batch远近input/labels/sample_id一致。此刻处于初始化/编译，尚无训练吞吐。证据：[启动回执](../../../scratch/desk/streaming-fast-20261117/launched.json)、[读取检查](../../../scratch/desk/streaming-fast-20261117/preflight-result.txt)。

复测a1被desk主动停止：实际Transformers日志显示缺少causal-conv1d，Qwen3.5线性注意力fast path不可用。不能将该配置当作高吞吐候选出结果。a1尚无更新，原件保留；监督回执process_group_absent=true、wall=289.357805秒，计0.643017GPU小时。回执timed_out字段同时涵盖SIGTERM，本次是desk停止而非自然到时。

a2使用独立目录attempt-a2，准备安装官方Torch2.8/Python3.11/ABI TRUE的causal-conv1d wheel到本次deps；启动前和训练入口均断言Qwen3.5 fast path可用。a2计算限1650秒、清理55秒；包括a1实际成本后本轮最大约4.432GPU小时。其余配对、数据与统计口径不变。

a2已实际启动：causal-conv1d 1.6.2.post1安装于隔离deps；Qwen3.5 is_fast_path_available=True，12个远近batch input/labels/sample_id对照通过。n03 controller2506131；h01 supervisor3503471、torchrun3503478，8卡已加载权重，尚无有效吞吐。只读watch实际PID记录于attempt-a2/watch.pid；1650秒硬限包含初始化编译。原件：[a2启动](../../../scratch/desk/streaming-fast-20261117/attempt-a2/launched.json)、[a2预检](../../../scratch/desk/streaming-fast-20261117/attempt-a2/preflight-result.txt)、[a2进度](../../../scratch/desk/streaming-fast-20261117/attempt-a2/latest-summary.json)。


### a2已保存最终结果（2026-11-17，只读补记）

上段“尚无有效吞吐”是启动时状态，现有[最终汇总](../../../scratch/desk/streaming-fast-20261117/attempt-a2/latest-summary.json)与[回执](../../../scratch/desk/streaming-fast-20261117/attempt-a2/supervision-a2/receipt.json)已记录8rank各270更新、全部complete，rc0/无超时/进程组清理，wall979.597498秒×8GPU。DNA/packed SFT/混合各3组，每窗预热5步后测10步；远程79.78–81.17k input token/s，九组远程/本地比98.78–101.18%，远程供数占比最高0.01051%，通过本短窗供数门槛。逐rank日志在attempt-a2/results，不能把这组单节点、热小工作集短窗结果写成全库长期可靠性或双3D GPU准入；packing截断与原a1未更新即停止的限制仍保留。[当日结论总结](../../../docs/training-experiment-findings.md)。本补记未新跑GPU或改变原attempt。
