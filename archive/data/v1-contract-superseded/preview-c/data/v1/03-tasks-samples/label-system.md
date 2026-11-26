# 标签体系

本页定义 L3 选择表里由人或规则补充的标签：有哪些标签、取值是什么、与研发目标的关系、怎样取值、怎样修订。标签的存放格式和读入方式见[内容库与选择表](content-store.md#标签与分数侧表)；打标工作的执行说明见[打标任务书](../../../../../../../data_lake/03-tasks-samples/labeling-task.md)。取值词表的机器可读正本在 `labels/vocab/` 下的 `skill-v1.json`、`modality-v1.json`、`topic-v1.json`。

## 设计原则

- **标签服务分层，分层服务目标。** 选择表按条目内容属性分层：`modality`、`topic`、`task_id` 与 `skill` 描述不同维度；阶段选择和配比在 L4。标签体系只覆盖这些分层键里需要补充的部分，不引入与配比无关的属性。
- **标签挂身份。** 键是 `logical_id`；正文被修订后标签自动继承，不重标。质量分是另一类，挂内容。
- **一键一值。** 每个 `(logical_id, 标签名)` 只有一个取值；多个候选时按固定优先级取主标签，其余写入依据字段。
- **只用有出处的信息。** 标签来自来源说明、元数据字段或确定性规则；模型辅助只在规则无法覆盖时使用，且低于人工和规则。覆盖不到就不赋值，不猜。
- **取值有版本。** 词表有版本号；新增或修改取值写新版本，旧版本的标签仍按其版本有效；不原地改名。

## 标签总表

| 标签 | 取值 | 作用对象 | 谁来补 | 研发目标里的作用 |
| --- | --- | --- | --- | --- |
| `data_form` | `scientific_text`、`database_record`、`pure_sequence`、`sequence_text_pair`、`interleaved`、`instruction`、`trajectory`、`general_text` | 全部 | 来源和渲染配方决定 | 形态内可比的前提 |
| `modality` | `protein`、`small_molecule`、`dna`、`rna` | 科学内容的序列/分子/记录 | 来源和渲染配方决定；文献不填 | 四模态覆盖 |
| `task_id` | 任务合同里的小任务 | 任务条目 | 任务构造决定 | 任务覆盖与验收 |
| `skill` | 八个技能，见下 | 通用技能条目 | **打标**（任务 A） | 保住通用能力：对话、数学、代码、推理、多语言、指令遵循、工具使用 |
| `topic` | 32 个细分主题，见下 | 文献（科学内容 `scientific_text`） | **打标**（任务 B） | 让文献按领域平衡，向四模态相关领域倾斜 |

`data_form`、`modality`、`task_id` 已由构建过程确定，不需要打标；本页后面只定义 `skill` 和 `topic`。

## 与研发目标的对应

研发目标以科学理解能力及通用保留为依据，结构可作为输入，不以蛋白结构预测为目标（见[科学目标、任务与验收架构](../../../../../../../data_lake/design/training-map.md)）。四种建模对象是蛋白、小分子、DNA、RNA。标签与目标的关系：

- **通用能力保留** 靠 `skill`。大任务 G1（代码与终端执行、指令与数学保留）直接对应 `tool_agent`、`code`、`precise_instruction`、`math`；`reasoning`、`general_chat`、`multilingual` 保住语言与推理的广度。通用条目没有技能标签就无法按技能配比，也无法证明保留了哪项能力。
- **科学序列、功能与定量推理** 的文献语料靠 `topic`：A 组主题（蛋白、小分子、DNA、RNA、结构生物物理、生化分子生物、生物信息、合成生物）与四模态和大任务 C1–C5、P1、Q1、N1、N2 直接相关；B、C、D 组是相邻领域；E–H 组是背景。`goal_tier`（`core`/`adjacent`/`background`）写在词表里，供 L4 配方决定倾斜程度；L3 不做截断。
- **科学结构** 的数据主要是记录和任务，不依赖这两个标签。

## `skill`（通用技能条目）

取值固定为八个，不增减。机器可读正本：`labels/vocab/skill-v1.json`（含包含与排除、典型家族）。

| 取值 | 定义 | 对应目标 | 不属于 |
| --- | --- | --- | --- |
| `general_chat` | 开放式对话与一般协助：问答、写作、建议、闲聊，没有可验证的确定答案或专门格式约束。 | G1 通用保留：开放式对话与协助 | 带可验证格式约束（→ precise_instruction）；以做题为主（→ math/code/reasoning） |
| `knowledge` | 事实与百科类知识文本。没有来源，保持为空；取值保留给将来的知识类来源。 | G1 通用保留：事实与百科知识 | 不得赋给任何现有来源，包括 FineWeb-Edu |
| `math` | 数学题求解：应用题、代数、竞赛题，目标是得到数或证明。 | G1 通用保留：数学 | 目标是写出可运行程序（→ code）；逻辑谜题（→ reasoning） |
| `code` | 写、改、解释、调试程序；编程题与算法题。 | G1 通用保留：代码 | 含工具调用或函数签名的多轮轨迹（→ tool_agent） |
| `reasoning` | 逻辑谜题、算法式可验证推理、多步推导，主体既不是数学计算也不是编程。 | G1 通用保留：推理 | 数学计算为主（→ math）；编程为主（→ code） |
| `multilingual` | 目的就是非英语语言能力的数据，家族整体设计为多语言。 | G1 通用保留：多语言 | 英语家族里偶有的外语行；语言本身不是理由 |
| `precise_instruction` | 带明确、可验证的格式或约束的指令遵循（字数、格式、关键词等）。 | G1 通用保留：指令遵循 | 只是普通指令、没有可验证约束（→ general_chat） |
| `tool_agent` | 函数调用、工具使用、智能体轨迹（多轮，带工具调用记录）。 | G1 通用保留：代码与终端执行、工具使用 | 单轮纯文本代码题（→ code） |

判定顺序（第一条命中的为技能）：
1. 来源说明或字段明确给出用途
2. 含工具调用/函数签名/多轮轨迹 → tool_agent
3. 可验证的格式约束 → precise_instruction
4. 数学 → math；编程 → code；逻辑/算法式推理 → reasoning
5. 整体设计为非英语 → multilingual
6. 开放式对话与写作 → general_chat
7. 其余、摇摆或内容属科学 → 不赋值（defer）

不赋值（`defer`）的情形：安全拒答类、硬编码身份问答、内容属科学的家族，以及无法判定的家族；这些交由池归属或技能决定，不由打标者拍板。`knowledge` 保持为空。

## `topic`（文献）

两层：八个组、32 个主题。每篇文献只有一个主要主题；有细分标签的行写细分主题，没有的行保留来源级粗取值（`scholarly_literature`、`biomedical_literature`），它们不属于细分词表。机器可读正本：`labels/vocab/topic-v1.json`（含包含与排除、映射表）。

| 组 | 主题 | 目标层级 | 对应模态 | 定义 |
| --- | --- | --- | --- | --- |
| A 分子与结构生命科学（与四模态直接相关） | `protein_science` | core | protein | 蛋白质的结构、功能、折叠、酶学、蛋白工程与设计 |
| A 分子与结构生命科学（与四模态直接相关） | `small_molecule_chemistry` | core | small_molecule | 小分子的化学与药物化学：合成、性质、构效关系、配体与药物发现 |
| A 分子与结构生命科学（与四模态直接相关） | `dna_genomics` | core | dna | DNA、基因组、基因调控、测序与基因组分析 |
| A 分子与结构生命科学（与四模态直接相关） | `rna_biology` | core | rna | RNA 的功能与调控：mRNA、非编码 RNA、剪接、翻译调控、RNA 结构 |
| A 分子与结构生命科学（与四模态直接相关） | `biophysics_structural_biology` | core | protein | 生物大分子的物理性质与结构测定：晶体学、冷冻电镜、NMR、分子模拟 |
| A 分子与结构生命科学（与四模态直接相关） | `biochemistry_molecular_biology` | core | — | 分子水平的生化与分子生物学：代谢、信号转导、蛋白-核酸机制 |
| A 分子与结构生命科学（与四模态直接相关） | `bioinformatics_computational_biology` | core | — | 生物信息学与计算生物学：算法、数据库、系统生物学与建模 |
| A 分子与结构生命科学（与四模态直接相关） | `synthetic_biology_bioengineering` | core | — | 合成生物学与生物工程：基因线路、代谢工程、生物制造 |
| B 细胞、系统与生物体 | `cell_biology` | adjacent | — | 细胞结构与过程：细胞周期、运输、细胞器、细胞通讯 |
| B 细胞、系统与生物体 | `developmental_biology` | adjacent | — | 发育与干细胞：胚胎发育、分化、再生 |
| B 细胞、系统与生物体 | `genetics_evolution` | adjacent | — | 遗传与进化：群体遗传、进化生物学、系统发育 |
| B 细胞、系统与生物体 | `microbiology_virology` | adjacent | — | 微生物与病毒：细菌、真菌、病毒学、微生物组 |
| B 细胞、系统与生物体 | `immunology` | adjacent | — | 免疫学：先天与适应性免疫、抗体、免疫调控 |
| B 细胞、系统与生物体 | `neuroscience` | adjacent | — | 神经科学：神经元、环路、认知与行为的生物学基础 |
| B 细胞、系统与生物体 | `plant_agricultural_biology` | adjacent | — | 植物生物学、农业与食品科学 |
| B 细胞、系统与生物体 | `physiology_anatomy` | adjacent | — | 生理与解剖：器官系统功能与结构 |
| B 细胞、系统与生物体 | `cancer_biology` | adjacent | — | 癌症生物学：肿瘤发生、微环境、癌症基因组 |
| B 细胞、系统与生物体 | `life_sciences_general` | adjacent | — | 生命科学（无法细分时的兜底）：来源只给出‘生物学’而没有更细字段 |
| C 医学与临床 | `clinical_medicine` | adjacent | — | 临床医学：疾病、诊断、治疗与临床研究 |
| C 医学与临床 | `pharmacology_toxicology` | adjacent | small_molecule | 药理与毒理：药物作用、药代动力学、毒性 |
| C 医学与临床 | `epidemiology_public_health` | adjacent | — | 流行病学与公共卫生 |
| C 医学与临床 | `pathology_diagnostics` | adjacent | — | 病理与诊断：病理机制、诊断技术与生物标志物 |
| D 化学与材料 | `chemistry_general` | adjacent | small_molecule | 综合化学：有机、无机、分析、物理化学 |
| D 化学与材料 | `materials_science` | background | — | 材料科学 |
| E 物理、数学与计算 | `physics` | background | — | 物理学 |
| E 物理、数学与计算 | `mathematics_statistics` | background | — | 数学与统计 |
| E 物理、数学与计算 | `computer_science` | background | — | 计算机科学与通用机器学习 |
| F 工程与技术 | `engineering` | background | — | 工程与技术 |
| G 生态与地球环境 | `ecology_zoology` | background | — | 生态、动物学与古生物 |
| G 生态与地球环境 | `environmental_earth_science` | background | — | 环境、地球与地理科学 |
| H 心理、社会科学与人文 | `psychology` | background | — | 心理学与行为科学 |
| H 心理、社会科学与人文 | `social_sciences_humanities` | background | — | 社会科学与人文：经济、商业、教育、社会、政治、法律、历史、哲学、语言、艺术 |

### 取值规则

1. **来源自带的学科字段优先**，用确定性映射表转成主题：pes2o-v3 的 `s2fieldsofstudy`（缺失时 `extfieldsofstudy`）、bioRxiv 的 `category`、PubMed 的 MeSH 主要主题词（解析源 XML）。映射表在 `topic-v1.json` 的 `mappings`。
2. **多值取主标签。** pes2o 的多个学科按 `precedence` 取第一个；全部字段写入依据。`Biology` 只有在没有更细字段时才落到 `life_sciences_general`。
3. **没有学科字段的来源**（pmc-common-pile、没有 MeSH 的 PubMed、biorxiv-europe-pmc、pmc-oa）用期刊对照表覆盖高频期刊；覆盖不到的不赋值，保留粗取值。
4. **关键词细化是可选的第二步**：只把兜底主题（`life_sciences_general`、`chemistry_general`、`clinical_medicine`）细分到 A 组；每条规则在金标集上精确率不低于 90% 才启用。
5. **不用模型直接打 `topic`**，除非规则无法覆盖并且导师批准预算。

## 版本与修订

- 词表版本写在文件名里（`topic-v1.json`）。侧表的 manifest 登记所用词表版本；验证脚本按该版本检查取值。
- 新增主题或改变映射：写 `topic-v2.json`，不改 v1；已有标签仍是有效的 v1 标签，需要时再用 v2 重标。主题不改名，不再使用的主题标记为弃用。
- 词表的修订由导师批准，打标者提出修订建议并附证据（观测值、覆盖变化）。

## 不在本体系内

质量分和分档（挂内容，见侧表一节）、许可、评测筛查、划分、曝光组、准入状态；这些各有自己的来源和规则，不由打标决定。
