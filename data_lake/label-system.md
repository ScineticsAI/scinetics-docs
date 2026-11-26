# 标签体系

本页定义 L3 选择表里由人或规则补充的标签：有哪些标签、取值是什么、与研发目标的关系、怎样取值、怎样修订。标签的存放格式和读入方式见[内容库与选择表](content-store.md#标签与分数侧表)；打标工作的执行说明见[打标任务书](#训练条目标签操作)。取值词表的机器可读正本在 `labels/vocab/` 下的 `skill-v1.json`、`modality-v1.json`、`topic-v1.json`、`literature-v1.json`。

## 设计原则

- **标签服务分层，分层服务目标。** 选择表按条目内容属性分层：`modality`、`topic`、`task_id` 与 `skill` 描述不同维度；L4 提供阶段视图，目标配比在训练配方。标签体系只覆盖这些分层键里需要补充的部分，不引入与配比无关的属性。
- **标签挂身份。** 键是 `logical_id`；正文被修订后标签自动继承，不重标。质量分是另一类，挂内容。
- **一键一个取值。** 每个 `(logical_id, 标签名)` 只有一行。单值标签有多个候选时按固定优先级取主标签，其余写入依据字段；多值标签（`focus`、`goal`、`entities`）不设主标签，取值按字母序以逗号连接成一个取值，与 `modality` 相同。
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
| `focus` | 研究对象，多值，见「文献的研究对象标签」 | 生命科学文献 | **打标**（任务 D） | 按蛋白、小分子、DNA/RNA、单细胞与组学等目标领域给文献配比 |
| `goal` | 目标能力，多值 | 生命科学文献 | **打标**（任务 D） | 文献讨论的性质对应目标矩阵里的哪项能力，CPT 按能力配比 |
| `doc_type`、`text_depth`、`language`、`entities` | 文献类型、正文深度、语言、实体类型 | 生命科学文献 | **打标**（任务 D） | 区分信息密度，供选择规则取舍 |

`data_form`、`modality`、`task_id` 已由构建过程确定，不需要打标；本页后面定义 `skill`、`topic` 和文献的研究对象标签。

## 与研发目标的对应

研发目标以科学理解能力及通用保留为依据，结构可作为输入，不以蛋白结构预测为目标（见[科学目标、任务与验收架构](design/design.md#科学理解目标与数据映射)）。四种建模对象是蛋白、小分子、DNA、RNA。标签与目标的关系：

- **通用能力保留** 靠 `skill`。大任务 G1（代码与终端执行、指令与数学保留）直接对应 `tool_agent`、`code`、`precise_instruction`、`math`；`reasoning`、`general_chat`、`multilingual` 保住语言与推理的广度。通用条目没有技能标签就无法按技能配比，也无法证明保留了哪项能力。
- **科学序列、功能与定量推理** 的文献语料靠 `topic`：A 组主题（蛋白、小分子、DNA、RNA、结构生物物理、生化分子生物、生物信息、合成生物）与四模态和大任务 C1–C5、P1、Q1、N1、N2 直接相关；B、C、D 组是相邻领域；E–H 组是背景。`goal_tier`（`core`/`adjacent`/`background`）写在词表里，供训练配方决定倾斜程度；L3 不做截断。
- **科学结构** 的数据主要是记录和任务，不依赖这两个标签。
- **生命科学文献按目标配比** 靠 `focus` 与 `goal`：`topic` 回答文献属于哪个学科，`focus` 回答它讲的研究对象，`goal` 回答它支撑目标矩阵里的哪项能力。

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

不赋值（`defer`）的情形：安全拒答类、硬编码身份问答、内容属科学的家族，以及无法判定的家族；这些交由条目名片条件或技能决定，不由打标者拍板。`knowledge` 保持为空。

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

## 通用数据的标注维度

通用数据（指令、对话、代码、工具轨迹）按九个维度标注，没有主标签。内容领域和语言的取值表以标注词表 `vocabulary.json` 为准，本页不重复。

| 维度 | 取值 | 选择方式 |
| --- | --- | --- |
| 内容领域 | 7 个，见词表 | 可多选；选其他科学时补充学科名称 |
| 推理需求 | `required`、`not_evidenced`、`not_applicable`、`unclear` | 单选 |
| 输出约束 | `true`、`false` | 单选 |
| 风格要求 | `concise`、`detailed`、`formal`、`informal`、`plain_language`、`persona`、`other_style` | 可多选，可为空 |
| 文本形态 | `text`、`code`、`hybrid` | 单选 |
| 任务 | `explicit`、`absent`、`unclear` | 单选 |
| 交互 | `true`、`false` | 单选；有外层用户与助手角色即为 `true` |
| 工具请求 | `real`、`simulation` | 可多选，可为空 |
| 语言 | `monolingual`、`cross_language`，加语言列表 | 模式单选，语言按实际填写 |

**写入与使用。** 九个维度都写入标签侧表（`labels.parquet`），标签名取词表里的键；其中 `data.form` 与选择表的 `data_form` 重名，在侧表里叫 `body_lang_type`。选择表不因此增加列：只有训练配比或筛选用到的维度，才经用户批准后由选择表构建器读入为列。

**来源自带的分类列不映射。** 各来源自带的 `source`、`category`、`domain` 等列取值口径不一，保留在 L1 记录里；来源身份已由选择表的 `source` 记录。这些列只在抽样核对标签时作线索，不写入标签表。

**写入与使用。** 九个维度都写入标签侧表（`labels.parquet`），标签名取词表里的键；其中 `data.form` 与选择表的 `data_form` 重名，在侧表里叫 `body_lang_type`。选择表不因此增加列：只有训练配比或筛选用到的维度，才经用户批准后由选择表构建器读入为列。

**来源自带的分类列不映射。** 各来源自带的 `source`、`category`、`domain` 等列取值口径不一，保留在 L1 记录里；来源身份已由选择表的 `source` 记录。这些列只在抽样核对标签时作线索，不写入标签表。

**单轮与多轮不打标。** 内容行的 `body_kind` 为 `messages` 时，`body` 里的消息带 `role`；数用户角色的轮次（连续的同角色消息合并为一轮，系统与工具消息不计），一轮为单轮，两轮及以上为多轮。`body_kind` 为 `text` 的内容没有轮次。该值随正文确定，需要时由正文计算，不进标签表，不进选择表。

**是不是指令数据** 由选择表的 `data_form` 回答（`instruction`、`trajectory`、`general_text` 等），它在构建时按来源确定；消息角色只说明正文是对话形式，不能据此判定指令数据。

## 文献的研究对象标签

生命科学文献（`scientific_text`）另有六个标签，与 `topic` 并列。取值只来自来源字段和确定性规则，不用模型打；覆盖不到就不赋值。通用数据不使用这组标签，两者共用 `language`。机器可读正本：`labels/vocab/literature-v1.json`（含取值、规则和映射表）。

### `focus`：研究对象（多值）

| 取值 | 范围 | 对应目标 |
| --- | --- | --- |
| `protein` | 蛋白序列、结构、功能、酶、蛋白工程 | 蛋白序列与功能 |
| `small_molecule` | 小分子、药物、代谢物、配体、化学反应 | 小分子与化学 |
| `dna` | 基因组、调控元件、变异、测序 | DNA/RNA |
| `rna` | 转录本、剪接、非编码 RNA、翻译调控 | DNA/RNA |
| `omics_cell` | 单细胞、表达谱、空间与多组学 | 单细胞与组学 |
| `materials` | 材料的结构与性质 | 材料 |
| `cell_organism` | 细胞、发育、免疫、神经、微生物、植物、生理（分子以上层次） | 背景 |
| `clinical_population` | 临床、流行病学、公共卫生 | 背景 |
| `computational_method` | 生物信息工具、生物机器学习方法 | 跨模态与科学推理 |
| `non_life` | 以上都不属于的非生命科学 | 范围外 |
| `unknown` | 没有依据；不与其他取值并存 | 不猜 |

蛋白配体复合物可同时取 `protein` 与 `small_molecule`，写作 `protein,small_molecule`。

### `goal`：目标能力（多值）

取值是[目标矩阵](../archive/experiments/maps/T14-sci-fm-survey/tickets/09-targets-benchmarks-datasets/matrix.csv)里 15 项模态能力的编号：`D1`–`D3`（DNA/RNA）、`P1`–`P3`（蛋白）、`C1`–`C3`（小分子与化学）、`S1`–`S3`（单细胞与组学）、`M1`–`M3`（材料）。文献讨论的性质属于哪项能力就取哪项，例如溶解度与脂溶性文献取 `C1`，剪接位点文献取 `D2`。不属于任何一项的不赋值。`goal` 的粒度是目标矩阵的能力，条目侧 `capability` 取核心 benchmark 表的行 ID，两者不同名也不互换。

### 其余四个标签

| 标签 | 取值 | 说明 |
| --- | --- | --- |
| `doc_type`（单值） | `research_article`、`review`、`case_report`、`short_item`、`unknown` | `short_item` 指社论、信件、评论、勘误；信息密度低 |
| `text_depth`（单值） | `fulltext`、`abstract`、`title_only` | 由条目正文长度和来源得出；只有标题的条目不与有摘要的同权 |
| `language`（单值） | `monolingual:<语言>`、`cross_language:<语言>,<语言>` | 语言用 ISO 639-1，如 `monolingual:en`、`cross_language:en,zh`；与通用数据同一维 |
| `entities`（多值） | `sequence`、`chemical_structure`、`accession`、`measurement` | 标题与摘要中出现的实体类型：核酸或氨基酸序列串、SMILES 或 InChI、数据库登录号（UniProt、PDB、GenBank、PubChem 等）、带单位的数值测量结果 |

### 取值规则

1. **来源自带字段优先**：`focus` 与 `goal` 用确定性映射表读 MeSH 主要主题词、bioRxiv `category`、pes2o `s2fieldsofstudy` 和期刊对照；映射表在 `literature-v1.json` 的 `mappings`。字段缺失或太宽时，用标题与摘要的关键词规则补充。
2. **规则须有精确率**：每条关键词规则在金标集上精确率不低于 90% 才启用；`entities` 的正则同样抽样核对。
3. **`doc_type` 取来源的出版类型字段**（如 PubMed 的出版类型）；没有此字段的来源不赋值。`language` 取来源语种字段或确定性语种检测。
4. **不用模型直接打这组标签**；规则覆盖不到的不赋值，保留空缺。
5. `topic` 与这组标签互不替代，同一篇文献可以同时有两者。

## 版本与修订

- 词表版本写在文件名里（`topic-v1.json`）。侧表的 manifest 登记所用词表版本；验证脚本按该版本检查取值。
- 新增主题或改变映射：写 `topic-v2.json`，不改 v1；已有标签仍是有效的 v1 标签，需要时再用 v2 重标。主题不改名，不再使用的主题标记为弃用。
- 词表的修订由导师批准，打标者提出修订建议并附证据（观测值、覆盖变化）。

## 不在本体系内

质量分和分档（挂内容，见侧表一节）、许可、评测筛查、划分、曝光组、准入状态；这些各有自己的来源和规则，不由打标决定。

## 训练条目标签操作

标签附在条目稳定身份 `logical_id` 上，质量分附在正文哈希上。L3 不建通用池；L4 按条目标签和准入条件选择阶段视图。

### 输入与执行

1. 固定条目表、选择表和词表版本，核对 `logical_id = item_id` 的关联范围。
2. 通用技能使用 `skill`，文献主题使用 `topic`，生命科学文献另用 `focus`、`goal`、`doc_type`、`text_depth`、`language`、`entities`；取值与冲突优先级见[标签体系](label-system.md)。只使用可回查的元数据或规则，无法判断时留空并说明。
3. 标签侧表登记身份、标签名、取值、依据与规则版本；同一身份同一标签保持唯一。正文变动后标签可以继承，质量分须重新核对正文版本。
4. 按输入分母报告已赋值、留空、冲突和失败；不得把未处理项记为完成。标签补齐不自动改变训练准入。
5. 先验证侧表键与条目表一致，再由选择构建过程绑定侧表版本；不就地改正文或冻结发布。

### 输出与检查

侧表与评分表格式见[内容库](content-store.md#标签与分数侧表)。检查取值域、唯一键、引用范围和依据可追溯性；配比、阈值和阶段消费由 L4 配方决定。

来源快照、旧命令和旧发布的定量回执保留在[原任务存档](../archive/data/v1-contract-superseded/data/v1/03-tasks-samples/labeling-task.md)，不作为当前条目构建命令。
