---
format_version: 2
id: B-20261117-02
title: RNA benchmark→L1/L3 数据构造与能力缺口闭合
assignee: xux
reviewer: wzc
requester: wzc
status: assigned
source: maps/T45-other-modalities-rule-sft/map.md; scratch/desk/rna-benchmark-data.md
created: 2026-11-17
due: 待定（xux 接单后先回报首版时间）
access: 内部非商业研究；选定 RNA train-only 来源只读；新 L1/L3 写个人工作目录或经 DATA 接收的新不可变目录；不改 DNA 分支
---

# 1117-02｜RNA benchmark→L1/L3 数据构造与能力缺口闭合

请 xux 根据当前选定的 11 个 RNA benchmark endpoint，先诊断能力与数据缺口，再从 train-only 来源构造缺失的 L1 来源单元和对应的 L3 训练条目，帮助 wzc 决定哪些 RNA 任务可以进入后续训练交付。已有可复用的 L1/L3 只引用，不重复构造；本任务不做 L4 编码或模型训练。

负责人：xux；复核：wzc；首版时间：接单后回报；截止：待定。

## 需要回答的问题

1. 对 SSP、SSI、SPL、APA、ncRNA、Modif、MRL、VDP、PRS、CRI-On、CRI-Off，当前选定 benchmark 的输入、原生目标、阶段和指标是什么？历史评测请求数与 train/L1/L3 数量分别是多少？
2. 每个 endpoint 是否已有可复用的 L1 来源单元？若没有，能否仅用现有 train-only 来源构造新的 L1 单元，并满足当前放宽的 L1 读取标准？
3. 每个 endpoint 的 L3 条目缺口是什么？能否从 L1 原生字段直接构造对应的直接分类、回归或结构预测条目？哪些必须 HOLD，原因是什么？
4. 哪些任务应作为第一阶段直接理解/分类/回归，哪些应保持结构预测单列？机制推理和 RNA 生成还缺哪些监督与契约，并且为什么不能在本任务中自动补造？

## 输入与已知情况

第一步先阅读[技术输入与字段说明](B-20261117-02/technical-reference.md)和[RNA benchmark 定义](../../benchmark/scientific/rna/README.md)，再按表中路径读取已有 train-only 来源与 T45 回执。以下为 2026-11-17 资产快照；请求数是评测输入分母，不是 train 分母。

| endpoint | 阶段 | 历史评测请求 | 当前已有 train/L3 记录 | 当前缺口重点 |
|---|---|---:|---:|---|
| SSP | structure_prediction | 1,305 | 81,854 L3 candidate | L1 规范化与 L3→后续消费的来源/结构字段交接 |
| SSI | structure_prediction | 3,095 | 14,049 L3 candidate | L1 与缺失位置/结构分数原生字段交接 |
| SPL | direct_classification | 16,505 | 144,628 L3 candidate | train-only L1、位置标签与 L3 条目 |
| APA | direct_regression | 49,755 | 145,463 L3 candidate | ratio、library 字段与 L3 回归目标 |
| ncRNA | direct_classification | 2,600 | 5,670 L3 candidate | family label 原值与 L3 分类条目 |
| Modif | direct_classification | 1,200 | 304,661 L3 candidate | 12-label 原值与多标签条目 |
| MRL | direct_regression | 7,600 | 76,319 L3/L4 已有回报 | 复用既有来源/L3；不重复构造，只补 L1 关联或缺口说明 |
| VDP | direct_regression | 629 | 1,920 L3 candidate | 五通道原生目标与 L3 回归条目；记录数不乘五 |
| PRS | direct_regression | 9,154 | 73,227 L3 candidate | ON/OFF/ON_OFF 原值与三目标条目 |
| CRI-On | direct_regression | 416 | 1,453 L3 candidate | `seq`/`label` 原生字段与 L3 条目 |
| CRI-Off | direct_regression | 4,064 | 14,223 L3/L4 已有回报 | 复用既有来源/L3；不重复构造，只补 L1 关联或缺口说明 |

当前明确缺口是：七个官方 endpoint 合计 689,151 条 candidate、SSP 81,854 条、VDP 1,920 条尚需按 L1/L3 标准整理或确认；MRL 与 CRI-Off 已有交付不重复。阶段 2 RNA 机制/证据推理和 RNA 生成目前没有 ready 监督，分别记录为独立缺口，不从上述 11 个 endpoint 推断。

## 交付与验收

产物先写入 `/nas/nas8/users/xux/rna-benchmark-l1-l3-20261117/`；若 DATA 接收为正式不可变数据，另回报实际接收路径，不覆盖已有目录。

| 交付 | 验收重点 |
|---|---|
| `rna-capability-gap.csv` | 13 行：11 个 endpoint、`mechanism_reasoning`、`generation`；列出阶段、指标、请求数、train/source 数、L1 数、L3 数、单位、native fields、状态、缺口、优先级和 evidence path |
| `l1/<endpoint>/` | 需要新增时包含原生记录分片、`index.parquet`、`manifest.json`、`verification.json` 和来源元信息；已有 L1 则给出复用路径与版本 |
| `l3/<endpoint>/` | 需要新增时包含 L3 记录、条目/选择所需 manifest 或当前接收格式；每条保留 `logical_id`、L1 来源定位、task/stage、native input/target、source split 原值和构造元数据 |
| `rna-l1-l3-gap.md` | 用一张表说明当前能力缺口、已构造范围、CPT/SFT 作用、下一批和阻塞；明确 direct、structure、reasoning、generation 边界 |
| `next-ticket.md` | 给出下一批可执行 endpoint、输入路径、预期数量单位和阻塞；不分配新 owner，不扩到 DNA |

通过条件：L1 每个新增单元记录数与冻结来源分母相等，整文件 SHA 与 manifest 一致即可读；L1 不以 catalog、专用 reader 或随机回读作为前置。L3 每条新增记录可从 L1 原生字段重放，保留原值与来源定位，规则文本不制造科学真值；未知项写 `HOLD/unknown`，不填零。

通过例：APA 使用 train-only 原始记录构造一个新 L1 单元，manifest/verification 给出记录数和整文件 SHA；L3 行保留 `seq`、`proximal_isoform_proportion`、`library`、`library_index`，标记 `direct_regression`、`target_origin=native_label`，并能回到 L1 行。反例：把 APA 的 49,755 个评测请求写成 train 数，或把 SSP/SSI 写入 reasoning。

## 范围与边界

- 只处理上述 11 个 RNA benchmark；阶段 1 direct classification/regression、结构预测单列。reasoning 和 generation 只做缺口诊断，不构造监督样本。
- 优先复用已有 train-only 原件、L1 和 T45 L3；已有 MRL、CRI-Off 的 L3/L4 只引用，不重建。
- L1 使用当前放宽标准：记录数守恒、整文件 SHA 与 manifest 一致即可读取；不新增 catalog、专用 reader、随机回读、dedup、split、来源内容校验、哈希扫描或独立对账。
- L3 保留原始标签、数值、比较符、条件字段和 source split；不读取 benchmark test 的题目、答案或 rubric，不用 test 补 train 标签。
- 不改 L1/L2/已有 L3/L4，不删除或覆盖任何既有数据，不改 DNA map、T31 或其他 desk 文件，不启动 L4、训练或其他运行任务。
- 首批使用已有 train-only 来源；若某 endpoint 缺来源、标签或权限，写清路径、缺字段和 HOLD 原因，不猜真值。新增公开下载需由 DATA/wzc 另行确认。
- xux 可在个人目录写诊断、L1/L3 staging 和脚本；正式不可变数据目录的接收由 DATA/wzc 确认。

## 协作与时间

接单后先向 wzc 回报：选定 endpoint 是否按上述 11 项执行、首批 L1/L3 构造顺序、预计首版时间和一个主要阻塞。首版交付包括缺口 CSV/Markdown 和第一批可读 L1/L3；不能交付时给具体 HOLD 证据。

如实际构造在 executor 上运行，额外回报 run/PID、输入/输出路径、L1/L3 manifest、记录数和失败数；没有运行证据不得写已完成。资源不足或范围变化向 wzc/DATA 提出，不停止其他作业。

## 变更记录

- 2026-11-17：根据 wzc 新要求，将任务从“RNA 能力缺口诊断与 L4 handoff”修订为“按选定 benchmark 构造 train-only L1 与对应 L3”；保留 xux 负责人、wzc 复核和 RNA/DNA 阶段边界。
- 2026-11-17：选定 benchmark 暂按 RNA README 当前保留的 11 个 endpoint；MRL、CRI-Off 既有交付只复用，不重复构造；reasoning 与 generation 独立记录为缺口。
