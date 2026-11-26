# u098000：基于训练 GT 的 GRPO 与原生结构监督

状态（2026-11-03 13:32 UTC）：独立代码分支与两组诊断配置已实现，8项CPU测试通过；node-16 已完成3步真实训练TM奖励smoke及连续6步工程更新。断点续训因身份不一致被防护拒绝，控制器状态`BLOCKED`；尚无GRPO结构质量或benchmark结论。代码在 `/nas/nas8/users/wzc/code/adt-grpo-native-20261103/`，诊断数据在 H100 NAS `/nas/nas8/users/wzc/experiments/adt-grpo-native-20261103/`。该GPU试验已结束，不接管正在运行的DPO数据采样。

## 问题与继承关系

承接[原GRPO](20261029-adt-grpo.md)与[新checkpoint原生正样本DPO](20261103-native-positive-dpo.md)，要回答：u098000上用真实训练结构TM作奖励的在线GRPO，是否优于冻结模型和相同来源的DPO；额外原生token监督是否带来收益或几何退化。

旧GRPO已有同步采样、实际采样概率、microbatch回放一致性、固定参考KL、原子恢复，但reward插件明确拒绝GT；真实训练TM一直未接通。新目录冻结复制最小依赖与训练器（UPSTREAM.json记录SHA），新增GT奖励、独立native NLL、split准入和std floor，不修改旧目录。原DPO的u076000成绩不充当u098000基线。

GT的两种用途必须分开：G0用GT坐标给**在线策略采样**结构打分；G1额外用编码后GT token做独立监督。原生GT不是策略随机采样，不能作为第17个组成员，也不能伪造采样logp进入GRPO分母。

## 版本与数据

基座和reference均为T11-67 `model-u098000-ema-bf16.pt`，SHA256 `79ea1760a2b2eaefacdddc4e786be0411122148eae261da8ba1a130e538791db`。固定ADT、AtlasLM、tokenizer和序列投影器，LoRA从零初始化。reference通过关闭adapter实现；不与在线策略同步。若后续从DPO初始化则是新实验，不能沿用“关闭adapter=起始reference”的假设。

工程数据直接从12条原生可行性试验的已验证NPZ导出，排除同源命中的2条后10条；仍包括不满足DPO大间隔门槛的序列，避免GRPO因偏好对准入而被选择偏置。每条不同cluster40，配置仅允许<=20次诊断更新。192条扩采完成后可用来评估吞吐、组内差异和奖励稳定性，仍不充当干净测试集。

正式方案建议先2,000–5,000条不同cluster40序列，按来源/长度分层，一条/簇均匀取样；使用独立验证、测试家族并做双向覆盖同源检查。先在共同DPO可用子集比较算法，再另报告GRPO全量训练，避免混淆样本准入。数据需绑定结构mask、序列、参考坐标、编码器和来源哈希。

新基座记录已有CAMEO/CASP同家族、完全重复条目和配方选样曝光，因此三套旧benchmark仅作固定协议回归。真正泛化测试需从完整基座训练来源排除家族并封存；来源清单不完整时必须标为unknown exposure，不能借当前微调去重宣称无泄漏。

## 首轮实验

| 组 | 目标 | 唯一主要变化 |
|---|---|---|
| B0 | 冻结u098000 | 起始greedy/固定候选预算基线 |
| D0 | 新模型最佳 vs 最差DPO | 使用相同训练序列、离线16候选 |
| D1 | 原生GT token vs 相同最差候选DPO | 仅在匹配可用子集比较 |
| G0 | 在线GRPO，真实训练TM奖励 | 16在线候选全部参与，不只保留极值 |
| G1 | G0 + 0.01×原生token平均NLL | 独立监督anchor，非组内伪样本 |

优先B0/G0闭环→G1→与新基座D0/D1比较；不首先扫大量KL或奖励权重。辅助NLL系数0.01是起点，需记录两个loss的梯度尺度，不能声称普适最优。G1 eligibility为原生编码回环TM>=0.9且几何通过，与采样worst差无关。

固定参数：G=16，温度0.5，FP32，Euler50/tau0/seed0，LoRA r8/alpha16，lr1e-6，token ratio clip0.2，KL beta0.02，梯度裁剪1.0。DPO beta0.1与GRPO beta_KL不是可互换量。初版单GPU一条序列/更新，microbatch4候选、累计16候选；不冒充DPO batch128。将来扩展8序列/更新需要多组累积/DDP实现及归一化验收，目前没有实现。

奖励R=TM(pred,train_GT)，固定对应、完整参考长度归一化。首轮不使用未验证学习评分器，不把AFDB伪结构混称实验GT。优势 `(R-组均值)/max(组标准差,0.01)`；std<1e-6整组跳过，并报告跳过率。std floor避免微小TM波动被放大，属于相对标准GRPO的显式改动。不要减去同序列GT回环TM作为“新信号”：组内常数在中心化后会消失。几何指标先作诊断，加入惩罚需独立消融。

每个候选token loss先按长度取均值，再对16候选平均；避免跨序列长蛋白自动占更大权重。参考KL使用k3采样代理，不称精确词表KL。每组只更新一次，然后丢弃该组并重新采样；本轮不支持陈旧轨迹、多轮重用或异步SGLang权重。

## 工程验收与效率

已通过8个CPU测试：reward平移不变性、微小std抑制、零方差、非有限奖励拒绝、GRPO梯度方向、独立native NLL梯度、GT单序列约束、真实old概率分母。语法编译、训练模块导入与两配置split检查通过。另以真实PDB:3q91:A的16个已保存候选坐标走新CPU奖励接口重算TM，最大绝对差0.0（`CPU_REWARD_CHECK.json`）；此检查替代了GPU decoder，不能声称在线端到端通过。GPU前后向、解码、reward接入和断点逐位恢复仍未实测。数据检查不等于训练成功。

必须继续核查recurrent rollout/chunk replay差异：u098000试采FP32仍有约0.04–0.08最大logp误差。现有0.15/0.025容差只作为工程初筛；统计初始ratio偏离1、clip fraction、误差与优势相关性，判断是否收紧/修复。禁止通过替换old logp或随意放宽阈值掩盖偏差。候选非有限、参考缺失、哈希变更直接停止，不能静默删低质量候选来改变组分布。

同一蛋白16候选天然等长，先测真实训练microbatch 2/4/8/16及解码按残基预算分批；保留有效组不变。冻结序列特征需重新按u098000投影器构建，一次缓存后复用；不能复用u076000缓存。先测rollout/reward/replay/backward各段耗时，再决定是否迁移SGLang。静态旧权重parity不能替代在线adapter发布、版本校验及训练概率一致性验收。Pro/H100分属独立NAS；本分支配置仅绑定H100，不自动部署到Pro。

## 预算与验收

先10个诊断更新和恢复测试，再192条工程规模；尚无实测在线更新耗时，不给出整夜可完成的虚假估计。总成本必须报告GPU小时、训练序列数、在线候选数、更新数。在线GRPO每步重采16候选，不能与已离线生成完数据的DPO仅比训练秒数。

验证固定greedy和相同候选数/选样规则，报告TM、lDDT、bb-lDDT、GDT-TS、RMSD、碰撞和肽链异常、分长度/来源/cluster的配对差值与置信区间。奖励均值上升不等于验证改善，best-of-16不等于greedy收益。早期先看100/500更新的趋势；验证持续退化、非有限梯度、异常clip/KL或奖励崩塌先诊断，不继续盲目扩预算。正式优胜配置还需独立seed复验。

参考：[DeepSeekMath / GRPO](https://arxiv.org/abs/2402.03300)、[TRL GRPO文档](https://huggingface.co/docs/trl/grpo_trainer)。库默认参数仅作方法参考，本实现的std floor、GT辅助损失和蛋白长度归一化均需单独验证。


## 2026-11-03：node-16 一小时框架优化

用户授权node-16，实测8卡空闲。先使用1卡做串行可比试验，不因卡多而并发污染耗时。节点输入由资源执行器核对H100域路径和SHA，初始run `grpo-native-smoke-1793696151`：重建u098000的10条特征、执行3步真实G16/GT-TM更新。首次进入FLA/Triton/Inductor编译，冷启动不能与稳态耗时混算。

工程预算从 `optimization/budget.json` 的started开始计3600秒。后台启动器 `grpo-native-opt-node16-20261103.service` 等待初始smoke成功后提交独立GPU托管任务；任何失败不自动放宽parity阈值。后续脚本 `profile_microbatch.py` 在3个代表长度上固定同一rollout、奖励、模型权重，用lr0仅测更新梯度和耗时；比较microbatch4/1/2/8/16，每项3次，舍首次预热。相对基线梯度L2<=0.01且cos>=0.9999方可参与速度选择，并要求三个长度均通过。此为显式工程容差，不是逐位数学等价保证。

随后执行连续6步对比3步断点恢复至6步，要求adapter、optimizer、采样及CPU/CUDA RNG、cursor完全一致；再跑baseline20/optimized20/G1辅助监督20步，分别报告rollout/reward/parity/update耗时、clip/KL和显存。只有完整端到端确实更快才写推荐优化配置。试验受一小时总预算约束，不为凑时长空转；不足时保存BLOCKED/预算原因与已完成结果。GPU任务由资源执行器每分钟检查，最终REPORT.json在H100实验目录optimization内。此次仍只覆盖10条诊断序列，不作为泛化收益结论。

### 实际终态核对（2026-11-03 13:32 UTC）

`optimization/baseline-smoke/result.json`记录3次真实奖励更新完成、`debug_reward=false`，墙钟221.66秒；`optimization/continuous6/result.json`记录连续6次更新完成、墙钟55.11秒。这只是训练闭环，两个回执均明确`scientific_quality_validated=false`。三条长度95/212/331残基的固定rollout探针在microbatch1/2/4/8/16均通过预设梯度容差；较大batch热更新通常更快，峰值显存增加，原始逐项结果见`optimization/same-rollout-profile.log`，不将其称为全训练吞吐。

断点恢复臂`resumed6`因`ValueError: resume configuration/input/code/reward identity differs`在训练前拒绝；`optimization/REPORT.json`于对应attempt写`BLOCKED`，后续20步和G1对照没有运行。下一步逐项比较连续/恢复配置、输入清单及代码/奖励SHA，找到真实不一致源后重跑6步逐位恢复；不能删除身份校验绕过。原一小时预算尚余时间不等于已完成该试验。
