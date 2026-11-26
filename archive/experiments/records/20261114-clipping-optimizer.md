# 梯度裁剪时间线与优化策略探索

2026-11-14，DESK bus #82；T16-07，由T17执行。截止13:30Z报告。沿用 [前轮固定身份与评估](20261114-gradient-clipping.md)，本轮是已有结果驱动的探索性筛选，固定general/science评估已成为选择集，不称独立质量确认。

当前结论（最终独立Fair/Spec/Code PASS）：七条训练各1000步，六优化策略0/6通过原联合门槛；后观察登记的W0同流冻结重放1000梯度批、0次更新，norm首100/尾100中位比1.025272，历史训练V0为3.112463，支持参数适应参与原下降，不能拆分Adam/初始化/模态因果。全轮18.016600 GPU·h，资源已释放；无候选，不追加确认seed。完整[结果、分母与边界](../maps/T16-training-framework-stable/tickets/07-clipping-optimizer/results.md)及[终审](../maps/T16-training-framework-stable/tickets/07-clipping-optimizer/result-review.md)。

## 问题与先行诊断

先在≤20分钟内、无新训练地分析已有七条1000步日志，产出 [逐步图](../maps/T16-training-framework-stable/tickets/07-clipping-optimizer/timeline.png)、[窗口统计](../maps/T16-training-framework-stable/tickets/07-clipping-optimizer/timeline.json)。50步尾随裁剪率、原始norm、LR、loss一起画；窗口固定1–30、31–100、101–200、201–500、501–800、801–1000。

已观察：所有七臂前200步均100%裁剪。V0末200步26/200与45/200；M2/M3为198/200、200/200。第一步梯度在第一次optimizer.step之前，含初始化与输入影响；随后共同时间趋势不能证明与数据无关。已有无更新通用诊断只有50个单样本梯度，不是训练时间对照。因此加入纯通用G0，在相同起点/更新设置下比较，不预先断定来源原因。纯通用与科学数据改变多个内容特征，只能检查“纯通用是否也有共同早期现象”。

## 运行前预登记（11:45Z前落盘，无新训练结果）

每臂1000 optimizer steps、seed42，8×H100单节点DDP；全球输入预算每步65,536、总65,536,000 tokens。V0历史seed42/43为参照，默认AdamW beta1=.9、beta2=.999、eps=1e-8、wd=.1、peakLR5e-5、warmup30，cosine至1000；clip1。模型、scorer、0/500/1000评估及262,016预测token分母不变。FP32参数/状态、BF16 autocast、SDPA与冻结视觉不变。科学输入统一使用前轮V0冻结流，无新数据配比臂。

| 臂 | 相对V0唯一主要改变 | 固定输入 |
|---|---|---|
| G0 | 纯通用文本训练对照，默认优化器 | 前轮FineWeb replay的9600块带放回抽样32000块，rng20261114；保留重复统计与SHA；整篇排除general验证的前轮证据复用 |
| O1 | peakLR=5e-6，warmup仍30 | V0同流 |
| O2 | warmup=300，peakLR仍5e-5 | V0同流 |
| O3 | AdamW beta2=.95，其余默认 | V0同流 |
| O4 | AdamW eps=1e-6，其余默认 | V0同流 |
| O5 | weight decay=0，其余默认 | V0同流 |
| O6 | seq1024、globalbatch64、每卡microbatch1累积8 | V0每2048块切成两个连续1024块，输入顺序/每步token完全相同；预测token每步65,472，前轮为65,504。上下文和batch同时改变，不能分开归因 |

O1–O6固定六变体，先不根据中途PPL换参数。G0是诊断对照，不计优化策略候选。L1前轮已测peakLR2.5e-5+warmup60，仅作为背景，不复跑。clip阈值仅离线>0.5/1/2/5计数，不新增阈值训练臂。报告全1000步主裁剪率，另报预设时间窗、warmup/postwarmup、norm中位/p95/max、loss、固定评估、真实吞吐与GPU时。

候选仍须全部满足前轮门槛：相对历史V0seed42裁剪率下降≥20%，绝对降幅>两历史V0裁剪差2倍（>6pp）；general终点PPL≤共同起点×1.02；science终点NLL≤历史V0seed42终点×1.02。单seed仅[暂定]探索，不称稳定改善。若有候选且时间允许，按O编号最小的首个候选补seed43、44（相同冻结输入，模型seed变化；与旧V0 seed43 loader不同须记录），否则明确确认未完成，不为赶deadline缩步。无候选不追加搜索。

停止：任何非有限loss/norm、DDP范数不一致、输入/scorer控制失败、资源冲突、nas3/5/6低于300/500/500GiB立即停止相应任务。每臂最多一次纯操作故障重试，保留原目录；参数/测量故障不按负结果。GPU总预算≤32 GPU·h（7条正式+最多2确认及余量）；13:20Z后不新起无法在报告前完成的任务，13:30Z前报告完整或部分状态。执行器probe/plan/lease启动，空闲H100优先；Pro5000输入域不同，无已验同SHA副本则本轮不为占资源复制大模型。

## 有效性与代码验收

新代码只加显式优化器/序长参数，默认行为保留；记录解析后的完整optimizer/schedule配置。CPU测试验证1000步LR、O6每步相同input token跨度及不同prediction分母；scorer正/零信息控制、clip[3,4]控制、rank norm一致性沿用。G0冻结输入通过executor生成并核对全流general来源计数、train/eval SHA、重复/遗漏与评估身份。无需重扫整个10B。

启动前独立Code复核；最终Fair/Spec/Code复核后结论入map。原始输出新目录 `/nas/nas8/users/wzc/datasets/t16-07-runs/`，不覆盖前轮。仅本地commit/bundle，不push；ADT与AtlasLM不改。

## 执行与结果

11:41Z CPU executor v1在context检查失败：训练入口需要同步MODEL_TRAINING/DATA_CONTRACTS领域页，尚未执行单测/G0冻结/任何GPU训练。已补领域文档，本地context检查PASS；训练源码与9ac8103相同，文档提交516aee2，完整bundle v2。保留v1失败目录；v2重跑同一协议。

11:44Z，最终启动Code PASS；CPU v2 COMPLETE/exit0，106通过/2跳过。G0@n01、O1@n02由executor启动，各1000步。所有任务/收据见票目录。

11:49Z，队列预算静态复核发现原elapsed+3GPUh只是估计，无法约束32GPUh；在首批运行期间停止旧队列（无后续臂启动），保留queue_v1.py和旧events。v2按每活动任务剩余最长运行时间+60秒停止余量、新任务3600+240秒启动/停止余量预留，同轮即时扣减，31GPUh保守上限（余1GPUh缓冲）；另每15秒检查实际累计，达到31或13:25Z请求executor停止本队列作业，明确停止/未完成不作为1000步负结果。13:20后不新起。此为资源保护修正，未改参数与判据。

12:02Z：G0/O1 COMPLETE/exit0，各1000步/1000次clip；G0 general PPL14.679299，O1 10.801510（共同起点+2.5467%），O1未过原联合判据。完成范围增量Fair/Spec PASS；不能从纯通用同样裁剪推断与输入无关。O2/O3接续运行，三剩余策略按固定队列；详见ticket当前Answer。

12:14Z probe发现n04整节点8GPU空闲。停止仅控制队列（不停止O2/O3），保留v2；O6尚未启动，部署从计划n01改为n04，参数/输入/1000步不变。v3恢复旧完整账本/active状态并把O6加到n04队列；预算不足时等待已有运行结束释放最坏时长预留，避免误删待运行策略。仍逐次probe/plan/lease与原31/32GPUh和13:25停止保护。此为资源安排变更，待独立delta复核通过再恢复控制队列。

同次资源修订：尚未启动的O4/O5/O6 executor最长运行时间由3600收紧至2700秒（已测前两臂约15–17分钟，仍留充足余量；O6若超时则不作完整结论）。队列最坏预留读取逐臂实际task上限，既有O2/O3仍按3600。旧task留档。新增节点不是数据或优化器变体。

## 补充诊断 v2：冻结权重同流重放（12:20Z登记，执行前）

已有G0/O1完整结果和O3终点已见；以下是受这些观测启发的额外诊断，不冒称初始预登记，也不扩展六优化候选。问题：历史V0的norm从早到晚下降，是否只由固定输入顺序造成？

W0：使用与历史V0seed42相同的初始化、同一V0冻结输入、同样8rank/batch32/seq2048/4累积，计算1000批global gradient、记录norm及clip1越界；**optimizer.step调用数必须0，参数版本全程不变，AdamW state为空**。每批清梯度；clip只改梯度，不改权重。固定评估0/500/1000必须与初评相同（NLL tolerance1e-6），否则测量失败。无训练checkpoint或Adam状态输出，避免将诊断伪装为训练。代码新flag默认false，前七条运行仍钉原516aee2，不改其源码。

读全1000批及原先六个时间窗的norm中位/p95/clip率，逐batch与历史V0对应，报告first100/last100中位数比值与全1000的配对norm差；不预设数值方向。若冻结权重的时间变化明显小于训练V0，则支持原下降含参数适应成分；若同幅下降则支持输入顺序可解释。该诊断不能拆分初始化、各次优化更新或具体模态，也不能直接证明哪组优化器更好。raw norm在当步Adam更新前测量，因此当步optimizer状态只能通过既往参数变化间接影响它。

不再增加任何优化候选；W0仍纳入本轮32GPUh总账。仅一个1000批诊断、seed42、executor最长2700秒，空闲H100节点重新probe；同样磁盘/有限值/预算/13:25硬停止门槛。先CPU回归与独立Code复核，再启动；若无时间或资源则报告未执行，不阻塞已完整训练的结论。

12:32Z W0启动：n03八H100空闲probe、Code PASS与CPU106pass/2skip后，经executor启动；启动前总upper29.544497GPU·h<31，含原7任务和W0最长2700s及启动余量。独立总账guard已运行，时间/磁盘约束不变；初版guard读错处理FAIL已修正并保留，CPU故障注入PASS。

12:47Z完成：G0+O1–O6均1000步、W0为1000梯度批/0次更新，八条全部executor COMPLETE/exit0。总GPU占用18.0165996811125h，524,288,000输入tokens（65,536,000为无更新重放），原始日志/三次eval/训练checkpoint/逐臂复现卡和源码bundle均保留。六候选0/6通过，不追加搜索或确认；W0冻结参数与eval断言全通过。独立终审Fair/Spec/Code PASS，最后probe确认n01–n04全卡空闲；local commits未push。系统python绘图缺numpy后改用既有scinetics-cpt-tf590环境，属报告工具问题，无GPU重试或测量更改。
