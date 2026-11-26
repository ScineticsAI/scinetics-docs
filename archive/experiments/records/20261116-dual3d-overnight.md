# 双3D编码器与BioMatrix原编码方式的12小时对照

## 最终报告（2026-11-17，授权窗口已结束）

**未达成“双3D整体优于BioMatrix”。** SaProt在本次蛋白EC任务、指定checkpoint和读出系统下优于GCP；ADT冻结QM9读出明显落后MolStructTok，9B配对实验没有稳定优势。有效的负结果保留，不能用蛋白单项胜出替代双模态总体胜出。

授权为2026-11-16 16:08:31至2026-11-17 04:08:31 UTC，h01–h08共64 H100，最多768 GPU小时。新增作业已停止；没有自动续跑或下一批GPU排队。

### 结果与适用范围

数值的±为3个固定seed的样本标准差；同一批样本的重复不扩大独立样本数。AP/F1越高越好，MAE越低越好。

| 对照 | 分母及预算 | 新方案 | 旧方案 | 结论 |
|---|---|---|---|---|
| 蛋白冻结EC，micro AP | 共同test1898/1919；3seed、等候选读出预算 | SaProt0.781169±0.001271 | GCP量化前0.043749±0.002411 | 差+0.737420，95%配对CI[0.718681,0.753842]，满足既定≥0.02且CI下界>0 |
| 蛋白9B，micro F1 | 共同valid1716/1729；每臂3seed×1931步 | SaProt0.592440±0.014202 | GCP0.054587±0.003562 | 仅验证集系统对照优势；未做独立test生成验收 |
| 分子冻结QM9 μ，MAE | 共同test11984/12775；3seed、相同搜索预算 | ADT0.944703±0.004494 | MolStructTok0.862107±0.002878 | ADT误差高9.58%；旧减新差−0.082596，95%CI[−0.091310,−0.073192]，未通过既定5%改善判据 |
| 分子9B固定LR1e-4，MAE（Debye） | 共同valid16325/17377；每臂3seed×5747步 | ADT0.650988±0.005484 | MolStructTok0.656288±0.009795 | 配对差均值−0.005300、SD0.014381，seed42反向，未建立稳定优势 |

蛋白补充控制：同一SaProt将3Di遮蔽后micro AP0.598509；GCP code频率读出0.167943。不能把GCP量化前低分直接解释为量化造成损失。两种编码器的预训练目标、规模、特征维数及读出参数不同，蛋白结果不是纯架构因果实验，也不是完整BioMatrix复刻。

分子冻结比较实际用的是ADT每原子512维隐藏层均值与MolStructTok量化前64维均值，**不是连续特征对离散token**。9B实验使用相同基座、数据曝光与预算，但Adapter、可训练embedding行、符号分词长度不同，不能抹去这些系统差异。

### 全部学习率探索结果

下表均为完整16325条valid、固定最终5747步checkpoint、原greedy24解码，全部预测可解析；没有用固定test选择学习率。3e-4的第三seed在已见valid后追加，属于探索性分析。

| LR | seed | ADT MAE | MolStructTok MAE |
|---|---:|---:|---:|
| 3e-5 | 17 | 0.652755834 | 0.652836067 |
| 3e-5 | 42 | 0.634013598 | 0.647097984 |
| 3e-4 | 17 | 0.651948403 | 0.655278872 |
| 3e-4 | 42 | 0.648874364 | 0.653374443 |
| 3e-4 | 123 | 0.641559362 | 0.636785917 |

第三seed反转前两seed方向。3e-4三seed描述性均值ADT0.647461、MolStructTok0.648480，不能作为独立确认或选择性宣称胜出。seed42该档NLL也与MAE方向相反。所有旧结果保留。T41/T42相关结果已有独立Fair/Spec/Code复核；最新T42-11三轴PASS仅指探索性结果可信，不等于优越性判据通过。

### 硬截止与最终训练产物

04:05:46 UTC、早于04:08:31硬截止，8节点64卡快照已全部零显存且无计算进程。04:08:58 UTC开始的截止后只读逐节点复查同样64卡为空。最后六个监督器全部rc0、timed_out=false、process_group_absent=true；不是把故障退出写成完成。之前配对训练/评分已完成并保存回执，无待启动GPU任务。

| 持续任务 | 最终累计步数／输入tokens | 最终检查点 | 停止方式 |
|---|---|---|---|
| DNA，h01/h04/h06/h07，32卡 | 5570／1,460,142,080 | checkpoint-step-00005570-tokens-001460142080-final，COMPLETE，world_size32 | TRAIN单次STOP于04:03:31.101983Z触发，预留保存时间，四监督正常退出 |
| 分子ADT，h05/h08，16卡 | 3019／44,741,488 | checkpoint-step-00003019-tokens-000044741488-final，COMPLETE，world_size16 | 已配置04:03:31 time_limit，最终保存，两监督正常退出 |

DNA检查点根目录为`/mnt/h100t-30t/users/wzc/dna-resume-4400-r2/continuous/checkpoints/`；分子为`/mnt/h100t-30t/users/wzc/dual3d-overnight-20261116/molecule-continuous-a3/run/checkpoints/`。DNA累计数包含恢复前历史；从4400恢复后新增1170步，不是本轮新消耗1.46B独立tokens。两者completed_token_budget=false表示按时间停止，不能声称完成那个持续训练用的大token上限。最终单步吞吐DNA约51,741 token/s、分子约1,674 token/s，分别32/16卡；不是整夜均值，也不是同任务横向效率对比。

### 故障、瓶颈和未完成目标

- h02在00:54:08Z出现Power key pressed后关机，02:37Z重启，约1小时43分不可用。不能推定操作人或硬件损坏。DNA4562步中断，恢复自4400，损失162步未保存更新。
- DNA恢复r1因active_heads列表/元组接口不匹配失败；r2修正后32rank恢复验收通过。旧全N窗口低loss不是质量提升，恢复版跳过全N/EOS窗口，前后数据流差异保留。
- 分子早期OOM/NCCL失败后经FSDP修复持续运行。周期检查点保存曾耗时约90–121秒，出现有进程却低GPU利用率的窗口；不得记成空卡。DNA最终停点与监督截止原本重合，本轮通过提前正常STOP避免冲突。
- ADT差距原因尚未确定。优先排查实际接线与坐标/原子顺序、旋转及排列敏感性、h512对本征瓶颈层的选择、mean池化和训练目标差异；以上是待检假设，不是已证实原因。已交yjx的B-20261117-02任务书，未为此新增训练。
- 没有独立9B测试集总体胜出结论；没有证明双模态联合任务优于完整BioMatrix。持续DNA/分子训练的loss与步数只是工程产物，不替代下游评测。

### 用卡记录

最后采样2026-11-17T04:07:49.465886+00:00。覆盖736.560卡小时，区间内未知24.869卡小时，估计占用649.723卡小时（已覆盖区间88.21%），利用率积分495.974卡小时（67.34%）。授权总上限768卡小时；未覆盖首尾及采样间隙不填零。未实现全夜64卡满负荷，不能如此汇报。

| 节点（各8卡） | 覆盖卡小时 | 未知间隙卡小时 | 估计占用卡小时 | 利用率积分卡小时 |
|---|---:|---:|---:|---:|
| h01 | 93.843 | 1.336 | 92.007 | 81.432 |
| h02 | 79.662 | 15.517 | 74.595 | 65.492 |
| h03 | 93.843 | 1.336 | 81.250 | 67.854 |
| h04 | 93.843 | 1.336 | 86.230 | 78.920 |
| h05 | 93.843 | 1.336 | 76.111 | 64.693 |
| h06 | 93.843 | 1.336 | 76.640 | 35.076 |
| h07 | 93.843 | 1.336 | 76.590 | 35.039 |
| h08 | 93.843 | 1.336 | 86.301 | 67.468 |

这是≤90秒采样间隔内的左保持估算，长间隙未知，不是作业计费或有效FLOPs。h02停机、准备/恢复等待、评分低利用率和保存窗口均计入实际现象；h02/h03最后提前完成后没有为占卡重复跑实验。

### 原件与决定

- [最终退出、步数与检查点指针](../../../scratch/desk/dual3d-overnight-20261116/final-closure-probe.txt)、[最终COMPLETE原件](../../../scratch/desk/dual3d-overnight-20261116/final-checkpoint-complete.txt)、[截止后全节点GPU复查](../../../scratch/desk/dual3d-overnight-20261116/post-deadline-gpus.txt)。
- [蛋白冻结读出独立复核](../maps/T41-protein-encoder-comparison/tickets/02-ec-comparison/fresh-final-review.md)、[蛋白9B独立复核及措辞修正](../maps/T41-protein-encoder-comparison/tickets/05-valid-generation/fresh-result-review.md)。
- [分子冻结负结果复核](../maps/T42-dna-molecule-9b-execution/tickets/04-qm9-readout/fresh-final-review.md)、[原固定配方三seed](../maps/T42-dna-molecule-9b-execution/tickets/08-matched-repeats/fresh-result-review.md)、[最后探索性seed123复核](../maps/T42-dna-molecule-9b-execution/tickets/11-lr-seed123-exploratory/fresh-final-review.md)。
- [逐卡用量](../../../scratch/desk/dual3d-overnight-20261116/usage-report.md)、[机器可读采样汇总](../../../scratch/desk/dual3d-overnight-20261116/usage-summary.json)。

决定：保留SaProt蛋白路线和MolStructTok分子对照；ADT进入原因排查，不以当前证据替换旧路线。执行窗口关闭，后续新GPU实验不由本轮授权自动续接。以下保留原协议和逐时执行记录。

## 对照与判据

- 蛋白：现SaProt对旧GCP-VQVAE，使用同一DeepFRI EC原划分、相同结构与标签。已有[蛋白方案](20261116-protein-encoder-comparison.md)的冻结表示比较保留；后续同9B初始权重、同样本曝光和同调参预算，比较连续特征Adapter与真实旧离散符号路线。
- 分子：现ADT对BioMatrix仓库实际MolStructTok。用户已明确确认以MolStructTok＋GCP-VQVAE作为BioMatrix基线。已有QM9结构、属性及保存划分可准备同输入对照；固定具体原划分和性质槽/单位后运行，不能把它冒称官方SMP分数。
- 第一阶段冻结编码器与公平读出用于快速筛查，不以它单独宣布完整9B问答系统优于BioMatrix。第二阶段使用当前同一9B、tokenizer、样本与预算比较编码方式。
- 所有迭代只看train/valid。测试集仅最终确认；新增数据只进入训练端，不将测试题或答案用于训练。比较最终选择配置的3seed均值、方差、配对置信区间；全部对照使用相同调参候选数。
- 蛋白沿既定micro average precision优势阈值0.02且95%配对区间下界>0。分子主指标与阈值在读出训练前固定。两模态分别报告，不能用单项胜出替代双3D总体胜出。
- “更好”是实验目标，不是验收数据必须呈现的方向。无优势、负结果和未完成均保留。

## 资源与执行

- 现有DNA h01–h04先保持运行；匹配对照执行包就绪后，通过已存在STOP接口保存检查点并正常退出，再重新分配，不能直接杀rank抢卡。
- h05优先旧GCP环境和真实蛋白编码；其余空闲资源用于共同输入编码、分子两路编码、同预算训练和独立seed，不为占卡运行无关重复作业。
- 训练数据与派生特征保存在N池；H使用持久文件句柄和有界预取。模型和依赖可缓存于H。
- 每个GPU作业有监督PID、日志、输出目录、协作租约及不晚于总截止时刻的硬时限。watch只读监控和唤醒desk，不宣称会自动修复未知故障。
- 无新大模型下载、不删除历史数据、不commit/push。此次授权覆盖资源限额，不授权污染测试集或伪造结论。

## 当前证据与工作入口

- [蛋白对照图](../../../maps/T41-protein-encoder-comparison/map.md)：共同工程输入96/96完成；SaProt两臂真实编码正常退出，38.04秒占卡。GCP工程96条rc0，245.712秒，八卡全量已正常完成；四臂×3seed读出12/12 rc0，GCP权重匹配已通过，N CPU固定终评完成，独立三轴复核PASS，限定结果见T41冻结读出票。
- [训练执行图](../../../maps/T42-dna-molecule-9b-execution/map.md)：DNA持续运行；小分子真实ADT16卡step3后rank5 OOM继发NCCL超时，FSDP梯度分片修复CPU通过，待GPU验证；分子公平冻结读出负结果另行保留。
- 完整EC共同输入N CPU exit0，19101/19199可用，98失败保留。SaProt七卡全量19057成功/44明确不支持；GCP全量及固定12个读出已完成；分子全量八worker已正常完成（本批120076/127796成功），h05逐残基SaProt全量八worker rc0，GCP全量八worker也rc0；h05固定六seed/arm分子读出全部rc0；h05两臂9B工程pilot均完成step2/rc0；r3 SaProt八卡16步已rc0；GCP在h06因缺N挂载训练前失败，移h05重试已16步rc0；h07/h08小分子step3后NCCL失败已清理，现接续蛋白seed42（3046035/2004238），h05/h06配对r4 seed17已启动（3726541/3149934），各1931步固定训练/验证，19:23Z SaProt17已1931步rc0/valid NLL0.189071，GCP17也1931步rc0/valid NLL0.378032；h06已接续GCP123（3183214）；SaProt123也1931步rc0/NLL0.185638；h05已接续固定SaProt17验证生成工程（3765031）；逐kernel绑定将实测，聚合warning不证明全快速路径关闭。

- [逐卡使用记录](../../../scratch/desk/dual3d-overnight-20261116/README.md)：60秒采样，PID1946637；h06–h08首批ADT成功后续批覆盖余1700分片，24卡7200秒上限。完整9B与双模态总体结论尚未闭合。

- 分子固定读出协议已于17:38Z预注册：[QM9 mu同预算比较](../maps/T42-dna-molecule-9b-execution/tickets/04-qm9-readout/ticket.md)，固定test不用于迭代。

- 分子冻结mu读出三轴复核PASS：共同test11984/12775，ADT MAE0.944703、MolStructTok0.862107，ADT误差高9.58%。该负结果固定保留，不据test改参；非完整9B结论。

- 19:36Z：SaProt三seed均1931步rc0，NLL17/42/123为0.189071/0.195606/0.185638；GCP42/123仍训练。h05/h07正在做固定checkpoint首8条valid生成工程（3765031/3079322）。

- 19:39Z最新：蛋白六训练均1931步rc0；h05/h08小分子FSDP修复6步验证运行（3775928/2038010），h06 SaProt42生成工程（3186187），h07 GCP17完整valid1716评分（3089681）。DNA32卡保持。两臂17生成工程8/8正常，不据工程分数调参；正式EC结论待完整评分。

2026-11-16T19:44:30.088608+00:00 GCP17完整valid1716/1716完成，rc0/无超时/进程组清理，199.001827秒×8GPU；microF1=0.0553633、exact-set=0.0337995，无invalid/truncated。仅单seed valid，不作最终结论。h07接续GCP42工程监督3099865/worker3099874；h06 SaProt17 full监督3196439/worker3196447。原件scratch/desk/dual3d-overnight-20261116/tick-h07-full.txt及tick-h07-next.txt。固定test未使用。

分子a2已完成step2，step1含编译241.59秒、step2为7.02秒，尚未完成6步验收，不能宣布OOM修复已通过。DNA32卡维持。

2026-11-16T19:46:16.802278+00:00 SaProt17完整valid1716/1716 rc0/清理完成，212.635488秒×8GPU，microF1 .591347873、exact-set .473776224；invalid1/truncated1/unknown58保留。与GCP17 .055363322仅单seed验证集系统比较，未作最终泛化结论。GCP42工程8/8 rc0/清理完成56.762593秒。h06/h07接续两臂seed42 full，监督3206422/3101090，worker3206431/3101099，8GPU各自租约live已核。原件tick-1946.txt、tick-1946-next.txt。test未用。

DNA已到step2000/累计524288000输入tokens，末步43659 tokens/s；仍占卡，尚未核到最终退出回执，不宣称完整结束。分子a2仍step2/无最终回执，stderr尾为checkpoint ShardedTensor警告，继续观察保存阶段，不自动重启。

2026-11-16T19:50:12.993068+00:00 两臂seed42完整valid1716均rc0/清理完成；SaProt microF1 .578815081（invalid1/truncated1/unknown78），GCP .050700979（invalid0/truncated0）；wall159.068523/149.345586秒×8GPU。h06/h07接续seed123工程worker3207904/3102548，监督3207894/3102539。证据tick-next-release.txt、tick-a3-start.txt。test未用。

2026-11-16T19:50:12.993068+00:00 分子a2两节点6步rc0/清理完成，wall622.145696/621.476762秒×8GPU，109387输入tokens，rank0峰值36.87GB，越过此前step4 OOM位置。仅6步修复验证PASS，长期稳定性待验。已启动h05/h08持续a3（worker3802320/2065094，监督3802314/2065088），保留原数据、配方、FSDP修复source；新输出molecule-continuous-a3，max_updates=None，固定initializer重新开始（FP8 resume明确不支持），04:03:31Z协作停止/原监督绝对截止不变。未修改a2或DNA运行。证据tick-next-release.txt、tick-a3-start.txt及molecule-continuous-a3/prepare.py。

2026-11-16T19:51:21.464777+00:00 seed123两臂工程8/8 rc0、进程组清理、无invalid/truncated；SaProt unknown4保留。wall51.004298/50.655011秒×8GPU。h06/h07接续固定1716valid full，worker3209120/3103754，监督3209111/3103746，live租约已核。原件tick-seed123-gate.txt、seed123-full-start.txt。未据工程分数修改配置，test未用。

DNA继续到2038步，累计534249472 tokens，最新单步49948 tokens/s；此前step2000是周期保存非终点。分子a3初始化权重760/760，尚未首步，不宣称持续训练稳定性通过。

2026-11-16T19:55:08.484939+00:00 seed123 full两臂1716/1716 rc0/清理完成，wall157.500792/149.585815秒×8GPU；SaProt microF1 .607155635、GCP .057695957。六full已完成，summary均值±sample SD为SaProt .592439530±.014201779、GCP .054586753±.003561562，仅valid系统比较，fresh review已派。原件seed123-full-result.txt；镜回results及six-summary.json。h06/h07释放，下一固定seed17残基对齐置换诊断包准备中（两臂同置换/AA及槽数不变），尚未launch；不重跑已有结果填卡。

2026-11-16T20:05:14.265511+00:00 TRAIN核已冻结置换代码/CPU证据后启动两臂seed17工程：h06 SaProt监督3212210/worker3212219，h07 GCP监督3106979/worker3106987，live租约已核。仅valid1716/1729（13 unavailable），不据test调参；原评分和checkpoint不改。证据tick-permute-start.txt。DNA2166步、累计567803904tokens；分子a3已54步、827293tokens、ADT梯度0.390159，无新失败回执。

2026-11-16T20:07:50.409708+00:00 两臂置换工程8/8 rc0/清理完成，无invalid/truncated，wall124.913360/128.872487秒×8GPU；不据工程分数修改配置。h06/h07已接续1716/1729可评估valid完整置换，监督3222401/3117405、worker3222410/3117414，live核实。证据permute-engineering-gate.txt、permute-full-start.txt。分子a3到69步、1035556输入tokens，ADT梯度0.614162；DNA节点仍99–100%占用。无test使用。

2026-11-16T20:12:58.775397+00:00 两臂置换full1716/1729均rc0/清理完成：GCP microF1 .049646744、invalid1，wall201.810233秒×8GPU；SaProt .397708372、invalid/truncated83，wall263.745160秒×8GPU。原异常输出全部计入，待fresh复核；不是去结构或单纯几何因果。证据permute-full-result.txt、tick-mol-pair-start.txt。

2026-11-16T20:12:58.775397+00:00 分子配对工程包stage.rc=0；h07 MolStructTok监督3127381/worker3127390、h06 ADT监督3232713/worker3232721，8GPU各自live租约已核。固定128train/32valid、16步、1800秒各臂，工程验收非胜出实验；真实符号按当前tokenizer原样拆分，非原BioMatrix词表复刻。证据tick-mol-pair-start.txt、molecule-9b-paired-a1/adt-start.txt。a3已93步，其他训练不变。

2026-11-16T20:17:13.484113+00:00 两臂配对工程16步均rc0/无超时/组清理：MolStructTok wall222.200962秒×8GPU、valid32目标tokenNLL1.511688370；ADT wall232.500491秒×8GPU、NLL1.157910752。末步LoRA和各interface梯度均非零。仅128train/32valid工程验证，非性质优劣结论。原件molecule-paired-gate.txt；小JSON镜回并派fresh复核。h06/h07已空，完整first_train/valid配对制备与同预算新包交原worker推进，未将准备称为GPU启动。a3到127步/1885653tokens，其余作业保持。

2026-11-16T20:30:06.858329+00:00 全量分子配对N制备COMPLETE，45970train/16325valid、1.184GiB。H传输3825232在途，条件启动已排（仅传输rc0后核空卡/锁），尚无GPU PID。h06/h07等待传输；DNA32卡/a3 16卡保留。下一票T42-06，未用test。

2026-11-16T20:38:22.334273+00:00 stage.rc=0/launch.rc=0已核：h06 ADT监督3251704/worker3251713，h07 MolStructTok监督3146565/worker3146574；实际训练至128/140步，LoRA及interface梯度非零，末步约0.230/0.229秒（非含初始化平均）。两臂目标5747步/最终valid不变。DNA到2432步、637534208输入tokens，最近单步18.74秒较早慢，仍前进；a3到264步、3974428tokens。64卡均有现有任务，不新增抢占。原件tick2038-progress.txt。test未用。

2026-11-16T20:48:23.565651+00:00 监督：ADT2039/MolStructTok2003步，目标5747未变，interface/LoRA梯度非零，未见退出回执，stderr尾仅既有barrier警告。DNA2499步/655097856tokens、最新单步49800.95tokens/s；a3 333步/5047220tokens。64卡均有作业，无空卡可调度。证据tick2048-progress.txt及20:47:55Z latest快照。保持原配置/最终valid，无test。

2026-11-16T20:58:47.037235+00:00 监督原件tick2058-progress.txt：ADT4036/MolStructTok4019步（目标5747），两接口梯度非零；DNA2589步/678690816tokens，a3 400步/6095227tokens（周期保存点）。64卡有任务，无新增退出回执。已派准备固定最终checkpoint的valid-only数值生成评分设计，尚未批准或启动该GPU评分；不改训练配置、不使用test。

2026-11-16T21:09:07.581300+00:00 两臂均完成5747训练updates，仍在最终valid/保存，未有退出回执；不能抢h06/h07。DNA2670步/699924480tokens，a3 456步/6988871tokens。已审固定最终checkpoint的mu生成包及完整分母失败处理，部署中，尚无评分GPU启动。原件tick2108-progress.txt；test不动。

2026-11-16T21:10:16.935207+00:00 两臂完整训练及最终valid均rc0/无超时/组清理：ADT5747步/valid NLL1.013039952、wall2168.210742秒×8GPU；MolStructTok5747/NLL1.014636241、wall2131.368744秒×8GPU。仅单seed验证NLL，尚非mu MAE或胜出。证据molecule-full-final.txt。

2026-11-16T21:10:16.935207+00:00 h06/h07清理后接续32valid生成工程，ADT监督3273907/worker3273915，MolStructTok监督3169375/worker3169384，8GPU各自live已核。原件mu-engineering-start.txt。预算/解码按冻结协议，无test。

2026-11-16T21:14:59.460526+00:00 TRAIN核两臂engineering均32/32解析、rc0/清理完成。每rank4条含冷启动generation最大75.04/75.53s；机械外推约10.7小时，不可视作稳态ETA，现有证据不足保证完成。批准原协议full全16325、固定解码及各7200s硬限内尝试，保留任何未完成原件，不缩分母/不延长预算。预算在剩余授权内；不改配置、不用test。

2026-11-16T21:16:57.865500+00:00 h06/h07完整mu验证已启动：ADT supervisor3284023/worker3284033；MolStructTok supervisor3179880/worker3179898（h07本机进程核实，h01共享盘目录一度延迟可见）。各8GPU/全16325valid/7200s原限不变。DNA32卡与a3 16卡保持；无test。证据mu-full-check.txt、mu-full-h07-diagnosis.txt及mu-full-*-progress.txt。

2026-11-16T21:23:37.791724+00:00 TRAIN监督：64卡仍各有已授权作业，无空卡。mu完整valid进展ADT10981/16325、MolStructTok9757/16325；rank样本1300/430.3s及1200/392.3s，当前速率粗估余4–5分钟（非完成承诺），未见最终receipt。DNA2800步/734003200tokens，短时0%快照后h01复查8卡99–100%，保持运行；a3 553步/8430195tokens。证据tick2123-adt.txt、tick2123-molstructok.txt、tick2123-train-followup.txt。固定test不动，无新启动或改参。

2026-11-16T21:28:53.052460+00:00 两臂full mu valid16325/16325均解析、rc0/无超时/进程组清理，ADT MAE0.650417205552、MolStructTok0.664480862629 Debye（单seed17、仅valid系统比较，待fresh复核）。wall713.939224/712.893746秒×8GPU。h06/h07已空；新独立seed42/123配对重复包准备中，保留5747步/数据/解码/优化器，不改原a2单seed协议或依据test调参。原件mu-full-final.txt，原始预测镜回中。

2026-11-16T21:31:02.593399+00:00 seed42两臂已接续：h06 ADT监督3290552/worker3290562，h07 MolStructTok监督3186431/worker3186440；本机live.json与8GPU租约已核，首步尚待。原a2源码/数据/5747步/优化器全部复用，仅seed和新输出目录变化。各7200s、原绝对截止不变；无自动seed123或评分。证据repeat42-adt-start.txt、repeat42-molstructok-start.txt。h01–h04 DNA及h05/h08 a3保持。

2026-11-16T21:38:57.301433+00:00 监督原件tick2138-adt/molstructok/train.txt：seed42 ADT772、MolStructTok824步，目标5747，LoRA及接口梯度非零；无退出回执，stderr尾仅既有barrier警告。DNA2942步/771227648tokens，a3 644步/9790726tokens。21:38快照64卡均有进程，无空卡，不抢占。已审后续seed42/123 evaluator差异仅配置seed/输出路由、原解码不变，CPU parser/aggregate/生成参数检查PASS；实际评分仍等训练rc0/清理后调度。无test/无新GPU启动。

2026-11-16T21:48:41.704863+00:00 监督tick2148原件：seed42 ADT2788/MolStructTok2874步，目标5747，接口/LoRA梯度非零；无退出回执，stderr尾仅既有barrier警告。DNA3026步/793247744tokens，a3 709步/10743654tokens。64卡各有作业；h06/h07采样利用率22–32%（占卡不等于满算力），其余节点约99–100%。保持冻结对照配方，不中途改batch；无空卡/新启动/无test。

2026-11-16T21:59:00.996541+00:00 监督tick2158原件：seed42 ADT4904/MolStructTok4950步（目标5747），接口/LoRA梯度非零，无最终receipt，stderr尾仅既有barrier警告。DNA3120步/817889280tokens，a3 776步/11756407tokens。64卡各有作业，无可调度空卡。保持配置及终限；完整训练/最终验证/清理完成后再接评分，不提前抢卡。固定test未用。

2026-11-16T22:06:27.616147+00:00 seed42两臂5747步及最终valid均rc0/无超时/组清理，ADT NLL1.013790083139、MolStructTok1.013669870750；wall2060.493625/2054.345598秒×8GPU。已审原评分适配、核空卡/锁后接续全16325valid：h06 ADT监督3313002/worker3313011，h07 MolStructTok监督3209243/worker3209254，live已核。各7200s受原截止约束，同greedy24/失败处理，无test。证据repeat42-*-final.txt、eval42-*-start.txt。其余48卡保持。

2026-11-16T22:16:52.232587+00:00 监督原件tick2208-*（实际22:16Z）：seed42评分ADT11740/16325、MolStructTok11809/16325，无最终receipt。DNA3239步/849084416tokens，a3 878步/13250965tokens。64卡各有作业，无空卡。新异常DNA3228起多次loss~1e-6与0.2–1.5交替，监督token数不变；25行原日志dna-loss-2216.txt保留，派只读定位，原因未知不当作质量提升、不自动停/改任务。固定test未用。

2026-11-16T22:21:06.879761+00:00 seed42完整评分两臂16325全解析、rc0/清理完成，ADT MAE0.656734822944、MolStructTok0.645438167788，方向反转，保留全部结果不选seed。wall803.258466/790.564785秒×8GPU。已接续原协议seed123：h06监督3326686/worker3326694，h07监督3222951/worker3222960，各5747步/7200s原终限，live已核；原件eval42-final.txt、repeat123-*-start.txt。DNA局部5MiB取证确认step3235全262144 tokens=9455 NN，3228为262143 NN+EOS；低loss不能视为质量提升。已向DATA发blocker#1483处理全N窗口，派最小修复方案，当前任务未改。证据dna-block-probe-result.json。固定test未用。

2026-11-16T22:30:52.305057+00:00 监督tick2230：seed123 ADT1268/MolStructTok1240步，接口及LoRA梯度非零；DNA3369步/883163136tokens，最新loss2.246945；a3 972步/14610222tokens。64卡各有任务，无空卡。DNA全N窗口根因已由局部原件定位：文档nonN筛选不保证窗口非全N，已派隔离最小reader修复+CPU回归，未改live/未停任务；DATA#1483仍未回。固定test不动。

2026-11-16T22:41:01.332257+00:00 监督tick2240：seed123 ADT3426/MolStructTok3356步，目标5747，接口/LoRA梯度非零；DNA3449步/904134656tokens、loss2.182675，a3 1028步/15422620tokens。64卡有作业，无空卡。全N reader隔离修复CPU PASS（scratch/dna-n-window-fix-r1），尚未部署；现FP8恢复guard不支持，不能热替换。未采用会丢已训练权重的new-init重启，已派只读恢复可行性定位，保留运行/检查点。固定test未用。

2026-11-16T22:51:26.391598+00:00 监督tick2250：seed123 ADT5532/MolStructTok5496步，目标5747，接口梯度非零，无最终回执；DNA3546步/929562624tokens，a3 1096步/16406015tokens。64卡各有作业，无空卡。DNA checkpoint latest已取step3400（891289600tokens）元数据，恢复只读分析认为可优先保留model/optimizer/RNG/cursor；尚未验证实际FP8恢复，已派独立tiny2GPU≤600s测试包准备，待当前配对评分后空卡再审执行，不删guard/不改live。固定test未用。

2026-11-16T22:55:29.276471+00:00 seed123训练及最终valid两臂均5747步rc0/无超时/组清理。ADT NLL1.014305546379、MolStructTok1.014529213477；wall2007.716089/2015.149939秒×8GPU。已核空卡后接续固定全16325valid评分：h06监督3348274/worker3348282，h07监督3244647/worker3244655，live8GPU租约已核。各7200s受原绝对截止，greedy24不变，无test。原件repeat123-*-final.txt、eval123-*-start.txt。其他48卡保持，DNA tiny恢复包已交待读审及空卡，不抢占当前评分。

2026-11-16T23:05:44.484651+00:00 监督tick2304原件：seed123 full评分ADT12038/MolStructTok11991 of16325，尚无receipt；DNA3656步/958398464tokens，a3 1187步/17738275tokens。64卡有作业，无空卡。TRAIN已读tiny FP8恢复probe/compare/run/supervisor，限定2GPU/600s、独立输出、不改生产guard；小文件staging已排，尚未GPU启动，必须待当前评分清理。固定test不动。

2026-11-16T23:12:50.653260+00:00 seed123评分两臂16325/16325全解析rc0/清理完成，ADT MAE.645811203、MolStructTok.658943944；三seed fresh三轴PASS仅描述结果，均值±SD .650987744±.005484114 / .656287658±.009795302，seed42反向，未建立稳定优势。tiny2GPU FP8/FSDP恢复两rank PASS，26.833s rc0/清理，不能外推32rank生产恢复。h06/h07接续T42-09同预算lr3e-5两臂：监督3362301/3258601，worker3362313/3258611，live8GPU租约和初始化显存已核；各5747步/7200s原截止，无test。证据eval123-final.txt、restore-probe/final-check.txt和output、molecule-lr-sensitivity-a1/*-live.txt。其余48卡保持。

2026-11-16T23:19:58.888097+00:00 监督tick2319原件：lr3e-5 ADT691/MolStructTok659步，目标5747，接口/LoRA梯度非零，无退出回执，stderr尾仅既有barrier警告。DNA3770步/988282880tokens，分子a3 1270步/18926086tokens。64卡均有作业；h06/h07瞬时23–33%利用率，其他节点97–100%，占卡不等于满算力，无空卡可接续。DNA恢复下一步需同拓扑32GPU及initial_state前置修复，已派离线接线，不停现任务/不改guard。固定test不动。

2026-11-16T23:30:03.560526+00:00 监督tick2329：lr3e-5 ADT2761/MolStructTok2612步，目标5747，接口/LoRA梯度非零，无退出回执；stderr尾仅既有barrier警告。DNA3849步/1008992256输入tokens，a3 1336步/19900929tokens。23:29快照64卡各有作业，无可调度空卡，h07单卡瞬时0%不视为释放。已派冻结最终checkpoint评分路由准备，未启动新GPU。独立32rank恢复入口离线交付CPU PASS、GPU待验证，缺同时空闲32卡，不停止现任务腾卡。原件tick2329-*.txt；固定test未用。

2026-11-16T23:40:23.253048+00:00 监督tick2339：lr3e-5 ADT4949/MolStructTok4656步（目标5747），接口/LoRA梯度非零，无最终receipt；DNA3934步/1031274496tokens，a3 1400步/20932359tokens。64卡有任务，无空卡。已审LR评分相对原版差异仅候选路由/完成门槛/结果身份，greedy24及指标不变，CPU检查PASS；小代码stage已排，未启动评分，待训练rc0及清理。原件tick2339-*.txt；固定test不动。

2026-11-16T23:46:57.292656+00:00 h06 lr3e-5 ADT5747步及最终valid rc0/无超时/进程组清理，NLL1.019651089439，wall2004.390495秒×8GPU。已接续固定全16325valid评分，监督3383780/worker3383789，live8GPU租约已核，各7200s原截止；证据lr3e5-adt-final.txt、lr3e5-eval-adt-live.txt。h07 MolStructTok5747步，最终valid/保存尚无receipt，保持运行不抢卡。DNA3998步/1048051712tokens，分子a3 1435步/21493354tokens。无新失败，固定test未用。

2026-11-16T23:48:40.868276+00:00 h07 lr3e-5 MolStructTok5747步及最终valid rc0/无超时/组清理，NLL1.022532091909，wall2121.769941秒×8GPU。接续固定全16325valid评分监督3280856/worker3280864，live8GPU租约已核；h06评分已加载权重，尚无最终receipt。证据lr3e5-molstructok-final.txt、lr3e5-eval-molstructok-live.txt、tick2348-adt-eval.txt。DNA step4000/1048576000tokens，快照32卡0%后h01复查8卡100%，不视为释放，不自动启停；原件tick2348-dna.txt。64卡有任务，原截止/解码/固定test不变。

2026-11-16T23:58:42.173812+00:00 监督tick2358：lr3e-5全valid评分ADT14587/16325、MolStructTok11946/16325，持续前进但均无最终receipt；DNA4093步/1072955392tokens，a3 1511步/22671711tokens。64卡各有已授权任务，无空卡/新失败回执，不提前抢占；lr3e-4两臂包已备，须本评分完成清理再接。原件tick2358-*.txt。固定test未用，原截止不变。

2026-11-17T00:01:19.741666+00:00 h06 lr3e-5评分8rank COMPLETE合计16325，rc0/无超时/组清理，wall799.342832秒×8GPU；尚待双臂全量聚合不报单rank为总分。已接续预定lr3e-4 ADT训练5747步，监督3397061/worker3397070，live8GPU租约已核。h07 lr3e-5评分15111/16325尚无receipt，保持运行。h05低利用率快照复查7/8GPU100%，有进程不作空卡。原件lr3e5-eval-adt-final.txt、lr3e4-adt-live.txt、tick0000-*.txt。固定test未用，原截止不变。

2026-11-17T00:03:05.200901+00:00 lr3e-5两臂全valid均16325/16325解析，rc0/清理完成；ADT MAE.652755833750、MolStructTok.652836066637，单seed验证近似持平，不作稳定优势声明。h07评分wall792.275509秒×8GPU，原件lr3e5-full-final.txt，raw镜回中。已接续lr3e-4 MolStructTok训练5747步，监督3294718/worker3294728，live8GPU租约核实；h06同候选训练已运行。证据lr3e4-molstructok-live.txt。其他48卡保持，固定test未用，原截止不变。

2026-11-17T00:14:08.937232+00:00 监督tick0012：lr3e-4 ADT1557/MolStructTok1285步，接口/LoRA梯度非零，无最终receipt；DNA4209步/1103364096tokens。分子a3到1600步/23982929tokens，h05/h08 0%但进程/显存保留；原件确认checkpoint1600.building和16个约9GB rank文件，rank0 Rsl，尚无完成标记，不能宣称保存完成或空卡。已派保存流程定位，未signal/改live。证据tick0012-*.txt、tick0013-molecule.txt及save-progress.txt。其余对照/训练继续，固定test未用。

2026-11-17T00:23:12.803826+00:00 监督tick0022：分子checkpoint1600已发布/latest指向1600，rank0保存事件121.208915s，训练恢复到1655步/24793919tokens，h05/h08 99–100%；此前低利用率为保存窗口，未运行额外探针或干预。lr3e-4 ADT3690/MolStructTok3474步，接口/LoRA梯度非零，无最终receipt；DNA4297步/1126432768tokens，低loss约5e-6仍按既有全N窗口问题保留，不当质量改善。64卡各有作业，无空卡。原件tick0022-*.txt，固定test未用。

2026-11-17T00:33:26.716912+00:00 监督tick0032：lr3e-4 ADT5747步已到训练终点但最终valid/保存未出receipt，MolStructTok5675/5747；接口/LoRA梯度非零，stderr尾仅既有barrier警告。DNA4386步/1149763584tokens，a3 1722步/25810376tokens。64卡各有作业，无空卡；评分包已审且H已部署，必须待各臂rc0/清理后接续，不提前抢占。原件tick0032-*.txt。固定test未用，原截止不变。

2026-11-17T00:35:40.364530+00:00 h06 lr3e-4 ADT5747步和最终valid rc0/无超时/组清理，NLL1.015476029269，wall2034.139031秒×8GPU。已接续固定全16325valid评分，监督3418263/worker3418273，live8GPU租约已核。h07到5747步但最终valid/保存未有receipt，保持运行。原件lr3e4-adt-final.txt、lr3e4-eval-adt-live.txt；其他48卡保持，固定test未用，原截止不变。

2026-11-17T00:36:47.085656+00:00 h07 lr3e-4 MolStructTok5747步和最终valid rc0/无超时/组清理，NLL1.016278752723，wall1959.245100秒×8GPU。已接续固定全16325valid评分，监督3316368/worker3316377，live8GPU租约已核；h06同档评分运行。原件lr3e4-molstructok-final.txt、lr3e4-eval-molstructok-live.txt；其余48卡保留，固定test未用，原截止不变。

2026-11-17T00:47:06.710694+00:00 监督tick0046：lr3e-4全valid评分ADT13518/16325、MolStructTok12096/16325，均前进且无最终receipt；DNA4499步/1179385856tokens。分子a3 1800步/26980820tokens，checkpoint1800.building，h05/h08低利用率但进程和显存保留，按已识别周期保存观察，不视为空卡；最新已发布1600保存rank0耗时121.208915s。64卡有任务，无新失败回执。原件tick0046-*.txt，固定test未用，原截止不变。

2026-11-17T00:51:16.510143+00:00 lr3e-4两臂全valid16325/16325均解析、rc0/无超时/组清理：ADT MAE.651948403181、MolStructTok.655278872452，wall791.056500/802.433440秒×8GPU；raw镜回齐，fresh复核中，不作稳定优势。已按新冻结协议接续两档LR均做seed42重复的首档3e-5：h06监督3431964/worker3431972，h07监督3330144/worker3330152，live8GPU租约核实。仅seed/output变化、5747步/原截止，不选有利LR；第二档及评分须另核清理后派。证据lr3e4-full-final.txt、lrseed42-*-live.txt；使用记录usage-report已刷新。固定test未用。

2026-11-17T01:07:02.964379+00:00 TRAIN监督：DNA h01/h03/h04最终rc1，最后4562步，h02日志00:54Z收到SIGTERM（来源未知），随后NCCL collective超时300s；公网/内网SSH均超时，不视为空卡。完整checkpoint4400保留，恢复包scratch/dna-resume-4400-r1仅CPU准备，尚缺四可用节点，未恢复/未改旧STOP。核h01/h03/h04空卡及退出原件后，T42-10第二档lr3e-4 seed42改为与首档并行：h01 ADT监督3334074/worker3334082，h03 MolStructTok监督3065765/worker3065775，两节点各8实际GPU进程/live租约已核，首步待。配置/5747步/7200s及原终限不变，固定test未用。h05/h08分子及h06/h07首档继续；h04空闲，h02不可达。原件dna-finals-0106.txt、dna-diagnosis-0101.txt、dna-h02-internal-0102.txt、relocate-*-live.txt。

2026-11-17T01:12:43.284145+00:00 监督tick0113原件：seed42 lr3e-5 ADT4454/MolStructTok4422步；lr3e-4新臂ADT328/MolStructTok350步，目标5747，接口/LoRA梯度非零，无最终receipt，stderr仅既有barrier警告。分子a3 1967步/29460476输入tokens。01:11快照48卡各有进程，h04八卡空闲、h02 SSH仍超时未知；DNA需四节点恢复，当前未足，不缩拓扑/不丢优化器强启。已审seed42评分路由与原版差异、CPU检查，stage小文件命令已执行；评分须训练完成/清理后另派。原件tick0113-progress.txt、seed42-valid-stage.txt。固定test未用，04:08:31Z截止不变。

2026-11-17T01:22:02.409778+00:00 h06/h07 seed42 lr3e-5两臂5747步/最终valid rc0、无超时且进程组清理；NLL1.018698087879/1.021524653410，wall1762.761078/1768.325469秒×8GPU。已核空卡接续全16325valid评分：h06监督3438105/worker3438114，h07监督3336436/worker3336444，live八卡租约已核；初始化中，未报评分完成。证据seed42-first-final.txt、seed42-first-eval-*-live.txt。h01/h03第二档训练、h05/h08分子继续；h04空、h02不可达，DNA恢复仍缺四可用节点。固定test不动，原04:08:31Z截止不变。

2026-11-17T01:32:12.249709+00:00 监督tick0132：seed42 lr3e-4 ADT4362/MolStructTok4579 of5747，接口梯度非零；lr3e-5全valid评分14314/14122 of16325，均无最终receipt。分子a3 2084步/31218009输入tokens。48卡有运行进程；h04八卡空闲，h02不可达，未将未知节点当空卡。当前无新失败、无已完成可接续GPU任务；DNA仍等四可用节点，不抢占。证据tick0132-progress.txt。固定test未动，原截止不变。

2026-11-17T01:35:06.756042+00:00 seed42 lr3e-5两臂完整16325/16325全解析、rc0/无超时/清理完成；ADT MAE0.634013597989、MolStructTok0.647097984152，wall711.919625/704.750235秒×8GPU，单seed验证结果不作稳定优势声明。原件seed42-lr3e5-completion.txt，raw已镜回。lr3e-4 ADT4883/MolStructTok5141步，尚无完成回执。h04/h06/h07空闲，h02不可达；已审恢复入口并在H新目录dna-resume-4400-r1完成source隔离patch（dna4400-stage.txt RC0），未启动GPU，等第四空节点后验证32rank恢复，不抢占现任务。固定test未用、旧checkpoint/STOP未改。

2026-11-17T01:40:45.126743+00:00 h03 MolStructTok lr3e-4 seed42完成5747及valid，NLL1.015082106817，rc0/清理，wall1962.490960秒×8GPU；h01 ADT到5747仍等最终回执。已核四空节点并接续DNA4400隔离32rank恢复验证：h03/h04/h06/h07监督3087259/3144862/3441983/3340309，worker3087268/3144870/3441992/3340317，四live GPU/CPU租约齐；每节点含清理≤900s，最多8GPUh，仍受原终限。此为权重/optimizer/RNG/cursor恢复加一次更新验证，未宣称PASS或持续训练恢复。证据tick0140-final.txt、dna4400-node*-start.txt、dna4400-validation-live.txt。h02仍不可达；h05/h08分子保持。lr3e-4最终评分待资源，不改变冻结协议/固定test。

2026-11-17T01:42:02.269876+00:00 h01 ADT lr3e-4 seed42完成5747及最终valid，NLL1.016194744773，rc0/无超时/组清理，wall2049.767463秒×8GPU。核空后接续全16325valid评分，监督3355635/worker3355645，live八卡租约齐。MolStructTok同档评分尚待空节点/本臂评分完成，不自动排队。DNA四节点恢复验证仍初始化，原件仅barrier设备映射警告，无最终receipt，不能宣称PASS；h05/h08持续训练、h02不可达。证据tick0142-final.txt、seed42-second-adt-eval-live.txt。固定test未动、原截止不变。

2026-11-17T01:46:33.657786+00:00 DNA4400 r1验证四节点rc1/无超时/组清理，wall198.084385/197.661123/196.508216/195.588288秒×8GPU，合计1.750760028GPUh（监督wall口径）。确切异常入口67行JointCollator active_heads=[]，API要求tuple；未到验证更新，不能PASS。r2新目录仅修为()及独立路径，实际H validator正负控/调用AST PASS；H隔离staging RC0，旧r1/源/检查点未改，尚未重试GPU。h03接续MolStructTok lr3e-4 seed42全16325valid评分监督3089426/worker3089435，live8GPU租约齐；h01 ADT评分及h05/h08分子继续，h04/h06/h07空闲等待第四恢复节点，h02不可达。证据dna4400-failure.txt、dna4400-exact-trace.txt、dna4400-r2-stage.txt及scratch/dna-resume-4400-r2/r2-fix-check.txt。固定test未用。

2026-11-17T01:56:17.987949+00:00 h01 lr3e-4 seed42 ADT评分8rank COMPLETE共16325，rc0/无超时/组清理，wall785.717064秒×8GPU，尚待另一臂完整聚合不以单rank代总分。已接续DNA4400 r2验证到h01/h04/h06/h07：监督3369176/3148724/3445923/3344262，worker3369186/3148732/3445931/3344270，四live各8GPU租约齐。修复tuple调用，仍保留原检查点、全部恢复条件与≤900s/节点含清理限额，未宣称验证PASS或持续恢复。h03 MolStructTok评分及h05/h08分子继续；h02不可达。原件seed42-second-adt-final.txt、dna4400-r2-live.txt；固定test未动。

2026-11-17T01:59:59.417698+00:00 h03 MolStructTok lr3e-4 seed42评分rc0/无超时/清理完成，wall793.892140秒×8GPU。两臂16325/16325全解析，ADT MAE.648874363784/MolStructTok.653374443178；raw镜回，T42-10两档完整结果交独立review，未认定稳定优势。h02公网持续超时，最新经h03到172.16.0.5:22内网也超时，不能判断硬件损坏或算空卡。DNA r2四节点仍运行，无最终receipt，日志尾仅FSDP弃用警告；h03当前八卡空，h05/h08分子继续；无已准备独立任务需要抢占/重复执行。证据tick0159-results.txt、h02-internal-0159.txt。固定test不动、原截止不变。

2026-11-17T02:04:01.573448+00:00 DNA4400 r2验证验收32/32 PASS到4401，optimizer步数各增1，loss2.311262233233、grad1.12234056、lr5e-6；四监督rc0/无超时/清理齐，wall343.322477/342.679365/341.887324/341.133659秒×8GPU。原件镜回scratch/dna-resume-4400-r2/results，acceptance.json记录。已接续原四节点h01/h04/h06/h07持续恢复：监督3386153/3165822/3462806/3361083，worker3386165/3165836/3462821/3361096，live各8卡租约核齐，当前重新加载4400，持续首步待；不宣称恢复4562未保存更新。原终限仍04:06:01执行/04:08:31清理。h03空闲、h02不可达、h05/h08分子保持。T42-10 fresh三轴PASS仅描述性验证重复，lr3e-4 seed42 NLL反向，不能用MAE单独声称稳定优越；全结果保留。固定test未动。

2026-11-17T02:13:13.464649+00:00 监督tick0213原件确认DNA恢复已实际更新到4468（从4400新增68），累计1171259392输入tokens，最近两步loss2.203/2.261、grad.681/.462、5.28/5.44s，无最终失败回执；四节点32卡99–100%利用率。分子a3 2342步/34945606tokens。48卡运行；h03空闲、h02不可达。已完成对照不无故重复占卡，当前无新就绪独立GPU任务。证据tick0213-progress.txt。保留原STOP/checkpoint与新恢复轨迹，固定test未动，原终限不变。

2026-11-17T02:24:05.796651+00:00 监督tick0223：DNA4571步/1198260224输入tokens、loss1.91567，恢复持续前进。分子2400步保存完成/latest指向2400，rank0保存92.387816s；h05/h08零利用率采样为保存窗口，复查h05八卡100%，已到2401步/35797371tokens，不视为空卡。48卡有任务，h03空闲/h02不可达，无新增失败/新启动。证据tick0223-progress.txt、tick0224-save.txt。固定test与原截止不变。

2026-11-17T02:34:18.012043+00:00 监督tick0234原件：DNA4670步/1224212480输入tokens、loss1.94310；恢复后checkpoint4600已发布/latest指向4600（1205862400tokens），无最终失败回执。分子a3 2468步/36774615tokens、loss.80014。48卡有进程且快照96–100%利用率，h03空闲、h02不可达。无新就绪GPU任务/无新启动，固定test及04:08:31Z截止不变。证据tick0234-progress.txt；用卡记录已刷新。

2026-11-17T02:46:03.961406+00:00 h02恢复：last显示00:54Z shutdown、02:37Z reboot，约1h43停机；sudo journal原件00:54:08Z Power key pressed→Powering Off，不能据此判实体/远控或操作人。8H100枚举空闲，未做硬件健康过度推断。DNA4783步/1253834752tokens，分子2538步/37811039tokens。经审新探索性第三seed123、lr3e-4两臂5747步（看过valid后选择LR，非独立确认，全部旧结果保留），h02监督7301/worker7311、h03监督3111614/worker3111636已启动/live八卡租约核齐，首步待；同source/data/预算，配置仅seed/output变，受原绝对终限。证据h02-return-0245.txt、h02-shutdown-system-0246.txt、tick0245-progress.txt、lr123-live.txt。原48卡不停，固定test未动。

2026-11-17T02:57:04.617993+00:00 监督tick0255：DNA4876步/1278214144输入tokens，loss2.17725；分子a3 2600步/38662632tokens，最新已核保存事件仍2400，不提前认定2600保存完成。seed123 lr3e-4 ADT410/MolStructTok1609步，梯度非零，stderr尾仅barrier警告；02:56快照64卡各有进程。已审评分差异仅seed/路由、CPU检查PASS，小文件stage RC0；未启动评分，待各臂5747完成rc0/清理。证据tick0255-progress.txt、lr123-valid-stage.txt。固定test未动，04:08:31Z截止不变。

2026-11-17T03:04:45.542503+00:00 监督tick0304：DNA4980步/1305477120输入tokens；分子2658步/39445143tokens，2600 checkpoint保存完成（rank0 93.137秒）。seed123 lr3e-4 ADT2459/MolStructTok3658 of5747，接口梯度非零，无退出receipt，stderr尾仅barrier警告。64卡有进程，无空卡，不抢占启动评分；评分包已部署待训练完成。原件tick0304-progress.txt。固定test未动，原截止不变。

2026-11-17T03:14:49.626344+00:00 监督tick0314：DNA5074步/1330118656输入tokens，分子2723步/40461983tokens；seed123 lr3e-4 ADT4509/5747、MolStructTok5747训练步到达但最终valid/保存尚无退出receipt。64卡仍有进程，h03不可提前当释放；评分包已部署，待rc0及清理再派。原件tick0314-progress.txt，stderr尾仅barrier警告，固定test及原截止不变。

2026-11-17T03:23:50.957475+00:00 h02/h03 seed123 lr3e-4两臂5747步及最终valid rc0/无超时/进程组清理，NLL1.016197134146/1.013839757580，wall2219.299746/1831.049492秒×8GPU。实时确认两节点8卡无计算进程/零显存后，接续全16325valid评分：h02监督34222/worker34236，h03监督3122297/worker3122306，live八卡租约和监督存活已核；当前初始化，未宣称评分完成。证据lr123-*-final-0323.txt及lr123-valid-*-live.txt。其他48卡按最新快照仍运行；固定test未用，执行04:06:01/清理04:08:31原终限不变。

2026-11-17T03:33:22.037001+00:00 监督tick0333：seed123 lr3e-4全valid评分ADT11360/MolStructTok13500 of16325，两臂无最终receipt，stderr尾为权重加载，无新失败证据。DNA5258步/1378353152输入tokens，分子a3 2832步/42046705tokens。03:32快照64卡各有进程；评分16卡利用率33–40%，训练48卡99–100%，无空卡，不额外启动。原件tick0333-progress.txt，固定test未动，原终限不变。

2026-11-17T03:36:44.953534+00:00 监督tick0336：h03 MolStructTok seed123全valid16325行、评分rc0/无超时/进程组清理，wall721.276347秒×8GPU；快照8卡零显存无计算进程。h02 ADT16112/16325，尚缺最终receipt，聚合门槛拒绝执行，未报告最终双臂分数。原件tick0336-eval.txt、lr123-full-final.txt。h03暂空：当前已准备配对评分接近结束，无另一个就绪GPU包；不重跑已完成任务或临时用固定test调参。其他56卡保持原任务，原截止不变。

2026-11-17T03:37:54.961647+00:00 seed123 lr3e-4双臂全valid16325/16325均解析，rc0/无超时/进程组清理；ADT MAE0.641559362120、MolStructTok0.636785916605 Debye（本seed方向与前两seed相反）。ADT评分wall789.772112秒×8GPU，Mol721.276347秒×8GPU。既有聚合程序完成，原预测及回执镜回lr123-valid-raw，已交fresh三轴review，未结票或声称稳定优势。原件lr123-completion.txt。h02/h03共16卡空闲，无其他准备完成的新GPU包；其余48卡继续，不为占卡重复实验。固定test未动，原04:08:31截止不变。

2026-11-17T03:47:59.730740+00:00 监督tick0347：DNA5400步/1415577600输入tokens，最新已发布checkpoint5200；分子2924步/43379260tokens，最新checkpoint2800。DNA部分节点瞬时0%但进程显存仍在，不视为空闲或将5400保存说成已完成。h02/h03空16卡，其余48卡有进程，无新失败证据。T42-11 fresh三轴PASS仅探索性valid，已据原文结票并更新map，未推出稳定优势；原件tick0343-progress.txt（实际03:47采样）。固定test/原截止不变。

2026-11-17T03:58:41.279218+00:00 监督tick0358：DNA5510步/1444413440tokens，checkpoint5400已发布；分子2992步/44349634tokens，checkpoint2800已发布。DNA配置stop_at04:06:01与外层终止重合，已核STOP→最终save路径，部署单次04:03:31正常停点脚本到h01，PID 3417078，仅写本恢复run STOP，04:06:01后拒写，预留最终保存窗口；尚未触发/未宣称保存完成。分子已有04:03:31自行停止。其他任务不改，固定test未用，04:08:31清理终限不变。原件tick0358-progress.txt、dna-final-save-stop-start.txt。

2026-11-17T04:06:33.805630+00:00 最终收尾：DNA STOP于04:03:31.101983Z触发，最终5570步/1460142080累计输入tokens，32rank最终checkpoint COMPLETE存在；四监督全部rc0/未超时/进程组清理。分子a3因time_limit正常停止，3019步/44741488累计输入tokens，16rank最终checkpoint COMPLETE存在，两监督rc0/未超时/组清理。两者completed_token_budget=false是持续任务按时限收尾，不能声称完成预设token总量。04:05:46快照h01–h08全部64卡零显存、无计算进程。无剩余已就绪GPU任务，执行终限04:06:01已到，不开新run；固定test未动。原件final-closure-probe.txt、final-checkpoint-complete.txt；usage-report已刷新。
