# 共同SELFIES语义下的分子3D增益验证

用户于2026-11-17授权使用h02–h08，在昨天数据上验证“语义单独、语义＋ADT、语义＋MolStructTok”。9次训练与全量验证评分均已完成，监督回执均正常结束且无剩余自有后代。ADT均值领先约3%，未达到预登记的5%有用增益门槛。只回答QM9偶极矩读出，不将其视为全部分子理解能力。

## 最终结果

共同9B、45970训练样本完整一遍/360更新、16325验证样本，seeds17/42/123。九次评分均100%解析成功，无fallback替代；下表为MAE（Debye，越低越好），±为3seed样本标准差。[机器汇总与逐seed结果](../../../scratch/desk/molecule-semantic-20261117/result.json)。

| 输入 | seed17 | seed42 | seed123 | 均值 ± 标准差 |
|---|---:|---:|---:|---:|
| SELFIES语义 | 0.714736 | 0.705949 | 0.697007 | 0.705897 ± 0.008865 |
| SELFIES＋ADT | 0.676231 | 0.685503 | 0.697103 | 0.686279 ± 0.010457 |
| SELFIES＋MolStructTok | 0.698913 | 0.707633 | 0.715284 | 0.707276 ± 0.008192 |

ADT相对MolStructTok均值MAE降低2.969%，三seed均领先。配对差（ADT−MolStructTok）95%t区间为[-0.027094,-0.014901] Debye，在本轮三个seed下支持方向一致的小幅改善，但没有达到预定≥5%的有用增益门槛。

ADT相对语义单独均值MAE降低2.779%，seed17/42改善，seed123几乎持平且略差；配对差95%t区间[-0.067596,0.028360]跨零，尚不能确认稳定的3D额外收益。MolStructTok均值略差于语义单独，本轮未观察到其明确额外收益。

结论是统一SELFIES与等长结构槽后ADT在本QM9偶极矩任务上呈小幅优势，两个预登记联合成功判据均未通过。不能称显著达到预设实用目标，也不能外推全面分子理解或完整BioMatrix系统胜出。MolStructTok采用本轮统一残差槽接口；这与昨日原接口不同，不可仅归因于“增加语义”或直接当作昨日同协议复现。验证集已用于此前探索，仍属探索性证据；测试集未使用。

正式9run合计21.73614 GPU小时；含首轮监督异常按600秒保守计费及两次校准，总计23.69481 GPU小时。九次正式任务的内外层均正常完成、评分8rank齐全、剩余自有后代为空：[完成与费用原件](../../../scratch/desk/molecule-semantic-20261117/batch-finished.json)。每节点固定作业队列造成末批仅h02/h03评分、h04–h08空闲，不能把启动时56卡并发写成全程满载。

## 问题与已知背景

昨天两个9B臂已包含完整plain SELFIES，并非ADT臂完全没有语义。旧接口还分别插入中性结构SELFIES与带码结构SELFIES，长度及化学字符串重复不同。因此本轮统一共同语义、独立结构槽，并新增语义单独消融；不能把任何增益仅归因于“首次加入语义”。[昨夜报告](20261116-dual3d-overnight.md)和[yjx诊断任务](/nas/nas8/users/wzc/share-tasks/yjx/assignment/tasks/B-20261117-02-adt-molstructok-diagnosis.md)保留原结论。

## 协议

- 复用H域昨日prepared/train.jsonl与valid.jsonl、features.f32：训练45970、验证16325条。原split、顺序、样本ID、原μ单位及标签保持。无新增划分或数据筛选。
- 三臂共同完整SELFIES、同样每原子1个中性结构槽。语义臂不注入结构特征；ADT臂注入冻结512维原子特征经Adapter的残差；MolStructTok臂注入原离散码的可训练embedding残差。两结构分支零残差初始化，初始预测一致。MolStructTok是原码的新统一接口，不声称完全复刻BioMatrix原系统。
- 同一9B初始化、264472 tokenizer、LoRA rank16/alpha32、q_proj/v_proj、dropout0；LR1e-4、AdamW betas(.9,.95)、eps1e-8、weight_decay.01、clip1。冻结ADT、基础模型与语义embedding；只训练LoRA和适用结构分支。均用BF16及相同已可用快路径，不混用不同精度来解释质量差异。
- seeds17/42/123，共9次。最终每卡batch16、单节点8卡、精确一遍45970训练样本，尾batch只计真实样本，共360更新（最初batch4/1437更新，经下方耗时校准前置修订）；短校准若需更改曝光量，须在看到正式效果前记录修订并统一三臂。
- Greedy数值生成，max_new_tokens24，沿用昨日EOS248046/pad264430及数值解析评分规则；全验证16325条，失败解析另报并按既有train-only fallback计入全分母。测试集不用于调参。本valid此前已多次用于探索，本轮结果仍属探索性验证。
- 主指标原μ MAE（Debye），比较ADT−语义、ADT−MolStructTok，报告3seed均值/样本标准差与逐seed方向。预定有用增益为相对MAE至少降低5%，且跨seed配对差95%t区间支持改善；小于阈值或方向不稳如实报告。不根据这轮valid选择额外LR/seed后称确认。
- 正式所有臂完成相同暴露量才出完整结论；超时、OOM、数值失败保留原件，不比较不同完成度冒充公平结果。

## 资源与执行

h02–h08，明确排除h01。首次只读资源探测7节点各8卡空闲，CPU/RAM有余量，[快照](../../../scratch/desk/molecule-semantic-20261117/snapshot.json)。启动前重探测、合作锁与本作业进程监督，不抢占其他作业。

上限：9次正式任务每次8卡、初始化/训练/评分/清理全包1800秒（各≤4 GPU小时，共≤36）；校准和有限修复合计≤3 GPU小时，整批≤39 GPU小时。复用已验收H-mount executor及inclusive 1800秒监督，不沿用已过期的昨夜12小时授权。先校准实际吞吐与显存，预计不能完成统一训练/评分则在正式启动前调整共同计划，不自动延长预算。

计划放置：h02/h03/h04跑seed17的语义/ADT/MolStructTok；h05/h06/h07跑seed42三臂；h08跑seed123语义；h02/h03完成清理后接seed123 ADT/MolStructTok。节点不可用时只在本授权七节点重排。输出为新目录，不覆盖昨天缓存、模型、日志。

## 实际执行

- 09:46 UTC左右：7节点只读探测完成；无新GPU启动。代码实现与CPU接口回归进行中。

- CPU转换已完成：`mol-semantic-prep-a1-20261117`，h02监督PID144736，exit0；45970训练/16325验证，结构码表498。原件：[准备回执](../../../scratch/desk/molecule-semantic-20261117/prep-status.txt)。
- ADT工程校准实际启动：`mol-semantic-adt-smoke-a1-20261117`，h02监督PID146170，8卡、inclusive600秒封顶；640训练/256验证仅用于工程与耗时，非正式效果。GPU fused loss/hidden-gradient parity已通过；正式9作业尚未启动。

- 首次校准训练20步/640例、评分256例全8rank均完成，warm训练末10步均值0.42799秒，显存reserved最大23.41GiB。外层监督器因累计pidfd未回收而EMFILE，不能称整个校准监督PASS；旧内层exit0。独立只读补证GPU无进程、当前无匹配子进程：[补充清理回执](../../../scratch/desk/molecule-semantic-20261117/smoke-cleanup-receipt.json)。费用保守按整600秒计1.333GPUh，旧原件保留；修复仅限本任务监督器副本。

- 10:10 UTC，修复后监督器的低64fd真实140子进程压力及5项生命周期控制通过：[CPU控制原件](../../../scratch/desk/molecule-semantic-20261117/watchdog-pidfd-controls-r3/result.json)。旧校准失败不改写。热态评分新run `mol-semantic-adt-warm-a1-20261117`（h02监督PID171259）完成并干净退出，全成本65.506秒/0.14557GPUh。各rank最后24例平均0.352–0.420秒/例，按最慢rank估全验证856秒，仅为估计。[耗时决策](../../../scratch/desk/molecule-semantic-20261117/timing-decision.json)。
- 正式效果尚未运行前，基于耗时决定校准每卡batch16（共同global128、完整一遍45970例、360更新），为全验证留余量；与最初batch4的差异显式保留。校准run `mol-semantic-adt-b16-a1-20261117`，h02监督PID172663，8卡/600秒上限。三次校准上限合计按首轮保守600秒+第二轮实账65.506秒+第三轮600秒计≤2.813GPUh，正式预算36不变。

- 10:15 UTC：batch16工程训练20步/2560例完成，末步梯度两分支均非零，reserved峰值23.41GiB；正式统一batch16/global128/360更新，完整45970例；不改LR、seed、评分或成功阈值。正式作业开始前部署新配置，后续只按固定9任务执行。

- 正式启动回执已齐7/7：控制器PID3450694；h02 semantic17 PID188968、h03 ADT17 PID3228675、h04 MolStructTok17 PID3285607、h05 semantic42 PID4082596、h06 ADT42 PID3582885、h07 MolStructTok42 PID3604397、h08 semantic123 PID2423922（均为外层监督PID）。[完整run-id与启动回执](../../../scratch/desk/molecule-semantic-20261117/formal-launches.json)。后两组仅在指定前作业完成并清理后启动。控制器每30秒存进度和逐卡显存/利用率，失败与队列结束会通知TRAIN。

- 10:20 UTC实际训练进展确认：7/7节点均完成优化器更新，h02至359/360步，h03/h04/h05/h07/h08至少30步、h06至少75步；日志末尾未见错误。三种实际GPU路径均已运行，尚未以训练loss推断最终MAE。[启动验证](../../../scratch/desk/molecule-semantic-20261117/launch-validation.json)。后续结果为 `scratch/desk/molecule-semantic-20261117/result.json`，仅9次全量评分完成才生成；逐作业 `*-usage.jsonl` 为30秒资源记录。
