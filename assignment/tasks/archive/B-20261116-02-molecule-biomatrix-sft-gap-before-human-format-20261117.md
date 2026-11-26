---
id: B-20261116-02
title: 小分子 BioMatrix SFT 缺口闭合：阶段一直接任务与阶段二证据推理
assignee: xux
reviewer: wzc
requester: wzc
status: assigned
source: scratch/desk/molecule-benchmark-data.md
created: 2026-11-16
due: 待定
access: 内部非商业研究；BioMatrix、benchmark、L1/L3 现有资产只读；产物写 xux 个人目录；不下载、不训练、不写生产 L1/L2/L3
---

# 小分子 BioMatrix SFT 缺口闭合：阶段一直接任务与阶段二证据推理

## 目标

- **场景**：假设 BioMatrix 小分子/interaction SFT 源数据与冻结编码已经可读，xux 只核对其与当前小分子 benchmark 的任务对齐并补最小缺口。阶段一做直接理解、分类、回归和简单事实问答；阶段二做有来源证据链的机制/条件 reasoning。生成任务（forward/retro/caption/edit）不并入本任务。
- **指标**：阶段一建立 8 个 benchmark 组（M-ESOL、M-LIPO、M-BBBP、M-ClinTox、M-HIV、X-MOLECULEQA、R-BH、R-SM）的覆盖矩阵，8/8 行都必须有覆盖状态、来源 revision、train/val/test 分母、单位、manifest SHA 或明确“未核”；对可闭合端点各交至少 3 条非测试研究候选，记录数对账差额为 0。阶段二交 20 条非测试证据 reasoning pilot；每条有来源定位、证据、答案、任务类型、版本和 `content_sha256`，20/20 可回查，测试 ID/hash 为 0。覆盖状态不完整时不得标记为 `covered-exact`。
- **完成标志**：wzc 能只凭 `coverage-matrix.csv`、两阶段 gap report、两个 pilot 文件和复跑命令，判断每个端点是 `covered-exact`、`task-family-only`、`candidate-only` 还是 `blocked`，并能决定下一批是否进入 L3/SFT；没有把公开 BioMatrix 评测分母冒充训练分母。
- 为什么做：BioMatrix 已有小分子任务族和公开评测证据，但当前缺的是 benchmark 版本、非测试 train/val 身份、逐行来源和 reasoning 证据字段。先把可用范围和最小缺口分开，避免重复造全库或把通用 SFT 数量当成 benchmark 覆盖。

## 背景与依据

### 已知结论

| 结论 | 数字与适用范围（含没覆盖的） | 出处（文件名） |
|---|---|---|
| BioMatrix 公开模型有小分子任务族评测覆盖 | 公开 4B-SFT 评测回执记录 76 个任务/子任务；SMolInstruct 14 项共 66,122 条主评测记录，包含 ESOL、Lipo、BBBP、ClinTox、HIV、caption、forward、retro、名称转换和分子生成。该数字是评测记录，不是训练行数 | `EVALUATION_REPORT.md` |
| 评测端点分母已知 | ESOL 112/112、Lipo 420/420、BBBP 197/185、ClinTox 144/143、HIV 4107/3813；前一数字为本地请求/评测输入，后一数字为核心表官方 test。两者不自动代表同一成员集合 | `EVALUATION_REPORT.md`；`core-benchmark-v1.md` |
| MoleculeQA 有公开评测格式 | Structure/Source/Property/Usage 四类共 11,572 条双表示评测记录；没有非测试 QA train/val 的当前准入回执 | `EVALUATION_REPORT.md`；`molecule-benchmark-data.md` |
| PEER 只覆盖部分跨模态端点 | 公开评测含 BindingDB 5,230、PDBBind 285 等 PEER 任务；这不是 M3D-LBA 的 3D split，也不是 SMP/rMD17 | `EVALUATION_REPORT.md`；`core-benchmark-v1.md` |
| BioMatrix 上游源行有分子与 interaction 子集 | `biomatrix-sft-public-v1` 登记 molecule_1d_smiles、molecule_1d_selfies、molecule_3d、interaction_1d、interaction_3d 等；9B 混合配方列 33,772,974 个 encoded views、123,163 validation views，其中 molecule/interaction 池列 404,967 个样本位。没有端点级 train/val 数量和当前 L3 准入证明 | `data/v0/sft/paths.md`；`sft-task-balanced-v2/README.md` |
| 当前真正缺的是任务对齐证据 | 公开 SFT/评测可以标记 `task-family-only`；只有 source revision、非测试成员、split、正文/答案 hash、manifest 和隔离证据齐全，才可标记 `covered-exact` | `molecule-benchmark-data.md`；`demand-driven-flow.md` |
| 阶段二不能用 DDB 测试内容补造 | DrugDiscoveryBench 登记 82 个 evaluation-only tasks，rubric/ground-truth/outcome/process 均为空；不得把题目、答案、rubric 或改写放入训练 | `molecule-benchmark-data.md`；`demand-driven-flow.md` |

已知缺口：BioMatrix public v1 的逐行 task/source map、各 benchmark 的非测试 train/val 成员、BH/Suzuki 的分类阈值与固定 IDs、SMP/rMD17/LBA 的 exact 3D payload，以及可验收的分子机制/证据 reasoning 监督尚未闭合。若某条输入无法读取，不补猜测，标为 `unknown` 或 `blocked` 并写明路径与原因。

### 两阶段范围

| 阶段 | 目标范围 | 本阶段要补的缺口 | 边界 |
|---|---|---|---|
| 第一阶段：直接理解/分类/回归 | M-ESOL、M-LIPO、M-BBBP、M-ClinTox、M-HIV、X-MOLECULEQA、R-BH、R-SM | BioMatrix 任务族与当前 benchmark 的 source revision、split、非测试成员、标签/单位、join key、正文 hash 和 manifest 绑定；可闭合端点交最小研究候选 | 不把测试题/答案/rubric 改写作训练；不把连续 yield 自动二值化；不处理 SMP/rMD17/LBA 3D exact split；不做生成 |
| 第二阶段：证据 reasoning | 小分子性质/用途/反应条件的出处约束问答与机制链 pilot | 从非测试 ChEBI、Rhea、PubChem 或已登记反应来源构造 20 条 evidence-grounded items，保留证据定位、答案和合成/人工属性 | 不使用 DDB 82 个测试任务及 rubric；不声称完成机制正确性 benchmark；不训练模型或构造长 CoT |

第一阶段先交覆盖矩阵和可用端点小批；某端点没有完整成员信息时仍要交 `blocked` 行，不等待所有端点闭合。第二阶段只需形成可审计 pilot，不以 20 条推断全量覆盖。

### 代码版本

- 无新增代码要求；可复用 `/nas/nas8/users/wzc/code/scinetics-data` 的只读读取工具。若写检查脚本，放 xux 个人目录，开始时记录实际 commit、Python/依赖版本和命令，不改共享工作树。

### 参考链接（最多 4 个，必须打开才能干活的）

- [核心 benchmark 表](../../../benchmark/scientific/core-benchmark-v1.md)
- [小分子 desk 缺口报告](../../../scratch/desk/molecule-benchmark-data.md)
- [BioMatrix 公开 SFT 评测回执](../../../archive/experiments/maps/T17-multimodal-tokenizer-in-scinetics/tickets/08-1115-3d-10b/resume-20261116-r1/fp8-large-2000-r1/source/legacy/biomatrix-reproduction/reference/evaluation/EVALUATION_REPORT.md)
- [需求驱动数据流](../../../data_lake/design/demand-driven-flow.md)

## 输入

| 路径 | 内容 | 读/写 | 版本 |
|---|---|---|---|
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-CPT/data/biomatrix-sft-public-v1` | BioMatrix public v1 上游源行：molecule/interaction 子集 | 只读 | 以目录内 manifest/revision 为准；若无 manifest，报告 unknown |
| `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/sft-task-balanced-v2` | 9B task-balanced 配方、接受回执和小型索引 | 只读 | 以 `data-acceptance.json`、mixture/index receipt 为准，不直接 glob 大文件 |
| `/nas/nas3/users/wzc/datasets/_catalog/l1-v3` | 已登记小分子 L1 单元、manifest 和来源定位 | 只读 | 开工记录实际 manifest SHA；遵循放宽 L1 标准 |
| `/nas/nas8/users/wzc/docs/benchmark/scientific/core-benchmark-v1.md` | benchmark 端点、官方分母和指标 | 只读 | 当前 core benchmark 版本 |
| `/nas/nas8/users/wzc/docs/maps/T9-item-card/` 与 `/nas/nas8/users/wzc/docs/maps/T20-molecule-reaction-understanding-brief/` | 小分子已有 L3、T20 候选和反应 handoff | 只读 | 只读相关 Markdown/小型回执，不做全库扫描 |

假设 BioMatrix 数据已存在且可读；无需下载、重新编码或启动数据作业。若实际路径或账号权限与上述不符，只记录阻塞，不自行改权限。

## 交付物

| 文件 | 格式与列 | 说明 |
|---|---|---|
| `coverage-matrix.csv` | `benchmark,stage,task_family,status,source_revision,train_n,val_n,test_n,unit,manifest_sha256,non_test_proof,leakage_check,evidence_path,gap_reason` | 8 个第一阶段 benchmark 组各至少一行；状态只能用 `covered-exact`、`task-family-only`、`candidate-only`、`blocked`、`not-in-scope` |
| `stage1-gap-report.md` | Markdown | 每个端点写已覆盖字段、缺失字段、可复用 BioMatrix 资产、最小补法、数量单位和当前阻塞；不得用评测记录数替代训练数 |
| `stage1-pilot.jsonl` | 每行至少含 `item_id,benchmark,source,source_revision,split,input,target_or_answer,evidence_ref,content_sha256,status` | 对能建立来源与非测试隔离的端点各至少 3 条；无条件闭合时写入 `blocked` 说明，不伪造样本 |
| `stage2-reasoning-pilot.jsonl` | 每行至少含 `item_id,task_type,question,answer,evidence_source,evidence_locator,evidence_text_or_structured_ref,source_revision,split,teacher_or_human,content_sha256` | 20 条非测试 evidence-grounded items；答案和证据分开保存，合成条目标明 teacher/version |
| `stage2-gap-report.md` | Markdown | 说明 reasoning 类型、证据来源、可验证字段、尚缺的 rubric/scorer/人工审查和下一批范围 |
| `progress.md` | 每行日期、阶段、已查端点/数量、阻塞、下一步 | 写在 xux 个人目录或本任务目录，不改 desk roster |

所有新文件写入 `/nas/nas8/users/xux/` 下的个人版本目录或 `assignment/tasks/B-20261116-02/`；不写生产 L1/L2/L3，不覆盖他人文件。

## 验收标准

1. `coverage-matrix.csv` 覆盖 8 个第一阶段 benchmark 组；每行都有状态、分母单位、证据路径和缺口原因。若没有 train/val 成员或 manifest SHA，必须是 `task-family-only` 或 `blocked`，不能是 `covered-exact`。
2. 阶段一可闭合端点各交至少 3 条非测试候选；每条有来源定位、原标签/答案、split、版本和正文 hash。候选数量按端点分别计，不跨端点相加；已有 BioMatrix 评测数据不能直接当候选训练数据。
3. 阶段二恰好交 20 条 pilot；每条证据可回查到来源记录/文档定位，答案、证据和 teacher/人工属性齐全；DDB test ID、答案或 rubric 的 hash 交集为 0，无法证明时标 `blocked`。
4. 所有汇总都能由输入 manifest 或交付文件复算；记录数、分母和状态对账差额为 0。不能读取的文件、缺失字段和权限错误分别计数，不用 0 代替 unknown。
5. 不写生产 L1/L2/L3、不下载大文件、不启动数据/训练作业、不改 T31 或其他 desk claim；报告中保留实际路径、revision、SHA 和时间点。

通过例：ESOL 的 BioMatrix 公开评测 112 条只记为 `task-family-only`；另从非测试来源找到 3 条有 train/val 身份、正文 hash 和 manifest 的候选，写入 `stage1-pilot.jsonl`，并在 gap report 中列出剩余版本差异。

反例：把 BioMatrix 的 404,967 个 molecule/interaction 样本位写成 ESOL train 数；把 BBBP 197/185 评测分母写成训练成员；把 DDB 测试题、答案或 rubric 改写成 20 条 reasoning；把 BH/Suzuki continuous yield 无阈值转为分类标签。

## 不做与约束

- 不做：模型训练、GPU/CPU 数据作业、大规模扫描、下载、生产 L1/L2/L3 写入、L4 发布、全库盘点、生成任务、SMP/rMD17/LBA exact 3D 对齐、DDB 测试集训练化。
- 现有 BioMatrix、L1、L2、冻结 L3 和其他 desk 资产只读；不删除、覆盖或修改他人文件，不接管 T31、T9 或 T20 claim。
- 需要批准（requester wzc）：任何超过 50 GB 的扫描、超过 100 MB 的下载、集群/worker/GPU 作业、生产数据发布、共享权限变化。当前默认不需要这些动作。
- 若某端点的标签、阈值、版本或 split 不能从来源确认，写 `unknown/blocked`，不能用常识补齐。

## 资源与权限

- 账号与目录：负责人 xux，`/nas/nas8/users/xux/`；现有输入只读，个人目录可写。任务书不承诺额外权限。
- 计算与额度：本任务默认 CPU 小型读取和 Markdown/CSV/JSONL 产物；不启动训练、worker 或集群作业。大扫描需先向 wzc 申请执行器。
- 数据政策：内部非商业研究；沿用记录数守恒、整文件 SHA 与 manifest 一致即可读的放宽 L1 标准；L3 覆盖分母取所用 L1 单元 manifest，按需读取 L2。

## 汇报

- 每个工作日向小分子 desk/wzc 汇报一行：阶段、已判定端点、数量与单位、`covered-exact/task-family-only/blocked` 计数、下一阻塞。
- 详细结果写入 `progress.md` 和两个阶段 report；不得只口头报告“有覆盖”。
- 完成后由 wzc 复核并决定是否进入后续 L3/SFT 任务；xux 负责认领与执行，不自行把候选发布为生产资产。

## 时间点

| 日期 | 里程碑 |
|---|---|
| 认领日 | 确认 BioMatrix 输入路径、revision、manifest 是否可读；先交 8 行 coverage matrix 草稿 |
| 第一个工作日 | 完成阶段一 8 端点状态、可复用/缺失字段和首批候选范围；提交 `stage1-gap-report.md` |
| 第二阶段开工 | 固定非测试证据来源和 item schema；不得先读 DDB test 内容构造训练题 |
| 后续首批 | 交 20 条 reasoning pilot、`stage2-gap-report.md` 和复跑/回查说明 |
| 截止 | 待定；如遇权限、版本或来源阻塞，先交带证据的 blocked 结果，不等待全端点闭合 |

## 问题与决定记录

- 2026-11-16（human）：用户要求在“假设已有 BioMatrix 数据”的前提下，重新列出小分子两阶段数据缺口，并形成由 xux 负责认领的任务书。
- 2026-11-16（desk）：将阶段一限定为 8 个直接理解/分类/回归/事实问答 benchmark 组；将阶段二限定为 20 条非测试 evidence-grounded reasoning pilot。公开 BioMatrix 评测覆盖只作为 `task-family-only` 证据，未将其评为 benchmark train/val 覆盖。
- 2026-11-16（desk）：沿用放宽 L1/L3 标准；不启动下载、数据作业、训练或生产层写入；生成任务、SMP/rMD17/LBA exact 3D 与 DDB test 训练化明确排除。
