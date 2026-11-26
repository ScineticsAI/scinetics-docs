---
id: B-20261113-01
title: L3 训练条目打标（skill / topic / 科学条目的 capability 与 evidence_tier / 生命科学文献的研究对象标签）与分层前置核对
assignee: why
reviewer: wzc
requester: wzc
status: assigned
source: maps/T4-l3-labeling-handoff/map.md
created: 2026-11-13
due: 2026-11-17
access: 只读条目表、词表与 L1 catalog；写入自己的 labels 版本目录
---

# L3 训练条目打标（skill / topic）与分层前置核对

## 目标
- **场景**：L3 训练条目（`training-items-v1`，版本在开始时固定）的标签补齐：任务 A 给通用技能条目打 `skill`，任务 B 给文献条目（`scientific_text`）打 `topic`，任务 C 给科学条目（记录、任务、序列对）打 `capability` 与 `evidence_tier`（词表已批准），任务 D 给生命科学文献打 `focus`、`goal`、`doc_type`、`text_depth`、`language`、`entities`（先做 200 条样本核对，取值表经 requester 批准后再全量）；平台为 CPU 规则脚本，不需要 GPU。
- **指标**：每个标签的覆盖率 = 已赋值 ÷ 输入分母，留空、冲突、失败单列并给原因；规则可复跑（同输入同版本输出逐行一致）；校验器 0 错误（取值域、唯一键、`logical_id` 在条目表内、`evidence` 非空且 ≤300 字符）。不设覆盖率下限：覆盖不到就留空，不猜。
- **完成标志**：`coverage-report.md` 的数字来自校验器输出，校验器通过，`tiering-precheck.md` 列出可作分层键的字段及覆盖率；评审人能抽 20 条核对依据可回查。
- 为什么做：L4 目标是 100B token，放行规则已放开（HOLD 条目默认准入，仅排除来源 val/test/dev、与已登记 benchmark held-out 完全哈希重合、许可或安全标签不允许），条目量大幅增加，靠标签才能控制配比。选择表按标签分层，L4 按条目标签和准入条件选择训练阶段视图；`skill` 保通用能力，`topic` 让文献按领域平衡并向四模态相关领域倾斜。质量分与分档的定义未定，本任务书只做前置核对，不打质量分。

## 背景与依据
### 已知结论
| 结论 | 数字与适用范围 | 出处（文件名） |
|---|---|---|
| `skill` 取值固定 8 个，不增减 | `general_chat, knowledge, math, code, reasoning, multilingual, precise_instruction, tool_agent`；`knowledge` 目前没有来源，保持为空，不得赋给任何现有来源（包括 FineWeb-Edu） | label-system.md |
| 通用数据九个维度的写入方式 | 九个维度写入标签侧表 `labels.parquet`，标签名取词表的键；`data.form` 在侧表里改名 `body_lang_type`，避免与选择表 `data_form` 重名；来源自带的 `source`、`category`、`domain` 列不映射，只在抽样核对时作线索；选择表不加列，需要时由 requester 批准 | label-system.md「通用数据的标注维度」 |
| 文献另有六个研究对象标签 | `focus`（11 个取值）、`goal`（目标矩阵 15 项模态能力 `D1`–`M3`）、`doc_type`、`text_depth`、`language`、`entities`；`focus`、`goal`、`entities` 多值，按字母序以逗号连接成一个取值，不设主标签；只用来源字段和确定性规则 | label-system.md「文献的研究对象标签」 |
| `topic` 取值 32 个细分主题 | 只给文献（`scientific_text`）；A 组主题（蛋白、小分子、DNA、RNA、结构生物物理、生化分子生物、生物信息、合成生物）对应四模态，是倾斜方向 | label-system.md；词表正本 `labels/vocab/` |
| 一键一值 | 每个 `(logical_id, 标签名)` 只有一个取值；多候选按固定优先级取主标签，其余写入依据字段 | label-system.md |
| 标签挂身份 | 键是 `logical_id`；正文修订后标签继承不重标；质量分挂正文哈希，不同类 | label-system.md |
| 只用有出处的信息 | 来源说明、元数据字段或确定性规则；模型辅助只在规则覆盖不到时用，且低于人工和规则；覆盖不到就留空 | label-system.md |
| 不需要打标的键 | `data_form`、`modality`、`task_id` 已由构建过程确定 | label-system.md |
| 词表有版本 | 新增或修改取值写新版本，旧标签按旧版本有效，不原地改名 | label-system.md |

| 科学条目需要的标签与已有的不重复 | `modality`、`data_form`、`task_id` 已有；缺的是两件事：条目训练的是哪项 benchmark 能力（覆盖统计和 L4 配比要按能力数条目），以及标注可信度（实验证据与预测、人工校对与自动导入；加权和筛选要用）。两者都能由 `task_id` 映射表和来源字段确定性得到，不需要模型 | T24 `capability-items.csv`；[核心 benchmark 表](../../../benchmark/scientific/core-benchmark-v1.md)；desk 2026-11-13 判断（未实验） |
| 放行规则 | HOLD 默认准入；硬排除仅三类；间接泄漏（近重复、外部引用）不再核查 | docs/decisions.md 2026-11-13 |

已知缺口：质量分与分档定义未定；条目表版本要等 T9 放行改动（relax-admission）交付后固定，分母以固定版本为准；各来源家族的元数据字段清单和 `topic` 的优先级规则细节在词表文件里，开工第一步读词表并在决定记录里写下你的理解。

### 代码版本
- 无（规则脚本由你编写，放入 `rules/`；词表只读）。

### 参考链接
- [标签体系](../../../data_lake/03-tasks-samples/label-system.md)：八个技能与 32 个主题的完整定义。
- [内容库与选择表](../../../data_lake/03-tasks-samples/content-store.md#标签与分数侧表)：侧表格式与目录。

## 输入
| 路径 | 内容 | 读/写 | 版本 |
|---|---|---|---|
| `/nas/nas6/users/wzc/datasets/training-items-v1/` | 训练条目产物（以 T9 逐包交接清单为准，见[L3 资产汇总](../../../maps/T9-item-card/L3-asset-summary.md)） | 只读 | 固定为 T9 放行放开修订 `training-items-v1/t9-41-relax-admission-20261113-r1`（wzc 2026-11-13 批准）；开工时核对其 `PASS.json` 与 manifest 链并记入决定记录 |
| 受控词表 `labels/vocab/`（路径见内容库页） | `skill`、`topic` 词表 | 只读 | 以[标签体系](../../../data_lake/03-tasks-samples/label-system.md)的版本为准 |
| `/nas/nas3/users/wzc/datasets/_catalog/l1-v3` | L1 线上 catalog；`topic` 规则要读来源学科字段（pes2o 的 `s2fieldsofstudy`、bioRxiv 的 `category`、PubMed 的 MeSH）和期刊名，这些在 L1 记录的原生字段里 | 只读 | 开工时记 manifest SHA |

### L1 读取方式（只读）
- **入口**：线上 catalog `/nas/nas3/users/wzc/datasets/_catalog/l1-v3`（软链，指向当前发布版本；开工时把 `manifest.json` 的 SHA 记入决定记录）。读取器 `/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3/reader.py`，在该仓库根目录下 `import` 使用；依赖版本以仓库 `requirements.lock` 为准。
- **常用调用**（出自 reader.py 文件头说明）：`read_record(record_id, dataset=None, columns='core')` 读一条；`scan(dataset, columns=[...], filters=...)` 按数据集流式读，每次返回一个 pyarrow Table；`scan_unit(unit, columns='core')`；`children(record_id, child)` 读子表；`keys(namespace, value)` 按实体键反查。`columns='core'` 会跳过正文和 `raw_record` 等重列；需要正文时只取需要的列。列名与取值以 `ops/l1_v3/contract.py` 为准。
- **规则**：只读，不写 L1、L2、内容库，不改 reader；不用目录遍历代替 catalog；单次扫描预计超过 1 小时或读取超过 50 GB 时，先向 desk 申请走集群执行器；n01 上只做抽样检查。
- **第一天自检**：从条目表取 3 个来源记录，用 `read_record` 读回并把 record_id、数据集、读到的列写入决定记录。账号读不到或缺依赖时报告 desk，不自行改权限或装包（本任务书不承诺权限，账号在 L1 路径上的读权限与可用 Python 环境未核实）。

## 交付物
| 文件 | 格式与列 | 说明 |
|---|---|---|
| `labels/<labeler_id>/<label_version>/labels.parquet` | 列：`logical_id, label_name, label_value, method, rule_or_model_id, confidence, evidence, labeler_id, label_version`；同版本内 `(logical_id, label_name)` 唯一 | 任务 A（`skill`）与任务 B（`topic`）各一个 `label_version` 或同版本分 `label_name`，写完不可变，修订=新版本 |
| `coverage-report.md` | 每个标签：输入分母、已赋值、留空、冲突、失败，各自占比与原因；依据类别（规则/模型/人工）占比 | 数字来自校验器输出，不手写 |
| `tiering-precheck.md` | 列出打标后可作为分层键的字段及其覆盖率；列出质量分需要的正文版本哈希范围；标出会让质量分重跑的条目类别 | 只核对前置条件，不定义质量分、不分档 |
| `rules/` | 规则脚本与版本说明 | 同输入同结果可复跑 |
| `capability-evidence-proposal.md`（任务 C 第一步） | 提案：`capability` 取值取自核心 benchmark 表的能力行 ID，`task_id`→`capability` 映射表；`evidence_tier` 取值（`experimental`、`curated`、`predicted`、`unknown`）及每个来源家族的判定字段；每个来源家族列分母、可判定比例、样例 5 条 | 提案随任务 C 一起交；词表已获批准（见决定记录），按提案取值直接打标，取值与提案不一致处先问 requester |
| `literature-sample-200.csv`（任务 D 第一步） | 列：`logical_id, source, title, focus, goal, doc_type, text_depth, language, entities, note` | 从生命科学文献条目按固定种子随机取 200 条，按 label-system.md 的取值表逐条标注；附 `focus` 与 `goal` 各取值的条数分布和“分不开或没有合适取值”的清单。requester 据此批准或修订取值表，之后 `literature-v1.json` 才放入 `labels/vocab/` |
| 任务 D 的 `labels.parquet` | 同上列；多值标签（`focus`、`goal`、`entities`）每个 `(logical_id, label_name)` 一行，取值按字母序以逗号连接 | 取值表批准后全量，只用来源字段与确定性规则 |

## 验收标准
- 校验器通过：取值域合法、唯一键无重复、`logical_id` 全部在条目表内、`evidence` 非空且不超过 300 字符、依据可回查。
- 覆盖率按分母如实报告，留空与冲突单列，不把未处理计为完成。
- 通过例：某条目 `skill=math`，`method=rule`，`rule_or_model_id` 指向规则脚本版本，`evidence` 引用来源元数据字段。
- 反例：同一 `(logical_id, skill)` 出现两个取值；依据写“模型认为”且无规则；无法判断却硬赋值。
- 任务 D 通过例：`focus=protein,small_molecule`（字母序、逗号连接、一行）；`goal=C1`，`evidence` 引用 MeSH 主要主题词。反例：`focus=unknown,protein`（`unknown` 与其他取值并存）；`goal=C9`（不在 15 项内）；`entities` 的正则未经抽样核对精确率就全量。

## 不做与约束
- 不做：质量分与分档；用模型给科学条目打 `capability` 或 `evidence_tier`（只用 `task_id` 映射和来源字段）；序列同源簇、scaffold 聚类（已列为目标，但须先咨询刘思哲有无现成积累与方法，结论回来后再另立任务；需要集群计算）；改条目表、选择表、内容库或冻结发布；改受控词表（词表修改需 requester 批准）。
- 模型辅助：规则无法覆盖时才用，须低于规则和人工；只经项目提供的脚本调用，不通过编码代理读写数据；任何密钥不得写入任务书、日志或交付物。
- 任务 D 不做：`abstract_structure`、`claim_direction`、`question_type` 等更细标签（未纳入设计）；用模型打 `focus`、`goal`、`entities`；先于取值表批准就全量打标。
- 需要批准（requester）：扩大账号权限；改或新增词表（含 `capability`、`evidence_tier`、`literature-v1.json`）；写入 L3 发布；超过 50 GB 的 L1 扫描。

## 资源与权限
- 账号 `why`（`/nas/nas8/users/why/`）。条目与词表只读；只在自己的 labels 版本目录写。权限变更向 requester 申请，任务书不承诺。
- 计算：小规模规则脚本即可；大批量扫描走集群执行器前先与 requester 约定。

## 汇报
- 每个工作日一行进展与阻塞写入 `assignment/tasks/B-20261113-01/progress.md`（日期、做了什么、分母与数字、阻塞）。
- 完成时给出 coverage-report、校验器输出和交付物路径。
- 汇报对象是文献 desk（[desk 页](../../../docs/agents/literature-desk.md)），尚无会话时由数据 desk 代收；词表批准、权限和删除仍由 wzc 决定。

## 时间点
| 日期 | 里程碑 |
|---|---|
| 2026-11-14（周六） | 固定条目表（`training-items-v1/t9-41-relax-admission-20261113-r1`）与词表版本，day-1 自查读 3 条 L1 记录 |
| 2026-11-15（周日） | 任务 A（skill）交付 |
| 2026-11-16（周一） | 任务 B（topic）交付 |
| 2026-11-17（周二，due） | 任务 C（capability、evidence_tier）、`coverage-report.md`、`tiering-precheck.md` 交付；覆盖不到的留空并在报告说明 |
| 任务 D | 先交 `literature-sample-200.csv`；取值表批准后全量。日期由 requester 在收到样本后另定，不在 due 之内 |

## 问题与决定记录
- 2026-11-13：wzc 批准：条目表固定为 `t9-41-relax-admission-20261113-r1`；`capability`、`evidence_tier` 词表批准（`capability` 取值取自核心 benchmark 表能力行 ID，`evidence_tier` 为 `experimental`、`curated`、`predicted`、`unknown`）；不等 ADT，基于当前 L1 开工。
- 2026-11-13：wzc 决定序列同源与 scaffold 聚类纳入目标，先咨询刘思哲（有相关经验，可能有积累）；咨询结论回来前不动手，本任务书不含此项。
- 2026-11-13：按最新进展修订：加入 L1 读取方式（catalog 入口与 reader 调用，账号可用性待第一天自检）；加入任务 C（科学条目 `capability`、`evidence_tier`，提案先行）；条目表版本待 T9 放行改动交付后固定。
- 2026-11-13：按最新契约重写（L3 为训练条目；训练池在 L4；旧“三池”下的打标说明已移至存档）。质量分定义待 requester 与用户讨论，未纳入本任务书。
- 2026-11-13：按 wzc 意见重写目标与背景：目标写明场景、指标、完成标志；关键结论写入正文，外链收到 3 个以内。
- 2026-11-14：wzc 定 due 为 2026-11-17（周二），里程碑按日填入；时间紧，三类标签覆盖不到的留空，不猜。
- 2026-11-16：wzc 批准文献标签：`focus`（多值，不设主标签）、`doc_type`、`text_depth`、`language`（与通用数据共用）、`goal`（目标矩阵 15 项模态能力）、`entities`；不做 `abstract_structure`、`claim_direction`、`question_type`。加入任务 D，先 200 条样本核对取值表。
- 2026-11-16：wzc 提出通用数据要区分单轮与多轮；该信息由消息角色确定，不作为标注维度，通用数据仍为九维，why 的词表与校验器不改。
- 2026-11-16：wzc 批准通用数据九维写入标签侧表，`data.form` 侧表名改为 `body_lang_type`，来源自带分类列不映射；单轮与多轮由消息角色计算，不打标。
- 2026-11-16：wzc 决定整份任务书归文献 desk，任务内容、due 与验收不变；审批权仍归 wzc。
