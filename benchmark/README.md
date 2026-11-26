# Benchmark 全库目录与阶段选择

本目录登记科学、通用与Agent评测的输入、指标和协议。**全库覆盖与12月4日阶段候选分开**：全库保留暂缓和历史项，阶段表不代替全库，也不表示全部已可运行。模型分数仍由模型结果页维护。

## 全库按模态与任务查找

| 类别 | 登记范围与阅读入口 | 当前边界 |
|---|---|---|
| DNA | [任务与指标](tasks.md#dna)：GUE七类显示任务、28源端点；[科学核心候选](core-benchmark-v1.md)另含GenomicBenchmarks/NT | 81,156历史请求，显示名和源端点聚合待定；不是去重DNA数 |
| RNA | [BEACON全部端点与诊断](tasks.md#rna--beacon-评测)：SSP、SSI、SPL、APA、ncRNA、Modif、MRL、VDP、PRS、CRI-On、CRI-Off | 当前11端点96,323请求；CMP/DMP另2历史项各7,527。暂缓项仍可见 |
| 分子与反应 | [完整任务表](tasks.md#分子-1d)：名称转换、性质、描述、编辑/优化、反应、问答；[指标取舍](biomatrix.md) | 低优先级/诊断不删除，分母按来源与表示分别保留 |
| 分子3D | [完整任务表](tasks.md#分子-3d)与[科学核心候选](core-benchmark-v1.md)：条件/无条件生成、QM9/ATOM3D、rMD17 | 输入坐标、输出结构与属性回归分开；候选不代表已评分 |
| 蛋白 | [完整任务表](tasks.md#蛋白序列)：序列功能、结构、生成与文本；[BioMatrix协议边界](biomatrix.md) | OPI、CLEAN、DeepFRI、DeepLoc等保留各版本；结构顺序与专属输入仍有缺口 |
| 跨实体 | [完整任务表](tasks.md#跨实体)：PDBBind、BindingDB、PPI；[核心候选](core-benchmark-v1.md)补充跨模态诊断 | 不混用2019/2020、1D/3D、PEER/ATOM3D分母 |
| 全原子结构 | [FoldBench](tasks.md#foldbench全原子生物分子结构预测)：9类、1,522组装体 | 原记录完整参考结构和模型适配未闭合；核酸三维/蛋白—核酸等暂缓仍登记 |
| 通用知识/数学/指令 | [MMLU-Pro](protocol.md#mmlu-pro)、[GPQA](protocol.md#gpqa-diamond)、[IFEval](protocol.md#ifeval)、[MATH-500](protocol.md#math-500) | 输入加载通过，不等于本轮已评分 |
| 编程与工具 | [EvalPlus](protocol.md#evalplus)、[BigCodeBench](protocol.md#bigcodebench)、[BFCL-v4](protocol.md#bfcl-v4) | 隔离执行或工具运行器待接通；BFCL为选定9类 |
| Agent | [搜索与终端协议](protocol.md#通用-agent-评测协议)：BrowseComp、Terminal-Bench 4.0；2.0/2.1、WebWalkerQA历史单列 | 版本、模型和judge不同不混分；无本轮完整成绩 |

## 12月4日阶段候选

目标是新9B显著优于1009版9B SFT step11688。科学候选、3D候选、通用护栏及扩展诊断见[阶段完整表](phase1-benchmarks.md)（53行含多视图，非53个独立官方任务；[CSV](phase1-benchmarks.csv)）。RNA阶段仅ncRNA、MRL、Modif、APA四项，全RNA库仍为11当前＋2历史端点。

主端点、显著性阈值与护栏判据尚待冻结；已有OPI功能描述/GO首批配对协议各4,562固定请求，不等于独立实体数。本轮不恢复暂停计算，FoldBench、Terminal-Bench和暂缓端点不自动变成12月4日硬门。

## 阅读与计量

[任务指标明细](tasks.md)、[指标解释](protocol.md#指标解释与比较边界)、[输入规模](protocol.md#科学评测的本地数据规模)、[通用协议](protocol.md)、[科学核心候选与来源](core-benchmark-v1.md)均为根目录主题页。CSV/JSON保留机器字段；多个视图可能指向同一任务，记录数不能相加为独立评测数。

## 如何理解这里的数字

旧索引为 148 条；当前以 `tasks.csv` 的实际 149 条为准。团队提到的“123 个指标、100+ 任务”是另一套精简口径，目前尚未逐项对齐。记录行数、源端点数、输入请求数和最终评分数不能互换。

数据文件存在，只说明找到了输入；还要确认任务身份、划分、提示、输出解析和评分器，才可以比较模型。遇到无效输出时，报告原始分母、完成数和有效子集；缺失分数不能写成 0。

## 测量规则

固定输入快照、任务划分、模型 checkpoint、提示与解码设置、输出解析和评分器后，分别报告原始输入数、完成数、解析有效数、有金标数及实际评分数。全量主指标因无效输出或协议缺失而不能定义时记为 `null`，有效子集得分另列，并说明缺失原因；不能把 `null` 当作 0，也不能只报有效子集。

## 状态含义

| 状态 | 在本目录的含义 | 下一步 |
|---|---|---|
| 输入已定位 | 找到来源文件、快照或题目清单；不保证显示任务已有专属输入。 | 核对任务 ID、划分、样本身份与数量。 |
| 输入加载通过 | 运行器能按固定清单读入该项；不表示已生成模型输出或完成评分。 | 固定模型、提示、解码及评分器，保存运行回执。 |
| 协议待确认 | 任务映射、指标、金标或比较规则仍不充分。 | 补齐协议并核验评分分母；暂不发布可比较分数。 |
| 成绩已登记 | 对应模型结果页记录了具体 checkpoint、协议、运行覆盖与分数。 | 按同一协议比较，并披露缺失与失败。 |

## 当前待确认事项

下表列出仍妨碍正式评分或解释分母的四类问题；逐行状态见 [tasks.csv](tasks.csv)，输入定位见[科学评测](README.md#科学评测)。

| 范围 | 已定位的输入 | HOLD 原因与解除条件 |
|---|---|---|
| GUE：PD、CPD、SS、TF_H、TF_M、EMP、CV | [28 个源端点](/nas/nas7/AI4AI/benchmarks/scientific-v1/prepared/GUE) | 显示名与源端点、子集重叠和聚合规则未确定；逐项映射并核对分母后解除。 |
| MoleculeQA Application | [Usage 输入](/nas/nas7/AI4AI/benchmarks/scientific-v1/prepared/legacy/extended-cases.jsonl)，含 1,198 条双表示输入 | Application 与原始 Usage 的对应未确认；确认任务身份后再填其分母。 |
| 蛋白结构理解及六种结构/序列生成顺序 | [相关生成家族输入](/nas/nas7/AI4AI/benchmarks/scientific-v1/prepared/legacy/protein-generation-cases.jsonl) | 专属输入、前缀、生成顺序和独立/联合协议未逐项对应；完成映射后解除。 |
| 3D Molecule–protein Interaction / PDBBind v2020 | [PDBBind timesplit 363 专项](/nas/nas7/AI4AI/benchmarks/scientific-v1/external/historical-results/pdbbind-timesplit363-v1) | 专项与 v2020 的版本、划分及评分分母未核同；完成版本对照后解除。 |

这里的 HOLD 只表示这四类**显示任务的正式评分或解释仍有缺口**，不是判定家族输入不存在。`task_id_status=unmapped` 表示权威任务 ID 未正式对应，`count_status=task_denominator_pending` 表示显示任务的分母未确认。结果需分别报输入记录数、模型完成数、解析有效数和实际评分数；指标缺失或为 `null` 时不填零分。

## 下一步

以下是恢复评测后的接续顺序；当前暂停未解除。先完成上表的任务与输入映射，再验收评分器和训练数据污染隔离。通用任务按[评测协议](protocol.md)接通尚未运行的执行环境；具体模型结果在 [v0](../models/milestone/v0/results.md)、[init](../models/init.md#init-模型通用评测2b--9b) 和[1205](../models/milestone/1205/README.md#1205-评测结果) 分开登记。

可评分视图走 `scinetics-std` 格式和 `/nas/nas8/users/wzc/code/scinetics-eval` 的 EvalScope 适配器，见[标准评测格式](protocol.md#标准评测格式scinetics-std)。旧的 `python -m scinetics.benchmark` 统一入口（xux catalog）已不再使用。

机器表：[任务指标表](tasks.csv)、[科学输入端点](inputs.csv)、[阶段完整表](phase1-benchmarks.csv)、[通用数据位置](general-catalog.csv)；可评分视图的统一格式见[标准评测格式](protocol.md#标准评测格式scinetics-std)。FoldBench 与 Agent 版本清单已归档到 [旧 catalog](../archive/benchmark/catalog-20261123/supplemental-tasks.csv)。同一评测可出现在不同视图，计数不能相加当作独立评测数。已接通的四项通用任务使用 EvalScope 1.13.0。其余条目的启动条件在入口中显示，T50 与原适配器记录用于接续输入、模型接口和评分。

## “evidence”指什么

旧记录里的 evidence 指文件哈希、运行回执、原始预测或评分输出，用来核对一句结论的来源；它不是另一篇需要阅读的正文。现在这些材料只在相关页面末尾或机器表格中保留入口，阅读从上面的任务说明开始即可。

## 阅读类型

[指标解释](protocol.md#指标解释与比较边界)说明指标的意义；[任务参考](tasks.md)和各基准专页定义输入、分母与评分接口；[通用协议](protocol.md)用于执行核对。模型成绩由 models 的结果页维护，避免在本目录建立另一份成绩总表。

## 科学评测

所选理解能力、生成诊断与通用护栏的完整范围见[科学理解核心 benchmark 清单](core-benchmark-v1.md)，其中按来源列出协议缺口与 held-out 登记要求。

这里汇总 DNA、RNA、分子、蛋白和跨实体任务的已有输入。2026-10-20 完成了文件盘点、NAS7 快照和哈希核对；**没有在这次盘点中运行模型或生成新分数**。当前重点是把显示任务、真实输入和评分规则接起来。

广域研究路线保留BioMatrix与FoldBench，12月4日阶段目标另见上文；DNA/RNA序列、调控、功能与性质也为必须覆盖范围；核酸二级/三维与蛋白—核酸结构本版暂缓；[BioMatrix指标选择建议](biomatrix.md)区分官方协议、项目主指标与诊断项。

### 评测怎样产生分数

从某个任务的固定划分读取 `cases`；以 `source_id` 对齐独立保存的 `scorer-labels`；保存模型原始输出，再解析并评分。`train-exemplars` 仅在协议允许时做提示示例，不计入测试分母。文件哈希只能证明快照身份一致，不能证明参考标签正确。

以 GUE 的 `GUE/EMP/H3/test/1` 为例：这是一个二分类请求，输出先检查是否属于两类，再与同 ID 标签比较；端点分数按规定计算 MCC 或 Macro-F1。RNA 的结构输出还要检查长度和括号合法性，具体见 [BEACON](tasks.md#rna--beacon-评测)。

### 目前有哪些输入

| 领域 | 已定位的来源 | 已知规模和用途 | 还需确认 |
|---|---|---|---|
| DNA | GUE | 28 个端点，81,156 条输入请求 | PD、CPD 等显示名如何对应源端点及聚合规则 |
| RNA | [BEACON](tasks.md#rna--beacon-评测) | 当前保留 11 个端点、96,323 条请求；历史另有 CMP、DMP | 各端点评分和有效分母；[初始诊断](tasks.md#历史诊断)为历史观察 |
| 分子 | SMolInstruct、CheBI-20、USPTO50K、MolOpt、MoleculeQA 等 | 名称转换、性质、生成、问答；SMolInstruct 有 14 个原始 test 文件 | 表示版本可能重叠；Application 与 Usage 的对应 |
| 分子 3D | QM9 条件/无条件输入 | 坐标和性质生成 | raw/mmff、几何工具和评分权重 |
| 蛋白 | OPI、protein-design、pdb-date 等 | 序列、结构、设计、功能 | 输入任务身份、生成顺序和结构评分依赖 |
| 全原子结构预测 | [FoldBench](tasks.md#foldbench全原子生物分子结构预测) | 9 类任务、1,522 个组装体；源码、目标 CSV 与示例已下载 | 完整参考结构尚未落盘，2B 结构输出适配及官方 scorer 未验收，无模型分数 |
| 跨实体 | PEER、PDBBind 专项 | 分子—蛋白与蛋白—蛋白关系 | random/holdout、v1/v2、timesplit 与 v2020 的版本对应 |

以上是输入来源，不等于所有显示任务均有专属数据或运行器。逐来源文件、划分与数量见 [inputs.csv](inputs.csv)，按集合汇总见 [输入规模](protocol.md#科学评测的本地数据规模)；仍有缺口的任务见 [当前待确认事项](README.md#当前待确认事项)。不同表示、提示版本和旧快照可能覆盖同一实体，不能把全部记录直接相加当作去重样本量。

### 运行与存储

评测代码从 [AI4AI/evaluation](/nas/nas8/users/wzc/code/AI4AI/evaluation/README.md) 进入；具体模型分数归对应的[模型结果](../models/milestone/v0/results.md)。历史 baseline 只在核对原协议后复用。训练数据中出现同名任务，不代表它是独立测试集；训练与评测重叠仍需单独审计。

输入快照在 `/nas/nas7/AI4AI/benchmarks/scientific-v1/`：`prepared/` 是固定输入和标签，`metadata/` 放历史清单，`external/` 指向大型原始资产或历史结果。external 是目录链接，依赖原路径，并非备份。已复制 214 个文件，约 813 MiB，其中 124 个对照历史 manifest 哈希；其余核对源和目标内容。完整文件身份见 [inventory.json](/nas/nas7/AI4AI/benchmarks/scientific-v1/inventory.json)和[快照回执](../archive/benchmark/catalog-20261123/snapshot-receipt.json)。

当前最重要的未决工作是任务 ID 与源输入映射、评分器验收、训练污染审计，以及历史版本间的协议可比性。输入收集脚本 [snapshot.py](../archive/benchmark/catalog-20261123/snapshot.py) 只用于复制和核对，不是评测运行器。

## 通用评测

这组评测观察知识、指令、数学、编程和工具调用能力。对照对象包括原始后训练模型、CPT 起点和后续 checkpoint；具体成绩见 [v0 模型结果](../models/milestone/v0/results.md)与 [init 模型结果](../models/init.md#init-模型通用评测2b--9b)。输入位于 `/nas/nas7/AI4AI/benchmarks/general-v1/`，后续运行走 [统一评测入口](README.md#下一步)。

### 选哪个评测

| 能力 | 评测 | 测什么 | 当前状态 |
|---|---|---|---|
| 知识与推理 | [MMLU-Pro](protocol.md#mmlu-pro) · [GPQA Diamond](protocol.md#gpqa-diamond) | 跨学科知识、高难科学问答 | 输入加载通过 |
| 指令遵循 | [IFEval](protocol.md#ifeval) | 格式、关键词等可核验约束 | 输入加载通过 |
| 数学 | [MATH-500](protocol.md#math-500) | 多步求解后的最终答案 | 输入加载通过 |
| 编程 | [HumanEval+ / MBPP+](protocol.md#evalplus) · [BigCodeBench](protocol.md#bigcodebench) | 函数实现、多库编程 | 输入已核验，隔离执行待接通 |
| 工具调用 | [BFCL-v4](protocol.md#bfcl-v4) | 选工具、填参数、多轮状态 | 输入已核验，工具运行器待接通 |

这里的“输入加载通过”不代表模型推理或评分已完成。8 个登记项共对应 21 条指标；同一题可能贡献多个指标。[任务表](tasks.md)解释分母和指标，[评测协议](protocol.md)说明对照、抽样及失败处理。

### 两种评测规模

**quick** 是固定子集，用于开发期间观察变化；**milestone** 是完整集合，包含 quick，不能视为独立留出集。当前通用运行器已加载 MMLU-Pro、IFEval、MATH-500、GPQA：quick 共 706 题，milestone 共 13,271 题。其他四项已固定题目清单，但执行环境尚未接通。各项数量见[评测协议](protocol.md#题目规模)。

### 核对原始记录

[catalog.csv](general-catalog.csv)列出每项数据的位置和就绪状态。下载文件的来源、版本和哈希见[下载回执](/nas/nas7/AI4AI/benchmarks/general-v1/receipts/download.json)，样本 ID 与转换结果见[准备回执](/nas/nas7/AI4AI/benchmarks/general-v1/receipts/preparation.json)，最终准入以[最终回执](/nas/nas7/AI4AI/benchmarks/general-v1/receipts/FINAL_RECEIPT.json)为准。

首次 milestone 输入检查误用了 quick 缓存，只加载 706 题；修复缓存隔离和逐项数量检查后，milestone-v2 加载 13,271 题。旧记录不得用作全量输入已加载的证明。这些回执供追溯文件与运行身份，不是额外的评测结果页。
