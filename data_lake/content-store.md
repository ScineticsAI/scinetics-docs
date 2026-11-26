# L3 内容库与选择表

概念对应：L3 有三个对象：内容库（含条目表，条目由锚点、刻面、配方组成）、选择表（tier、标签、分数、准入状态；名片是条目表行与选择表列的视图）、发布（含覆盖核对，分母为 L1 单元 manifest 的记录数）；不变的在内容库，会变的在选择表；标签挂身份，分数挂正文哈希。L3 无池，阶段池只在 L4。

内容库按正文哈希寻址，选择表维护可变的准入、分数、标签和划分，发布冻结内容与选择引用。训练条目另以条目表保存锚点、刻面引用和渲染配方。上位约定见[数据分级契约](design/tiering-contract.md)。条目的组织、锚点与渲染见[训练条目](training-item.md)：条目由 L1/L2 引用和配方重放，`logical_id` 等于 `item_id`；训练池在 L4 按阶段划分。

## 设计理念

- **正文只存一份。** 条目选择条件、分层和分数都是索引上的列，不产生内容副本。
- **内容只追加，不修改。** 修改等于新增一个版本，再由选择表切换指向。
- **会变的东西放在最便宜改的地方。** 打分、分层、准入状态都在选择表，改它们不触碰正文。
- **发布可复现。** 发布钉住具体的内容哈希，之后的任何修改都不影响它。

## 三个对象

| 对象 | 存什么 | 可变性 |
|---|---|---|
| 内容库 | 训练正文，按内容哈希寻址 | 只追加 |
| 选择表 | 按条目身份关联：位置、分层、分数、split、状态 | 可变，按版本发布 |
| 发布 | manifest，钉住内容库文件哈希和选择表哈希 | 冻结 |

阶段池在 L4 按条目名片条件形成。训练用的导出文件由“选择表 + 内容库”生成，属于可删除重建的缓存。

## 身份

| 字段 | 含义 | 何时改变 |
|---|---|---|
| `logical_id` | 这件东西的稳定身份 | 永不改变 |
| `content_sha256` | 正文字节的哈希：文本取原文，对话取 `messages` 和 `tools` 的规范 JSON | 正文任何改动 |

一个 `logical_id` 下可以有多个内容版本。选择表引用 `content_sha256`。

## 分段

内容库按段组织。一个段 = 一个来源 × 一种来历 × 一个配方版本，命名为 `<来源>/<来历>-v<N>`，写完不可变。

| 来历 | 含义 | 例子 |
|---|---|---|
| `verbatim` | 原文照录 | `pmc/verbatim-v1` |
| `rendered` | 规则把记录字段渲染为文本，可重放 | `chebi/rendered-v1` |
| `generated` | 新生成，带证据引用 | `science-task/<task_id>/generated-v1` |
| `rewritten` | 模型改写原文，登记父对象 | `pmc/rewritten-v1` |

每个段的清单登记：配方名和版本、代码哈希、输入的 L1/L2 版本、行数、文件哈希。

## 段的物理布局

一个段是一个目录：

```text
<来源>/<来历>-v<N>[.patch<K>]/
  segment.json      清单
  index.parquet     分片内每个行组的哈希范围
  part-00000.parquet, part-00001.parquet, …
```

- **文件格式**：Parquet，zstd 压缩，每个分片不超过 1 GB，行组约 4096 行；行按 `content_sha256` 升序排列。
- **内容行的列**：`content_sha256`、`body_kind`（`text` 或 `messages`）、`body`、`source_refs`。对话的 `messages` 与 `tools` 以规范 JSON 存入 `body`，哈希口径同“身份”一节。池、`split`、分层、分数不进内容行，只在选择表。
- **去重**：同一段内同一 `content_sha256` 只存一行；哪些 `logical_id` 引用它，只记在选择表。
- **点查**：选择表按 (`segment`, `content_sha256`) 定位；读取时先查 `index.parquet` 的哈希范围得到分片和行组，再解这一个行组。不存字节偏移，所以重写分片不要求更新选择表。
- **整段读取**：按段内顺序流式读取，导出不依赖点查。
- **清单字段**：`segment`、`kind`（`full` 或 `patch`）、`parent_segment`（增量段填写）、`provenance`、`rows`、`files`（名称、字节数、行数、SHA256）、`sort_key`、`compression`、`row_group_size`、`recipe`（名称、版本、代码哈希）、`inputs`（L1、L2 版本）。
- **写入**：先写临时文件，校验后改名；清单最后写入，清单存在才算段写完。

## 规则渲染配方

`rendered` 来历的正文由确定性模板从 L1 记录生成，不用模型，同样输入得到同样字节。配方带名称和版本，写入段清单。

**序列边界**：序列块用与模型词表同名的成对边界字符串包裹（见[模型架构](../models/milestone/v0/architecture.md#模态表示)），块内保留原始字母。残基级符号（如 `<A X>`、`<|dna_A|>`）由 L4 分词时映射，L3 不写。

| 表示 | 边界 |
|---|---|
| 蛋白一维 | `<|prot_aa_start|>` … `<|prot_aa_end|>` |
| 分子 SMILES | `<|mol_smi_start|>` … `<|mol_smi_end|>` |
| 分子 SELFIES | `<|mol_sfi_start|>` … `<|mol_sfi_end|>` |
| DNA | `<|dna_seq_start|>` … `<|dna_seq_end|>` |
| RNA | `<|rna_seq_start|>` … `<|rna_seq_end|>` |

三维表示（`mol_3d`、`prot_3d`）依赖外部结构编码器，不是规则渲染，不在本配方内。

| 数据形态 | 来源 | 模板 |
|---|---|---|
| `pure_sequence` | 蛋白：Swiss-Prot；分子：ChEBI | 只有一个序列块 |
| `pure_sequence`（SELFIES） | 同一批分子，由 SMILES 按规则转出 | 单独一条，与 SMILES 条共享 `exposure_group`；转换失败的分子只有 SMILES 条 |
| `sequence_text_pair` | Swiss-Prot | `Protein: <名称>` / `Organism: <物种>` / `Keywords: <关键词>` / `Sequence (<长度> aa):` / 蛋白序列块 |
| `interleaved` | Swiss-Prot | `<名称> is a protein of <物种> (UniProt <登录号>), with the sequence <蛋白序列块> (<长度> residues). It is annotated with the keywords: <关键词>.` 有基因名时追加 `Gene: <基因名>` |
| `interleaved` | ChEBI | `<名称> (<分子式>) has the structure <SMILES 块>. <定义>` |
| `database_record`（DNA） | Ensembl 基因注释加基因组序列 | 首行记录注释版本；次行为基因 ID、基因名、生物型、坐标和链、来源；第三行写基因跨度、展示长度，以及截断时的说明；最后是 DNA 序列块 |

- DNA 记录的序列最多取 8000 bp；基因更长时截断，取基因方向的前 8000 bp（基因的 5′ 端，两条链都一样），并在第三行注明。负链基因取反向互补，按基因方向写出。坐标为 1 起、闭区间。
- 同一来源按来源内顺序渲染，不随机；每种模板一个固定句式。
- Swiss-Prot 的名称、物种、关键词先把源行折行产生的换行与连续空白并为单个空格；`Gene:` 只写 GN 行第一个 `Name=` 的值（去掉 `{ECO:…}` 证据），没有 `Name=` 时省略该句。

## 修改内容

| 想做的事 | 做法 | 选择表怎么变 |
|---|---|---|
| 修一部分记录 | 写增量段 `<来源>/<来历>-v<N>.patch<K>`，只含变更记录 | 这些 `logical_id` 指向新的 `content_sha256` |
| 换渲染模板或生成配方 | 新建 `-v<N+1>` 整段 | 整批切换指向 |
| 撤回 | 不动内容 | `status` 改为 `HOLD` 或 `REJECT` 并写原因 |
| 模型改写 | 以 `rewritten` 来历建新段 | 新 `logical_id`，与原文共享 `exposure_group` |

- **合并**：同一来源累积到 3 个增量段时，合并为新的整段。`content_sha256` 不变，选择表和发布不受影响。
- **回收**：段只有在没有任何冻结发布引用、且用户批准后才可删除。
- **版本解析**：先应用有效的撤回事件，得到禁用范围（单内容版本、逻辑对象、来源版本或其派生闭包），再在剩余的完整段版本中取每个 `logical_id` 最新的 `ADMIT` 版本；被撤回的版本不会因“取最新”而回退，除非事件明确允许回退到列明的旧版本；发布时写死为 `content_sha256` 列表。

## 属性归属

属性挂在哪个身份上，决定了改正文之后什么要重做、什么自动继承。

| 挂在内容上，改后必须重算 | 挂在逻辑身份上，改后不变 |
|---|---|
| `quality_score`、`n_chars`、`n_tokens_text`、内容复核结论 | `split`、`exposure_group`、评测保护、`modality`、`topic`、`source`、`skill`、许可 |

## 标签与分数侧表

标签和分数是选择表上的列，但生产它们的人和代码与构建选择表的不同。它们先写进只追加的侧表，由选择表构建器按固定规则读入既有列；侧表的增加、修订都不触碰内容库和选择表的结构。

| | 标签 | 分数 |
|---|---|---|
| 键 | `logical_id`（身份拥有） | `content_sha256`（内容拥有） |
| 读入的选择表列 | `skill`、`topic`、`modality` | `quality_score`、`quality_tier` |
| 正文被改后 | 标签随身份保留，继续有效 | 新哈希没有分数，须重跑打分器；覆盖率照实报告 |
| 目录 | `labels/<labeler_id>/<label_version>/` | `scores/<scorer_id>/<score_version>/` |
| 数据文件 | `labels.parquet` | `scores.parquet` |

两个目录都位于 `/nas/nas3/users/wzc/datasets/three-pools-v1/` 下，另有 `labels/vocab/`（受控词表）、`labels/inputs/`（打标任务的输入）和各自的 `_template/`。每个 `<版本>` 目录写完不可变；修订等于新版本，版本号形如 `v<N>`。

**标签表列**：`logical_id`、`label_name`（`skill`、`topic`、`modality`、`focus`、`goal`、`doc_type`、`text_depth`、`language`、`entities`，以及通用数据九个维度的标签名之一）、`label_value`、`method`（`rule`、`model`、`human`）、`rule_or_model_id`、`confidence`（0–1，可空）、`evidence`（短依据，不超过 300 字符）、`labeler_id`、`label_version`。同一版本内 `(logical_id, label_name)` 唯一。

**分数表列**：`content_sha256`、`data_form`、`stratum`、`score`、`tier`、`scorer_id`、`score_version`、`scorer_code_sha256`。同一版本内 `content_sha256` 唯一，`(content_sha256, data_form)` 必须出现在输入发布的选择表中。

**取值域**：由 `labels/vocab/` 下带版本号的词表文件定义——`skill-v1.json`（八个取值）、`modality-v1.json`（`protein`、`small_molecule`、`dna`、`rna`，多值时按字母序以逗号连接）、`literature-v1.json`（`focus`、`goal`、`doc_type`、`text_depth`、`language`、`entities` 的取值与规则；多值标签按字母序以逗号连接，同 `modality`）、`topic-v1.json`（32 个主题；没有细分标签的文献保留粗取值 `scholarly_literature` / `biomedical_literature`，侧表里的粗取值必须标记 `coarse_fallback`）。标签的含义、定义和映射规则见[标签体系](label-system.md)。

**清单** `manifest.json` 登记：输入发布（名称和 manifest 哈希）、代码文件哈希、行数、数据文件哈希、覆盖统计、取值域和方法说明。验证脚本核对清单与文件、目录名、键和取值域是否一致。

**读入规则**（`label_policy.json`）：

- 优先级 `human` > `rule` > `model`；同一方法内取 `label_version` 数字更大者。
- 同一方法、同一版本给出不同取值时记为冲突，该键不取侧表值；构建器自带的映射表是最低优先级的回退，侧表取值与之不同时同样报告。
- 低于所属方法最低置信度的标签被忽略并报告。冲突逐条写入构建报告，不静默处理。
- 解析结果写入选择表**已有**的 `skill`、`topic`、`modality`、`quality_score`、`quality_tier` 列，不增加列。发布 manifest 钉住所用的每一份侧表 manifest 的哈希。

**边界**：

- 标签不改变 `status` 和 `split`；`skill` 缺失导致的待处理由准入规则判定，标签只是填上这一项。
- 分数不决定准入。阈值由选择与准入契约确定，目标配比属于训练配方，不写在侧表或选择表构建器里。
- 侧表只引用选择表中已有的键，不新增行、不改正文。

实现与命令见代码仓库 `ops/pool_mvp_v1/` 的 `sidecar.py`（模式、取值域、验证、解析）和 `label_tools.py`（命令行）。

## 选择表字段

| 组 | 字段 |
|---|---|
| 身份与位置 | `logical_id`、`content_sha256`、`segment` |
| 来历与分层 | `provenance`、`data_form`、`source`、`modality`、`topic`、`skill`、`task_id` |
| 隔离 | `split`、`exposure_group`、`parent_ids` |
| 准入与质量 | `status`、`quality_tier`、`quality_score` |
| 规模 | `n_chars`、`n_tokens_text` |

## 分层

训练配比按实际 token 定，同时记录条目数。L3 按内容属性分层：

| 内容属性 | 分层键 |
|---|---|
| 模态与主题 | `modality` 或 `topic` × `data_form` × `source`，层内再按 `quality_score` 分档 |
| 任务目标 | `task_id` |
| 通用技能 | `skill` |

取值约定：

- `data_form`：`scientific_text`、`database_record`、`pure_sequence`、`sequence_text_pair`、`interleaved`、`instruction`、`trajectory`、`general_text`。
- `modality`：`protein`、`small_molecule`、`dna`、`rna`。只在内容里真有该类对象时填写；文献填 `topic`，不填 `modality`。
- `skill`（通用技能标签）：`general_chat`、`knowledge`、`math`、`code`、`reasoning`、`multilingual`、`precise_instruction`、`tool_agent`。
- `quality_score` 只在同一 `data_form` 内可比：文献用教育价值类分数，数据库记录用证据等级，序列用冗余簇。先分层，再在层内按分数分档或软采样，不做全局截断。
- 长度是记录属性，不是分层键；切分和打包在 L4 处理。
- 没有内容的分层在清单里显示为空，不省略。

## 重叠与隔离

- 同一父对象的原文和派生问答可以同时进训练，用 `exposure_group` 共同限制采样。
- `split` 按父对象或更粗的泛化组划分，先定划分再派生内容；同一组不得跨 train 和 dev/test，跨所有条目与阶段选择合并检查。
- 评测实体及其同源内容不进任何阶段的 train。
