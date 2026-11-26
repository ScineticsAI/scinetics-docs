---
id: B-20261117-02
title: RNA benchmark 能力缺口诊断与 SFT 交付
assignee: xux
reviewer: wzc
requester: wzc
status: assigned
source: maps/T45-other-modalities-rule-sft/map.md; scratch/desk/rna-benchmark-data.md
created: 2026-11-17
due: 待定（接单后先回报诊断首版时间）
access: 内部非商业研究；现有 L1/L3/L4 只读；新产物写个人目录或经批准的新不可变目录；不改 DNA 分支
---

# RNA benchmark 能力缺口诊断与 SFT 交付

## 目标

- **场景**：Scinetics D1 数据准备的 RNA 分支，面向现有 RNA benchmark 的 L3→L4 交付；第一阶段只处理直接理解、分类和回归，结构预测单列，第二阶段推理和生成另列；不处理 DNA，不启动模型训练。
- **指标**：以 RNA benchmark endpoint 为单位，覆盖 11 个 endpoint，并另列“机制/证据推理”和“RNA 生成”两个阶段缺口；每行给出 benchmark 请求数、现有 train/L3/L4 记录数及单位、原生目标字段、当前状态、具体阻塞和下一步。现有 L3 candidate 中，优先形成可消费 L4 的首批交付；已有 MRL 与 CRI-Off L4 不重复构造。
- **完成标志**：xux 交付一份完整的 RNA 能力缺口矩阵和优先级清单；每个 endpoint 都能被判定为 `L4-ready`、`L3-candidate` 或 `blocked`，并能由 reviewer 按 manifest、字段和交付回执核对，不把 benchmark test 请求数写成训练数量。
- 为什么做：T19 的旧任务书只覆盖 R-NCRNA、R-MRL 且形成于 T45 之前；T45 已新增 RNA candidate 资产，需要把“能力缺口”和“candidate→可消费 SFT”的剩余工作重新固化。

## 背景与依据

### 已知结论

| 结论 | 数字与适用范围（含没覆盖的） | 出处（文件名，不做链接） |
|---|---|---|
| 当前 RNA benchmark 有 11 个 endpoint | SSP 1,305、SSI 3,095、SPL 16,505、APA 49,755、ncRNA 2,600、Modif 1,200、MRL 7,600、VDP 629、PRS 9,154、CRI-On 416、CRI-Off 4,064；这些是历史评测请求数，不是 train/SFT 分母 | benchmark/scientific/rna/README.md；benchmark/tasks.csv |
| 第一阶段 direct 能力与结构能力要分开 | SPL、APA、ncRNA、Modif、MRL、VDP、PRS、CRI-On、CRI-Off 是直接分类/回归；SSP、SSI 是结构预测；结构任务不能归 reasoning | benchmark/scientific/rna/README.md；scratch/desk/rna-benchmark-data.md |
| T45 已有的 RNA L3/L4 状态不均 | R02/MRL 76,319 条有全量 L4 回报；CRI-Off 14,223 条有 L3/L4 回报；R01/SSP 81,854 条 L3 candidate；R03/VDP 1,920 条 L3 candidate；SSI、SPL、APA、ncRNA、Modif、PRS、CRI-On 合计 689,151 条 L3 candidate，当前没有全量 L4 完成回执 | assignment/tasks/B-20261117-01/inventory.md；maps/T45-other-modalities-rule-sft/tickets/04-official-rna-train/ticket.md；maps/T45-other-modalities-rule-sft/tickets/15-cri-off-rule-sft-l3-l4/ticket.md |
| candidate 不等于可消费 | T45 candidate 行保留原生字段和 `target_origin=native_label`；仅有 L3 manifest 不能写成 L4-ready；L4 要能按 264472 tokenizer、`qwen3_5_nothink`、final-assistant-only 和 native EOS 的现行合同消费 | maps/T45-other-modalities-rule-sft/map.md；T45 ticket receipts |
| RNA/DNA/混合库存不能合并作 RNA 分母 | RNAcentral/SILVA 的已确认 RNA 记录与 nas4 混合库存、未核模态的 rna-ensembles 分开；混合库存不计为独立 RNA 来源；现有 benchmark 请求数也不能替代来源 train 分母 | scratch/desk/rna-benchmark-data.md；T33/T9 inventory |
| 第二阶段和生成尚无 ready 监督 | RNA 机制/证据推理缺问题—证据—答案—评分契约；RNA 生成缺 paired prompt/target/protocol/约束语料；二者当前均为 0 ready，不从第一阶段 endpoint 自动推断 | scratch/desk/rna-benchmark-data.md；data_lake/03-tasks-samples/capabilities.md |
| 现有 T39 SFT 不是 RNA 缺口的自动覆盖 | T39 已有 SFT 需按既有 delivery override 解释；T45 的 R02/MRL 不在 T39 中，不能因已有大规模 SFT 总量而声称 RNA benchmark 能力已覆盖 | maps/T39-existing-sft-task-intake/tickets/02-build/delivery-overrides.json；T45-01 ticket |

已知缺口：尚未有统一的 RNA candidate→L4 全量回执、TRAIN 消费确认或 benchmark scorer 结果；本任务不把这些未知写成已完成，也不以目录存在代替交付状态。

### 代码版本

- 无新增代码版本要求。复用 T45 已有规则模板、L4 编码合同和 manifest；如需执行编码，记录实际 executor run/PID、输出 manifest 和合同版本。

### 参考链接（最多 4 个，必须打开才能干活的）

- [RNA benchmark 定义与请求分母](../../../benchmark/scientific/rna/README.md)
- [RNA 首轮缺口诊断](../../../scratch/desk/rna-benchmark-data.md)
- [T45 官方 RNA train candidate 回执](../../../archive/experiments/maps/T45-other-modalities-rule-sft/tickets/04-official-rna-train/ticket.md)
- [T45 CRI-Off L3/L4 回执](../../../archive/experiments/maps/T45-other-modalities-rule-sft/tickets/15-cri-off-rule-sft-l3-l4/ticket.md)

## 输入

| 路径 | 内容 | 读/写 | 版本 |
|---|---|---|---|
| `/nas/nas8/users/wzc/docs/benchmark/tasks.csv` | RNA benchmark 任务、指标与历史请求数 | 只读 | 当前工作区 |
| `/nas/nas8/users/wzc/docs/benchmark/scientific/rna/README.md` | RNA endpoint 定义、阶段和请求分母 | 只读 | 当前工作区 |
| `/nas/nas8/users/wzc/docs/scratch/desk/rna-benchmark-data.md` | 首轮 RNA CPT/SFT 缺口诊断及 RNA/DNA/混合分母边界 | 只读 | 当前工作区 |
| `/nas/nas8/users/wzc/docs/assignment/tasks/B-20261117-01/inventory.md` | 当前 L3/L4 资产状态与数量单位 | 只读 | 2026-11-17 清单 |
| `/nas/nas8/users/wzc/docs/maps/T45-other-modalities-rule-sft/tickets/01-first-batch/ticket.md` | R02/MRL 原生 train→L3/L4 回执 | 只读 | T45 已完成票 |
| `/nas/nas8/users/wzc/docs/maps/T45-other-modalities-rule-sft/tickets/02-expand-deliver/ticket.md` | SSP/VDP L3 candidate 回执 | 只读 | T45 已完成票 |
| `/nas/nas8/users/wzc/docs/maps/T45-other-modalities-rule-sft/tickets/04-official-rna-train/ticket.md` | 七个官方 RNA train endpoint 的 L3 candidate 回执 | 只读 | T45 已完成票 |
| `/nas/nas8/users/wzc/docs/maps/T45-other-modalities-rule-sft/tickets/15-cri-off-rule-sft-l3-l4/ticket.md` | CRI-Off L3/L4 回执与 264472 合同 | 只读 | T45 已完成票 |
| `/nas/nas6/users/wzc/datasets/` 下 T45 manifest 路径 | 已有 candidate/L4 manifest；按上述回执使用，不重新全库扫描 | 只读 | 以 manifest 自身时间为准 |

## 交付物

产物写入 `/nas/nas8/users/xux/rna-benchmark-gap-20261117/`；docs 中只登记任务书和必要回执，不把个人目录复制成第二正本。

| 文件 | 格式与列 | 说明 |
|---|---|---|
| `rna-capability-gap.csv` | `endpoint,stage,benchmark_request_count,train_or_source_count,unit,existing_l3_records,existing_l4_records,l3_l4_status,native_fields,target_type,gap,priority,next_action,evidence_path` | 11 个 endpoint 加 `mechanism_reasoning`、`generation` 两行；未知写 `unknown`，不能留空或用 0 伪造 |
| `rna-capability-gap.md` | Markdown 表和短结论 | 写出当前能力缺口、已交付范围、首批顺序、具体阻塞；明确哪些是 direct、structure、reasoning、generation |
| `rna-sft-handoff.md` | 每个候选/已交付 endpoint 一行 | 记录 L3 manifest、L4 manifest（如有）、records/input tokens/supervised tokens、合同版本、消费状态；已有 MRL/CRI-Off 只引用，不重建 |
| `progress.md` | 每次一行：日期、结论、文件、阻塞 | 首次接单即回报诊断预计时间；有实际编码时补 run/PID |
| `next-ticket.md` | Markdown | 若仍有缺口，按优先级列下一张可执行票；不猜人类 owner，不重复 DNA 分支 |

如果 DATA 在本任务执行期间明确允许继续做 L4，则优先消费现有 L3 candidate，顺序为：R01/SSP 结构、R03/VDP 直接回归、七个官方 RNA endpoint；不得重做 R02/MRL 或 CRI-Off。实际 L4 产物必须放新不可变目录并附 manifest，不改写已有 L1/L2/L3 或既有 L4。

## 验收标准

- `rna-capability-gap.csv` 至少有 13 行：11 个 RNA benchmark endpoint、`mechanism_reasoning`、`generation`；每行都有 stage、数量单位、当前状态、gap、priority、evidence_path。
- SSP/SSI 标为 `structure_prediction`；SPL/APA/ncRNA/Modif/MRL/VDP/PRS/CRI-On/CRI-Off 标为第一阶段 direct classification/regression；不得把结构、推理或生成混成一个 reasoning 类别。
- MRL 76,319 和 CRI-Off 14,223 只引用现有 L4 回执；R01/VDP 与七 endpoint 的 candidate 数量分别列出，不把 benchmark request count 当作 train count，也不把五通道 VDP 乘倍数冒充独立记录。
- 每个声称 `L4-ready` 的行都能指向 L4 manifest；只有 L3 manifest 的行必须标 `L3-candidate` 或 `blocked`，并写下一步。
- 不新增 dedup、split、来源内容校验、哈希扫描或独立对账；使用已有 manifest 和回执给出状态，缺失证据就写具体阻塞。
- 通过例：R03/VDP 行写 `direct_regression`、1,920 条 L3、五通道 native target、`L3-candidate`，并指向 T45-02 manifest；若后续有 L4，再追加 L4 manifest 和 token 计数。
- 反例：把 APA 的 49,755 个 benchmark 请求写成 49,755 个 train rows；把 R01/SSP 写进 reasoning；或只看到 L3 manifest 就写 `L4-ready`。

## 不做与约束

- 不改 DNA 任务书、DNA map、其他 desk 的 map 或设计页；不重复构造 DNA。
- 不启动模型训练，不改变既有运行任务，不删除、覆盖或迁移 L1/L2/已有 L3/L4。
- 不使用 benchmark test 的题目、答案或 rubric 生成训练样本；不把测试请求分母当训练分母。
- 不新增 dedup、split、来源内容校验、哈希扫描或独立对账；沿用已有 T45 输入、原生标签和 manifest。
- 不把阶段 2 reasoning 或 RNA generation 自动归入阶段 1；它们只做缺口诊断和下一票建议，除非另有明确授权。
- 需要新增公开 train 下载时，只能使用 DATA 明确允许的 train-only 来源；缺来源时报告 URL、缺字段和阻塞，不以 test 替代。
- 需要启动 executor/worker 做 L4 时，先在 `progress.md` 写清输入、输出、资源、停止条件和不影响其他任务的范围；不得由本任务书推断 GPU 预算或停止其他作业。

## 资源与权限

- 账号与目录：xux 使用 `/nas/nas8/users/xux/` 个人目录；现有 docs、T45 manifest 和既有数据只读；个人任务目录可写。
- 数据输出：新增 L4 只能写经 DATA 接收的新不可变目录；生产 L1/L2/L3 和已发布 L4 不可覆盖。
- 计算与额度：诊断阶段不需要 GPU；若获准编码，使用现有 executor/worker 路径并回报真实 run/PID，不启动训练、不抢占其他任务。
- reviewer：wzc；需要改变范围、下载非 train 数据、改合同或触碰其他 desk 资产时先回报 reviewer/DATA。

## 汇报

- 接单后先在 `progress.md` 回报：诊断预计完成时间、当前最优首批、一个主要阻塞。
- 首版交付后回报四项：能力缺口结论、文件路径、可立即执行的下一票、仍需 wzc/DATA 决定的事项。
- 若启动实际 L4，额外回报 run/PID、首批 manifest、records/input tokens/supervised tokens 和阻塞；没有实际运行证据不得写“已完成”。

## 时间点

| 日期 | 里程碑 |
|---|---|
| 2026-11-17 | 任务书登记并分配给 xux；接单后先交 RNA 能力缺口诊断首版时间 |
| 接单后第一阶段 | 完成 `rna-capability-gap.csv` 与 `rna-capability-gap.md`，冻结首批优先级 |
| 首版诊断评审后 | 按 DATA/wzc 确认的范围执行 candidate→L4 交付或提交明确阻塞 |

## 问题与决定记录

- 2026-11-17：wzc 要求先诊断当前 RNA 能力缺口，再生成并分配任务书给 xux。
- 2026-11-17：诊断结论为：阶段 1 direct/structure 有 T45 candidate，MRL 与 CRI-Off 已有 L4 回报；阶段 2 reasoning 与 generation 当前无 ready 监督，另列不自动归类。
- 2026-11-17：本任务不接管 DNA 分支，不新增可选数据审计，不启动训练；reviewer 为 wzc，assignee 为 xux。
