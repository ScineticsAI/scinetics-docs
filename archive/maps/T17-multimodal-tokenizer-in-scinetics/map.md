---
id: T17
title: 训练框架与 tokenizer：scinetics 训练代码、stage-1 训练配方（含回放配比）与多模态 tokenizer/编码头
status: closed
outcome: 用户依 bus3045/3048 退役本图派发。未验收票保留历史状态，h05 9B 后依 bus3056 停于第 8 步并释放。
updated: 2026-11-19
---

## 退役交接

2026-11-19 JST 起本图停止派发。保留原目录、代码、冻结输入、权重引用及结果。h05 9B 在退役时转至 TRAIN 独立监督，后依 TRAIN3056 于 14:04:41 JST 清理释放，保留第 3 步断点。27B T17-18 已终态并释放。[TRAIN 现行交接](../../scratch/agents/department-context-20261118/TRAIN-handoff.md) · [h05 独立运行卡](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/17-d18-9b-science-night/runs/9b-fresh-c0-20261119.md)

## Destination

可判定的终点：下列四部分都有结论，即对应票 resolved 且独立 review PASS，或者由用户明确搁置。
- **A 训练代码**：一个钉住的 scinetics 提交能在 H 池单节点跑 2B/9B/27B，并包含 run1114 的 `schedule_mode: legacy|full`，以及与 LLaMA-Factory 兼容的按步分桶采样器（T28-09 的 (a)–(f) PASS）。
- **B 训练配方**：一张 stage-1 CPT 配方卡，写明提交、配置、数据清单 SHA 和评测口径，并附同数据、同评测的证据。配方最终怎么取舍由用户定。证据共四项：
  - (i) 早期高裁剪的原因：有对照证据的因果结论，或已排除候选表加剩余未解项；(ii) 新、旧配方的通用 NLL 与科学 NLL；
  - (iii) 回放 R0/F20/F30/D30→10 各 arm 的分布外通用 NLL Δ 和科学 NLL Δ；(iv) 评测协议与 science 泄漏审计。
- **C tokenizer**：统一 tokenizer 带版本和 SHA，按追加兼容契约迭代；CPU 模态（DNA/RNA、蛋白 1D、SMILES、SELFIES）在固定样本上与 v0 参考实现的 token id 不一致数为 0。
- **D 3D 编码接口**：分子 3D ADT 和蛋白 3D SaProt（[T30](../T30-saprot-protein3d-head/map.md)，独立 map）都是默认关闭的特征头；GCP4096 的 id 260322–264417 留在词表但不再使用（用户作废GCP路线），蛋白3D仅SaProt/文本坐标；给蛋白 desk 的消费接口有书面约定。

## Notes

- 原执行范围为票13/14及必要11接口，票15已按用户最新决定撤销；原TRAIN授权移交，独立driver与监督边界见[接管回执](../../scratch/agents/training-map-driver-handoff/T17-accepted.json)。旧native A/B仅完成CPUparse/R4在途阶段，不重复launch；其他旧frontier不恢复。

- 用户 bus #571（2026-11-15）：T17、T28 以及 T14 的训练方法部分合并为本 map，由训练 desk 全权处理。
  - [T28](../T28-grad-clip-h01/map.md) 关闭，`superseded_by: T17`，保留为导航页。
  - 目录不移动，因为 T28 的票和 run 写死了绝对路径。
  - 票保留原 ID，由 driver w6:p3 执行。
- 前身是 [T16](../T16-training-framework-stable/map.md)（已关闭），钉住 `35f9646`。现在 main 是 `57c8874`（PR #5），加入了默认关闭的 `ExternalEncoderFeatures`。
- T14 并入方式：
  - T14-01..07 的训练策略结论作为外部证据，见 [综合表](../../archive/experiments/maps/T14-sci-fm-survey/tickets/07-synthesis/ticket.md) 和 [启示](../../archive/experiments/maps/T14-sci-fm-survey/tickets/07-synthesis/results/implications.md)。共 47 个模型，作者自报分数不当作复现。
- T14-08/09 的 benchmark/目标结果由 T9 消费，T14-10 的下载与 L1 接入由 T2 消费；T14 只保留历史证据，不再作为活动 map。
- 与蛋白 desk（w5:p1）的边界：
  - 训练 desk 管 token id、编码头、trainer 行约定、训练 run，以及消费接口（[T31-07 回复](../../archive/experiments/maps/T31-pdb-verifiable-spatial-tasks/tickets/07-delivery-format/consumer-reply.md)）。
  - 蛋白 desk 管结构来源与蛋白任务、数据加工。
  - 本 map 不再开蛋白数据加工的新票。
- 原话：
  - 用户 2026-11-13：“这些 tokenizer 的处理，都需要加入到当前的 scinetics 的架构中，我们也要不断的迭代我的 tokenizer。”
  - 用户 2026-11-15：“新配方挺好的”；回放“固定30% 20% 逐渐减少到10%”。
- 数据：p2 10B 的 H 副本 `/mnt/h100t-30t/datasets/scinetics-tokens/l4-stage1-10b-p2/`，93 个文件 SHA 一致。

## Contract

- **Benchmark**：
  - A、B 用 T16-06/07 和 [T28-06](../../archive/experiments/maps/T28-grad-clip-h01/tickets/06-eval-protocol/protocol.md) 的口径：同数据、同评测子集、同步数、同 seed，先写预登记再跑。
  - C 用固定样本，逐样本比较 token id。
- **Without asking**：只读检查；在 worktree 写代码，跑 CPU 测试；本地提交；h01–h08 空闲 GPU（用户 2026-11-13 授权），受 STYLE 限额：单票 >5、批 >40、单次 >50 GPU-h 要先问。
- **先问**：push、合并、打 tag（T30 按其 Contract 例外）；改 token id 或 tokenizer.json；改 v0 权重或 BioMatrix；读凭据；超出上面的限额。

## Decisions so far

- 用户批准夜间两个独立轨道。 [D18 9B 科学 SFT](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/17-d18-9b-science-night/ticket.md) 与 [27B ZeRO-2 验证](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/18-27b-zero2-night/ticket.md) 由各自独立执行 driver 实读和准入，按各自首次实际占用计时。

- [1118 科学 SFT 小试](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/16-1118-science-sft-pilot/ticket.md) 已独立复核通过工程验收。两次实际更新和完整 checkpoint-2 保存通过，CPT 起点与 checkpoint-2 各完成固定 24 题预测，均 0/24 可解析，质量无结论。训练和评测合计上界 0.686018 GPUh，资源已释放。

- [SMILES 和蛋白词表决定](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/15-native9b-protein-format/ticket.md) 按 bus2968 保留 1117 版 264472 扩展词表及现有编码、标签、数据和配套权重。票15原生词表及连续 AA 接续取消，CPU 测量留作历史。A r2 保持 OOM 终态，已应用 214 步，最近完整保存为 checkpoint-92。

- [保存与清理依赖](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/13-27b-fresh-optimized/driver-9b-native-r1/retention/dependencies.json)：用户要求7200秒周期、保留最新2份完整周期checkpoint及final/固定项；当前9B live无动态钩子，自动清理未生效，checkpoint-2与新checkpoint-92均保护，第三份完整保存后再判最旧项。STORAGE唯一删除writer；旧权重仅按既有精确文件清单解除依赖hold，保留781整树、模型、数据、代码与当前env-overlay。

- [27B ZeRO2有界配置](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/14-zero2-efficiency-h07/ticket.md)：独立三轴PASS；交付BF16 CPUoffload m1/GA2/global16，R5恢复3→4/save/清理闭环。N=1暖窗377.112 inputTPS，FP8m1暖355.753且无checkpoint roundtrip；不作总体最优/质量结论，B已释放。

- [27B原生词表与3D接入](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/13-27b-fresh-optimized/ticket.md)：用户2504/后续补充固定原Qwen词表；文本按原tokenizer重编码，ADT/SaProt经投影融合与sidecar接入，不新增ID。旧expanded搜索已下达停止，原10h截止18:07:04保持。
- [当前独立driver执行](../../scratch/agents/map-execution-receipts/T17.json)：用户改A为同CPT原生9B对照；27B A已0update停止并释放；同CPT原生9B r2已真实28GPU正式更新，checkpoint2/112曝光与FP32 master/moments门通过，当前781步目标有速度风险；B有限配置筛选与恢复保存fresh三轴PASS且resolved/released。480GPUh/18:07不变，原票路径保留。

- [27B 六节点恢复验证](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/12-1117-sft-seven-node/night-sequence/migration-gpu-r3/report.md)：R102完成48rank恢复104→保存106→原生重载106→保存108，六节点释放；21分04秒/16.490GPUh，限定工程PASS。step108梯度尖峰未解，global192非旧224同轨迹；未做长训或优化GPU。
- [27B恢复r2](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/12-1117-sft-seven-node/night-sequence/recovery-r2/RECOVERY.md)：2026-11-18 02:45Z，H02–H08 R053–R059真实step1→2、输入92912/监督37129；每rank本地编译缓存修复r1 stale handle。02:51确认56rank原生恢复且step4；巨大但有限梯度如实保留，04:23截止不延。
- [1117七节点12小时SFT](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/12-1117-sft-seven-node/ticket.md)：用户最新优先授权，唯一worker接续T17-10工程，新RESOURCE申请1676；r1固定数据不改，新增结构另版。
- [二进制SFT消费接入](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/09-binary-sft-consumer/Answer.md)：6项CPU回归、9 lanes 18条生产读取与真实collator通过；完整引擎/GPU未验。
- [共同C0 SFT首训](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/10-c0-sft-gpu-readiness/ticket.md)：用户新授权/DATA1633要求ready后开训；独立worker `/root/c0_sft_ready_launch` 已启动，工程≤5GPUh，RESOURCE需求bus1635；H路径/环境/recipe/保存恢复正在闭合，未称GPU已启动。
- [quick706答案NLL打分器](../../archive/experiments/maps/T28-grad-clip-h01/tickets/06-eval-protocol/scorer/README.md)：Pro5000同卡双进程578答案/937token逐位一致，fresh三轴PASS，0.0269GPU-h；正式评分设备仍须重验，不作质量结论。

- 回放：
  - [T28-09 分桶采样器](../../archive/experiments/maps/T28-grad-clip-h01/tickets/09-bucket-sampler/ticket.md)：CPU 准备已按 bus #661 停止，通用采样器 (a)–(f) 尚未实现/验收，保留 open。
  - [T28-10 回放配比](../../archive/experiments/maps/T28-grad-clip-h01/tickets/10-replay-schedule/ticket.md)：superseded_by [T32-01](../../archive/experiments/maps/T32-replay-mix-2b-9b/tickets/01-2b-replay-mix/ticket.md)；停止 CPU 准备，无数据物化作业启动。
- B(ii) [新配方 NLL](../../archive/experiments/maps/T28-grad-clip-h01/tickets/08-new-recipe-nll/ticket.md) [tentative]：1000 步通用 NLL 升幅为 2B +0.036、9B +0.025、27B +0.016，共 64.06 GPU-h，复核 PASS。
- B(i)：
  - [01 证据合并](../../archive/experiments/maps/T28-grad-clip-h01/tickets/01-evidence-merge/ticket.md) PASS：V0 裁剪 635/665，G0 1000/1000。
  - [03 A 计量控制](../../archive/experiments/maps/T28-grad-clip-h01/tickets/03-cause-bisect/ticket.md) 16/16 PASS，B 已批≤2GPU-h，CPU准备中。
  - T16-07：W0 范数比 1.025（V0 为 3.112）。
  - [04 文献](../../archive/experiments/maps/T28-grad-clip-h01/tickets/04-literature/ticket.md) 在做全文核验。
- B(iv)：[06 评测协议](../../archive/experiments/maps/T28-grad-clip-h01/tickets/06-eval-protocol/ticket.md) 盘点 PASS；[07 science 重叠审计](../../archive/experiments/maps/T28-grad-clip-h01/tickets/07-science-overlap/ticket.md) 进行中。
- A：
  - [02 h01 环境](../../archive/experiments/maps/T28-grad-clip-h01/tickets/02-h01-reproduce/ticket.md)：单节点 8 卡可用。h05↔h07 在 11-14 的 TCP 失败（[分析](../T28-grad-clip-h01/overnight/multinode-failure-analysis.md)）11-15 复查已复现不了：IB 链路 Active，IPoIB 上的 TCP 双向通。NCCL IB 多节点还没验证。
  - [05 规模与权重](../../archive/experiments/maps/T28-grad-clip-h01/tickets/05-scale-and-weights/ticket.md)：盘点 PASS，比较未跑。
- C（均已 resolved）：[编码器接口](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/01-architecture/ticket.md)；[版本盘点](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/05-tokenizer-inventory/ticket.md)，scinetics 248044+33；[迭代流程](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/04-iterate-workflow/ticket.md) [tentative]，0 不一致。[CPU parity](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/02-cpu-codecs/ticket.md) 还缺 v0 参考源码和固定样本。
- D：
  - [ADT 头](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/03-neural-codecs/ticket.md) [tentative]：1115候选`e5b6f05`接main，CPU/关闭恒等/32步GPU与fresh三轴PASS；[持久bare本地1115](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/03-neural-codecs/merge-1115/README.md)已核，待T30双头合并，不推GitHub；无质量结论。
  - SaProt-650M 交给 T30；`<S n>` 和既有 L3 保留。
  - [T17-07 GCP 10B 构建](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/07-protein3d-10b/ticket.md) superseded：被 T30 取代，用户 2026-11-15 让停掉并关闭；run 已在 `generate-A` 自行失败，未交付。约 91 GB 中间产物删除要等用户批准。
- [100B 起训](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/06-2b-100b-pretrain/ticket.md) 搁置：DESK 2026-11-14 改为先做 10B 裁剪筛选。

- [真实3D训练](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/08-1115-3d-10b/ticket.md)：用户最新取消3D关，仅ADT+SaProt开，先2B再9B。T9实际端点9980737153不缩。旧1052 on源继续使用，off补丁原件保留但不消费。a2完成20步/39020tokens后检查器padding错误FAIL；a3零重训加载其checkpoint，真实route/sensitivity/恢复与清理PASS，fresh三轴通过仅分段单卡工程。累计工程已用0.391292639100，余4.608707360900/5GPUh。现[单on完整条件包](../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/08-1115-3d-10b/resume-20261116-r1/on-pipeline-request.md)已fresh Code/Spec PASS：原Gate5 2×8→8×8、Gate6 20+50、实际weightedTPS/全成本+20%核完整端点在450内才正式启动，任一FAIL/缺测/UNKNOWN即停；新测量与正式共享450，9B不自动启动。H由TRAIN #1225自管w6:pC执行，旧queue/watch不恢复。


## Fog

- 早期高裁剪的机制：W0 说明参数适应参与其中，但不能归因于 Adam，也不能归因于模态。
- 回放的收益在 9B/27B 上是否还在：未测，T28-10 之后另外报批。
- H 池多节点：IB 链路和 IPoIB TCP 现在都通（11-15 复查），但 NCCL 多节点 collective 还没跑过；正式多节点训练前先跑一个有界的 NCCL 控制任务。

## Out of scope

- 最终科学配比、100B 生产预训练；重新生成已有的预计算数据；蛋白数据加工（归蛋白 desk）；benchmark 登记与下载（由 T9/T2 各自维护）。
