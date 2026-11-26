---
id: B-20261113-03
title: 2B／9B／27B 双3D头效率优化：冻结编码器预计算与多节点训练
assignee: xux
reviewer: wzc
requester: wzc
status: assigned
source: ../../docs/decisions.md
created: 2026-11-13
due: 2026-11-17
access: 已分发材料只读；代码和缓存写本人新目录；计算和数据路径由训练desk批准，不新增权限
---

# 2B／9B／27B 双3D头效率优化：冻结编码器预计算与多节点训练

## 目标

- **场景**：stage-1 科学 CPT（本任务中的 midtraining），主干为2B、9B、27B，分子ADT与蛋白SaProt两个3D理解分支均开启。优化完整流程：token预计算 → 冻结3D编码器批量预计算 → 特征读取与可训练投影 → 语言模型训练。生产目标为8节点、每节点8张H100；xux的测试权限仍为n01–n04池内最多4节点，不新增h01–h08权限。
- **指标**：CPU token预处理报tokens/s/核；3D预编码报样本/s、原子或残基/s、缓存字节与IO带宽；训练报全局有效输入token/s、token/s/GPU、扩展效率；全流程报含预编码、加载、训练、保存的GPU-h及峰值内存。扩展效率=N节点吞吐÷（单节点吞吐×N），缺基线则标“未测”。
- **指标**：token ID、样本顺序和结构映射完全一致；在线／缓存的特征、投影与梯度在预先批准的精度容差内一致；固定诊断集NLL相对差≤0.5%，loss与梯度范数全程有限。单项优化采用门槛：配对重复测量的吞吐中位数至少+5%，并说明预计算成本能否摊销。
- **完成标志**：交付可复现的预投影特征缓存与消费路径、在线／缓存等价报告、2B同配置性能对照、9B／27B已测与未测清单、优化recipe及端到端成本报告。不把缓存写完、FP8模块存在或短窗启动成功当成提速。
- 为什么做：三个主干可以复用相同编码器输出；当前64卡有效吞吐低于历史纯文本参考，需要查清编码、数据利用率、FP8与通信开销，不能预设缓存或FP8必然提速。

## 背景与依据

### 已知结论

| 结论 | 数字与适用范围（含未覆盖部分） | 出处 |
|---|---|---|
| 当前3D架构 | 分子坐标／元素→冻结ADT→可训练projector；蛋白AA＋结构字母→冻结SaProt-650M→可训练projector；按atom_rows／residue_rows加到LM输入embedding。主干与projector训练，编码器固定eval/no_grad | 当前joint.py、adt_features.py、saprot_features.py；TRAIN #1295 |
| 预计算边界 | 缓存projector之前的编码器输出和有效mask；projector持续更新，不能缓存其输出。保留原子／残基顺序、坐标单位与中心化、BOS/EOS去除规则、标签mask和结构路由 | 当前ADT.encode／SaProt.encode |
| 缓存状态 | 已核当前每个结构样本在线编码，没有特征缓存；新缓存路径尚未完成生产验收，编码器占时和缓存提速均未测 | TRAIN #1295 |
| 词表 | 当前目标模型容量264,472；9B-CPT由264,465追加7行；27B由物理容量248,320追加16,152行，其原命名token为248,070。tokenizer项数与embedding容量不能混用 | 已核两档VOCAB_ALIGNMENT_COMPLETE.json |
| 当前数据 | T9 release-r2，9,980,737,153 tokens，含分子／蛋白3D。H入口为/mnt/h100t-30t/users/wzc/t9-46/release-r2-20261115/manifest.json；xux可读副本由desk指定，不能假设NAS同路径存在 | T9 FINAL_H_DELIVERY |
| 当前2B观察 | 64×H100、双3D开、FP8、micro1、累积4、seq上限2048、未packing；连续112–510共399更新，46,187,842有效输入tokens／1974.159s，约23,396 token/s。不含初始化与最终保存，不代表已证明优化收益 | 2026-11-16 TRAIN #1293；watch s0015／s0031 |
| 历史纯文本参考 | 2B、8×H100、DDP、BF16 autocast、GBS32、seq2048，1000更新约84,477 input token/s。数据、3D开销、并行和批量不同，不能用来算当前FP8加速比 | T16-06 V0-s42-v1.md |
| 当前FP8 | torchao0.13.0、tensorwise dynamic、large linears、eager、pad_inner_dim=True；2B实有138个Float8Linear，FP32 master、BF16 autocast。未对齐尝试首个backward失败、0更新，修复后实际更新通过；调用覆盖不证明提速 | joint_fp8.py；TRAIN #1278／#1281 |
| 快速路径 | FLA chunk／fused recurrent／RMSNorm实际可用，flash-linear-attention与fla-core均0.4.1；causal-conv1d缺失。通用warning不能解释为全部FLA回退，占时未测 | 可见CUDA fastpath probe r2；TRAIN #1289 |
| 历史候选优化 | 旧2B单节点v23组合11.44–11.57→7.13s/步，涉及Liger fused CE、MLP重计算、TE原生amax等。不是当前joint／torchao双3D配置的已验方案 | models/v1/training.md TR-007 |
| 当前缺口 | 编码器各自耗时、缓存IO／容量、短序列利用率、eager FP8量化和FSDP通信占比未测；无同双3D配置BF16对照；9B／27B实际吞吐尚未测 | 当前生产与准备包 |

### 代码版本

- 在线参考源码归档：resume-20261116-r1/fp8-2000-r2/packet/candidate-source.tar.gz，SHA256为8f114f2fbd555ae36de13cad7402349827ae362c7169f3cabc8c9c0307435945。这是已核完整source snapshot，不冒充已提交commit；bare1115的926d7c8缺当前joint入口，不能替代。
- 分发包：/nas/nas8/users/wzc/share-tasks/xux/assignment/tasks/B-20261113-03/joint-online-source-20261116.tar.gz，附joint-online-source-files-20261116.json。核归档SHA后解到本人新目录，保留基线；缓存实现另交代码delta、完整源码SHA和配置，不改生产快照。
- 当前H环境：Python3.11、Torch2.8.0+cu128、Transformers5.6.0、torchao0.13.0、FLA0.4.1；路径/mnt/h100t-30t/users/wzc/envs/t17-fp8-20261116-r1仅作身份说明，不表示已授权xux读取。n池实测环境由desk冻结，旧TF5.9／TE配方不作本轮依赖。
- 9B／27B另有CPU→FSDP初始化改动，静态Code/Spec通过、GPU未验证。27B不能先把完整FP32主干移到一张80GB卡；CPU内存、分片临时峰值和最终保存空间须独立验证。

## 输入

| 输入 | 要求 | 权限 |
|---|---|---|
| 分发任务书、源码归档与文件清单 | 先核字节／SHA，不依赖私有docs链接链；权限不可用即报desk | 只读 |
| T9 r2固定面板 | desk提供可读路径与manifest；包含文本、分子／蛋白3D、长短样本、有效及错误映射。优先覆盖同种子2000更新实际消费前缀，再评估是否扩全量 | 只读，不改release |
| ADT／SaProt及tokenizer | desk提供当前权重／代码／tokenizer完整pins；缺身份不测，不用AtlasLM、GCP或MolStructTok代替 | 只读 |
| 2B／9B／27B主干 | 264,472容量版本及实际配置和tensor pins由desk分配；先2B，再按准入与资源测9B／27B；不再以4B为主基线 | 只读 |

## 交付物

| 文件 | 必须包含的内容 |
|---|---|
| panel.md＋panel.csv | sample_id、模态、输入SHA、tokens、原子／残基数、映射SHA、split；固定消费前缀、精度容差及测量预算，先交审批 |
| feature-manifest.json＋生成／读取代码 | 编码器权重／代码SHA、tokenizer／预处理SHA、输入身份、mask／行序、shape、dtype、特征文件SHA／字节与完成标记；新目录分片产出，可跨三档主干复用 |
| equivalence.csv | sample_id, modality, dtype, feature_max_abs, feature_max_rel, projection_diff, projector_grad_diff, mapping_equal, tolerance_id, pass；含在线／缓存、单样本／批编码、padding边界与负控 |
| prep_bench.csv | stage, modality, impl, cores, nodes, gpus, samples, atoms_or_residues, tokens, bytes, seconds, peak_cpu_gib, peak_gpu_gib, run_id；CPU token处理与GPU编码分开 |
| ablation.csv | model, precision, cache_mode, packing, nodes, gpus, microbatch, accumulation, valid_input_tokens, supervised_tokens, padded_tokens, updates, warmup_updates, seconds, global_valid_tps, valid_tps_per_gpu, scaling_eff, nll_rel_diff, run_id |
| cost.csv | 在线／缓存路径的预编码、加载、训练、保存GPU-h与IO时间，峰值内存、首次与三模型复用摊销，含失败成本 |
| recipe.yaml、report.md、runs/ | 每档完整配置与pins、≤2页结论、每次run日志位置／COMPLETE／清理回执；未测、失败与不采用理由明确列出 |

## 验收标准

- 先冻结面板、输入身份、精度容差、停止条件和预算。token ID、样本顺序、标签及atom／residue到LM行的映射完全一致，无静默截断、重排、过滤或错配。
- 只缓存冻结编码器的预投影特征；缓存命中时训练编码器前向调用数为0，projector仍有梯度与参数更新，两编码器无梯度。在线／缓存的特征、投影、projector梯度与固定NLL满足事先批准的容差。
- 核批编码与单样本、不同padding长度、attention mask、坐标中心化、BOS/EOS和混合精度差异；不先假定逐位一致。容差由wzc在正式测量前批准，不用任意放宽容差换速度。
- 负控必须拒绝错权重SHA、错sample_id／映射、错shape／dtype、损坏或未完成缓存、NaN／Inf；缓存缺失不静默退回在线编码。
- 对照顺序：同双3D配方在线／缓存 → 同数据路径BF16／实际FP8 → 批量与分片策略。各对照保持同样本、有效全局batch、标签、学习率、种子与节点数，仅变一项。packing如改变上下文可见性，作为独立协议审批。
- 每臂至少3次配对重复，预热规则预先固定，正式窗口每次≥50更新；含完整慢步，报告中位数与分散度。全局有效tokens只计一次，不乘rank数，不将padding容量当有效输入。单项吞吐中位数≥+5%、固定诊断NLL相对差≤0.5%才采用。
- 先完成2B同配置实测；9B／27B按独立准入和额度测量，没测则标“未测”。单节点不可行时不造扩展效率，不把n池4节点或其他平台外推成h池8节点实测。
- 同时报首次及三模型复用全成本；训练循环变快但预计算／IO导致总流程更慢时，不得写“整体提速”。
- 通过例：双3D在线／缓存各3次，缓存臂编码器调用0、projector梯度非零，映射一致、数值误差达标，完整窗口中位数吞吐+8%、NLL相对差0.2%，附原件及全成本表。
- 反例：缓存projector输出使其不再训练；拿纯文本8卡对双3D64卡算FP8收益；挑最快两步；缓存错配时静默回退；只报告Float8Linear数量。

## 不做与约束

- 不解冻或更换ADT／SaProt，不用AtlasLM、GCP离散码或MolStructTok替代；不改T9冻结release、tokenizer、样本顺序、mask、配比或token停点凑速度。
- 不热改、停启desk当前2B。FP8 r2当前明确不支持resume；checkpoint存在不代表跨代码／缓存路径可续训。生产切换须desk核主干、投影、optimizer、scheduler、RNG与数据cursor恢复一致性，不丢进度后冒充接续。
- 本任务书不另行授权生产三档各2000步，也不授权消耗TRAIN既有额度；xux测量独立分账。3D关不属于当前生产组，性能对照保持双3D开启。
- 不预先全量生成大特征库：先量固定前缀字节／样本、读写带宽与复用成本，经desk批准范围后生成；保留原始数据和失败结果。
- 需wzc批准：单ticket超过约5 GPU-h、批次超过约40 GPU-h、单提交或扫描超过50 GPU-h；任何commit／push。节点、时段、数据路径与额外访问由desk批准。本次文档更新不修改权限，不包含凭据。

## 资源与权限

- 账号/nas/nas8/users/xux/；代码和产物写本人新目录，不覆盖旧运行。分发材料在/nas/nas8/users/wzc/share-tasks/xux/，访问失败报desk，不能自行读取私有docs。
- GPU仍仅限desk分配的H100 n01–n04（executor node-3／node-7／node-12／node-16，每节点8卡），经cluster-resource-executor登记run-id；不新增h01–h08或Pro5000权限。n01 shell只做轻量检查，重任务走执行器。
- H与NAS是不同存储域，同名路径不代表同文件；desk给可读模型／数据副本与逐SHA回执后方可消费。保留其他用户内存和磁盘余量，失败不自动重试或扩资源。

## 汇报

- 产物目录内维护progress.md，每个工作日一行进展、一行阻塞，附实际文件与run-id；优先交基线吞吐、阶段占时和缓存是否实际命中。
- 向wzc交report.md与复现配置；候选优化未测不得写成采用结论。

## 时间点

| 日期 | 里程碑 |
|---|---|
| 2026-11-16 | 确认源码／权重／面板可读，提交缓存边界、容差、容量和配对测量方案；完成可做的CPU等价与负控 |
| 2026-11-17（原due不变） | 优先交2B在线／缓存同配置实测与全成本、recipe与报告；2／4节点扩展及9B／27B按批准余量推进，没完成则明确未测和阻塞，不用旧4B或外推补数 |

## 问题与决定记录

- 2026-11-13：wzc指定xux负责、wzc复核，状态assigned。
- 2026-11-14：wzc限定xux GPU为n01–n04、due为2026-11-17；本次不扩权限或延期。
- 2026-11-16：wzc要求按当前架构更新任务书：主基线改2B、覆盖9B／27B；ADT与SaProt编码器冻结，预计算其预投影特征，投影层与主干在线训练。旧4B／AtlasLM／GCP与264,465容量不再作为当前执行依据；旧正文保存在archive的修订前副本。
- 2026-11-16：缓存尚未完成生产验收，同双3D配置FP8收益和主要瓶颈未证明；当前2B保留运行，后继9B／27B不自动沿用未核性能路径。更新任务书不构成新增实验或资源批准。
