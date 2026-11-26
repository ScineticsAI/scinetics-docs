# 评测协议

这页规定不同 checkpoint 怎样用**同一批题、同一套评分规则**比较。当前通用运行器已加载四项选择/问答任务；代码和工具任务仍在接入中。

## 比较哪些模型

分别登记原始后训练 Qwen、实际 D1 CPT 起点和后续候选 checkpoint。每次运行记录权重、tokenizer、chat template、推理服务版本和 thinking 模式。科学词表扩展、warmup、CPT、SFT 的影响需按阶段解释。

## 一次运行怎么做

1. 固定输入版本、逐题 ID 和 quick/milestone 选择。
2. 通用四项由 EvalScope 1.13.0 加载：MMLU-Pro 使用 5-shot，其余三项 0-shot。初版候选配置为 temperature 0、输出上限 8192 tokens、seed 42、并发 4。
3. 首次基线先看截断率，再冻结最终生成预算。若修改预算，创建新协议版本并公平重跑；服务端的模板和 thinking 设置也要核对。
4. 保存每题原始输出、解析结果与评分。依次报告请求数、完成数、截断数、解析失败数、执行失败数和实际评分分母。

IFEval 主报 prompt strict，另报 instruction strict 与两种 loose；MMLU-Pro 报总体和 14 学科；MATH-500 按难度分项；GPQA 固定 Diamond 198 题。模型输出失败不能事后手工修成正确答案。

代码任务用官方 EvalPlus 0.3.1 的完整 plus_input，先接通隔离执行。BigCodeBench 固定 v0.1.4、Instruct 候选协议、依赖和超时。BFCL-v4 只评固定 9 类，单轮与多轮分别报分；不把它写成完整官方总榜。

## 怎样解释差异

基础设施缺失不能伪装成模型零分。不同任务独立报分，不把不同指标平均为单一“总能力”。优先同题配对比较相对起点的百分点变化；小子集的一两题差异不足以断言退化。阈值等基线复测后再定。

原始快照与已发布 prepared 不原地修改。下载目标由 sources.lock.json 固定，download.json 和 preparation.json 分别绑定原始文件与转换视图；变更创建新版本。数据和答案只用于评测，不加入回放训练池。GPQA 的数据许可随来源登记；MATH-500 的再分发条款仍需核对。模型已有预训练曝光未知，成绩不能证明完全无污染。

## 题目规模

quick用于开发监控，milestone用于里程碑评测。quick固定按sha256(["quick-v1",benchmark,source_id])排序选样；按学科/难度分层后保留上游原顺序。这里的quick分数不是官方全量分数。milestone是全量集合，包含quick，不能称作完全独立的最终holdout。

|任务|quick已固定|milestone|执行状态|
|---|---:|---:|---|
|MMLU-Pro|14学科×20=280|12032|输入加载通过|
|IFEval|128|541|输入加载通过|
|MATH-500|5难度×20=100|500|输入加载通过|
|GPQA Diamond|198|198|输入加载通过|
|HumanEval+|164|164|清单固定，隔离执行待接通|
|MBPP+|128|378|清单固定，隔离执行待接通|
|BigCodeBench|128|1140|清单固定，隔离执行待接通|
|BFCL-v4选定类别|9类×50=450|2040|清单固定，工具runner待接通|

当前runner只执行通用四项：quick706题，milestone13271题；MMLU另有70条validation作为5-shot示例，不能加入测试分母。其他任务的清单已登记但未挂到可执行套件。

建议先对原始后训练模型与CPT起点跑基线；随后约每1000步quick、阶段结束milestone。频率是规划，需按真实成本调整，没有创建自动GPU任务。

## 科学评测的本地数据规模

统计源：[inputs.csv](inputs.csv)，2026-10-20 输入快照。本表统计输入记录或生成请求，不是去重实体数、训练集规模或已成功评分数。

| 输入集合 | 源 task 分组数 | 输入记录 / 请求数 | 口径 |
|---|---:|---:|---|
| GUE | 28 | 81,156 | 28 端点；prom 的 all 与 tata/notata 存在集合关系，不是去重 DNA 数。 |
| BEACON | 13 | 111,377 | 历史 13 端点含 CMP/DMP；当前保留 11 端点共 96,323 请求；VDP 金标可得性另核。 |
| chebi20-cases | 2 | 13,200 | 历史预处理输入；可能包含表示变体，与其他版本/集合有重叠。 |
| extended-cases | 29 | 128,179 | 历史预处理输入；可能包含表示变体，与其他版本/集合有重叠。 |
| molinstructions-cases | 4 | 9,128 | 历史预处理输入；可能包含表示变体，与其他版本/集合有重叠。 |
| molopt-cases | 3 | 101,152 | 历史预处理输入；可能包含表示变体，与其他版本/集合有重叠。 |
| opi-format-v2-cases | 5 | 8,492 | 不同提示/格式版本不能相加为新样本；同名任务保留源协议身份。 |
| pdb-date-cases | 2 | 898 | 历史预处理输入；可能包含表示变体，与其他版本/集合有重叠。 |
| peer-cases | 5 | 6,472 | 不同提示/格式版本不能相加为新样本；同名任务保留源协议身份。 |
| peer-v2-cases | 5 | 6,472 | 不同提示/格式版本不能相加为新样本；同名任务保留源协议身份。 |
| protein-design-cases | 2 | 6,383 | 历史预处理输入；可能包含表示变体，与其他版本/集合有重叠。 |
| protein-generation-cases | 2 | 10,000 | 历史预处理输入；可能包含表示变体，与其他版本/集合有重叠。 |
| qm9-conditional-cases | 6 | 60,000 | 历史预处理输入；可能包含表示变体，与其他版本/集合有重叠。 |
| qm9-unconditional-cases | 1 | 10,000 | 历史预处理输入；可能包含表示变体，与其他版本/集合有重叠。 |
| unconditional-cases | 1 | 40,000 | 历史预处理输入；可能包含表示变体，与其他版本/集合有重叠。 |
| uspto50k-cases | 1 | 10,014 | 历史预处理输入；可能包含表示变体，与其他版本/集合有重叠。 |
| SMolInstruct | 14 | 30,344 | 14 个原始 test 文件；与其他分子 benchmark 的实体重叠未审计。 |

逐任务数见 [总任务表](tasks.md)与 [输入 CSV](inputs.csv)。任务对应关系或样本量未确认的项目不依据名字强行补数（不是说本地家族数据不存在，见 [当前待确认事项](README.md#当前待确认事项)）；结构生成的 5,000 条 seq_to_struct/struct_to_seq 输入不能自动对应全部登记生成顺序。所有 benchmark 的样本量也不能替代模型实际运行的完成数、解析数和评分数。

## 指标解释与比较边界

本页解释 [总任务表](tasks.md)中的科学指标；general 各指标的具体定义与分母直接列在总表。CSV 每一行也保存解释、方向和数据量。

| 指标 | 方向 | 含义与注意事项 |
|---|---|---|
| ACC | ↑ | 分类正确样本占全部评测样本的比例。 |
| Accuracy | ↑ | 分类正确样本占全部评测样本的比例。 |
| Precision | ↑ | 预测为正/预测标签中正确的比例；须固定标签集合与 micro/macro 聚合。 |
| Recall | ↑ | 真实正例/真实标签中被找回的比例；须固定标签集合与 micro/macro 聚合。 |
| F1 | ↑ | Precision 与 Recall 的调和平均；分类/序列配对任务须固定匹配与聚合规则。 |
| MCC×100 | ↑ | Matthews 相关系数，综合混淆矩阵；范围 −100～100，0 附近表示无相关。 |
| Macro-F1×100 | ↑ | 先逐类别求 F1，再等权平均并乘 100；少数类与多数类权重相同。 |
| EM | ↑ | 按固定规范化规则精确匹配参考答案的比例；分子规范化规则必须固定。 |
| RMSE | ↓ | 误差平方的均值再开方，对大误差更敏感；单位与目标相同。 |
| MAE | ↓ | 绝对误差的平均值；单位与目标相同，不同性质不能直接平均。 |
| METEOR | ↑ | 基于词匹配、对齐与惩罚的文本相似度；不直接证明化学事实正确。 |
| FTS | 待协议核对 | 原登记通常指分子指纹 Tanimoto 相似度；指纹类型、半径及聚合方式须核对评分器。 |
| SR | ↑ | 满足该任务预定义成功条件的比例；编辑/优化/定制生成的条件不同。 |
| Correct (S) | 待协议核对 | 保留历史指标名；S 的 strict/其他具体定义尚未核实，不能自行当作通用准确率。 |
| 2D FCD | ↓ | 生成分子与参考集合的特征分布距离；必须固定特征提取器和样本量。 |
| 3D FCD | 待协议核对 | 历史登记名称；3D 表示、特征提取及其与通常 FCD 的关系尚待评分协议核对。 |
| Family Level | 待协议核对 | 这是 fold 任务的家族级划分标签，不是完整指标定义；须补明确评分函数及分母。 |
| SuperFamily Level | 待协议核对 | 这是 fold 任务的超家族级划分标签，实际评分函数须绑定原协议。 |
| Fold Level | 待协议核对 | 这是 fold 任务的折叠级划分标签，实际评分函数须绑定原协议。 |
| Hold-Out | 待协议核对 | 这是留出集划分名称，不是指标；定位任务的实际分类指标待原协议确认。 |
| Rouge-L | ↑ | 基于最长公共子序列的文本重合度；固定分词与 P/R/F 聚合，不代表功能事实验证。 |
| PPL | ↓ | 评价语言模型对序列的困惑度；依赖评价模型、tokenizer 和长度归一化。 |
| Rep | 待协议核对 | 重复性指标的历史缩写；重复单位与计算窗口需确认后再判断尺度和方向。 |
| pLDDT | ↑ | 结构预测器的局部置信度，常用 0～100；高置信度不等于实验结构正确或有功能。 |
| PAE | ↓ | 预测对齐误差，通常以 Å 报告；是模型置信度估计，不是实验测得误差。 |
| ProTrek | 待协议核对 | 评价模型/方法名称；需明确相似度、检索还是其他得分，不能凭名称固定量纲。 |
| EvoLlama | 待协议核对 | 评价模型/方法名称；实际打分目标、聚合和方向须绑定实现。 |
| Retr. Acc | ↑ | 检索命中比例；必须指定候选池、top-k 与正确匹配定义。 |
| RMSD | ↓ | 结构对齐后对应原子位置差异的均方根，通常 Å；依赖原子选择与对齐方式。 |
| TMscore | ↑ | 按长度归一化的结构相似度，通常 0～1；须固定参考方向和对齐实现。 |
| AAR | ↑ | 逆折叠生成序列与参考序列的氨基酸恢复比例；不直接等于功能恢复。 |
| scTM | ↑ | 生成序列重新折叠后与目标/生成结构的自一致性 TM-score；依赖折叠器。 |
| scRMSD | ↓ | 重新折叠结构与目标/生成结构的自一致性 RMSD；须固定残基对应。 |
| Pearson | ↑ | 预测与目标的线性相关系数，−1～1；不能替代绝对误差。 |
| Spearman | ↑ | 预测与目标排序的相关系数，−1～1；须固定并列值处理。 |
| Global Spearman | ↑ | 在完整规定样本集合上计算秩相关；不是分组相关系数的平均。 |
| Pearson r squared | ↑ | Pearson 相关系数的平方，0～1；会丢失相关符号，不等于决定系数 R²。 |
| Pearson r squared after logit | ↑ | 按原协议对概率作 logit 变换后计算 Pearson r²；边界裁切规则须固定。 |
| Mean Pearson r squared across 3 targets | ↑ | 三个目标分别计算 Pearson r² 后平均；须保留逐目标结果与缺失规则。 |
| Mean acceptor/donor top-k accuracy | ↑ | 剪接受体/供体位点的 top-k 命中结果再聚合；k 和位置分母以原协议为准。 |
| Mean AUROC across 12 labels | ↑ | 12 个标签分别计算 ROC 曲线下面积再平均；需要连续分数，常量/缺类不能随意计零。 |
| MCRMSE | ↓ | 各目标列分别求 RMSE，再对列取平均；核对目标列、mask 和标签是否可得。 |

### 比较规则

- 比例默认先按 0～1 理解；名称中明确 ×100 的按百分制展示。实际报告必须标注尺度，不能把 0.8 与 80 当成不同结果。
- 相关系数高不等于误差小；Pearson r² 不等于决定系数 R²，且负相关平方后也可能很高。
- pLDDT/PAE 是结构模型置信度，自一致性是模型间一致程度，均不替代实验功能验证。
- Family Level、Hold-Out、ProTrek 等原始字段不是充分定义的指标。本次显式标出缺口，正式评分前要补评分函数、划分、量纲与分母。
- 各任务分别报分，不跨不同量纲或数据集平均成一个总能力分。失败、无效解析与缺失 gold 单独报覆盖，不能只报成功子集而隐去完整分母。

## 标准评测格式（scinetics-std）

可评分视图统一成一种格式，由 `/nas/nas8/users/wzc/code/scinetics-eval` 的 EvalScope 适配器直接读取，不为每个 benchmark 单独写适配。目录命名见[命名规范](../development/internal/naming.md)：内容变了升次版本，schema 变了升主版本。

| 字段 | 含义 |
|---|---|
| `id` | 样本 ID，`<视图>/<序号或原 ID>` |
| `question` | 完整 prompt，原样送模型，不再二次模板化 |
| `answer` | 参考答案字符串：分类为类别号，回归为数值，Modif 为 JSON 0/1 列表，OPI-go 为 `;` 分隔条目 |
| `split` | 固定 `test` |
| `metric` | `mcc`、`rmse`、`mae`、`pearson_r2`、`spearman`、`auroc`、`auprc`、`acc`、`rouge_l`、`f1`；EvalScope 的 benchmark 名为 `scinetics_<metric>`，一个视图只用一种指标 |
| `protocol` | `checked` 或 `unchecked`；`unchecked` 的结果报告里标"协议未核" |

每个视图一个 `<视图>.jsonl`，目录里的 `manifest.json` 记每个视图的 `n`、`metric`、`protocol`、`source`、`sha256`。分母是视图行数；解析失败的样本计入分母，不删除。回归、AUROC、AUPRC 的视图级指标只在可解析样本上算，同时报告 `valid`（可解析占比）。

现有版本在 `/mnt/nfsdata/users/wzc/datasets/`（读自各版 `manifest.json`）：`scinetics-std-v1.1` 47 个视图 107,661 行（TDC 22、PharmaBench 11、SMol 5、GUE 4、BEACON 3、OPI 2；两个 ADMET 榜分开，不混算）；`scinetics-std-v1.2` 29 个视图 88,895 行（通用四集 MMLU-Pro、GPQA-Diamond、MATH-500、IFEval，GUE 24，BEACON_ncRNA 1），v1.2 另记录沿用自 v1.1 的视图。v1.2 的 29 个视图 `protocol` 均为 `unchecked`；其 `metric` 为 `accuracy`（28 个视图：GUE 24、BEACON_ncRNA、MMLU-Pro、GPQA-Diamond、MATH-500）或 `prompt_level_strict`（IFEval），所以 `metric` 取值在上表之外还有这两个。转换脚本和逐版本差异记在 [M104 的标准化工单](../maps/M104-1121-sft-phase1-eval/tickets/03-standardize-general-and-m92/ticket.md)与[格式说明](../maps/M104-1121-sft-phase1-eval/tickets/03-v260480-chain-check/standard-format.md)。

## 通用评测：知识、数学、指令、编程与工具调用

七项通用评测的输入、状态和指标放在这一页。所有输入固定在 `/nas/nas7/AI4AI/benchmarks/general-v1/` 下；文件身份和准备过程见[评测首页](README.md#核对原始记录)，运行设置、抽样和失败处理见[评测协议](protocol.md)，实际成绩看[模型结果](../models/milestone/v0/results.md)。

读表时三点通用：表中规模是固定输入数量，**不是已完成评分的数量**；quick 是完整集的子集；同一题目的多个指标不能相加当作新题目。

| 评测 | 检查什么 | 输入 | 状态 |
|---|---|---|---|
| [MMLU-Pro](#mmlu-pro) | 跨 14 学科知识与推理 | 12,032 道 test 题 | 输入加载通过 |
| [GPQA Diamond](#gpqa-diamond) | 高难科学四选一 | 198 题 | 输入加载通过 |
| [IFEval](#ifeval) | 可程序判定的指令遵循 | 541 条提示 | 输入加载通过 |
| [MATH-500](#math-500) | 多步数学的最终答案 | 500 题 | 输入加载通过 |
| [EvalPlus](#evalplus) | HumanEval+ 与 MBPP+ 函数实现 | 164 + 378 题 | 数据已核验，隔离执行待接通 |
| [BigCodeBench](#bigcodebench) | 多库组合的 Python 编程 | 1,140 题 | 数据已核验，依赖与隔离执行待接通 |
| [BFCL-v4](#bfcl-v4) | 工具选择、参数填写、多轮状态 | 9 类 2,040 个样本或对话 | 数据已核验，运行器与模型 handler 待接通 |

“输入加载通过”的评测，模型推理和评分器执行情况以模型结果页为准。

### MMLU-Pro

给模型一道多选题，比较选项是否与参考答案一致；化学概念题和历史题分别进入各自学科统计。

- **输入**：12,032 道 test 题；另有 70 条 validation 作为 5-shot 示例，不计测试分母。
- **位置**：`prepared/v1/mmlu_pro`。**来源**：[TIGER-AI-Lab/MMLU-Pro](https://github.com/TIGER-AI-Lab/MMLU-Pro)。
- **指标**：Accuracy（↑），选项正确的题目比例；总体按题目计分，另报 14 学科，不把学科等权均值混作总体。规模 12,032 / quick 280。

### GPQA Diamond

模型从四个选项中选答案；小模型接近随机选择的 25% 时，要先判断是否存在地板效应。

- **输入**：固定 Diamond 子集 198 题。
- **位置**：`prepared/v1/gpqa_diamond`。**来源**：作者公开的 [GitHub archive](https://github.com/idavidrein/gpqa)，数据许可随来源保存。
- **指标**：Accuracy（↑），四选一答案正确比例，随机期望 25%。规模 198 / quick 198。

### IFEval

检查模型是否遵守可程序判定的指令；一条提示的所有约束都满足才计入 prompt strict 成功。

- **输入**：541 条提示；上游 split 名叫 train，本地固定作为评测输入。
- **位置**：`prepared/v1/ifeval`。**来源**：[google-research/instruction_following_eval](https://github.com/google-research/google-research/tree/master/instruction_following_eval)。
- **指标**（↑，规模均为 541 / quick 128）：

|指标|如何理解|
|---|---|
|prompt_level_strict|严格检查下，一条提示的所有指令均满足才计正确；分母是提示数|
|inst_level_strict|严格检查下满足的指令数 / 全部指令数；一题可含多条指令|
|prompt_level_loose|按官方宽松文本处理规则检查，一条提示的所有指令均满足才计正确|
|inst_level_loose|按官方宽松规则通过的指令比例；并非人工放宽要求|

### MATH-500

模型写出推导后，评分器抽取答案并判断数学等价，不比较推导文字是否相同。

- **输入**：500 题，另按五级难度分项。
- **位置**：`prepared/v1/math_500`。**来源**：[HuggingFaceH4/MATH-500](https://huggingface.co/datasets/HuggingFaceH4/MATH-500)；快照卡的许可信息仍需核对。
- **指标**：Answer accuracy（↑），固定答案抽取与数学等价判定后的正确比例，不按推理过程文字相似度计分。规模 500 / quick 100。

### EvalPlus

模型按函数说明写出可运行的 Python 代码，再用原始测试和增强测试分别判断是否全部通过。

- **输入**：HumanEval+ 164 题，MBPP+ 378 题；使用官方 EvalPlus 0.3.1 与完整 plus_input。
- **位置**：`datasets/{humaneval-plus,mbpp-plus}/`。**来源**：[evalplus/evalplus](https://github.com/evalplus/evalplus)。
- 正式评分使用官方 release 与官方 EvalPlus，保留完整增强测试，不以另存的 HF parquet 代替。隔离执行环境待接通，目前不能把代码生成当作已正式评分。
- **指标**（pass@1，↑；每题全部要求测试通过才成功，不是单元测试通过数占比）：

|指标|如何理解|完整 / quick|
|---|---|---:|
|HumanEval+ base|原始测试集上的一次生成通过率|164 / 164|
|HumanEval+ plus|包含增强测试的完整测试集上的一次生成通过率|164 / 164|
|MBPP+ base|同 HumanEval+ base|378 / 128|
|MBPP+ plus|同 HumanEval+ plus|378 / 128|

### BigCodeBench

检查需要组合多个库的 Python 编程；单次生成的代码必须通过任务测试。

- **输入**：固定 v0.1.4 的 Instruct 候选协议，完整集 1,140 题。
- **位置**：`prepared/v1/bigcodebench`。**来源**：[bigcode-project/bigcodebench](https://github.com/bigcode-project/bigcodebench)。
- **指标**：pass@1（↑），一次生成通过官方任务测试的比例；固定 Instruct、依赖、超时与执行隔离。规模 1,140 / quick 128。

### BFCL-v4

检查工具选择、参数填写和多轮状态；例如用户请求一个未提供的功能时，irrelevance 类别判断模型能否正确不调用工具。

- **输入**：固定 9 类、2,040 个样本或对话；不包含 web/memory，不能称作完整官方榜单。
- **位置**：`prepared/v1/bfcl-official`。**来源**：[gorilla / berkeley-function-call-leaderboard](https://github.com/ShishirPatil/gorilla/tree/main/berkeley-function-call-leaderboard)。
- **指标**（accuracy，↑）：单轮按官方 AST/参数匹配规则，多轮按官方多轮状态与响应检查。单轮 AST 匹配与多轮状态/响应检查衡量不同层面，不能把两者当作同一种端到端 Agent 成功率；类别名以本地固定官方包为准。

|类别|检查的能力|如何计分|完整 / quick|
|---|---|---|---:|
|simple_python|给定工具定义，生成正确的 Python 函数调用和参数|官方 AST/参数匹配，不是自由文本字符串 EM|400 / 50|
|multiple|从多个候选工具中选出所需工具并正确调用|同上|200 / 50|
|parallel|按请求生成多个可并行的调用|同上|200 / 50|
|parallel_multiple|在多个候选工具中选择并组合多个调用|同上|200 / 50|
|irrelevance|工具无法满足请求时正确不调用|遵循官方相关性评分规则|240 / 50|
|multi_turn_base|在多轮交互中完成工具任务并保持状态正确|通过官方多轮状态与响应检查的对话比例，不能用单次调用参数正确率代替|200 / 50|
|multi_turn_miss_func|所需工具缺失时作出正确处理|同上|200 / 50|
|multi_turn_miss_param|所需参数缺失时作出正确处理|同上|200 / 50|
|multi_turn_long_context|在较长上下文中保持任务信息与工具状态|同上|200 / 50|

### 通用 Agent 评测协议

#### 当前状态（2026-10-29 UTC）

本轮主流评测选型已明确为 **BrowseComp 全量1,266题 + Terminal-Bench 4.0全量66题**。两者分别衡量网页搜索与终端任务能力，Terminal-Bench不能替代搜索基准。BrowseComp使用Exa免费MCP；按用户要求，由Qwen3.5-2B作答并单独自评，必须标注同模型judge，不能直接对比强独立judge的榜单分数。TB4包含3个H100任务，涉及训练/性能评分，需要可比的独占任务GPU条件。当前仍无本轮完整分数。

依据：[BrowseComp官方说明](https://openai.com/index/browsecomp/)、[Qwen搜索评测采用情况](https://huggingface.co/Qwen/Qwen3.5-397B-A17B)、[TB4官方版本说明](https://www.tbench.ai/news/terminal-bench-4-0)。GAIA另测浏览、文件、多模态和工具综合能力，后续扩展时应单列；本轮不再将WebWalkerQA小样本作为主结果。

05:31 UTC 核验：BrowseComp 完成并自评 26/1,266 题，3 题判对，因 Exa 配额停止；TB4 的单题 oracle 已通过，但模型全量尚未启动。完整分数均未形成。接续入口为 [AgentBench+FoldBench 统一记录](../archive/experiments/records/20261028-agent-full.md)。

Terminal-Bench 官方 2.1 版本的 89 个任务源码已保存至 `/nas/nas8/users/wzc/benchmarks/Terminal-Bench-2.1`（仓库提交 `7131e4375048a0e408a8fb404b5f499d726b695b`）。该旧分支使用 Scinetics `scinetics-v0-2b-init`，与当前原版 Qwen3.5-2B 权重不同；r9 已于 10-28 16:21 UTC 失败退出，0 个有效 reward。官方说明 2.1 更新了 26 个任务，修复 2.0 中 28 个任务问题。详见[2.0 实验记录](../archive/experiments/records/20261028-agent-benchmark.md)和[2.1 基线记录](../archive/experiments/records/20261028-terminal-bench-2-1.md)，不合并版本或模型成绩。

2026-10-28 核验：**原有通用 benchmark 数据登记及单题 websearch demo，不足以说明端到端 Agent benchmark ready。** 已增加 Terminal-Bench 的固定任务执行与结果审计、WebWalkerQA 的真实搜索批量入口。Terminal-Bench 的 fix-git 已有有效 oracle 与 Qwen3.5-2B non-thinking 单题成功；这不构成完整89题基线。v2 thinking 同题运行在900秒后失败，non-thinking另一次运行因工作目录破坏中断；全部结果分别保留。Web search 的独立语义/引用评分尚待验收。

| 能力 | 入口与版本 | 就绪边界 |
|---|---|---|
| Terminal / coding agent | Terminal-Bench 2.0，官方 89 题；Harbor 0.25.0 / Terminus-2 | fix-git 的 oracle 和 Qwen3.5-2B non-thinking 均为2/2测试通过；v2 thinking为0/2测试通过，另一次non-thinking无有效评分；其余88题及全集模型成绩未验收 |
| Web search / fetch | WebWalkerQA 固定 revision，680 题；复用 websearch-lab 工具 | 已验证小规模真实搜索；固定问题、预算、响应及工具回执。独立答案和引用评分未验收，不报正式准确率 |
| Tool calling | 既有 BFCL 输入与 EvalScope | 输入登记不表示多轮服务、评分及模型基线通过；见[通用评测](README.md#通用评测) |

#### 固定条件

Terminal-Bench 用官方任务与 scorer，冻结源码 commit、全部任务文件 SHA、题目清单、agent/Harbor 版本、模型与 tokenizer 身份、推理服务和采样参数。先跑 oracle，确认测试实际执行；依赖安装失败不能被算成模型 0 分。单题 smoke、子集分数、完整 89 题分数与多次重复的榜单口径分别报告。2.0、2.1、4.0 的结果不能直接混比。

WebWalkerQA 本地协议按 SHA256(question) 排序选题，问题给模型，答案仅供评分；不提供 root_url 提示。默认 4 次调用、8 轮、每次 2K 输出。ToolHost 保存调用参数、搜索/读取结果及执行回执。此协议测开放搜索，不声称复现原论文的指定网站浏览设置。

答案正确、最终答案非空、调用成功、引用存在与引用支持是不同指标。模型只有 reasoning 而无最终答案记为 `empty_final`；长度/轮数/调用预算耗尽分别报告。语义判断必须绑定原始响应 SHA 和独立 grader 身份，未覆盖全题时 accuracy=null；不能将 URL 正则或 exact match 诊断替代正式评分。

#### 完成标准

- 固定输入、权重、提示、工具、环境和预算，能从独立输出目录复跑。
- 官方 oracle/评分器和故障分类通过；每题保留轨迹、测试报告和 reward。
- 报告原始分母、完成数、有效评分数、缺失/环境故障数，不把子集当全量。
- Web search 还需稳定配额、独立语义评分和来源支持检查；小规模免费入口不证明批量稳定性。

训练来源选型见[轨迹数据调查](../archive/data/data-lake-20261115/raw/reports/20261028-agent-trajectories.md)。任何评测问题、答案和运行轨迹均与训练数据隔离。
