# 打标任务书

本页是打标任务的唯一说明：照着做即可开工，不需要另外询问。任务分两部分：**任务 A** 给通用保持池的数据补 `skill` 标签；**任务 B** 把文献按预定义的主题词表打上 `topic`。标签体系（有哪些标签、取值、定义、映射规则）已经预先定义，见[标签体系](label-system.md)，机器可读正本在 `labels/vocab/`；本页只说明任务怎么做、交付什么、怎样验收。标签存放格式和读入规则见[内容库与选择表](content-store.md#标签与分数侧表)。

**唯一固定的是交付格式**（6.1 节）。做法、工具、脚本语言都由你选择；任务书里提到的 `label_tools.py` 等只是可选的辅助工具。

数字均来自**输入快照**：`labels/inputs/release/manifest.json` 所指的发布（选择表 615,037,754 行）。发布换新时数字会变，方法不变。

## 目录

1. [目标与原因](#1-目标与原因)
2. [不做什么](#2-不做什么)
3. [背景十行](#3-背景十行)
4. [任务 A：通用池技能标签](#4-任务-a通用池技能标签)
5. [任务 B：文献主题标签](#5-任务-b文献主题标签)
6. [交付格式、输入与验证](#6-交付格式输入与验证)
7. [金标协议（验收标准）](#7-金标协议验收标准)
8. [阶段交付与验收清单](#8-阶段交付与验收清单)
9. [约束](#9-约束)
10. [谁决定什么](#10-谁决定什么)
11. [术语表](#11-术语表)
12. [常见问题](#12-常见问题)

## 开始之前先做三件事

1. 读完第 1–3 节和[标签体系](label-system.md)（约 30 分钟）。
2. 读第 6.1 节的交付格式，并跑通 6.3 节的前两段代码，确认能读到库存表。
3. 按第 8 节做 A0：读样例、写技能定义页，交给导师确认后再进入 A1。

## 1 目标与原因

通用保持池的作用是在科学训练中保住语言、对话、数学、代码、推理、工具使用等通用能力（见[三个训练池](pools.md)）。通用池按 `skill` 分层配比，一条记录没有 `skill` 就不能准入。

输入快照中的通用池：

| 量 | 数值 | 来源 |
|---|---|---|
| 通用池行数 / token | 12,677,706 行 / 12.99B | `labels/inputs/general_skill_inventory_summary.json` |
| 已准入且 `split=train` | 1,003,469 行 / 0.44B（占 token 的 3.4%） | `labels/inputs/release/manifest.json` 的 `pool_counts` |
| 因 `skill` 缺失而待处理（HOLD）的行 | 11,258,174 行 / 11.55B（占 token 的 88.9%） | 同上汇总文件 |
| 其中 FineWeb-Edu | 9,268,156 行 / 9.59B | `general_skill_inventory.csv` |
| 其中 Dolci / Tulu 混合集的家族 | 1,989,998 行 / 1.96B | 同上 |
| 其中 OpenR1-Math（数学或推理，待规则） | 20 行 | 同上 |

**只补 `skill` 并不会让这些行准入**：快照里每一条缺 `skill` 的行同时还有 `license_unclosed`（11,258,174 行中 0 行只缺 `skill`）。要让它们准入，`skill` 和许可两项都要解决。如果 Dolci / Tulu 家族的许可也闭合（另一项决定，见第 10 节），则会有 1,786,533 行 / 1.48B token（其中 `train` 为 1.45B）从待处理变为可准入，通用池 `train` 准入量会从 0.44B 增加到约 1.89B。FineWeb-Edu 的 9.27M 行没有技能决定，也没有来源许可登记，不在这个增量里。

这决定了任务 A 的优先级：**价值在 Dolci / Tulu 的 30 个家族名（Dolci 与 Tulu 各 15 个，约 17 个实际家族）**。详细的家族表在 `general_skill_inventory.csv`。

文献侧：`topic` 只有两个粗取值（`scholarly_literature` 45.1M 行 / 79.28B token；`biomedical_literature` 34.3M 行 / 51.82B token），不能按学科平衡取材，也不能向与蛋白、小分子、DNA、RNA 相关的领域倾斜。任务 B 用预定义的 32 个主题把它们细分。

## 2 不做什么

- **不打分、不定阈值。** 分数写在另一类侧表，阈值属于 L4 配方。
- **不改 `status`、`split`、许可。** 标签不改变它们；许可闭合是单独的决定。
- **不改任何已有数据。** L1 / L2 / 内容库 / 选择表 / 发布 / 词表都只读；你的产出写在你自己的目录，不写进数据树。
- **不给 FineWeb-Edu 标 `knowledge`。** `knowledge` 技能没有来源，保持为空；FineWeb-Edu 的行保持无技能，在库存表中是“等待池/技能决定”，不是你的任务。你不得给任何行写 `knowledge`。
- **不标科学内容。** 通用池里内容属于科学的家族（例如 Dolci 的 OpenThoughts3+ Science、SciRiff，以及 OpenThoughts3 中的化学、物理子集）一律 `defer`（需要池归属决定），不写技能标签。
- **不用评测或受保护基准的内容调规则或挑例子。**
- **不把模型输出直接当标签。** 模型辅助只在规则无法覆盖、且汇报预算并获批后使用（第 9 节）。

## 3 背景十行

1. L1 保存来源记录，L2 保存科学证据，L3 把它们整理成训练资产，L4 做分词和配比（[四层](../layers.md)）。你的工作在 L3。
2. L3 有三个对象：内容库（正文，按哈希寻址，只追加）、选择表（每行一个成员，决定谁进哪个池）、发布（冻结两者的哈希）。
3. 池是选择表里的 `pool` 列，不是三份数据。通用池的 `pool` 取值是 `general_retention`。
4. 每行有两个身份：`logical_id`（这件东西，永不改变）和 `content_sha256`（正文字节的哈希，正文一变就变）。
5. 属性分两类：挂在**身份**上的（`skill`、`topic`、`modality`、`split`、许可……）正文改后不变；挂在**内容**上的（分数）正文改后要重算。
6. 所以**标签挂身份**：键是 `logical_id`。正文以后被修订，标签自动继承，不需要重标。
7. 标签写在侧表 `labels/<labeler_id>/<label_version>/`，只追加；选择表构建器按固定规则（人工 > 规则 > 模型，新版本优先）把它们读进已有的 `skill`、`topic` 列。
8. 通用池的 `skill` 有八个取值：`general_chat`、`knowledge`、`math`、`code`、`reasoning`、`multilingual`、`precise_instruction`、`tool_agent`；文献的 `topic` 有 32 个主题（8 组）。
9. 构建器里已经有一份内置的技能映射（见 4.2；代码在 `selection_v2.py` 的 `FAMILY_MAP`、`GENERAL_SKILL`）。你的标签补的是它没有覆盖的部分；侧表与内置映射不同时会被报告，不会静默覆盖。
10. 一行是否准入由许可、评测筛查、`skill` 等多项共同决定，其中 `skill` 只是一项（第 1 节的数字说明了这一点）。

## 4 任务 A：通用池技能标签

### 4.1 要产出什么

| 产出 | 内容 | 阶段 |
|---|---|---|
| 技能定义页 | 八个技能的定义、判定规则、边界案例，附你从样例里挑的真实行 | A0 |
| 家族 → 技能的映射 | 每个（来源 `source`，家族 `family`）一行：技能、依据、置信度；科学内容和不确定的记 `defer` | A1 |
| 行级规则标签 | 只针对**一个家族内技能不一致**的混合家族，用规则逐行标注 | A2 |
| 交付的侧表与覆盖、影响、金标报告 | 见 6.1、第 7 节 | A3 |

家族内技能一致时只需要家族级映射，再展开成每行一条标签（`expand-map` 可以做这件事，你也可以自己写）。`skill_alt`（备选技能）可以写在你的笔记里，不进交付物。

### 4.2 八个技能：定义、判定、例子

八个技能的定义、包含与排除、典型家族以[标签体系](label-system.md#skill通用保持池)和 `labels/vocab/skill-v1.json` 为准。下面是判定顺序的摘要，以及从输入快照挑出的真实例子（`logical_id` 即选择表主键，文本截断）。

| 技能 | 一句话 |
|---|---|
| `general_chat` | 开放式对话与协助，没有可验证答案或格式约束（no-robots、OpenAssistant） |
| `knowledge` | 事实与百科文本；**没有来源，保持为空，不得赋值** |
| `math` | 数学题求解（GSM8K、Tulu 3 Persona MATH） |
| `code` | 写、改、解释、调试程序（Python Algorithms、Persona Python） |
| `reasoning` | 逻辑谜题、算法式可验证推理（Logic Puzzles、Verifiable Reasoning） |
| `multilingual` | 家族整体设计为非英语语言能力（Aya） |
| `precise_instruction` | 带可验证格式或约束的指令遵循（Precise IF） |
| `tool_agent` | 函数调用、工具使用、智能体轨迹（Nemotron-Agentic、SWE-smith 轨迹） |

| 技能 | `logical_id` | 开头 |
|---|---|---|
| `general_chat` | `general:27ec633051cac2ba17d773257de3ab71d53a5b5070d59179e00477df9c9d5f2c` | “My work's family fun day is this weekend, and I'm in charge of planning some kind of game…” |
| `general_chat` | `dolci-instruct-sft:2e3603641d28a6500e07003ad525389e7fa95984dee56d29289cb04a8acde48b:v2:000000037653` | “How does the EU work?”（OpenAssistant） |
| `math` | `gsm8k:7a55c794554b65b1ce16c747e92b3e66fa17ce543c07958fd93bd09004d199fc:v2:000000002715` | “Marcus, Humphrey, and Darrel are bird watching…” |
| `code` | `dolci-instruct-sft:6eec9ee5f65bf64c6e4fcaf51bcf7e6823959b4020e639a112ee39fee55793ca:v2:000000088715` | “Given a list of integers provided as input, compute the sum of the cube of each number…” |
| `code` | `dolci-instruct-sft:771f6b6348694b02627e414bf4cb4d83893eef34fc2c4e5ea42652c2c8628326:v2:000000043826` | “Given a list of data items where each item is a dictionary with keys 'id', 'name', 'value'…” |
| `reasoning` | `dolci-instruct-sft:3540f583327e7f1f05b3f43c3c71f68b5f20a6856401ecb53f3e5e598f4bdf09:v2:000000133592` | “This is a logic puzzle. There are 5 houses…” |
| `reasoning` | `dolci-instruct-sft:b6d943dcef5bb93062f2e8eb7384a84a777ef50f3b7ce7116b349b81f3ab7161:v2:000000092008` | “You are given 3 items labeled from 0 to 2, and 2 sets…” |
| `multilingual` | `dolci-instruct-sft:15a9310b2f4675221439c610bde77e29f8e2a13071e7dd94f267bfc4965d6ca7:v2:000000131509` | 僧伽罗语问答（Aya） |
| `multilingual` | `dolci-instruct-sft:41bb1d6862cc8a0bf8168117bad9d8e3e858c66196009785baddbb77a1e6d485:v2:000000080639` | 古吉拉特语写信任务（Aya） |
| `precise_instruction` | `dolci-instruct-sft:6eec9ee5f65bf64c6e4fcaf51bcf7e6823959b4020e639a112ee39fee55793ca:v2:000000037317` | “Craft a complex piece of programming script that…” 带输出约束（Precise IF） |
| `tool_agent` | `nemotron-agentic:85f2172258d9863a363f8814b6d73c29302a31eb29eff8e4bc9b0cdfab5fa3e4:v2:000000010720` | 用户请求核验注册，助手发出 `<tool_calls>` |
| `tool_agent` | `swe-smith-trajectories:25c535f716d313acd41befa94bc2144578b39f1437450dd36c027b849d778d47:v2:000000001725` | “You are a helpful assistant that can interact with a computer to solve tasks…”（长轨迹） |

### 4.3 判定规则与优先级

对一个**家族**判定时，按下面的顺序，**第一条命中的就是技能**（与标签体系一致）：

1. **来源说明或字段明确给出**用途（数据集卡片、L1 的 `domain` / `source_dataset` 字段、数据集名）：采用，并把依据写进 `evidence`。
2. 家族的记录**含工具调用 / 函数签名 / 多轮轨迹** → `tool_agent`。
3. 家族的设计目的是**可验证的格式约束** → `precise_instruction`。
4. 家族主体是**数学题** → `math`；主体是**编程** → `code`；主体是**逻辑 / 算法式可验证推理** → `reasoning`。
5. 家族整体设计为**非英语语言能力** → `multilingual`。
6. 开放式对话与写作 → `general_chat`。
7. 以上都不成立、或在两项之间摇摆、或内容属于科学 → 不要猜：记 `defer` 并写明原因，交给导师。

**边界案例的处理：**

| 情形 | 做法 |
|---|---|
| 数学题里有代码（用 Python 算数学） | 看**任务目标**：目标是得到数 → `math`；目标是写出可运行的程序 → `code` |
| 多语言 vs 特定语言 | 家族设计为“多语言能力”才标 `multilingual`；一个英语家族里偶有的外语行不改变家族技能（例：OpenAssistant 里的俄语问答仍是 `general_chat`）。语言本身不是理由 |
| 带约束的指令 vs 内容类型 | Precise IF 家族整体是 `precise_instruction`，即使个别行问的是编程或外语（例：一条葡萄牙语问题加输出格式约束，仍属该家族） |
| 工具轨迹 vs 编程 | 含工具调用记录或函数签名 → `tool_agent`，即使内容是修代码（SWE-smith 轨迹） |
| 安全 / 拒答类（WildGuardMix、CoCoNot、WildJailbreak） | 没有对应的技能取值，一律 `defer` |
| 硬编码身份问答（Hardcoded Data） | 同上，`defer` |
| 同一内容在 Dolci 与 Tulu 里各有名字（例：`Tulu 3 Persona MATH` 与 `ai2-adapt-dev/personahub_math_v5_regen_149960`） | 两个名字都要有映射，且技能必须一致 |

### 4.4 方法阶梯

从便宜、可复核的开始，上一级不够才进下一级，每进一级在笔记里写明原因：

1. **文档化的来源与家族事实**：数据集卡片、论文、L1 的 `domain`、`source_dataset` 字段。目标：每个家族的技能都有一条可引用的依据。
2. **元数据字段**：L1 载荷里除正文外的字段（样例文件的 `l1_fields_json` 列，或直接读 L1）。
3. **规则**：标记词、模板句式、消息结构、语言检测等确定性规则，只用于一个家族内部技能不一致的情形。
4. **模型辅助**：只在规则无法覆盖时使用。动手前先给导师一份**预算报告**（用哪个模型、行数、token 数、耗时、占用的资源），批准后才能跑；模型标签的 `method` 记为 `model`，`confidence` 必填，且低于人工和规则标签。

不要为了提高覆盖率降低依据标准。覆盖不到的家族记 `defer`。

### 4.5 家族映射的写法（建议）

家族映射是你的工作产物，格式自定。若使用可选辅助工具 `expand-map`，建议用下面的 CSV（UTF-8，表头固定）：

```csv
source,family,skill,evidence,confidence,rule_id,action
dolci-instruct-sft,Tulu 3 Persona MATH,math,"L1 载荷 domain=Math（样例文件 l1_fields_json）；此行仅为格式示例，依据须是真实可复核的引用",1.0,,label
dolci-instruct-sft,SciRiff,,"science content: pool decision, not labelled",,,defer
```

- `source` 与 `family` 与库存表一致（`family` 可以为空，表示整个来源一个家族）；同一对键只出现一次。
- `action`：`label`（缺省）写标签；`defer` 不写标签，`skill` 必须为空，原因写在 `evidence`。
- `evidence` 不超过 300 字符，必须是可复核的依据：文件路径、字段名、数据集卡片的章节，而不是“看起来像”。
- `confidence`：依据明确时填 1.0；其余填 0–1，并在笔记里说明依据强度。

## 5 任务 B：文献主题标签

`topic` 词表（32 个主题，8 组）已预先定义，见[标签体系](label-system.md#topic文献)和 `labels/vocab/topic-v1.json`：每个主题有定义、包含、排除、目标层级（core / adjacent / background）和对应模态；文件里的 `mappings` 给出了初始的字段值映射（pes2o `s2fieldsofstudy` 及优先级、bioRxiv `category`、PubMed MeSH、期刊对照规则、关键词细化规则）。一键一值：每条文献只有一个主要主题，其余字段写进 `evidence`。没有细分标签的行保留来源级粗取值，不算未完成。

任务 B 分三个阶段：

| 阶段 | 做什么 | 交付 |
|---|---|---|
| **B0 核对并补全映射** | 1. 补全各来源观测值的完整列表（盘点表只列前 15 个）；2. 补齐 bioRxiv 66 个 `category` 中词表尚未映射的类别（临床类逐个归入 `clinical_medicine` / `epidemiology_public_health` / `pathology_diagnostics` / `pharmacology_toxicology`，或写明不赋值）；3. pes2o 的 `s2fieldsofstudy` / `extfieldsofstudy` 全部取值的映射和优先级核对；4. PubMed MeSH：见下面的说明；5. 为 pmc-common-pile 和 PubMed 中没有 MeSH 的记录建立期刊对照表，**覆盖这两类来源至少 80% 的行**，每个期刊条目有依据（期刊范围说明）；6. 逐来源测量映射覆盖率（有字段值的行 / 映射成功的行 / 无字段值的行） | 扩展后的映射表、未映射值清单、覆盖率表、期刊依据；对词表的修订建议（附证据，**只提议、不自行改词表**） |
| **B1 按映射打标** | 导师批准 B0 的映射表后，按映射表给文献行写 `topic` 标签；同一行多个字段值时按 `rank` / 优先级取第一个，全部字段写进 `evidence` | 交付格式的侧表（6.1），逐来源覆盖报告 |
| **B2 关键词细化（可选）** | 只用于把兜底主题（`life_sciences_general`、`chemistry_general`、`clinical_medicine`）细分到 A 组主题；规则是标题和摘要里的确定性关键词；**每条规则在金标集上精确率 ≥ 90% 才能启用** | 规则、每条规则的金标精确率、启用清单 |

输入：`labels/inputs/literature_metadata_inventory.csv`、`literature_metadata_notes.md`、`selection_topic_modality_by_source.csv`（各来源的字段、覆盖率、取值）。要点：

- pes2o-v3（45.1M 行）的 `metadata.s2fieldsofstudy[]` 覆盖 99.44%（抽样），缺失时用 `extfieldsofstudy`（81.57%）。
- bioRxiv 摘要集有自带的 `category`（覆盖 99.98%）；`biorxiv-europe-pmc`、`pmc-oa-xml-txt-partial` 没有学科字段，只能靠期刊或保留粗取值。
- PubMed 载荷里只有期刊；MeSH 在源 XML（`raw_record`）里，抽样中 82.38% 的记录有。记录里只有描述词名称和主要主题标记，没有树号，所以词表按**描述词名称**映射（主要主题 `MajorTopicYN=Y` 的描述词，按出现频率排序处理高频者），并报告覆盖率；词表也写明：MeSH 映射只是起点，必须按金标验证后才能采用。
- 每个字段值的行级读取：直接读 L1（6.2 节的路径和读取器），或使用 `labels/inputs/literature_field_values.parquet`（333 MB，每个文献选择表行一条，共 79,424,720 行；列：`logical_id`、`source`、`s2_fields`、`ext_fields`、`category`、`mesh_major`、`has_mesh`、`journal`；`mesh_major` 是 PubMed 源 XML 中 `MajorTopicYN=Y` 的描述词名称，`journal` 在 pmc-common-pile 中已去掉年份卷期；逐来源行数在 `literature_field_values_counts.csv`）。
- 旧段 `pmc` 的 `topic` 写了模态词，本任务不触碰它们。

词表的修订（新增主题、改映射）是**修订提案**，由导师批准后写成新版本词表（`topic-v2.json`），不改 v1；见第 10 节。

## 6 交付格式、输入与验证

### 6.1 交付格式

**这是任务里唯一固定的东西。** 其余（用什么工具、什么语言、怎么组织中间文件）自由。

一个目录 `<labeler_id>/<label_version>/`，含两个文件：

- `labeler_id`：小写字母、数字、下划线，例如 `alice_skill_rules`；`label_version`：`v1`、`v2`…… 修订写新版本，**只追加，不覆盖旧版本**。
- `labels.parquet`，列和类型如下：

| 列 | 类型 | 要求 |
|---|---|---|
| `logical_id` | string | 选择表里存在的 `logical_id` |
| `label_name` | string | `skill` 或 `topic`（侧表机制另允许 `modality`，由来源或渲染配方决定，不是本任务的内容） |
| `label_value` | string | 在词表里：`skill` 为 `labels/vocab/skill-v1.json` 的八个 id；`topic` 为 `topic-v1.json` 的 32 个 id（单值，不能逗号连接）。`topic` 的粗取值 `scholarly_literature` / `biomedical_literature` 只在 `rule_or_model_id` 以 `coarse_fallback` 开头时允许 |
| `method` | string | `rule`、`human`、`model` |
| `rule_or_model_id` | string | 生成该标签的规则 / 映射 / 模型的标识，非空 |
| `confidence` | double | 0–1，可空 |
| `evidence` | string | 不超过 300 字符，可复核的依据 |
| `labeler_id`、`label_version` | string | 与目录名一致 |

  同一个版本内，每个 `(logical_id, label_name)` 只出现一行。

- `manifest.json`，必须包含：

```json
{
 "labeler_id": "alice_skill_rules",
 "label_version": "v1",
 "input_release": {"name": "<发布名>", "manifest_sha256": "<发布 manifest 的 sha256>"},
 "code_sha256": "<生成标签的脚本（或脚本归档）的 sha256>",
 "file": "labels.parquet",
 "file_sha256": "<labels.parquet 的 sha256>",
 "row_count": 123456,
 "vocab_version": {"skill": "v1"},
 "coverage": {"rows_by_label_name": {"skill": 123456}},
 "value_domains": {"skill": ["code", "general_chat", "math"]},
 "method": "一段话：标签怎么产生的，没做什么"
}
```

`input_release.manifest_sha256` 必须等于 `labels/inputs/release/manifest.json` 的 sha256（也在该目录的 `SHA256` 文件里）；`row_count` 与文件行数一致；`file_sha256` 是文件实际哈希；`vocab_version` 给出每种 `label_name` 用的词表版本，并且对应的 `labels/vocab/<name>-<version>.json` 必须存在；`value_domains` 要覆盖文件里实际出现的取值。

**交付流程：** 你把这个目录写在你自己的目录下（建议 `~/work/<labeler_id>/<label_version>/`；`labels/` 对你是只读的，你没有写权限，也不需要），把路径告诉导师。导师运行 `label_tools.py validate`，退出码 0 即验收通过，并把目录安装到 `labels/<labeler_id>/<label_version>/`。你也可以先自己跑 `validate`（6.4）自检。

### 6.2 数据与参考路径（只读）

下列路径都可以直接读取，**全部只读，不要修改**（你对 `labels/` 没有写权限；任务书和标签体系的副本在 `labels/docs/`）：

| 对象 | 路径 |
|---|---|
| 数据根 | `/nas/nas3/users/wzc/datasets/three-pools-v1/`（下文记为 `$B`） |
| 输入发布（最终版） | `$B/releases/<发布名>/`：`manifest.json`、`content/<segment>/`（指向内容库段目录的符号链接）、`exclusions*.jsonl` |
| 选择表 | `$B/selection/<发布名>/selection.parquet`（615,037,754 行，约 50 GB；列：`logical_id`、`content_sha256`、`segment`、`pool`、`provenance`、`data_form`、`source`、`modality`、`topic`、`skill`、`task_id`、`split`、`exposure_group`、`parent_ids`、`status`、`quality_tier`、`quality_score`、`n_chars`、`n_tokens_text`、`l2_evidence_status`、`benchmark_screen`、`license`、`domain`、`hold_reason`、`l2_scope`）。按列、按 `pool` / `source` 过滤读取，不要整表载入 |
| 内容库 | `$B/content-v1/<segment>/` 与 `$B/content-v2/<source>/<provenance>-v<N>/`。每个段目录：`segment.json`（清单）、`index.parquet`（分片内行组的哈希范围）、`part-*.parquet`；内容行的列：`content_sha256`、`body_kind`（`text` / `messages`）、`body`、`source_refs`（JSON，含 `family`、`l1_path`、`record_id`）。行按 `content_sha256` 升序，点查先查 `index.parquet` 再读一个行组 |
| 通用池 L1 | 目录 `/nas/nas3/users/wzc/datasets/l1-v3-general/`；目录 `_catalog` 是读取器的入口。读取器：`/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3/reader.py`，用环境变量 `L1_V3_CATALOG=/nas/nas3/users/wzc/datasets/l1-v3-general/_catalog` 后 `reader.read_record(record_id, columns='core')`，`payload` 里有除正文外的原始字段（如 Dolci 的 `domain`、`source_dataset`、`id`） |
| 文献 L1 | 内容行 `source_refs` 里的 `path`（例如 `/nas/nas3/users/wzc/datasets/pes2o-v3/l1/.../records/part-*.parquet`、pmc-common-pile 在 `nas5`、PubMed 与 bioRxiv 在 `nas2`），是普通 parquet，列 `record_id`、`payload`（结构体）、`raw_record`（源字节） |
| 标签根 `$L` | `$B/labels/`（你的主目录下的 `~/labels` 是指向它的只读链接）：`inputs/`（方便输入）、`vocab/`（词表）、`_template/`（一行示例）、`README.md`；交付后的侧表在 `$L/<labeler_id>/<label_version>/` |

选择表主键 `logical_id` 的形式因来源不同而不同（例如 `dolci-instruct-sft:<record_id>`、`general:<hash>`），一律以选择表为准。

### 6.3 方便输入（`$L/inputs/`，只读）

这些是导师从输入快照预先生成的，省去重复的重读取；你也可以直接读上面的原始数据自己算。

| 文件 | 内容 |
|---|---|
| `general_skill_inventory.csv` | 每个（来源，家族）一行：行数、token、当前技能状态（`mapped` / `unmapped` / `ambiguous`）、状态分布、待处理原因分解、“若只补技能能否准入”的反事实 |
| `general_skill_hold_reasons.csv`、`general_skill_inventory_summary.json` | 原因逐项计数、汇总数字 |
| `_index/general_rows_index.parquet` | 通用池每行一条（约 0.5 GB）：`logical_id`、`content_sha256`、`segment`、`pool`、`source`、`family`、`l1_dataset`、`record_id`、`data_form`、`skill`、`status`、`hold_reason`、`split`、`n_tokens_text` 等 |
| `general_skill_samples.parquet` | 分层样例：68 个（来源，家族）各至多 40 行，共 2,407 行（1.7 MB），含正文前 3,000 字符和 L1 原始字段 |
| `gold_candidates_skill.parquet`、`gold_template.csv` | 金标候选 400 条（0.4 MB）与填写模板（第 7 节）；与样例互不相交 |
| `literature_metadata_inventory.csv`、`literature_metadata_notes.md`、`selection_topic_modality_by_source.csv` | 任务 B 的字段盘点、说明、当前取值 |
| `release/manifest.json`、`release/SHA256` | 输入发布 manifest 的副本及其 sha256（`81485321e909c289551eea2853d5c60091e73c2e15162cff6e2e9136190c93d9`） |

样例与金标候选的列：`logical_id`、`content_sha256`、`source`、`family`、`l1_dataset`、`record_id`、`data_form`、`n_tokens`、`skill_current`、`status_current`、`hold_reasons_current`、`split`、`text`（前 3,000 字符，对话渲染为 `[角色] 内容`）、`l1_fields_json`（L1 载荷中除正文外的原始字段）；样例另有 `stratum_rows`（该家族总行数）。

环境（读文件用的 Python；`PYD` 另带 duckdb，可选辅助工具需要它）。你的工作区是自己的主目录下的 `~/work`（`W`）；没有这两个环境时，用 `pip install pandas pyarrow duckdb` 装一个自己的也可以。

```bash
PYA=/nas/nas8/users/wzc/envs/scinetics-cpt-tf590/bin/python   # pandas + pyarrow
PYD=/nas/nas8/users/wzc/envs/scinetics-data/bin/python        # pyarrow + duckdb，运行 label_tools.py
B=/nas/nas3/users/wzc/datasets/three-pools-v1
L=$B/labels
R=$L/inputs/release                                           # 输入发布 manifest 的副本目录
T=/nas/nas8/users/wzc/code/scinetics-data/ops/pool_mvp_v1/label_tools.py   # 同目录的 sidecar.py 一起用
W=~/work                                                      # 你的工作区和交付目录（可写）
```

读库存表并确认第 1 节的数字：

```bash
$PYA - <<'EOF'
import pandas as pd
L = "/nas/nas3/users/wzc/datasets/three-pools-v1/labels/inputs"
inv = pd.read_csv(f"{L}/general_skill_inventory.csv")
inv["family"] = inv["family"].fillna("")      # 空家族 = 整个来源一个家族
print(len(inv), "families")
u = inv[inv.skill_state != "mapped"]
print("rows needing a skill:", u.rows_with_skill_reason.sum())
print("rows that become ADMIT with the skill label alone:", inv.rows_admit_if_skill_labelled.sum())
print("... with skill + family licence closed:", inv.rows_admit_if_skill_and_family_license_closed.sum())
print(u.sort_values("n_tokens", ascending=False)[["source", "family", "n_rows", "n_tokens", "skill_state"]].head(12).to_string(index=False))
EOF
```

读行索引（按来源取列，不要整表读入）：

```bash
$PYA - <<'EOF'
import pyarrow.parquet as pq
L = "/nas/nas3/users/wzc/datasets/three-pools-v1/labels/inputs"
t = pq.read_table(f"{L}/_index/general_rows_index.parquet",
                  columns=["logical_id", "source", "family", "skill", "status", "hold_reason", "n_tokens_text"],
                  filters=[("source", "=", "dolci-instruct-sft")]).to_pandas()
print(len(t), "dolci rows;", t.family.nunique(), "families")
print(t.groupby(["family", t.skill.fillna("(none)")]).size().sort_values(ascending=False).head(8))
EOF
```

读样例：

```bash
$PYA - <<'EOF'
import pandas as pd, json
a = pd.read_parquet("/nas/nas3/users/wzc/datasets/three-pools-v1/labels/inputs/general_skill_samples.parquet")
print(a.groupby(["source", "family"]).size().head())
r = a[a.family == "Tulu 3 Persona MATH"].iloc[0]
print(r.logical_id, r.skill_current, r.status_current)
print(json.loads(r.l1_fields_json))      # 原始字段：domain、source_dataset、id ...
print(r.text[:500])
EOF
```

按哈希点查内容库的一行（通过 `index.parquet` 只读一个行组），并读 L1 记录：

```bash
$PYD - <<'EOF'
import os, sys, bisect, json
import pyarrow.parquet as pq
B = "/nas/nas3/users/wzc/datasets/three-pools-v1"
seg = f"{B}/releases/<发布名>/content/dolci-instruct-sft/verbatim-v1"      # 即 content-v2 下同名段
a = pq.read_table(f"{B}/labels/inputs/general_skill_samples.parquet", columns=["content_sha256", "source", "record_id", "l1_dataset"],
                  filters=[("source", "=", "dolci-instruct-sft")]).slice(0, 1).to_pylist()[0]
h = a["content_sha256"]
idx = sorted(pq.read_table(f"{seg}/index.parquet").to_pylist(), key=lambda r: r["min_sha"])
i = bisect.bisect_right([r["min_sha"] for r in idx], h) - 1
t = pq.ParquetFile(f"{seg}/{idx[i]['file']}").read_row_group(idx[i]["row_group"]).to_pylist()
row = next(r for r in t if r["content_sha256"] == h)
print(row["body_kind"], row["body"][:120].replace("\n", " "), row["source_refs"][:120])
os.environ["L1_V3_CATALOG"] = "/nas/nas3/users/wzc/datasets/l1-v3-general/_catalog"
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3")
import reader
rec = reader.read_record(a["record_id"], columns="core")
print(rec["dataset"], list(rec["payload"].keys()))     # 较早入库的来源（如 gsm8k）是旧版记录，没有 payload，只有 raw_record
EOF
```

### 6.4 可选辅助工具

`label_tools.py` / `sidecar.py` 是现成的辅助，**不是必须使用的**。你可以用任何自己顺手的工具生成交付物，只要满足 6.1。需要时：

```bash
# 家族映射 CSV（4.5）展开成每行一条的技能标签，并自动写好 manifest
$PYD $T expand-map --map <family_map.csv> --index $L/inputs/_index/general_rows_index.parquet \
    --out $W/<labeler_id>/v1 --labeler-id <labeler_id> --version v1 --release $R --code <生成标签的脚本>
# 给你自己写出的 labels.parquet 补全 manifest 的机械字段（行数、哈希、取值域、词表版本）
$PYD $T seal $W/<labeler_id>/v1 --release $R --code <脚本> --method "<说明>"
# 校验：退出码 0 才算通过
$PYD $T validate $W/<labeler_id>/v1 --release $R --selection $L/inputs/_index/general_rows_index.parquet
# 覆盖：每个池、来源有多少行得到了标签
$PYD $T coverage $W/<labeler_id>/v1 --release $R --selection $L/inputs/_index/general_rows_index.parquet
# 任务 B：从词表生成初始映射表，再按映射表展开成 topic 标签（并做覆盖检查）
$PYD $T topic-seed --vocab $L/vocab/topic-v1.json --out <映射表.csv>
$PYD $T expand-map --label-name topic --map <映射表.csv> --fields <literature_field_values.parquet> \
    --out $W/<labeler_id>/v1 --labeler-id <labeler_id> --version v1 --release $R --code <脚本> --min-coverage pes2o-v3=0.9
```

- `--release $R` 只读 manifest 副本，`--selection` 指向行索引（或任意含 `logical_id` 列的 parquet），所以这些命令不需要读 50 GB 的选择表。对完整选择表的校验由导师在验收时运行（去掉 `--selection`）。
- 文献主题标签（任务 B）自检时把 `--selection` 指向 `$L/inputs/literature_field_values.parquet`（含全部文献行的 `logical_id`）；通用池技能标签用行索引。一个版本只放一种 `label_name`，两种标签分别交付。
- `seal` 的 `labeler_id`、`label_version` 取自交付目录名（`…/<labeler_id>/<label_version>`），目录名按 6.1 取好再运行。
- 词表目录默认 `labels/vocab`；交付目录放在数据树之外时仍按这个默认目录校验，也可以用 `--vocab-dir` 指定。
- 主题映射表列：`source,field,value,topic,rank,evidence,confidence,action`；`field` 取 `s2_fields`、`ext_fields`、`category`、`mesh_major`、`journal`；同一行有多个候选时取 `rank` 最小者（并列时按字段优先级、位置）；`topic` 必须是词表里的 32 个 id 之一；`expand-map` 在映射表里出现词表外 id、重复键、缺少依据，或低于 `--min-coverage` 时直接报错，并写出 `topic_mapping_coverage.csv`（每个来源有字段值的行 / 映射成功的行）和 `topic_unmapped_values.csv`（未映射值及行数）。
- `validate` 检查：文件和清单齐全；`labeler_id` 只含小写字母、数字、下划线；技能不得为 `knowledge`；FineWeb-Edu 的行不得带技能；列名和类型；必填列非空；`label_name`、`method`、取值在对应词表内；`topic` 单值；粗取值必须标记；置信度在 0–1；证据不超长；同一版本内 `(logical_id, label_name)` 唯一；清单行数、文件哈希、输入发布哈希、`vocab_version`（对应词表文件必须存在）与实际一致；目录名与清单一致；所有 `logical_id` 都在选择表中。

### 6.5 给导师：生成输入与验收

输入由 `label_tools.py make-inputs` 在资源执行器上生成（需要 duckdb、读内容库，属于重读取）；发布换新时重跑：

```bash
$PYD $T make-inputs --release <发布目录> --out $L/inputs \
     --steps index,inventory,gold,samples,literature --seed 20261111 --per-stratum 40 --cap 6000 --gold-n 400 \
     --memory 48GB --threads 12
```

步骤顺序固定（先 `gold` 再 `samples`，两者互不相交）。输出：样例、金标候选、行索引和文献元数据清单。任务 B 需要的逐行字段值文件用 `--steps literature_fields` 生成，可用 `--sources` 分来源并行（各来源写部分文件），再用 `--steps literature_fields_merge` 合并。逐来源行数等于选择表和内容段的行数；合并后可随机抽样与直接读 L1 的结果核对。重跑后同步更新 `release/manifest.json` 副本及其 `SHA256`，并重新生成 `labels/_template/`。

验收：对交付目录运行 `validate`（不带 `--selection`，用完整选择表），退出码 0 后安装到 `$L/<labeler_id>/<label_version>/`。

### 6.6 与选择表构建的衔接（给构建者）

侧表本身不改选择表。读入发生在**下一次选择表构建**时，不在本任务内。接入点（`ops/pool_mvp_v1/selection_v2.py`）：

- `cmd_part` 中，行循环结束、`# --- evidence joins` 之后、逐行调用 `decide(...)` 之前：加载已钉住的侧表，对每行调用 `sidecar.resolve_labels`（以内置映射为 `builtin` 回退，`domains` 来自词表文件），把解析结果写进 `cols["skill"]`、`cols["topic"]`、`cols["modality"]`（并同步 `skill_why`，使有了技能的行不再因 `skill_unmapped` 待处理）；再把分数按 `content_sha256` 写进 `cols["quality_score"]`、`cols["quality_tier"]`（它们不进入 `decide`）。
- `cmd_old`（旧段）在循环调用 `decide` 之前同样处理。
- `build_release` 把所用每份侧表的 `manifest.json` 哈希写进发布 manifest（`sidecars` 字段），使发布可复现。
- 冲突报告（`resolve_labels` 返回的 `conflicts`）写进构建输出，不静默处理。

## 7 金标协议（验收标准）

金标集用来**估计**标签的准确率，不用于调规则。这一节是**验收标准**，不规定你用什么工具。

1. 金标候选 400 条（`labels/inputs/gold_candidates_skill.parquet`），从所有无技能的通用行中**均匀随机**抽取（固定种子 20261111），不含 FineWeb-Edu，且与样例互不相交。
2. 在你的规则定稿（映射和脚本冻结，记下哈希）**之前不得打开**金标候选的文本。冻结之后才能标金标。
3. 标注者两位：实习生（标全部 400 条）和导师（标其中 100 条，`gold_template.csv` 的 `double_labelled=1`）。两人**独立**标，互不看对方的结果。
4. 每条的取值：八个技能之一、`defer`（科学内容或需要池决定）、`unclear`（读完仍无法判定）；`knowledge` 不是可选值。
5. 一致性：在 100 条双标上报告 Cohen’s kappa、一致率、混淆矩阵。**提议阈值：kappa ≥ 0.7**，低于则先对着分歧修订第 4.2 节的定义，再对另一批新抽样重标，不得直接改标签凑一致。
6. 分歧由导师裁定，裁定结果即金标。
7. 评估：把你的标签对金标行给出的技能与金标比较，**逐技能**报告：样本数、准确率、Wilson 95% 区间、混淆矩阵；覆盖不到的行单列“未覆盖”，不计入准确率但必须报告比例。
8. **接受阈值（提议）**：家族级标签要求每个家族 100% 有文档化依据；行级规则标签在金标上每个技能的准确率 ≥ 90%，且该技能的金标样本数 ≥ 20；样本数不足的技能只报告，不判定通过，并标明需要追加金标。
9. 任务 B 的同类标准：B2 的每条关键词规则，在该规则命中行的随机样本（至少 30 条，固定种子，两人标注）上精确率 ≥ 90% 才能启用；B1 的映射本身用逐来源 200 行随机抽样（固定种子）与导师的主题判断对照，一致率报告并不低于 90%（提议）。

计算示例（工具自由；下面用 pandas，把自己的标注文件放在 `$W/gold_done.csv`，列同 `gold_template.csv`；`gold_ref` 为导师裁定后的最终金标，`pred` 为你的标签给出的技能）：

```bash
$PYA - <<'EOF'
import os, pandas as pd, numpy as np
g = pd.read_csv(os.path.expanduser("~/work/gold_done.csv"), keep_default_na=False)   # 即 $W/gold_done.csv
d = g[(g.double_labelled == 1) & (g.skill_mentor != "") & (g.skill_intern != "")]
labels = sorted(set(d.skill_intern) | set(d.skill_mentor))
cm = pd.crosstab(d.skill_intern, d.skill_mentor).reindex(index=labels, columns=labels, fill_value=0)
n = cm.values.sum(); po = np.trace(cm.values) / n
pe = (cm.sum(1).values * cm.sum(0).values).sum() / n**2
print("n=%d agreement=%.3f kappa=%.3f" % (n, po, (po - pe) / (1 - pe)))
print(cm)

def wilson(k, n, z=1.96):
    p = k / n; c = p + z * z / (2 * n); s = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - s) / (1 + z * z / n), (c + s) / (1 + z * z / n)

# 逐技能准确率：需要 gold_ref 与 pred 两列
if {"gold_ref", "pred"} <= set(g.columns):
    for s, x in g[g.pred != ""].groupby("gold_ref"):
        k = int((x.pred == x.gold_ref).sum()); lo, hi = wilson(k, len(x))
        print("%-20s n=%3d acc=%.3f [%.3f, %.3f]" % (s, len(x), k / len(x), lo, hi))
EOF
```

## 8 阶段交付与验收清单

| 阶段 | 交付 | 验收 |
|---|---|---|
| **A0 读入与定义页** | 1. 读完本页和标签体系，复述第 1 节的关键数字；2. 技能定义页（八个技能，各附至少 2 个你从样例里自己挑的真实行与判定理由）；3. 边界案例清单（本页没覆盖的情形） | 导师确认定义，A0 通过前不开始标注 |
| **A1 家族映射** | 覆盖库存表里**全部**未映射家族的映射，每个家族要么给出技能要么 `defer`；每个家族的依据来源；对内置映射的核对结果 | 每个标签都有可复核的依据；Dolci 与 Tulu 同名家族技能一致；无 `knowledge`；科学内容、安全 / 拒答、硬编码问答为 `defer` |
| **A2 行级规则** | 仅针对技能不一致的混合家族：脚本、规则说明、每条规则的覆盖与反例；若无混合家族，写明“无”并给出核对方法 | 代码可复现（含哈希）；规则不依赖评测内容；未获批准不使用模型 |
| **A3 交付与影响** | 按 6.1 交付的侧表（`validate` 通过）；金标评估（第 7 节）；覆盖与影响表：每个技能的行数、token 数；“只补技能”和“技能 + 许可闭合”两种情形的准入影响；仍未处理的家族及原因 | 金标阈值判定；影响表数字可由文件重算 |
| **B0 核对并补全映射** | 见第 5 节：完整观测值列表、补齐的映射表、未映射值清单、逐来源覆盖率、期刊对照（覆盖 pmc-common-pile 与无 MeSH 的 PubMed ≥ 80% 的行）、词表修订提案 | 导师批准映射表；覆盖率可由文件重算 |
| **B1 按映射打标** | 按 6.1 交付的 `topic` 侧表（`validate` 通过）；逐来源覆盖报告；逐来源抽样核对 | 一致率达标（第 7 节第 9 点） |
| **B2 关键词细化（可选）** | 规则、金标精确率、启用清单 | 每条启用的规则精确率 ≥ 90% |

通用验收清单（每个交付都要满足）：

- [ ] 每个数字来自保存的文件，写明来源路径、分母和范围（全量还是抽样）。
- [ ] 没有被静默丢弃的失败项：无法判定的行 / 家族单独列出，不计入分子也不当作 0。
- [ ] 所有产出可复现：代码、种子、输入哈希、输出哈希都在清单或笔记里。
- [ ] 没有用金标行调规则；金标冻结前后的哈希记录在笔记里。
- [ ] 没有修改任何已有数据文件。
- [ ] 侧表通过 `validate`（退出码 0）。
- [ ] 没有 `knowledge` 标签，没有对 FineWeb-Edu 和科学内容家族写技能标签。

## 9 约束

- **只读：** 所有已有数据、词表、`labels/inputs/` 都是只读的；你的产出写在你自己的目录，交导师安装。
- **可复现：** 每个标签结果有生成它的代码和该代码的哈希；随机操作必须有固定种子。
- **评测隔离：** 不使用评测集或受保护基准的内容来调规则或挑例子；发现样例里疑似评测内容时报告，不继续使用。
- **预算先行：** 任何模型标注都先交预算报告并获批；预算包括模型、行数、token 数、耗时和资源。
- **不占用集群：** 重计算的规模和占用的节点、核数、内存以导师批准的为限；一次只占一个节点的一份 CPU 租约，租约被占就换节点或稍后再试，不去抢。
- **不提交 git：** 文档和代码的提交由导师决定。
- **不确定就问：** 本页没说的、依据不够的、你觉得需要放宽标准的，一律写进笔记交给导师，不自行决定。

## 10 谁决定什么

| 事项 | 默认做法 | 谁决定 |
|---|---|---|
| FineWeb-Edu 的技能 | 不标 `knowledge`，`knowledge` 保持为空；FineWeb-Edu 的行保持无技能，不是实习生任务 | 固定 |
| 文献 `topic` 词表 | 预先定义（`topic-v1`）；词表的修订是**修订提案**，由导师批准后写成新版本（`topic-v2.json`），不改 v1，已有标签仍是有效的 v1 标签 | 已定 / 导师批准修订 |
| 技能词表 | 八个取值固定；新增取值同样走修订提案和新版本 | 导师 |
| 安全 / 拒答家族、硬编码身份问答 | `defer`，不写标签 | 固定 |
| 科学内容家族是否换池 | 保持 `defer`，不写标签 | 导师 |
| Dolci / Tulu 家族的许可何时闭合（NC 许可是另一件事，与技能无关） | **默认不闭合**，是独立于本任务的导师 / 用户决定；影响表同时给出“只补技能”和“技能 + 许可闭合”两种情形 | 导师 / 用户 |
| OpenR1-Math 20 行是 `math` 还是 `reasoning` | `defer` | 导师 |
| 是否允许模型辅助标注及其预算 | 不允许；规则不足时提交预算报告 | 导师 |
| 金标 kappa 与准确率阈值 | 第 7 节提议值 | 导师 |
| 文献 `topic` 是否单值 | 单值；是否两层由导师决定 | 固定 / 导师 |
| PubMed MeSH 的描述词到主题的映射依据（树号表） | 先按描述词名称映射并报告覆盖率 | 导师 |
| 旧段 `pmc` 的 `topic` 写了模态词 | 本任务不触碰 | 固定 |
| 侧表读入选择表的时机 | 由负责构建的驱动者在下一次选择表构建时接入（见 6.6） | 驱动者 |

## 11 术语表

| 术语 | 含义 |
|---|---|
| L1 / L3 | 来源记录层 / 训练资产层（[四层](../layers.md)） |
| 通用保持池 `general_retention` | 保住通用能力的数据，按 `skill` 分层 |
| `logical_id` | 一条记录的稳定身份，永不改变；标签的键 |
| `content_sha256` | 正文字节的哈希，正文一变就变；分数的键 |
| 选择表 | 每个成员一行，决定谁进哪个池、状态和各属性 |
| 发布 | 冻结选择表和内容库哈希的 manifest；输入快照是其中一次 |
| `status` | `ADMIT`（准入）/ `HOLD`（待处理）/ `REJECT`（拒绝），由多项规则决定 |
| 家族 `family` | 混合数据集里的子集名，来自来源记录的 `source_refs`；Dolci 和 Tulu 各有一套名字 |
| 侧表 | 只追加的标签或分数文件加清单，位于 `labels/` 和 `scores/` |
| 词表 | `labels/vocab/` 下的 `skill-v1.json`、`topic-v1.json`、`modality-v1.json`，带版本号 |
| 金标集 | 人工双标的小样本，用来估计规则准确率 |

## 12 常见问题

**补了技能为什么行还是待处理？** 准入由许可、评测筛查、技能等多项共同决定。快照里缺技能的行同时缺许可，补技能一项不会改变状态（第 1 节）。

**我必须用 `label_tools.py` 吗？** 不必须。唯一固定的是 6.1 的交付格式；工具、语言、中间文件自由。

**我的交付目录需要放在数据树里吗？** 不需要，也写不进去。写在 `~/work/<labeler_id>/<label_version>/`，把路径告诉导师；导师校验并安装。

**家族名在 Dolci 和 Tulu 里不一样怎么办？** 两个名字各写映射，技能必须一致，库存表里可以看到两套名字的行数（内容大量重复）。

**一个家族里大部分是数学，少数是别的怎么办？** 家族级仍按主体标，少数用行级规则，或在 A3 影响表里报告为已知误差；超过金标阈值允许的比例就要拆成行级规则。

**样例文件太大或打不开？** 文本已截断为前 3,000 字符；用 `pyarrow` 的 `columns=` 只读需要的列，行索引按 `filters=` 取来源。

**我找到了数据集卡片说用途，但与内置映射矛盾？** 不要改内置映射；在笔记里写明矛盾，标签里照实写你的依据，侧表与内置映射不同时构建会报告，由导师裁定。

**可以直接用大模型把 1,990,000 行都标一遍吗？** 不可以。先家族级，再规则，模型辅助需要预算报告和批准。

**词表里没有合适的主题，或我想改映射？** 不要自己加。把观测值、覆盖变化写成修订提案交给导师；批准后是新版本词表。

**一条文献跨几个学科怎么办？** 单值：按映射表的 `rank`（pes2o 按词表的 precedence）取第一个，全部字段写进 `evidence`。

**发现数据里有错误（正文错乱、疑似评测内容）？** 记录 `logical_id` 和现象，交给导师，不自己修改，也不继续用于规则。

**`validate` 报错怎么办？** 看输出里的 `errors`，每条指明哪项检查。不要手改清单的哈希，用 `seal` 或自己重新计算。

**这份任务书和实际情况不符？** 以实际文件和发布 manifest 为准，把差异写进笔记交给导师。
