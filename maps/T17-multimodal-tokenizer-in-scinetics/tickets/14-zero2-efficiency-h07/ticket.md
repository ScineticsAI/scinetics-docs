---
id: T17-14
title: 27B 在 h07 单节点 ZeRO2 的容量与有效训练效率
type: experiment
status: open
blocked_by: []
updated: 2026-11-18T09:58:59.756131+00:00
worker: zero2_h07
worker_session: /root/zero2_h07 (native child of TRAIN)
worker_state: submitted
worker_updated: 2026-11-18T09:58:59.756131+00:00
collaboration: joint
cost_cap: shared original 480 GPUh, deadline 2026-11-18T18:07:04.797836Z
jobs: [t17-14-zero2-h07-20261118-r1@h07, t17-14-zero2-h07-20261118-r2@h07, t17-14-zero2-h07-20261118-r3@h07, t17-14-zero2-h07-20261118-r4@h07]
job_receipts: [r4-terminal-status.json, r4-release.json]
verdict: training-save-pass; restore-update-unverified
---

## Question and pre-registration

在 h07 8×H100 80GB，原始 Qwen3.5-27B posttrained 权重及原版 tokenizer 下，ZeRO2 哪个有界配置能真实更新、保存恢复并提供最高有效吞吐？这是固定小样本工程筛选，不是完整正式数据或质量结论。

模型固定 `/mnt/h100t-30t/users/wzc/models/t28-20261114-v3/27b-h100-replica`；不使用 expanded/reserved-init，不扩词表。3D feature sidecar 与投影接口不新增 ID，本次效率样本只含已有 L3 真实原生文本和 assistant-only labels。

同一固定样本与 seed、sequence cap、有效 global batch；先 micro1/GC/ZeRO2 optimizer offload，再有界改 micro/GA/FP8 可支持项。仅比较实测相同输入与监督分母。CPU-offload 与 BF16 无 offload 以容量真实结果区分；禁 ZeRO3。有效 input/监督 tokens/s 取更新窗口的有效 attention/shift labels，排除装载与保存时间另报整体 wall；记录峰值 allocated/reserved、loss、grad、保存/恢复状态。只计真实完成步骤，OOM/软件失败保留，不把 finite/PID 当通过。

Stop: 所有工作（失败、装载、保存、清理）共享原始480GPUh预算，保留旧 R103 约9.1705GPUh；绝对截止不变。单次候选至多3个更新用于筛选，入选配置另做实际保存与恢复。预先固定数值可接受门槛：相对BF16-offload-m1同step loss绝对差≤0.03、首step全局grad norm相对差≤15%，FP8需实际kernel观测；吞吐选择取step2+3总input/总wall，step1是warmup，全部step仍保留。动态micro padding按真实collator口径，输入/监督与global16一致，padding成本差异属于micro配置影响；无进展15min报异常，CPU编译有实际进度时明确记录。重试仅修复已识别执行故障，不重复未知失败，不转ZeRO3。

## Execution

尚未启动GPU。准备原始文本有界编码、精确task与owner-ready后向RESOURCE请求 h07-only fresh lease；RESOURCE给分配后再复查空闲。唯一 intent/run，独立临时shell→SSH h07。远端输出progress.json与逐step metrics，持久只读watcher按真实step/计数变化观察，恢复入口保留config/样本/代码。

## Log

- 2026-11-18T08:24:54.712806+00:00: 接受TRAIN三路B派工；只写本票，保持T17既有claim。

- 2026-11-18T08:33Z: R105 CPU r2完成64行，83991input/7293监督，原AutoTokenizer实际248077；cpu-ready.json为证。r1 system参数故障保留，r2独立system字段保留语义。GPU exact/owner-ready交RESOURCE bus2552，未实启GPU。

- 2026-11-18T08:35:37.693435+00:00: R106实启；supervisor193202/torchrun193209@h07，独立普通shell wK:p24；全CPU/GPU协作锁、原硬deadline。只读watcher在wK:p25，PID见watch-pid.json；实际steps0/loading，不以PID代通过。source commit b51564d；首次commit缺identity而晚于launch、早于首次update，见source-commit.json。

- 2026-11-18T08:37Z: R106首候选在原模型载入后因默认nvcc11.5/torch12.8不匹配失败，非容量结论。本人supervisor193202停毕；r1-release.json证实GPU空、锁闭、0.284799GPUh/600.427CPU秒。R2固定/usr/local/cuda-12.8与local/tmp缓存，GPU exact/ready经bus2561重新请求fresh；原预算与截止保留。

- 2026-11-18T08:39Z before R2: 同一micro padding到16倍数（所有精度一致，valid input/labels不变），逐step额外报padded_tokens；仅在实际完整3step且loss/grad门槛过线后选择，FP8还需真实kernel观测。R1软件失败不进入吞吐比较。

- 2026-11-18T08:39:43Z: R107 R2实启h07 supervisor196247/torchrun196253，wK:p24；R2只读watch2913488@wK:p25。b77f4ca在R2启动前commit，原样本/global16，CUDA12.8与local/tmp缓存修复，原累计预算不reset。

- 2026-11-18T08:44:11.813922+00:00: R107软件故障Ninja不在PATH，已自动停/释放，0step；r2-release.json记录0.146300GPUh/285.551CPU秒。R3用实际既有envbin Ninja，CPU-only600s小张量CPUAdam step先编译，通过后再GPU fresh（bus2574），准备期无GPU占用。

- 2026-11-18T08:50:18.567159+00:00: R109 CPUAdam真实小张量更新与编译PASS，wall69.4165s/CPU67.089647s（compiler59.636941s），0GPUh；PID198639已退出、CPU锁随进程释放。cpu-optimizer-probe.json/cpu-probe-release.json为证。R3 GPU已ready交RESOURCE2585；恢复门槛另要求engine.global_steps与实际optimizer state step均为3，再真实更新到4。

- 2026-11-18T08:51:30Z: R111 R3实启supervisor200593/torchrun200601@h07，wK:p24。actual hard deadline12:31:30Z（含保存清理）取早；同原生样本/global16，ZeRO2-only。只读watch3001399@wK:p25，接既有execution_notify可靠TRAIN唤醒/超时PROJECT，不自动业务启动。训练源码724dbe0在launch前commit。当前0step初始化。

- 2026-11-18T09:02:39.326103+00:00: R111 R3 trace/peak已留r3-invalid-mode-failure.json，漏train导致GC失效，0step，排除容量比较。r3-release.json实证0.8400447761GPUh/2334.526282CPU秒、GPU空/锁闭。R118 tiny HF GC负正控PID213466实际PASS，wall16.487s/CPU6.66336s，0GPUh；eval时GC函数0次/train时实际nonreentrant checkpoint1次、梯度相等。R4显式train+64层GC/training运行断言，CPU PASS已交ready；后续detach不依赖已可关闭p24/p25。

- 2026-11-18T09:03:43Z: R119 R4已detach实启，h07 supervisor213984（PPID1/SID213984/TTY?）/torchrun213992，actual deadline12:33:43Z含清理。只读watch3084096（PPID1/SID同PID/TTY?）跨SSH返回存活，无pane依赖；p24/p25已由主关闭。40b1da2训练代码在launch前commit。当前0step初始化，GPU控制CPU负正控PASS。

- 2026-11-18T09:18:50.789977+00:00: R4 BF16-offload-m1真实3更新完成，73883input/5683监督，含15432token完整样本。step2+3 299.213216s，191.762920inputTPS/13.084315监督TPS；allocated76060274688B/reserved80859889664B。baseline-screen.json及r4-bf16-offload-m1-metrics.jsonl为证。当前m2/GA1同global16对照；保存恢复未做，尚不提交accepted-best。

- 2026-11-18T09:43:12.427262+00:00: saved-best同BF16m1重复已3update，正在写原生checkpoint；r4-saved-best-metrics.jsonl与warm-reference.json记录暖shape-cache边界。step2+3耗152.151183s，与初筛299.213216s不同，不能直接归因配置收益。保存/恢复完成标记仍未观察，未宣称PASS。

- 2026-11-18T09:45:47.500598+00:00: R4原生save完成step3/8optimizer shards，386.9237s，r4-saved-best-saved.json为证；当前restored-best fresh进程295405加载中，尚待实际optimizer step3→4。用户改由独立T17 driver编排；本worker仅完成当前R4保存/恢复/清理边界，普通产物直T17-DRIVER，allocator/compile后继由新driver派，不在旧root追加。

## Answer — 当前有界worker提交，后继由独立T17 driver派

BF16/micro1/GA2/global16 + ZeRO2 CPU optimizer offload在固定原生文本样本已完整3update，含15432token长样本，并实际保存step3/8optimizer shards（386.9237s）。[最佳观察配置](best-observed-config.json)与[可复用ZeRO2配置](best-zero2.json)已落；不是完整正式数据、3D或质量结论。

初筛step2+3为191.762920 inputTPS/13.084315监督TPS；同配置重复保存run为377.111758/25.730986。形状编译/缓存影响显著，不能将冷暖差归因配置收益。峰allocated76060274688B/reserved80859889664B。

m2同global16仅完成2update后长样本OOM；GPU Adam首步前OOM；FP8实际转换496层但默认Dynamo重编译上限8在首forward触发0update。这些失败与部分分母全部保留。

原生恢复在`measure.py:89 phase(restored,client_state=state)`将Tensor-containing client_state直接交JSON记录而失败（[原始栈](r4-restore-stack.txt)）。执行已到load_checkpoint与step3断言之后，但**没有真实step4，保存恢复验收未通过**。最小后继为只记录本票自有标量字段，fresh新intent从已有checkpoint恢复1step；不需要重训前3步。原R4终态保全，不在旧root重复恢复。

[终态与账](terminal-summary.json)：R4 FAILED并已释放GPU/CPU锁，apps空；CPU18776.757444s为RUSAGE_CHILDREN（覆盖边界已写），nativeGPU6.297752792h，含最终清理保守计6.298209848h。B前失败1.271144192h不reset，B已知累计7.569354040GPUh；共享R103约9.1705及其他路由RESOURCE共账。

普通产物已直T17-DRIVER。allocator预注册与FP8 compiler retry仅后继建议；本worker不追加launch。监控源码已保留Infra迁移的driver-first primary、TRAIN response120/handling600升级，无自动PROJECT；历史read-only observers均已退出，不为终态重复启动。

| Asset | 用途 |
|---|---|
| [run card](runs/zero2-h07-native.md) | 复现、冷暖边界、checkpoint与恢复argv |
| [handoff](worker-handoff.md) | 独立driver最小接续上下文 |
| [初筛](baseline-screen.json)、[重复窗口](warm-reference.json) | 固定分母/实测吞吐 |
| [保存回执](r4-saved-best-saved.json)、[恢复错误](r4-restore-failure-rank1.json) | 区分保存成功与恢复更新未证 |
| [allocator预注册](allocator-screen-prereg.json) | 未launch、仅新driver派的后继 |
