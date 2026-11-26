# SaProt 与旧 GCP 蛋白理解对照

2026-11-16 UTC。当前判断：**可开始输入适配和小样本工程运行，尚不能直接启动完整有效对照。** 本地已有功能标签、原划分、结构来源和两路权重；缺同链输入适配、GCP特征提取接口及共同可执行评测入口。无实验结果，不预设SaProt胜出。用户要求今晚在H池实验，不包含结构生成。

## 已有材料与缺口

| 材料 | 本次观察 | 还需完成 |
|---|---|---|
| DeepFRI EC | `/nas/nas6/users/wzc/benchmarks/deepfri_ec_202004/preprocessing/data/` 已有annot.tsv、FASTA及原train/valid/test名单；读取名单行数15551/1729/1919 | 保留原划分，构成标签与同一链输入；不是重新随机划分 |
| 原始结构 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/wwpdb/{中间两字符}/{pdb}.cif`；每个split前3个ID共9个路径存在 | auth链名、残基缺失和两路长度对应由实际输入适配处理；9个路径存在不证明全量可编码 |
| SaProt | T30已保存650M_AF2模型及Foldseek接线；H复制回执存在 | 用实际生产loader抽取同链残基特征；PDB实验结构不能把B-factor当pLDDT |
| GCP | `/nas/nas8/users/cqr/models/gcp-vqvae-large/checkpoints/best_valid.pth`，实际存在2545380820字节；yjx归档副本亦在 | 找回配套配置、实现与依赖，暴露量化前特征及旧离散码；不以随机GCP代替 |
| BioMatrix SFT | 旧protein_3d含离散结构表示，尚无当前SaProt所需的逐样本原结构配对入口 | 不作为本轮最快入口，不将结构生成目标倒灌为理解输入 |
| H资源 | 本次探针h01–h04每卡约40GB且计算活跃；h05–h08当时为空 | 用户已明确蛋白优先、小分子延后；使用h05空卡，DNA保持运行 |

[本次定位样例](../../../scratch/desk/protein-encoder-20261116/inventory.json)、[H探针](../../../scratch/desk/protein-encoder-20261116/h-probe.json)、[SaProt既有H回执](../maps/T30-saprot-protein3d-head/tickets/02-trainer-wiring/merge-1115/saprot-h-copy-receipt.json)。标签、序列与原划分是[DeepFRI官方任务](https://github.com/flatironinstitute/DeepFRI)的本地版本，不宣称等于SaProt论文过滤版数据。

## 第一阶段：不做CPT，检验现成表示

主任务为EC多标签功能预测。相同蛋白链、相同可用残基集合、相同训练标签、原划分、相同训练步数与超参候选；标签仅进入监督端。编码器全部冻结，离线特征只计算一次。

对照：

1. SaProt AA+3Di残基表示，masked mean pooling后训练线性多标签头。
2. 旧GCP-VQVAE encoder量化前连续残基表示，同样pooling和线性头。必须记录实际特征维度及参数量；维度不同不能宣称参数完全相等。
3. 同一SaProt权重，3Di改为其官方缺结构符号，AA保持相同，其他流程不变。用于估计结构输入贡献，不等同重新训练的纯序列模型。
4. 旧GCP离散码的频率表示加线性头，作为旧离散表示的次要诊断，不将该弱读出当完整旧LM路线。

主比较是1对2；3解释结构贡献；4区分量化损失。两类预训练目标、规模不同，结论限定为当前checkpoint系统选择，不声称架构本身的因果优劣。

预定训练头：AdamW，batch128，最多30epochs；LR候选1e-3/3e-4，两路同预算，weight decay1e-4，seeds17/42/123；只按valid主指标选超参和epoch。输入标准化统计仅取train。预算不足则所有臂以相同完成epochs报告探索性结果，不选择性延长SaProt。

主指标：test micro-AUPRC（所有蛋白×EC标签展开）；次指标macro-AUPRC及valid确定阈值后的micro-F1。报告3seed均值/标准差及蛋白为单位的配对bootstrap差值95%区间（1000次）。首轮实用优势判据：主指标绝对提升至少0.02且配对区间下界>0；否则报告无明确优势或不确定。SaProt结构贡献单独比较1对3，不合并为主胜出证据。

共同输入失败时不让两臂各自删不同样本；记录共同可编码范围及原分母，未完成全套则标为子集结果。长链不静默截断；先完成两路长度能力适配，若只能用共同长度范围，执行前固定范围并将结论限定该范围。先用每split原名单前32例做工程通路，不以此小样本精度下科学结论。

## 第二阶段：接入LM的理解能力

第一阶段只测表示，不直接证明9B问答理解改善。下一步复用相同EC任务，将输入改为AA序列+结构特征，输出EC标签文本；同一9B初始化，冻结编码器和LM，仅训练各自Adapter，保持相同中间宽度、样本暴露量和调参预算。若要比较原离散路线，再以同一9B+GCP码+同预算LoRA作独立系统对照，明确它与连续Adapter的参数差别。

今晚优先完成无CPT阶段。只有该阶段可解释且H有窗口才推进轻量SFT；暂不做CPT，避免把数据量和LM适应差异混入编码器结论。GO-MF作为后续第二任务，不能用EC一项概括所有蛋白理解能力。

## 执行边界与停止

计划第一阶段累计最多4 GPU小时（含编码、工程尝试与训练头）；这是上限不是耗时预测。先单H100完成小样本两路读取与计时，再据实估算全量是否能在上限内完成。无自动超额、无失败无限重试、不下载大模型、不停止DNA/小分子持续训练。已有评测test仅最终评分，不用于调参或CPT。

当前未启动本实验：还需完成GCP环境/接口、逐链输入及共同读出代码。H资源若持续被两组9B占满，则本实验待空卡，不能声称今晚已排上GPU。执行后在本页追加实际run-id、样本数、计时、失败与结果。

执行记录现归[蛋白编码器对照 map](../../../maps/T41-protein-encoder-comparison/map.md)；最新用户安排为蛋白优先、小分子延后，取代上文旧排队安排。
