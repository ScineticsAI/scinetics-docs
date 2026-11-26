---
id: B-20261113-02
title: AI4S 推理（reasoning）数据构造：核实文献、设计配方并做三个小试验
assignee: xux
reviewer: wzc
requester: wzc
status: assigned
source: maps/T14-sci-fm-survey/map.md
created: 2026-11-13
due: 2026-11-17
access: 只读 T14 产物、条目表、核心 benchmark 表与 L1；写入自己的目录；集群作业经 desk 或执行器
---

# AI4S 推理（reasoning）数据构造：核实文献、设计配方并做三个小试验

## 目标
- **场景**：科学模态理解训练（DNA/RNA、蛋白、小分子、细胞、材料及跨模态）所需的**推理类训练数据**，用我们已有的 L1 来源记录和 L3 训练条目构造；本任务书只做调研、配方设计和三个小试验，不训练模型，不需要 GPU（同源比对走 CPU 执行器）。
- **指标**：(1) 文献表：《先读》8 篇 100% 标“正文已读”，其余每行标证据级别；(2) 试验 1 泄漏：核心 benchmark 表中有可取评测实体的行 × 三级（实体 ID / scaffold / 同源簇）的交集数 ÷ 评测实体数；(3) 试验 2 可验证性：可程序判定的实体包占比，失败原因分类；(4) 试验 3：L3 facets 小图上 1–3 跳可出题数及高度数节点占比。所有数字来自提交的脚本。
- **完成标志**：评审人读完 `recipe-design.md` 和三份试验报告，能决定先做哪 2–3 个配方，以及各需要多少数据和算力（有来源或标“估计”）。
- 为什么做：本版训练侧重科学模态理解，推理数据是缺口；T14 只覆盖了模型与评测，没有系统调研推理数据怎么构造。

## 背景与依据
### 已知结论
| 结论 | 数字与适用范围 | 出处（文件名） |
|---|---|---|
| 阶段判据 | 有轨迹监督才记 CoT 蒸馏；有策略奖励更新才记 RL；“生成解释”不等于推理正确；ESM3 的“CoT”是序列→结构迭代，不是语言推理 | T14 synthesis.md；unified-reasoning.md |
| SciReasoner | SFT 后用 DeepSeek-R1-Distill-Qwen-32B 做 CoT 冷启动（只留答案正确的轨迹）→ DAPO；奖励为距离/匹配/工具验证归一到 [0,1]；Table1 列 570K CoT / 72K RL；论文内 token 与 SFT 总量互相矛盾 | T14 synthesis.md |
| Intern-S1 | BoN 奖励筛选 SFT → online RL（>1000 任务，规则/环境/验证模型）；完整去污染清单未公开 | T14 synthesis.md |
| Carbon-X（DNA） | SFT + 两轮 GRPO 可验证奖励；做 DNA 跨度、文本 n-gram、同源检索去污染；评测时 thinking=False | T14 synthesis.md 第 30 行 |
| ether0 | 640,730 题、18 类任务、375 子任务；题目来自 ChEMBL、COCONUT、ORD、PubChem，作者称只用已合成分子；SFT 轨迹由 DeepSeek-R1 在训练题子集上生成。数字来自 arXiv 正文提取，未复现 | literature-draft.md |
| 多数模型不公开细节 | 去污染、轨迹验证方式、配比几乎都未公开；“R1/迭代”类命名不能当语言 CoT 证据 | T14 synthesis.md |
| 初稿文献的证据质量 | 33 项新增中约 21 项只有检索摘要，数字未核验，只作线索；9 篇打开过但每次只读到前约 100k 字符的提取；教师模型许可未核查 | literature-draft.md |
| 评测边界 | 评测题、参考答案、rubric（含 DrugDiscoveryBench）只用于评测，不得进入训练数据构造；DrugDiscoveryBench 的数据卡尚未读取 | 用户指定 2026-11-13 |
| 评测集已固定 | 核心 benchmark 表（约 49 行，含各行指标与是否 3D）取代原“18 个目标”矩阵；协议状态多数仍标“未核” | [核心 benchmark 表](../../../benchmark/scientific/core-benchmark-v1.md) |
| 放行规则放开 | HOLD 条目默认准入，近重复与外部引用不再核查；只剩与已登记 benchmark held-out 的完全哈希排除。试验 1 因此成为间接泄漏的唯一度量 | docs/decisions.md 2026-11-13 |
| 本期规模 | L4 目标 100B token；10B 子集只用于稳定性与 infra 冒烟 | docs/decisions.md 2026-11-13 |

已知缺口：没有任何一条配方在我们的 L1/L3 上试过；L3 条目里能机器出题且程序可判定的比例未测；评测实体与 L3 的泄漏率未测。

### 代码版本
- 无现成代码；验证器用 RDKit 规则，同源比对用 MMseqs2。你的脚本放入自己的目录并随交付提交。

### 参考链接
- [文献初稿](../B-20261113-02/literature-draft.md)：33 项新增 + T14 已读 8 项，含《先读》清单。
- [核心 benchmark 表](../../../benchmark/scientific/core-benchmark-v1.md)：试验 1 的评测实体来源（以此表的行为目标，旧的 18 个目标矩阵仅作对照）。
- [训练条目定义](../../../data_lake/03-tasks-samples/training-item.md)：L3 条目与 facets。

## 输入
| 路径 | 内容 | 读/写 | 版本 |
|---|---|---|---|
| `maps/T14-sci-fm-survey/tickets/` | T14 模型表、benchmark 表、矩阵 | 只读 | 以开始日期的文件为准 |
| `/nas/nas6/users/wzc/datasets/training-items-v1/` | L3 训练条目产物 | 只读 | 开始前由负责人与 requester 固定并记入决定记录；T9 放行改动交付后的新修订版为准 |
| `/nas/nas3/users/wzc/datasets/_catalog/l1-v3` | L1 线上 catalog，试验 1–3 取评测实体、来源记录和 facets 对应的原始记录 | 只读 | 开工时记 manifest SHA |

### L1 读取方式（只读）
- **入口**：线上 catalog `/nas/nas3/users/wzc/datasets/_catalog/l1-v3`（软链，指向当前发布版本；开工时把 `manifest.json` 的 SHA 记入决定记录）。读取器 `/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3/reader.py`，在该仓库根目录下 `import` 使用；依赖版本以仓库 `requirements.lock` 为准。
- **常用调用**（出自 reader.py 文件头说明）：`read_record(record_id, dataset=None, columns='core')` 读一条；`scan(dataset, columns=[...], filters=...)` 按数据集流式读，每次返回一个 pyarrow Table；`scan_unit(unit, columns='core')`；`children(record_id, child)` 读子表；`keys(namespace, value)` 按实体键反查。`columns='core'` 会跳过正文和 `raw_record` 等重列；需要正文时只取需要的列。列名与取值以 `ops/l1_v3/contract.py` 为准。
- **规则**：只读，不写 L1、L2、内容库，不改 reader；不用目录遍历代替 catalog；单次扫描预计超过 1 小时或读取超过 50 GB 时，先向 desk 申请走集群执行器；n01 上只做抽样检查。
- **第一天自检**：从条目表取 3 个来源记录，用 `read_record` 读回并把 record_id、数据集、读到的列写入决定记录。账号读不到或缺依赖时报告 desk，不自行改权限或装包（本任务书不承诺权限，账号在 L1 路径上的读权限与可用 Python 环境未核实）。

| `assignment/tasks/B-20261113-02/literature-draft.md` | 文献初稿 | 可改（复制到自己目录再改） | 初稿 |

## 交付物
| 文件 | 格式与列 | 说明 |
|---|---|---|
| `literature.csv` + `literature.md` | 列：`work, year, domain, question_source, rationale_source, verifier, scale, training_use, evidence(正文已读/仅摘要/未读), url, notes` | 至少精读《先读》8 篇（ether0、Chem-R、BioReason、SciReasoner、ChemDFM-R、WildSci、神经科学 KG 课程、PFUA），补全摘要级条目的状态；不一致之处（如 ChemCoTBench 的“专家标注”与方法段不符）要写明 |
| `recipe-design.md` | 配方分类（题源 × 理据来源 × 验证器 × 规模），为每个模态（DNA/RNA、蛋白、小分子、细胞、材料、跨模态）写“可用 / 缺口 / 风险”，推荐 2–3 个先做的配方及理由 | 只写当前设计，不写进度 |
| `pilot-1-leakage.md` + 表 | 泄漏基线（见下）：18 个目标的评测实体与 L3 条目在“实体 ID / scaffold / 同源簇”三级的交集率 | 数字来自脚本 |
| `pilot-2-verifiable.md` + 表 | 3 个 ether0 式程序验证器（RDKit 规则）+ 可由 facets 机器出题且可程序判定的实体包占比与失败原因分类 | 含代码 |
| `pilot-3-facet-kg.md` + 表 | 把 L3 facets 的实体-关系组成小图，统计 1–3 跳可出题数与高度数节点占比 | 含代码 |
| `progress.md` | 每个工作日一行 | 见汇报 |

## 验收标准
- 文献表每行有证据级别和 URL，摘要级条目不得被引为结论；《先读》8 篇均为“正文已读”，并有各自 3–5 行的配方摘要。
- 每个试验写清分母、样本量、随机种子和命令；表中数字能由提交的脚本重跑得到。
- `recipe-design.md` 对每个推荐配方回答：题从哪来、理据怎么生成、怎样验证、泄漏怎么防、需要的规模与算力（有来源或标“估计”）。
- 通过例：试验 1 的表有“目标 × 级别 × 交集数 / 评测实体数”，并说明评测实体怎么取得。
- 反例：只写“泄漏很少”而无分母；把检索摘要里的数字当结论；用评测集或 DrugDiscoveryBench 的题目做训练题。

## 不做与约束
- 不做：下载模型权重或大数据集；训练模型；使用评测集、参考答案或 rubric 构造训练数据；把评测集内容写进配方示例。
- 教师模型：先只用开放权重模型；使用付费 API 前须 requester 批准，且任何密钥不得写入任务书、代码或日志。涉及大模型生成的批量任务，经 desk 指定的脚本，不用编码代理读写数据。
- 需要批准（requester）：下载超过 100 MB 的数据；提交集群作业超过约定算力；扩大账号权限。
- 同源比对（MMseqs2）属中等规模计算，走集群执行器，不在 n01 上跑。

## 资源与权限
- 账号 `xux`（`/nas/nas8/users/xux/`）。T14 产物与条目表只读；写入自己的目录和 `assignment/tasks/B-20261113-02/` 下。权限变更向 requester 申请，任务书不承诺。
- 计算：试验 2、3 是小规模；试验 1 中的同源比对走执行器，由 desk 协助起作业。 GPU 若需要，只用 H100 池 n01–n04，经执行器或 desk，不使用 Pro5000。

## 汇报
- 每个工作日一行进展与阻塞写入 `assignment/tasks/B-20261113-02/progress.md`（日期、做了什么、数字与分母、阻塞）。
- 每个试验完成后一页结论发给 requester 与 reviewer。

## 时间点
| 日期 | 里程碑 |
|---|---|
| 2026-11-15（周日） | 固定输入版本；《先读》8 篇精读 |
| 2026-11-16（周一） | 文献表核实完成；试验 1 |
| 2026-11-17（周二，due） | 试验 2、3；配方设计初稿；交付与评审 |

## 问题与决定记录
- 2026-11-13：按最新进展修订：评测目标改用核心 benchmark 表；记入放行放开（试验 1 变为间接泄漏的唯一度量）与 100B 目标；加入 L1 读取方式（账号可用性待第一天自检）。
- 2026-11-13：任务书由 desk 起草；文献初稿由子 agent 检索（9 篇打开、约 21 篇仅摘要，教师模型许可未核查，未跑代码）。试验范围从初稿的 11 个问题缩为 3 个，其余问题（难度分布、投票标签质量、指标与真值、许可清单等）留作后续。
- 2026-11-13：用户指定 DrugDiscoveryBench 为目标 benchmark（agentic 评测）；仅用于评测，其 HF 数据卡尚未读取。
- 2026-11-13：按 wzc 意见重写目标与背景：目标写明场景、指标、完成标志；T14 与初稿的关键结论写入正文，外链收到 3 个。
- 2026-11-14：wzc 决定：本任务一律使用 ADT 接入版代码：分支 `feat/adt-molecule-3d-20261114`（已 push 到 ScineticsAI/scinetics，基于 PR #5 `98e5310`），提交 `483800408803e2a057ed7d9ab3f047c22c807487`，只读本地副本 `/nas/nas8/users/wzc/code/scinetics-worktrees/t17-adt-4838004`；取代上面 `98e5310` 的代码版本。
- 2026-11-14：wzc 决定 xux 的 GPU 只使用 H100 池 n01–n04；due 定为 2026-11-17（周二），状态改为 assigned；时间紧，试验做不完的在交付里明说，不凑数。
