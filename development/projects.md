# 代码仓库地图

本页维护代码职责和开发入口；导航核对日期为 2026-10-19。开发步骤见 [开发流程](README.md)，依赖与运行环境见 [环境说明](environment.md)。数据来源和发布契约由 [data](../archive/data/training-history/README.md)维护，配方与训练规则由 [models](../models/README.md)维护，新实验过程由 [实验记录](../experiments/README.md)维护，各仓库的模块细节以仓库自身文档为准。

| 工作 | 维护仓库 | 主要输出 |
|---|---|---|
| 实体规范化、来源连接、去重、曝光选择、关系与证据归层 | [scinetics-data](/nas/nas8/users/wzc/code/scinetics-data) | 数据索引、选择清单、overlay、manifest 和校验回执 |
| 科学模态编码、数据读取、packing、CPT/SFT | [scinetics](/nas/nas8/users/wzc/code/scinetics) | 训练输入、模型权重与消费回执 |
| 历史实验编排、评测、诊断与研究记忆 | [AI4AI 归档](/nas/nas8/users/wzc/archives/code/ai4ai/README.md) | 已停维护；保留实验记录、代码、分支及未提交成果 |
| 数据规则、版本契约与发布说明 | [docs/data](../archive/data/training-history/README.md) | 人可读策略及权威产物入口 |

当前收束目标、评测入口和旧仓库接续顺序见[开发与评测收束](#开发分支与评测入口收束)。下文 AI4AI 的入口用于现存依赖与历史复核。

## scinetics-demo

旧推理Demo说明页已移除，当前正式入口待原维护者确认。模型服务、权重与正式评测沿各自入口管理。

## scinetics

- [项目地图](/nas/nas8/users/wzc/code/scinetics/PROJECT_MAP.md)、[本地项目契约](/nas/nas8/users/wzc/code/scinetics/docs/LOCAL_PROJECTS.md)、[工作约定](/nas/nas8/users/wzc/code/scinetics/AGENTS.md)。
- [训练入口](/nas/nas8/users/wzc/code/scinetics/train.py)、[配置说明](/nas/nas8/users/wzc/code/scinetics/configs/README.md)、[训练契约](/nas/nas8/users/wzc/code/scinetics/docs/MODEL_TRAINING.md)。
- [数据编码和读取](/nas/nas8/users/wzc/code/scinetics/src/scinetics/data)、[数据契约](/nas/nas8/users/wzc/code/scinetics/docs/DATA_CONTRACTS.md)；D1 训练读取和课程消费在此维护。
- [CPT 实现](/nas/nas8/users/wzc/code/scinetics/src/scinetics/train/pt)、[SFT 实现](/nas/nas8/users/wzc/code/scinetics/src/scinetics/train/sft)。
- [历史训练快照](/nas/nas8/users/wzc/code/scinetics/legacy/training-snapshots/README.md)、[复现说明](/nas/nas8/users/wzc/code/scinetics/docs/REPRODUCE.md)。历史源码与 baselines 保留证据身份，新功能在当前模块修改。

## scinetics-data

[模块地图](/nas/nas8/users/wzc/code/scinetics-data/PROJECT_MAP.md)划分公共库、构造工具、审计、固定版本发布器与历史脚本；[实现目录](/nas/nas8/users/wzc/code/scinetics-data/scidata)维护上游数据构造，[测试目录](/nas/nas8/users/wzc/code/scinetics-data/tests)维护对应校验。2026-10-19 只读盘点有 49 个 Python 源文件、9 个测试文件；该数量不表示所有入口都已完成全量验证。

| 功能 | 实现示例 |
|---|---|
| 实体解析和全局规范化 | [identity.py](/nas/nas8/users/wzc/code/scinetics-data/scidata/identity.py)、[normalize_index.py](/nas/nas8/users/wzc/code/scinetics-data/scidata/normalize_index.py) |
| 精确去重、单视图曝光选择 | [exact_cleaning.py](/nas/nas8/users/wzc/code/scinetics-data/scidata/exact_cleaning.py)、[select_protein_pure_views.py](/nas/nas8/users/wzc/code/scinetics-data/scidata/select_protein_pure_views.py) |
| 小分子表示补全 | [complete_molecule_1d.py](/nas/nas8/users/wzc/code/scinetics-data/scidata/complete_molecule_1d.py) |
| D1 准入与证据归层 | [d2_admission.py](/nas/nas8/users/wzc/code/scinetics-data/scidata/d2_admission.py)、[d2_evidence_classification.py](/nas/nas8/users/wzc/code/scinetics-data/scidata/d2_evidence_classification.py) |

这些实现已被 [D1 准入实验](/nas/nas8/users/wzc/archives/code/ai4ai/AI4AI/experiments/plans/20261017T100054Z_d2-evidence-admission-v1.md) 和 [分子补全实验](/nas/nas8/users/wzc/archives/code/ai4ai/AI4AI/experiments/plans/20261017T062700Z_d2-molecule-1d-completion-v2.md) 引用；发布产物保存源码快照与哈希。文档中的处理规则需要这些程序执行，不能以删除重复说明为由删除构造代码。

维护分工：已有 D1 CPT 发布资产及其历史训练配方见[模型 v1 CPT 说明](../archive/models/v1/cpt-preprocessing.md)；建设中的数据 v1 目标与状态见[数据 v1 当前入口](../data_lake/README.md)，仅构造 D1-SFT。数据版本信息要求见[版本契约](../data_lake/design/data-versions.md)；代码仓库保留 API、命令与测试说明。[仓库 README](/nas/nas8/users/wzc/code/scinetics-data/README.md)已精简为安装、验证与维护说明。两种版本/时点不能相互替代。

保留独立数据构造仓库。2026-10-19 建立首次源码基线 `d04c680`，整理模块地图和历史入口，补齐 DuckDB 依赖与环境锁，使用 pytest 覆盖函数式测试；58 项单元测试及 4 项真实 tokenizer 集成检查通过。历史执行仍以当时源码 SHA 与冻结快照为准，不追认使用了新 Git commit。49 个处理模块未改写；固定版本发布器的来源路径和规模假设仍需在后续泛化工作中显式配置。

## AI4AI 历史归档

项目已停止维护，原 code 下的 AI4AI/RSI 工作区集中至 `~/archives/code/ai4ai/`，不留原位链接。下列入口用于历史复核，不作为当前开发主线。

- [架构](/nas/nas8/users/wzc/archives/code/ai4ai/AI4AI/docs/ARCHITECTURE.md)、[开发说明](/nas/nas8/users/wzc/archives/code/ai4ai/AI4AI/docs/DEVELOPMENT.md)。
- [任务适配与治理](/nas/nas8/users/wzc/archives/code/ai4ai/AI4AI/rsi_governance)、[评测入口](/nas/nas8/users/wzc/archives/code/ai4ai/AI4AI/evaluation)、[研究记忆](/nas/nas8/users/wzc/archives/code/ai4ai/AI4AI/memory/README.md)。具体任务的接通范围以其协议和验收记录为准。
- [实验单元](/nas/nas8/users/wzc/archives/code/ai4ai/AI4AI/experiments/plans/README.md)记录完整生命周期，运行产物按各实验登记位置保存。
- [训练锁](/nas/nas8/users/wzc/archives/code/ai4ai/AI4AI/training.lock.json)记录审阅的训练实现。`AI4AI/training` 指向 scinetics，训练代码更新后显式更新审阅记录。

## 依赖与历史边界

2026-10-29 的[分支清理扫描](../archive/development/20261029-branches.md)确认43个已合并且未检出的本地分支、1个重复归档别名，以及8个干净worktree回收候选；本次未删除。近期开发、独有提交、未提交改动和共享Git对象库的保留依据见该记录。

BioMatrix 提供科学模态组件，LlamaFactory 提供训练引擎；代码位置、环境与兼容性核验入口见 [环境说明](environment.md#代码依赖与版本核验)。

`RSI` 是 AI4AI 的历史名称，其旧路径别名已移除；新导航使用归档入口。worktree 是分支工作副本，运行时记录实际路径、commit 和未提交补丁。旧 Scinetics 复现代码及迁移归档保留历史身份，不作为第二套当前实现。

[2026-10-16 仓库身份快照](../archive/project-inventory-20261016.json)只记录当时提交与工作树状态，不代表当前版本或运行验收；scinetics-data 不在该早期快照中。旧协作设想见 [历史提案](../archive/repository-proposal-20260920.md)。

## 开发分支与评测入口收束

日常开发保留两个职责清楚的代码入口：`scinetics/main` 负责模型、训练与推理评测，`scinetics-data/master` 负责可复用的数据构造。需要集成时最多维持一条 scinetics 活跃开发分支，实验和一次性报表进入原票与 scratch。既有训练、恢复和评测仍按原提交定位。这里的两条主线是维护目标，物理迁移和分支回收沿原 [T61](../archive/maps/T61-home-workspace-layout/map.md) 执行。

### 退役与接续顺序

| 项目 | 去向 |
|---|---|
| AI4AI 与 RSI | 已停维护并集中到 [AI4AI 历史归档](/nas/nas8/users/wzc/archives/code/ai4ai/README.md)，code 顶层原入口和 RSI 别名已移除。NAS7 评测工作树、数据和环境保持原位，关联 Git 指针已修复。 |
| EvalScope、FoldBench、Terminal-Bench | 按上游版本或实际提交固定，只维护必要的本地适配。观察到 EvalScope fork 为 `2da294fb`、FoldBench 为 `4273f687`、Terminal-Bench 为 `7131e437`。四项通用评测实际使用已安装的 EvalScope 1.13.0。 |
| BioMatrix、LlamaFactory、PAPERQA 及基础设施项目 | 依赖、在用服务或独立业务按各自维护边界保留。版本与配置随运行回执记录。 |
| 历史工作树与分支 | 已合入且无依赖的分支退出日常维护。未合入分支先判定合并还是冻结提交，工作树由 Git 原生流程处置。冻结保留独有提交和补丁。 |

2026-11-18 元数据快照覆盖 code 与 benchmarks 的 53 个顶层入口，23 个入口解析到 18 个 Git 存储，其中部分共用工作树。scinetics 有 20 个本地分支、19 个工作树（含本次隔离副本）。除 main 外，有 4 个分支已被当前 HEAD 包含，其中仍有已检出分支。AI4AI 有 49 个本地分支、37 个登记工作树。可达性只说明提交已合入，工作树清洁及运行依赖须另核。[仓库快照](../scratch/infra/T62-evaluation/repository-inventory.json)

### ADT 源码归属

ADT 模型接口沿 `scinetics/main` 维护。[protein_fold_grpo](/nas/nas8/users/wzc/code/protein-folding/README.md) 是蛋白结构偏好学习的统一项目，收纳 ADT-Fold 的单链 DX2 源码与 ESMFold 基线、评分器及负结果复现。已验收的 ADT 推理加速 worker 和相关 Python 源码已按原回执冻结入项目，实际部署继续沿原回执。旧 ADT / PPI 项目集中在 [legacy-projects](/nas/nas8/users/wzc/code/protein-folding/legacy-projects/README.md)，保留各自 Git 历史和未提交修改，code 顶层原入口已移除。历史整理依据见 [T61-07](../archive/experiments/maps/T61-home-workspace-layout/tickets/07-adt-consolidation/ticket.md)。

### 统一评测入口

以 `scinetics.benchmark` 为首个入口。已有 SGLang 或其他 OpenAI 兼容服务提供推理，EvalScope 提供通用评分。评测环境单独维护，模型服务保留其设备和算子兼容的运行环境。各任务共用模型身份字段、冻结输入引用和结果分母。服务端模型、模板与 tokenizer 溯源的依据保存在原回执。

已实测 quick 706 题、full 13,271 题可由同一环境读入。使用方式见[工作副本运行说明](/nas/nas8/users/wzc/code/scinetics-worktrees/unified-evaluation/docs/BENCHMARK.md)。指定实际服务和权重后再验收真实评分。科学任务优先复用 [T50](../archive/maps/T50-sglang-model-benchmarks/map.md) 的任务映射及 scorer，结构和 Agent 任务通过同一入口调用各自固定执行器。任一输出缺项按原完整分母记录。
