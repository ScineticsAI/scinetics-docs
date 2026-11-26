# 20万序列候选的 ranking 与两节点 DPO

2026-11-02 用户授权在已完成候选上生成偏好排序，并在两个节点做数据并行DPO。当前已启动独立ranking准备任务；Pro5000-2/3各4卡的8-rank NCCL求和测试通过。模型训练尚未开始，必须等待逐候选完整性校验、隔离筛查、特征缓存和实际DPO断点恢复测试。Pro5000-4保持释放、不参与本实验。

## 数据与审计

输入为百万候选项目20万完成序列的冻结train快照，不改写原候选。旧finalize报错的抽查原因是50步候选的实际配置key与旧200步全局配置key不同；抽查文件SHA正确，实际配置key也匹配。这不能替代全量审计。本轮按done与config-staged50.json核对实际配置，检查每个消费块的SHA、done/file回执一致性、token范围/形状、概率有限性及原parity门槛、坐标有限性、骨架mask、TM回执与参考结构SHA；不符合的条目拒绝并保留原因，不修写来源数据掩盖错误。

50步/200步候选保留各自来源配置，所有配对均在同一序列内部，不跨蛋白比较TM。AFDB标签表示对预测参考的结构一致性，PDB标签表示对实验结构的准确性，两来源分别汇报。当前评分沿用参考TM、CA-lDDT、CA碰撞比例与肽键距离异常，不将这些几何指标称为完整化学合理性校验。

固定160条验证序列（PDB/AFDB各80）及三个benchmark；延续MMseqs identity≥30%、max(qcov,tcov)≥80%、E≤0.001加精确序列/验证group排除。该操作性筛查不证明基座预训练无暴露。每个映射AFDB l2 family最多选一条代表序列；PDB无映射者单列。基于规则后可用数量决定实际训练分母，不为凑规模降低门槛。

## Ranking对照

| 方案 | 规则 | 用途 |
|---|---|---|
| A | 参考TM差≥0.05；每序列最多4对、候选不复用 | 主训练基线 |
| B | 几何通过候选之间按TM排序 | 离线诊断 |
| C | 0.7TM＋0.3CA-lDDT | 离线诊断 |
| D | TM差≥0.05；胜者几何通过；CA-lDDT回退≤0.01；CA碰撞比例增加≤0.01；肽键异常比例增加≤0.005 | 主训练新方案 |

D是带容差的多指标保护规则，不是严格Pareto支配，也不是已证明优于A。A/D使用共同序列、每序列相同对数；B/C只输出离线诊断配对，不强行让它们决定A/D可用序列。保持训练算法不变，以隔离ranking影响。大间隔对优先、候选不复用；不把同序列120个相关组合都当作独立数据。

研究背景：[Multi-Objective Preference Optimization](https://arxiv.org/abs/2505.10892)讨论多目标偏好优化，[Geometric-Averaged Preference Optimization](https://proceedings.neurips.cc/paper_files/paper/2024/file/688c7a82e31653e7c256c6c29fd3b438-Paper-Conference.pdf)讨论软偏好标签；这些工作提供避免粗糙二元标签/指标冲突的动机，但不构成上述蛋白排序阈值有效性的证据。本轮不同时修改loss为软标签或加权DPO，避免多个因素混杂。

## 训练与评测

A、D各自从同一u076000基座初始化全新LoRA，冻结reference，不接续第三轮权重。先后运行于Pro5000-2/3各4张实际空闲GPU，world_size=8，属于同一实验跨两个节点数据并行，不是两个节点各跑一个独立模型。global batch32、lr1e-5、beta0.1、LoRA rank8/alpha16、FP32、seed17，主预算每组1epoch。训练样本按同一seed shuffle，显式记录每组实际pair数量与更新数。

已通过8-rank NCCL集合通信测试及ranking边界/DPO梯度方向CPU检查；尚未通过的实际DPO smoke不冒称完成。后台顺序：ranking/audit → 两节点分别构建一半冻结特征（可安全复用旧缓存，不修改旧目录）→ 两节点8卡更新1步 → 完整optimizer断点恢复至第2步 → A训练 → D训练 → 全量验证 → BASE/A/D三个benchmark。任何科学错误或任务失败进入BLOCKED，保留回执；不自动放宽门槛。

训练每2000步评固定32条验证子集，最终160条。最终三benchmark使用greedy、FP32、Euler50/tau0/seed0，与原协议一致，报告TM/GDT-TS/lDDT/bb-lDDT/RMSD。benchmark不用于挑选本轮超参数。最终逐序列配对比较A/D、分别报告PDB/AFDB验证与三个benchmark，不以training preference accuracy替代结构收益。

## 运行位置

- 代码：`/nas/nas8/users/wzc/code/adt-dpo-family-20261102/`
- 原始产物：Pro NAS `/nas/nas8/users/wzc/experiments/adt-dpo-family-20261102/`
- 控制状态：H100同路径 `pipeline-state.json`；两存储域路径相同但不是同一文件系统。
- CPU ranking run：`adtdpofamily-rank-20261102`（Pro5000-2）。
- 后台编排：`adt-dpo-family-20261102.service`。
- 评测：Pro NAS `/nas/nas8/users/wzc/experiments/adt-dpo-family-benchmark-20261102/`。

后续用DATA_READY、TRAIN_READY、SMOKE_COMPLETE与最终benchmark回执更新实际分母、耗时和结论；当前尚无新DPO结构收益结果。

## 2026-11-02 09:30 UTC：ranking缺失跨池输入修复

首attempt已完成200000序列对469条保护序列（309 benchmark＋160验证）的MMseqs及精确/group隔离，共排除270条，剩余199730条。随后加载family-map失败：映射文件此前只存在H100 NAS，Pro同名路径并不存在；这属于输入部署遗漏，不是候选质量拒绝。尚未产出偏好对或开始模型训练。

已将family-map及回填回执同步到Pro域，两侧实际SHA256均为`e87214000ef781849a82b9729448b5419e7c672dd028d4a7195c53d23889c547`，并将映射纳入新任务launch输入hash绑定。首失败保留，新attempt `adtdpofamily-rank-20261102-retry02`已确认RUNNING；编排恢复RANKING_AND_AUDIT并等待新attempt，不跳过原科学校验。冻结快照和排序规则未改变；199730是筛查后的待校验序列数，不是最终有效偏好序列数。

## 2026-11-02：ranking和特征完成，等待两节点资源

DATA_READY确认最终共同训练集183448条（PDB1233、AFDB182215），映射AFDB覆盖182215个l2 family；A/D各580775对，18150更新/epoch。两种ranking的对应候选选择有139594对不同。B/C的配对数量分别566771/549393，不与A/D混称等规模；初始回执中B/C通过全表zip得到的disagreement会受每序列pair数不同导致的错位影响，不作为可靠排序差异结论。45条候选完整性拒绝保留，另去除530条重复family和无共同配对的序列。两分片特征缓存均完成，共183608条（训练＋160验证）。

13:00 UTC尚无正式训练更新：两节点启动要求的GPU不足，同时原25GiB保留＋5GiB输出预算大于NAS剩余21.53GiB。只读核实Pro5000-2由lsz/yjx占用；Pro5000-3随后释放空卡。没有停止其他用户任务，也没有使用Pro5000-4。

依据已完成特征无需再生成、单个optimizer检查点23.19MiB、adapter检查点7.73MiB、历史完整四模型benchmark约281MiB、三组第三轮训练检查点共353MiB，将后续任务预算改为新增2GiB、保留10GiB。保留运行时磁盘不足停止条件，不删除原数据。两节点编排持续等待资源；额外独立单卡smoke已启动于Pro5000-3（adtdpofamily-local-smoke-1793625004），用于提前验证真实DPO更新，不替代必须通过的两节点8卡smoke/恢复，也不算A/D正式训练。

单卡smoke随后以exit0完成真实2步：初始loss0.693147、reference logit0；第二步loss0.637874，梯度范数分别11.31/10.25且有限。只证明更新路径可运行，不代表结构质量提升；仍需两节点8卡恢复验收。最新资源计划只剩GPU不足，磁盘预算阻塞已解除。


## 2026-11-02 13:27 UTC：单节点大有效 batch 试验

用户要求先在Pro5000-3启动大bs训练。暂停原两节点编排服务，避免其重复提交A；原配置和数据保持不变。独立配置`config-A-bs128.json`、输出`runs/A-bs128/`，run为`adtdpofamily-A-bs128-1793626019`。资源执行器已分配Pro5000-3物理GPU1–4，启动状态RUNNING，尚待首条更新指标核验。

本次是协议修订：global batch由32改为128对；实际每卡microbatch为1对（2个结构），梯度累积32次，world size4。配置中原来继承的microbatch=4不被训练循环使用，本次显式改记为1。不是一次并行128对，也没有证明吞吐提升。lr仍为1e-5、beta0.1、其余LoRA和数值设置不变；580775对训练1epoch为4538次更新，每25步保存、每500步投递验证任务。大batch结果不与batch32混称同一协议；未来D排序对照需匹配batch和样本曝光量。当前只启动A-bs128，不宣称两节点恢复测试已通过，也没有自动恢复原A/D编排。

13:28 UTC已核实完成第2次真实更新：loss=0.692762，preference accuracy=0.546875，grad norm=2.4961（有限），该步8.83秒，rank0峰值显存3613MiB。仅为启动健康性证据，不代表验证TM收益；尚无大batch验证结果。


## 2026-11-02 13:48 UTC：beta消融已启动

用户重新授权Pro5000-2/4的4–7号卡及Pro5000-3全卡。保留Pro3 GPU0原SGLang服务；实际分配12卡训练、3卡验证。beta=0.05位于Pro2 GPU4–7（run `adtdpofamily-A-beta005-bs128-1793627219`）；beta=0.2位于Pro4 GPU4–7（run `adtdpofamily-A-beta020-bs128-1793627230`）；原beta=0.1在Pro3 GPU1–4继续。三组global batch128、lr1e-5、seed17、相同全量pairs-A及初始权重，独立初始化，固定4卡拓扑；唯一科学处理变量为beta。新增三名验证worker占Pro3 GPU5/6/7，共享文件锁队列，避免重复评分，全部三组完成且无待评任务后退出。资源执行器托管，每分钟健康检查，不承诺自动重启科学错误。

已实测beta0.1到133步、0.05到4步、0.2到1步，梯度均有限；这些不同进度的loss不得直接比较。按同step/样本曝光量对齐验证结果，当前仍无beta优劣结论。三组先配置1epoch，每500步32条验证、最终160条；初步比较可使用1000步（约0.22epoch）公共检查点。beta选择使用验证集，不使用benchmark调参。

数据维持全量183448条序列、580775对，保留182215个AFDB l2 family的一条代表序列，沿用benchmark同源排除。重新扫描偏好表：21499条各1对、27877条各2对、32766条各3对、101306条各4对。当前是偏好对均匀打乱，非严格family等权；AFDB远多于PDB，结果必须分来源报告。为隔离beta不在消融期间改变采样分布，也不因缩小子集损失family覆盖。l2 family是现有聚类定义，不等同于Pfam。独立family均匀采样应作为后续数据消融。


## 2026-11-03：最终权重独立benchmark评测

用户授权Pro5000-2前四卡。新增独立benchmark入口`benchmark_beta_prepare.py`、`benchmark_beta_eval.py`，固定BASE及三个beta最终4538步adapter，各一GPU跑完整309条。CAMEO22=183、CASP14=70、CASP15=56；长度31–1424。实际读取全部参考结构无权限错误，与本轮训练无完全相同序列；同源排除沿用已有MMseqs审计，不能据此排除基座预训练曝光。309条冻结特征通过逐条SHA、序列、shape和identity核验，OpenStructure 2.9.3可执行。

解码统一FP32 greedy、Euler50/tau0/seed0，不截断长序列，不按benchmark挑检查点。Pro2 GPU0=BASE、GPU1=beta0.05、GPU2=beta0.1、GPU3=beta0.2。输出在Pro NAS `/nas/nas8/users/wzc/experiments/adt-dpo-family-benchmark-20261102/`；每组生成全部结构后自动运行三个集合的OpenStructure评分，记录TM/GDT-TS/lDDT/bb-lDDT/RMSD，仅在全部目标TM完整且无失败时写成功完成状态。每组资源执行器托管上限24小时、每分钟检查进程，run回执在原实验目录的`adtdpofamily-bench-*.launch.json`。当前为已提交/启动阶段，尚无benchmark得分；不把验证160条替代benchmark。


### 追加Pro5000-4空闲卡协作生成

用户追加授权Pro4前四卡，实测GPU0/1已有进程，仅使用空闲GPU2/3。旧Pro2四组benchmark任务经资源执行器停止并确认USER_STOP，保留已完成PDB。新入口`benchmark_beta_coop.py`在每目标生成期间持有共享文件锁，拿锁后重新检查最终PDB存在性，写临时文件后原子替换；主worker顺序从长到短、辅助worker从短到长，不重复已完成目标。两辅助worker分别处理BASE→beta0.05、beta0.1→beta0.2。主worker遍历并核实全部目标后独占执行其模型的评分，辅助worker只生成不评分。原四组权重、目标和解码设置不变，记录新增run lineage与独立worker进度；Pro2四卡重新提交，Pro4两卡追加提交。实际是否RUNNING以资源回执为准，不能把提交当作结果完成。


## 2026-11-03：每序列一对极值偏好消融

用户要求测试16候选中TM最好/最差一对，并优化效率。冻结原183448条序列及family覆盖，直接取原A表中各序列第一对：原`make_pairs`枚举16候选全部有向差值，以差值降序、索引升序确定性排序，第一对即最高/最低TM；仍继承gap>=0.05、候选完整性和同源排除。新数据`pairs-extrema1.jsonl`含183448对，SHA256=`958c85422a12f575093f6b73bbaed32260e9042c706044be351da1e49f536c02`。每条序列等权，AFDB每l2 family一条；PDB不声称family等权。

固定beta0.1、lr1e-5、batch128、seed17、LoRA r8/alpha16、FP32、原u076000初始化；只训练1epoch即1434更新，与原多对4538更新比较属于相同序列遍历次数/不同优化预算，不能孤立归因于配对方式。不是基于已看benchmark重新挑beta，使用原中心设置；本轮是后续探索性实验，重复使用已观察benchmark不能称全新确认集。

效率优化：关闭模型梯度检查点，保留原logp/head计算和精度。单卡8对最短/最长样本、3次更新的开关对照已通过：adapter最大绝对差0.0，loss及梯度范数一致；稳态两步平均耗时约2.538秒→1.923秒，减少24.2%；峰值显存3637MiB→10549MiB。证据`extrema-pilot-result.json`，非全训练速度保证。没有采用先离线缓存参考概率，因为单epoch预计算仍要付相同前向成本；此轮不改变DPO公式或做额外近似。

正式run `adtdpo-extrema1-train-1793675264`已提交Pro2 GPU0–3，输出`runs/A-extrema1/`。后台服务`adt-dpo-extrema1-20261103.service`依次训练→单卡固定验证→三个benchmark，失败进入BLOCKED而非静默跳过；训练完成释放四卡，再申请一张空闲授权卡评测。验证每250步保存任务（训练后统一消费），最终160条；benchmark输出新目录`adt-dpo-extrema-benchmark-20261103`，固定最终权重、greedy/Euler50，不覆盖前一轮结果。训练预估2.5–3小时（四卡实际速度待核验），另加评测；尚无本轮质量结论。

### 2026-11-03：提高物理 microbatch 的试验与决定

问题是能否利用空余显存缩短当前 A-extrema1 的训练时间。当前 `global_batch=128` 由4个rank各累计32条、每次同卡只处理1条序列对实现；单纯调大 global batch 只会增加梯度累积、减少optimizer更新数，不会使同卡前向更并行，因而不能作为等价加速。正式训练第113/1434步仍健康，最近四步6.19–6.75秒/步，rank显存峰值10,556.65 MiB（PyTorch allocated），Pro2 GPU0–3的设备占用约14–15 GiB。来源：Pro NAS `runs/A-extrema1/metrics.jsonl`、Pro2 `nvidia-smi`，观察于本节记录时。

已在Pro3一张空闲GPU上隔离测试同卡2、4、8条序列对的批量 `logp`，不触碰正式训练。4条试验中，按原单条计算与新批量计算的稳态前向+反向耗时分别为：长度206残基0.646/0.492秒（批量快约24%）；512残基1.341/1.327秒（几乎无收益）；长度129/206/311/404混批0.783/1.008秒（批量慢约29%）。对应批量峰值显存约14.95/33.14/26.55 GiB。新形状首次调用约12–13秒，重复调用回落；本次没有测定整个变长数据集上的摊销成本。8条中位长度批量在约71 GiB设备占用时CUDA OOM，试验进程已退出。数值核对：4条试验的DPO loss相同、adapter梯度最大相对差约0.08%–0.17%，属于浮点计算顺序差异，不能宣称逐位等价。证据在Pro3资源运行日志 `~/.local/state/cluster-resource-executor/runs/adtdpo-batched-logp-v3-20261103/task.log` 与 `adtdpo-batched-logp-v4-20261103/task.log`；试验代码为 `batched_logp_probe_v3.py`、`batched_logp_probe_v4.py`，未并入正式 `train.py`。

决定：本轮A-extrema1不重启、不调整global batch或物理microbatch。收益只在等长中等序列的局部试验出现，长序列无收益，混长批次倒退，8条触发OOM；现有数据不足以保证全量183,448条上的净加速，切换还会引入梯度数值和训练轨迹差异。若后续单独开发长度分桶批量训练，需固定global batch=128和原样本/更新计划，再用完整长度分布的吞吐与验证指标判断是否采用。

### 2026-11-03：社区 DPO 训练加速方案调查

本节是调查和下一轮筛选顺序，不把其他模型/硬件的速度数字当作本项目实测。当前正式 A-extrema1 的 `global_batch=128`、4卡、FP32、确定性计算、逐条序列对前向和32次/rank累积保持不动；2026-11-03 03:25 UTC 查到第166/1434步仍正常、最近单步6.74秒。项目用Qwen3.5-0.8B文本骨干、8192结构词受限头及自写DPO循环，不能把通用TRL开关直接视为可用实现。

| 优先级 | 社区方法与本地匹配 | 下一步验证边界 |
|---|---|---|
| 1 | Qwen3.5的3:1 Gated DeltaNet/全注意力混合架构需要`fla`和`causal_conv1d`快路径；[Transformers文档](https://huggingface.co/docs/transformers/model_doc/qwen3_5)说明缺失时回退到更慢的PyTorch实现。[NeMo RL文档](https://github.com/NVIDIA-NeMo/RL/blob/main/docs/guides/models/qwen/qwen3-5.md)在自己的AutoModel路径观察到约2倍速度差，**不是本项目预期收益**。本地Pro3环境`fla==0.4.1`可用、`causal_conv1d`缺失，`is_fast_path_available=False`；先在隔离环境补齐依赖，核验FP32/确定性条件下前向、梯度和完整更新，再测相同128对的速度。 | 不能对正在训练的A方案热切换依赖或宣称结果等价。 |
| 2 | [PyTorch调优指南](https://docs.pytorch.org/tutorials/recipes/recipes/tuning_guide.html)强调避免热路径GPU→CPU同步。本地`policy.logp`每条chosen/rejected调用两次，每次以GPU张量布尔值检查token范围；`train.py`又对每条loss执行GPU布尔判定，至少3次主机同步/对。可把token范围核查移到离线数据验收，把finite检查合并到每更新一次，同时维持异常终止语义。输出头`score`还独立使用activation checkpoint，虽已关闭**骨干**的gradient checkpoint；可单独比较去掉此重算的速度及显存。 | 用profile区分CPU空隙与真实GPU算力瓶颈，固定样本和更新数做20–50步A/B。 |
| 3 | [TRL DPOTrainer](https://huggingface.co/docs/trl/dpo_trainer)与[AllenAI Open Instruct](https://allenai.github.io/open-instruct/algorithms/dpo/)均缓存冻结reference log-prob。当前reference每对重算一次；只缓存`ref_chosen−ref_rejected`的FP32标量，183448对裸值约0.70 MiB，但缓存键还需绑定候选、参考权重、tokenizer、数值配置和代码身份。 | 单epoch在同样GPU上预计算不省总前向；跨beta/多epoch复用或用额外空闲GPU异步预算才可能缩短墙钟时间，必须核对缓存与在线值一致。 |
| 4 | 长度分桶+同卡物理microbatch可减少短序列的启动开销；本轮已测4条等长206残基局部快约24%，混长反慢约29%。[Transformers padding-free说明](https://huggingface.co/docs/transformers/padding_free)要求Qwen3.5的GDN和卷积在打包时显式传入边界`seq_idx`；[TRL当前文档](https://huggingface.co/docs/trl/dpo_trainer)还说明其DPO `padding_free=True`暂时回退到标准padding。 | 先做同一更新内部长度分组，不跨原global batch换样本；完整packing需要GDN、卷积和注意力都验证样本边界，无隔离证明前不能使用。 |
| 5 | [DPO prefix sharing论文](https://arxiv.org/abs/2410.20305)在普通Transformer偏好任务报告1.1–1.5×吞吐，利用chosen/rejected共享prompt。本项目prompt约为序列长度加常数，值得研究；但Qwen3.5的GDN递归状态与卷积也需要分叉，单改FlexAttention掩码不足以保证两个答案互不污染。 | 作为独立研究分支，先做log-prob/梯度等价测试，再计时；不直接移植论文代码。 |
| 6 | [TRL加速指南](https://huggingface.co/docs/trl/speeding_up_training)建议BF16、优化注意力和Liger；[Liger官方项目](https://github.com/linkedin/Liger-Kernel)已列Qwen3.5支持。但本项目已经把完整词表缩至8192并分块计算，Liger的全词表CE节省不能照搬。BF16/TF32会改变FP32数值基准；ZeRO/offload在当前LoRA与14–15 GiB设备占用下主要解决不存在的显存压力。`no_sync()`已正确用于前31次累积。 | 这些作为低优先级独立数值实验；`torch.compile`还需控制变长输入触发的重编译，不能只看单形状热身结果。 |

综合决定：下一次性能实验先隔离验证缺失的GDN快路径，再测热路径同步与输出头重算；reference缓存用于多臂/多epoch复用。比较统一以同一128对、完整前反向及optimizer更新的秒/步和配对数/秒为主，并核验loss、梯度、训练曲线与冻结验证集。社区报告只用于排序候选，不替代本地收益与结构质量验证。

## 2026-11-03 06:47 UTC：偏好对策略与实际训练状态核对

Pro NAS 的 `DATA_READY.json` 已生成四种偏好表：A参考TM 580,775对，B几何通过候选内按TM排序566,771对，C按0.7TM＋0.3CA-lDDT排序549,393对，D参考TM优先且保护局部准确性/几何的580,775对。A/D共用183,448条序列及每序列配对数，但并非同一批chosen/rejected：逐位置139,594对不同。只取各序列第一对时，A/D各183,448对，其中21,765条序列的第一对不同。B/C为离线诊断表，尚无对应模型训练。

已完成的训练全是A来源：`A-bs128`、`A-beta005-bs128`、`A-beta020-bs128`各使用全量580,775对、1 epoch、4,538更新，均有`TRAINING_COMPLETE.json`及三benchmark完整评分。另一组`A-extrema1`从A中每序列选最大TM差一对，共183,448对，已在独立续跑`adtdpo-extrema1-resume-20261103-a`中完成1 epoch、1,434更新，训练回执和最终adapter均存在；它不是D排序训练。D尚无训练目录或checkpoint，故目前不能回答多指标保护排序是否优于纯TM排序。

旧`adt-dpo-extrema1-20261103.service`仍显示运行并持有原run `adtdpo-extrema1-train-1793675264`；原run实际以`OUTPUT_RESERVE`/exit1结束，而控制器`wait()`未把`OUTPUT_RESERVE`列为终态，因而卡在`TRAINING`，没有触发后处理。独立续跑已完整结束，但控制器没有感知这一run lineage；`A-extrema1`的160条结构验证和三个benchmark尚无完成回执。核对时Pro NAS约剩9GiB，旧任务要求的10GiB预留＋2GiB预计输出不满足。需要以实际续跑的完成checkpoint和新的输出预算显式恢复评测，不能把原控制器的`active`误报为正在训练。

当前明确的下一项排序实验是固定模型、训练预算和序列：比较A与D的每序列第一对（各183,448对，差异序列21,765条），再决定是否投入全量580,775对/臂。这个比较尚未启动；昨天算法消融使用的是A极值对子集，不是A/D排序实验。

## 2026-11-03：A-extrema1 极值配对版完整 benchmark

使用已完成的 `A-extrema1/step-001434.pt`（SHA256 `2d383e054003e4f71d18f3da2d78919da9cc956f24ca651a440e2927018df821`），冻结 FP32 greedy、Euler50、tau=0、seed=0；与既有 BASE 和多配对 `A-bs128` 使用相同的 309 条目标和 OpenStructure `bench_af.py`。CAMEO22=183、CASP14=70、CASP15=56，精确训练序列重叠数为0，参考结构均可读。Pro NAS 结果为 `/nas/nas8/users/wzc/experiments/adt-dpo-extrema-benchmark-20261103/A-extrema1/`；`FINISHED.json` 的 `all_scored=true`，三个集合的 TM 均满额且无失败。结构生成由主任务及两个不相交分段辅助任务完成，主任务统一执行官方评分；全部资源任务均 `COMPLETE/exit0`。

完成独立评测后，已停止此前卡在旧失败 run `OUTPUT_RESERVE` 的 transient `adt-dpo-extrema1-20261103.service`，避免其继续显示虚假的 `TRAINING`；本次完成的 checkpoint、验证和 benchmark 回执均保留。

| 数据集 | n | BASE TM | 多配对 A TM | 极值版 TM | 极值版−BASE，逐目标 bootstrap 95% CI | 极值版−多配对 A，95% CI |
|---|---:|---:|---:|---:|---:|---:|
| CAMEO22 | 183 | 0.7899 | 0.8001 | 0.8019 | +0.0120 [0.0056, 0.0194] | +0.0018 [-0.0014, 0.0050] |
| CASP14 | 70 | 0.5665 | 0.5939 | 0.6001 | +0.0336 [0.0190, 0.0497] | +0.0063 [-0.0017, 0.0138] |
| CASP15 | 56 | 0.5921 | 0.6157 | 0.6203 | +0.0282 [0.0165, 0.0416] | +0.0046 [-0.0018, 0.0113] |

相对 BASE 的其他平均差值（顺序 CAMEO22 / CASP14 / CASP15）：GDT-TS `+0.0164 / +0.0361 / +0.0222`，lDDT `+0.0065 / +0.0207 / +0.0130`，bb-lDDT `+0.0130 / +0.0353 / +0.0191`，RMSD `-0.435 / -1.319 / -0.138 Å`。其中 CAMEO22/CASP15 的 lDDT、CASP15 的 RMSD 逐目标 bootstrap 区间跨0，不能称为稳健改善。完整均值和逐目标结果见各数据集的 `scores-no-exact-overlap.json`。

逐目标 bootstrap 分析已保存为同一结果目录下的 `paired-vs-BASE.json` 与 `paired-vs-A-bs128.json`；验证集的对应分析为 `validation-paired-vs-BASE.json` 与 `validation-paired-vs-A-bs128.json`。使用固定随机种子20261103、10000次按目标重采样；区间未校正多重比较，也未把同源目标相关性显式建模。

固定160条验证集（PDB、AFDB各80）：极值版 PDB TM=0.7918，较 BASE +0.0085（95% CI [-0.0069, 0.0227]），较多配对 A -0.0089（[-0.0160, -0.0023]）；AFDB TM=0.7928，较 BASE +0.0340（[0.0228, 0.0457]），较多配对 A -0.0030（[-0.0095, 0.0032]）。验证结果在 Pro NAS `/nas/nas8/users/wzc/experiments/adt-dpo-family-20261102/eval-results/A-extrema1-001434.json`。中途每250步的32条子集仅供曲线诊断，不替代160条终点验证。

结论限定：极值版相对 BASE 在三套 benchmark 的 TM 都提高；相对多配对 A 的 TM 点估计虽略高，但三个配对区间均跨0。极值版每序列取一对、共183448对/1434次更新；多配对 A 为580775对/4538次更新，因此此次不是控制更新预算的配对策略消融，不能将差异归因于“极值排序更好”。本轮是在既有 benchmark 已被观察之后开展的探索性实验，也不是全新封存集上的确认结果；D 多指标保护排序仍未训练。
