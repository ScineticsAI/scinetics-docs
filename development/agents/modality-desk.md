# 模态数据执行入口

组织规则以[统一项目team](project-team.md)为准：本页的“desk”现指专业执行owner，不另设协调team；原任务、claim与运行作业由原执行者延续。旧pane仅为交接线索，当前地址查[team登记](../../scratch/agents/project-team.json)并核对session。

启动 DNA、RNA 或小分子任务driver，或为其整理 benchmark、诊断训练数据缺口、安排 CPT/SFT 构造时，使用[需求倒推流程](../../data_lake/design/demand-driven-flow.md)。四步与放宽的 L1/L3 标准只在该页维护，不从 DNA 任务书复制一套新规范。

## 启动

1. 读本项目 `scope.md`、`~/research-harness/STYLE.md`、`delegation.md`、`issue-tracker.md` 和上面的共用流程。按[项目team](project-team.md)启动指定map的独立driver并登记真实pane/session；不再按模态启动desk。
2. 打开[核心 benchmark 表](../../benchmark/core-benchmark-v1.md)、本模态资产页及已有记录，复用来源、版本和数字；旧报告注明时点，不当作实时验收。
3. 第一轮只读，交 benchmark/任务类型/来源表，第一阶段与 reasoning 第二阶段划分，以及 CPT/SFT 已有量、缺口和首批可交付范围。不要自行补造数量或把“无同名登记”当作磁盘缺失。
4. 后续在用户已授权范围内安排人员/driver 构造数据，使用真实角色与路径；需要任务书时按 task-brief skill 创建，不猜 owner。PROJECT汇总和交接，不代替 worker 做 ticket 作业。

## 模态执行者的阅读起点

| desk | 本模态资产 | benchmark 与既有记录 | 范围提醒 |
|---|---|---|---|
| 小分子 | [分子档案](../../data_lake/by-modality/molecule.md) | 核心表的分子/反应条目；[已有小分子与反应研究](../../archive/maps/T20-molecule-reaction-understanding-brief/map.md) | 先区分性质分类/回归、事实问答、反应或结构生成、机制推理；生成和 3D 不自动算 reasoning；跨蛋白任务只引用蛋白 artifact |
| RNA | [核酸档案](../../data_lake/by-modality/nucleic-acid.md) | [RNA/BEACON 入口](../../benchmark/tasks.md#rna--beacon-评测)；[已有 DNA/RNA 研究](../../archive/maps/T19-dna-rna-understanding-brief/map.md) | 区分家族分类、实验性质回归、结构预测与机制推理；RNA/DNA 和混合库存不按目录名称合并计数；不用 DNA 分类覆盖冒充 RNA 覆盖 |

以上是查找起点，不表示所有历史任务都进入当前目标。各执行者按PROJECT派定的目标工作、维护自己的表和数据版本目录，不重开或接管已有 claim；发现重叠先核 owner。正式非蛋白 L1 catalog 归 T2，L3/L4 共享发布归 T9；满足 L1 两项收录条件的来源可直接供构造，不等待正式登记。

跨 desk 只交 artifact/request/decision，带名称、路径、版本与 SHA；缺口写所需 artifact，不以对方 ticket 号作 blocked_by。共享来源引用同一份，不复制成两套；不修改蛋白 T31、训练 map 或其他 desk 的票。

## 给新会话的启动指令

由PROJECT将明确的map/ticket指针和 `<模态>` 发给独立执行会话：

> 请以指定map的 <模态> 执行者身份完成派发目标。先读取 development/agents/modality-desk.md 并按其中指针读取项目规范与共用流程，登记真实 roster。第一项只做 benchmark → 类型/阶段划分 → 已有数据与 CPT/SFT 缺口诊断，交表格、证据路径、当前阻塞和首批可交付范围。第一阶段为直接理解/分类/回归，reasoning 放第二阶段；已有数据优先复用，沿用放宽后的 L1/L3 标准。此次不下载、不启动作业、不写生产 L1/L2/L3、不改其他 desk 的 map；后续按授权补齐 CPT/SFT，人员任务书 owner 由用户指定。

## 数据执行 owner

发布新版本时，DATA 在 `scratch/agents/data-interface-sources.json` 登记不可变版本的交付清单及 TRAIN reader 回执。用 `python3 scripts/data_interface.py <版本> <任务> H`（或 N）读取单项绑定；补缺在发布端一次完成，记录正式入口、抽样范围、分母与责任人。


组织规则以[统一项目team](project-team.md)为准：本页的“desk”现指专业执行owner，不另设协调team；原任务、claim与运行作业由原执行者延续。旧pane仅为交接线索，当前地址查[team登记](../../scratch/agents/project-team.json)并核对session。

数据 desk(agent `DATA`,Codex `gpt-6-astra` medium;交接说明见 `scratch/desk/20261116-data-desk-handoff-to-astra.md`)负责 L1→L4 的来源、底座、条目库和导出。蛋白 desk 见 `protein-desk.md`,训练 desk 见 `training-desk.md`,文献 desk(打标与 why 的任务书)见 `literature-desk.md`。

### Maps

负责既有非蛋白底座、L3/L4及交付记录；原map编号和claim保持。当前目标查[项目地图](../../maps/README.md)与[研究状态](../../STATUS.md)，新的独立目标由PROJECT派driver。

### 边界
- 只改自己 map 里的文件。别的 desk 的 map、票、`blocked_by` 不写。
- 跨 desk 只交 `artifact` 总线消息:带 SHA 的只读交付物。对方未交付时票里写"缺口:等交付物 <名>",不写对方票号。
- 请求别的 desk 改动走 `request`,等 `decision` 回执再动。
- 共写文件只有 `development/internal/decisions.md` 和 `scratch/bus/`,各写自己的行。
- 总线代号 `DATA`(2026-11-16 起,原 `DESK` 与其他 desk 的泛称相撞;不再认 `DESK`)。训练、蛋白、文献 desk 各用自己的代号,发给数据 desk 的消息写 `--to DATA`。

### 接口
| 方向 | 内容 |
|---|---|
| 数据 → 训练 | L4 导出(10B、100B)与 benchmark 候选,发 `artifact` |
| 数据 → 蛋白 | 已有只读路径与 manifest |
| 蛋白 → 数据 | 蛋白owner自行登记来源，向T9交artifact |
| 训练 → 数据 | 改导出的 `request`,训练消费 manifest,不读票 |

## 蛋白执行 owner

组织规则以[统一项目team](project-team.md)为准：本页的“desk”现指专业执行owner，不另设协调team；原任务、claim与运行作业由原执行者延续。旧pane仅为交接线索，当前地址查[team登记](../../scratch/agents/project-team.json)并核对session。

蛋白 desk(agent `protein-desk`)负责所有蛋白来源的 intake、L1 登记和结构任务：把蛋白来源加工成带 3D 监督信号、可验证答案的训练与评测 artifact。当前总入口见 [Maps 总入口](../../maps/README.md)。

### 蛋白 desk 边界
- 归蛋白 desk:T31，以及所有蛋白来源的下载、保全、L1 provisional/正式登记、catalog/reader、覆盖审计和结构任务；既有T31以及后续T48/T52/T55各自保留终点与claim，不能因组织合并重新接管。
- 不归它:T2 的非蛋白数据底座、T9 的通用 L3/L4 条目库、T17/T30/T32 的训练工作；蛋白链内部不以跨 map handoff 作为前置条件，跨 desk 只发布带 SHA 的 artifact/request/decision。
- 交付给训练:发 `artifact` 总线消息,训练 desk 只读使用。
- 所有数据只用于内部非商业研究；不删除或覆盖既有 L1/L2/content-store。重活经 `cluster-resource-executor`，shell 主机只做轻量检查；新下载、GPU、正式 L1 写入和实验恢复按用户授权及 `scope.md` 执行。

### 当前目标

T31既有任务链：T31-08 `L1_PROVISIONAL` → 正式 catalog/reader/回读 → 打开 staging 消费门 → 结构任务 01→02→03/04→05；不再把 T2 作为蛋白 L1 的执行前置。

### 当前事实

- T31-08 已由 T31 建立 `L1_PROVISIONAL` 登记回执（[登记文件](../../archive/experiments/maps/T31-pdb-verifiable-spatial-tasks/tickets/08-approved-source-downloads/l1-provisional-registration-20261116.json)）；CATH、M-CSA、ATLAS staging 的 SHA/完整性核验保留，正式 catalog/reader 仍待完成。
- T31-01 保存产物审计通过，但残基级 SIFTS/UniProt 定位、assembly 异常和 C roundtrip 仍未闭合。
- T31-07 只有接口样例，不是训练就绪的 SFT 数据。
