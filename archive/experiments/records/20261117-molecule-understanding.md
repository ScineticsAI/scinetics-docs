# 仅ADT与SELFIES＋ADT：两小时分子理解对照

状态：**两小时窗口已结束，仅收尾，不续跑或重试。** 授权窗口为2026-11-17 **10:56:58–12:56:58 UTC**。本轮49个预排任务，实际启动42个：35个完整训练与评分、7个截止未完成；另7个未启动。42个已启动任务的逐job监督原件均确认自有进程残留为空。主比较为共同SELFIES下的joint ADT与MolStructTok，3 epoch七种子：MAE **0.631690±0.006162 vs 0.638194±0.011545 Debye**，相对降低**1.02%**，配对95%区间跨零，**未证明达到预设明确收益**。这仍是QM9 μ验证集探索。

## 最终结果与验收边界

最终[质量汇总](../../../scratch/desk/molecule-understanding-2h-20261117/summary.json)时间12:56:53 UTC；[控制器收尾](../../../scratch/desk/molecule-understanding-2h-20261117/finished.json)时间12:56:48 UTC。summary的`completed=41`包含**本轮35条及历史6条**（1 epoch joint/MolStructTok各3条），不能写成本轮41个完成；`state=PARTIAL`指预排实验矩阵不完整，不表示仍在运行。旧正文“尚无结果/全部运行中”仅适用于下方历史时点。

主比较双方均为种子17、42、123、202、314、515、777；每run3 epoch、1080更新、137,910样本曝光、完整valid16,325，均100%解析。七对配置逐项比较仅`arm`和独立`output`不同；共享SELFIES输入、9B初始化、训练器、LR、LoRA、优化器、曝光及评分设置。连续/离散接口容量不同，仍属系统比较，非隔离的编码器因果效果或BioMatrix原词表整套复现。

| Seed | joint ADT MAE | MolStructTok MAE | joint−MolStructTok |
|---|---:|---:|---:|
|17|0.635456|0.637983|−0.002527|
|42|0.636193|0.628074|+0.008119|
|123|0.639285|0.623462|+0.015823|
|202|0.634919|0.645406|−0.010487|
|314|0.625820|0.636386|−0.010565|
|515|0.623776|0.658788|−0.035012|
|777|0.626381|0.637262|−0.010881|

从summary内逐run数值独立重算：配对差均值−0.006504368 Debye、样本SD0.016291029、95% t区间 **[−0.021571056, +0.008562321]**，5/7种子方向有利。相对降低1.01918%，既未达到5%门槛，区间也未完全低于0。不能把“无明确收益”写成两方案等效，更不能只挑有利种子。该收尾核验重算的是已保存逐run MAE的跨seed统计；本地未镜回全部逐样本预测，不声称重新计算了每个run的原始MAE。

消融保留：3 epoch joint相对仅ADT七对降低37.89%，但这是语义有无的比较，不能替代MolStructTok基线；相对旧ADT输入路线三对反而高2.96%，区间跨零。原1 epoch历史三对ADT相对MolStructTok降低2.97%，不与3 epoch混作同预算结果。

5 epoch仅ADT完成6/7、joint完成5/7，完整配对仅种子17、42、123、202、314，共5对；joint−仅ADT均值−0.371693、95%区间[−0.439337,−0.304049]。不得用仅ADT六条均值与joint五条均值直接配对。seed515仅ADT完成而joint评分未完成；seed777双方训练未完成。**MolStructTok未排5 epoch，本轮没有5 epoch的主基线比较**。1 epoch本轮仅ADT四任务训练完成但评分不完整、其余7任务未启动；不能补零或引用历史joint伪造配对。

## 截止、失败与清理

七个失败任务的本地`*-latest.json`包含从H取回的`inclusive-watchdog.json`：全部`stop_reason=INCLUSIVE_DEADLINE`，实际TERM约12:56:26 UTC，绝对hard cap约12:56:56 UTC，早于用户截止。故分类为**预算截止造成执行不完整**，不是方法负结果。停止前的最后观察如下：

| 未完成任务 | 最后训练观察 | 完整评分 |
|---|---|---|
|adt_only-e5-s777|1723/1800更新，无训练COMPLETE|0/8 ranks|
|joint-e5-s777|1780/1800更新，无训练COMPLETE|0/8 ranks|
|joint-e5-s515|1800/1800，训练COMPLETE|0/8 ranks|
|adt_only-e1-s17、s42、s123、s202|各360/360，训练COMPLETE|各0/8 ranks|

这里0/8指没有完整rank结果，不代表一条预测也未生成；未完成部分不能产生全体MAE。原件示例：[5轮训练截止](../../../scratch/desk/molecule-understanding-2h-20261117/adt_only-e5-s777-latest.json)、[5轮评分截止](../../../scratch/desk/molecule-understanding-2h-20261117/joint-e5-s515-latest.json)、[1轮评分截止](../../../scratch/desk/molecule-understanding-2h-20261117/adt_only-e1-s17-latest.json)。其余逐job原件在[控制目录](../../../scratch/desk/molecule-understanding-2h-20261117)。

逐一核42份latest中的`remaining_owned_descendants=[]`，与finished的42个`clean=true`相符；35个完整任务各8rank评分完成。最后7个节点快照各`gpu_probe_rc=0`，各8卡显存/利用率为0。此证据支持**本轮自有作业清理及收尾时点节点快照**，不宣称全池实时all-clear。`*-receipt.json`是STARTING启动回执，不能用作清理证据；失败快照中stock `state=RUNNING`是被监督器结束前遗留状态，应结合终态watchdog读取。

## 资源与最终决定

[资源汇总](../../../scratch/desk/molecule-understanding-2h-20261117/resource-summary.json)的`completed_receipt_gpu_hours`命名容易误解：实际是全部42个终态任务的计费总和，包含失败，**106.435073 GPU小时**；其中35个完整任务98.689796、7个失败任务7.745277。相对112 GPU小时授权为95.03%，是计费/资源持有比例，**不是算力利用率**。

从七份`h0*-usage.jsonl`重新计算的逐GPU采样利用率：h02 47.33%、h03 48.10%、h04 47.79%、h05 46.95%、h06 44.46%、h07 47.81%、h08 45.62%；h05共2672个GPU样本，其余各2680。它们是自有任务期间采样均值，含训练/评分等阶段，不是全窗口加权利用率，也不是纯训练利用率；未观测时段未填值，不能据此宣称56卡满算。

本轮结论保留为**未通过MolStructTok主基线收益门槛**；窗口已结束，不补跑7失败或7未启动任务。后续若继续需新的明确授权。收尾任务见[两小时对照收尾](../maps/T42-dna-molecule-9b-execution/tickets/12-understanding-closeout/ticket.md)。下文保留协议修订及历史观察，避免把用户后来纠正的基线覆盖成事前协议。

## 问题与输入

在相同9B初始化、冻结ADT特征和训练暴露量下，加入SELFIES是否改善分子理解？本轮可直接使用的标签只有QM9偶极矩μ，因此结论限定于μ预测，不能外推全部分子理解。

- **仅ADT**：删除整个 `Molecule (SELFIES)` 文本字段，保留任务指令、Structure标记、原子特征槽和原答案。
- **联合**：SELFIES＋同一ADT特征，即[上一轮联合方案](20261117-molecule-semantic-3d.md)的实际输入。此前历史所谓“纯ADT”其实也有SELFIES，不能当作本轮无语义对照。
- 使用原有train45,970/valid16,325，不新建划分、不用test。原始512维ADT缓存只读复用。两臂目标token、原子、样本顺序与标签相同；输入长度有意不同。

## 固定协议

主分析3 epoch，次分析5 epoch；七个种子17、42、123、202、314、515、777，每个种子均从相同9B初始模型开始。另排1 epoch学习曲线；已有joint种子17/42/123的1 epoch结果直接引用，不重复计算。预排39个新任务，按3→5→1 epoch、种子、两臂相邻顺序动态领取；不根据结果改参数或优先级。

每任务单节点8H100，BF16 LoRA rank16/alpha32，LR1e-4、AdamW betas(.9,.95)、weight_decay .01、clip1、每卡batch16/global128。ADT投影同初始化且可训练，9B主体冻结，仅LoRA与投影更新。每epoch360更新、45,970样本，最后不足批次不补样。不是全参数CPT，不声称FP8。

主指标为完整valid的μ MAE（Debye），失败预测以既有训练均值回退并计入分母；同时报告解析成功率、NLL、训练步数。主分析使用完成配对的种子均值、标准差及配对95% t区间；若不足3个完整配对则只报告描述结果。相对仅ADT降低≥5%且配对差区间完全低于0才称有明确收益；所有失败、未完成与缺失配对列出。valid此前已参与探索，因此本轮仍是验证集探索，不能冒充独立测试确认。

## 执行和截止

[固定队列](../../../scratch/desk/molecule-understanding-2h-20261117/queue.json)、[配置](../../../scratch/desk/molecule-understanding-2h-20261117/configs)、[实现](../../../scratch/desk/molecule-understanding-2h-20261117/source/README.md)。资源由TRAIN现有H终端独立执行，不经DATA桥。实时probe后每节点只运行一个8卡任务，前任务确认清理后才取下一任务；未知占用不抢占。

每任务原有1800秒inclusive监督器保留，仅收紧为不晚于全局截止；TERM提前30秒、KILL提前4秒、reap提前2秒。无自动重跑；独立任务失败且清理确认后继续其他预排任务。逐20秒记录每卡利用率、显存与步数，区分训练、评分、编译与空闲，不用无效计算填卡。截止未完成任务保留为未完成，不能当完整比较。不得因准备耗时延长窗口。

执行路径：H共享盘 `/mnt/h100t-30t/users/wzc/molecule-understanding-2h-20261117/`。本地[控制目录](../../../scratch/desk/molecule-understanding-2h-20261117)记录PID、逐任务launch回执、清理与利用率。CPU输入转换和1/3/5 epoch暴露量回归通过，生产tokenizer单条转换78→55token且结构到答案后缀保持。所有七节点首次探测8卡均为空闲候选；实际分配仍以每次launch复查为准。

## 首批运行

控制PID **3902436**；[七份启动回执](../../../scratch/desk/molecule-understanding-2h-20261117/first-launches.json)。h02/h04/h06/h08为仅ADT种子17/42/123/202，h03/h05/h07为联合种子17/42/123；均3 epoch。后续按固定共享队列补位。

## 启动前结果未知时的协议补充

11:06 UTC，追加 **旧ADT输入路线** 三个3 epoch种子17/42/123：原 `adt.input_ids/labels` 与 `adt_rows` 注入位置保持，使用本轮相同训练器、优化设置和暴露量。原路线确实有SELFIES及结构块中的化学符号；这组比较用于直接回答相对旧方案的改变，不能称完全复现昨夜所有训练设置。不会用结果挑选这三个种子。

[修订队列](../../../scratch/desk/molecule-understanding-2h-20261117/queue-v2.json)共42个新任务。追加的三组在当前七个运行任务之后优先领取，后续原队列顺序不变，截止时间和预算不变。旧控制进程只负责调度；替换为可接管已有run的控制版本时不停止或重新启动任何H训练。每个任务仍使用原监督器及硬截止。主报告同时给出联合vs仅ADT、联合vs旧输入路线，不能将前者当作后者。

当前调度控制PID **3934149**，替代3902436；[接管回执](../../../scratch/desk/molecule-understanding-2h-20261117/controller-handover.json)与[首批真实训练进度](../../../scratch/desk/molecule-understanding-2h-20261117/first-progress.json)显示七个H任务PID保持。最终只读汇总器已启动，结束后生成summary.json与resource-summary.json并通知TRAIN核验。

## 12:14 UTC 中期结果

[完整中期汇总](../../../scratch/desk/molecule-understanding-2h-20261117/interim.json)：21个新任务已完成训练与8rank全valid评分，清理回执齐，无失败；七节点继续运行5epoch任务。3epoch两臂七种子已完成，joint MAE **0.631690±0.006162**，仅ADT **1.017049±0.014835**（样本标准差），相对降低37.89%，7/7方向一致，配对95%区间[-0.399494,-0.371225] Debye。

但真正的旧输入路线三种子MAE **0.618645**，相同三个种子的joint **0.636978**；新joint反而高2.96%，配对95%区间[-0.008509,0.045175]包含零。因此现在只能说语义文本相对去除语义有明显帮助，**尚未证明新输入方案优于旧ADT路线**。两种比较不能混为一谈。每run valid16,325，解析率100%；仍是同一QM9 μ验证集探索。5epoch仅两对完成，不据此调参；原固定队列与截止保持。

## 12:17 UTC 用户纠正：主要基线是MolStructTok

此前TRAIN把“旧方案”解释为旧ADT输入路线有误。用户明确指定MolStructTok，主比较改为 **共同SELFIES下的ADT vs MolStructTok**；此前仅ADT/旧ADT结果保留为消融，不能替代这个比较。

已有[一轮三种子结果](../../../scratch/desk/molecule-semantic-20261117/result.json)可直接同预算比较：ADT MAE **0.686279**，MolStructTok **0.707276**，ADT降低 **2.97%**，三个种子方向一致，配对95%区间[-0.027094,-0.014901] Debye；未达到预设5%收益门槛。不能将本轮ADT三轮0.631690与MolStructTok一轮0.707276作公平对照。

因此优先追加同样3 epoch、相同七种子/模型/LoRA/优化器/共同输入/全valid评分的MolStructTok，复用现有已实测离散码残差接口，配置只改变arm与输出路径。仍非原始BioMatrix整套训练复现。[修订队列](../../../scratch/desk/molecule-understanding-2h-20261117/queue-v3.json)共49个预排任务，MolStructTok七任务置于所有未启动任务之前，不依据质量结果挑seed。运行中的七个H作业不受影响，控制PID **422617** 接管，旧控制3934149已退出；[接管回执](../../../scratch/desk/molecule-understanding-2h-20261117/controller-handover-v3.json)。截止12:56:58 UTC、112GPUh不变。此次是用户指定基线的协议修订，完整三轮MolStructTok结果尚未形成；最终报告列明实际完成配对与缺测，不延长预算。
