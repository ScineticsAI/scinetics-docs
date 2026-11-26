# Scinetics 部门与协作

真实会话地址只看 [项目登记](../../scratch/agents/project-team.json)，发消息前按 session 核对 `herdr pane list`；pane 可迁移，session 不变。

## 部门

| 部门 | 负责人 | 交付什么 | 下属执行者 |
| --- | --- | --- | --- |
| 总裁办 | PROJECT | 管理目标、部门优先级、范围/预算决策、管理验收 | — |
| 数据 | DATA | 接入、构造、原版 tokenizer 编码、L3/L4 交付、benchmark 数据准备 | PROT、DNA、RNA、MOL、ANTIBODY、LIT、PAPERQA 及数据 map driver |
| Infra | RESOURCE | 资源调度服务与策略文件维护（不受理申请）、执行器配置、资源面板、存储与传输、共享框架 | STORAGE；旧 T60/T59 图保留历史 |
| 训练 | TRAIN | 实验设计与编排、训练、推理、评测协议与评分 | 训练与评测 map driver |
| HR | HR | 招聘与简历评估；独立部门，不进 Scinetics 验收统计，简历不广播 | — |
| 后勤 | SUPPORT | 临时问答、文档/工具查找；见下文 | — |

## 工作原则

- **运行审查部门已于 2026-11-21 由用户撤销**，原 OPS-REVIEW 会话升为 TRAIN 负责人；在途异常由原业务 driver/executor 的监督承担，只读进度面板保留，历史回执不删。切换合同与交接：`scratch/agents/claude-train-transition-20261121/`。

- 每项工作一个 owner、一个交付物、一个完成条件和下一动作；每张 map 一个真实 driver，按原授权直接执行。
- **状态看产物和执行器记录，不看消息。** 已启动 = 执行器 run 状态或 ticket `jobs:` 里的 `run-id@node`；已交付 = 产物路径存在且可读；工具 ACK 只证明触达。
- **派发、修正、验收与沟通：**统一遵循[STYLE：Map autonomy and bounded communication](/nas/nas8/users/wzc/research-harness/STYLE.md#map-autonomy-and-bounded-communication)；此处不另设进度回报、逐补丁ACK或验收循环。
- 进度查询使用 `python3 scripts/desk_status.py <任务键> --consumer <部门>`；原owner在[状态源登记](../../scratch/agents/desk-status-sources.json)绑定实际run与执行器记录。过期、缺失或身份不符不冒认新进展。
- 长作业的监督与恢复由原driver/executor承担，保留原run、恢复入口、资源授权和期限；消息触达、接单和实际解决分别以原执行记录为准。
- 跨 map 状态读各 map 自动生成的 `summary.json`（`map_summary.py --all`），不读他人票据目录。对同一 worker 的修正按同一交付修订汇成一份编号清单一次下发；中途只发安全、用户范围变更或需决定的阻塞。
- 同一错误第二次出现，加一条会失败的检查，不在本页加段落。本页保持 ≤80 行。

## 资源

- **统一入口：** 业务owner按[资源申请入口](../../scratch/agents/resource-intake-20261121.md)直接调用 `resource_request.py submit/status`，由全局资源调度接口受理：子申请自动继承项目策略，容量与锁检查通过即签发，否则写具体原因码；Infra 不在受理路径。资源状态读回执与 `notices.jsonl`，不发 agent 消息；bus 不承担入队。
- 原业务 driver 保持唯一作业 owner，收到新鲜分配后启动、监督和释放，在原执行记录中保留 `run-id/PID｜首个实际进展｜实际占用｜释放`。原 T56 自动调度和催办不因人工申请入口恢复；既有作业与分配不变。
- N/P 池准入由执行器在发射瞬间原子判定：重探 CPU/内存/显存/磁盘，每节点保留 max(8, 25%) 逻辑 CPU（不超过总数），按本账号每 CPU/GPU 协作锁占位；显存有占用即视为被占。不满足就拒绝，owner 等待或换节点。配置在 `cluster-resource-executor/references/cluster.json`，由 Infra 维护。
- H 池（h01–h08）不在执行器节点表，按 [H 池访问](../../reference/server/overview.md#h01-集群h01h08-八节点池) 启动，启动前由执行 owner 实查余量与锁。
- 同一资源出现优先级冲突时部门负责人直接协商，协商不成交总裁办。新增预算按 STYLE 门槛问用户。

## 跨部门交接

只有实际阻塞另一owner的产物接口才使用 `research-harness/tools/cross_desk_handoff.py`，沿原交接ID与双方任务记录；map内部修补不另建交接链。请求明确owner、产物版本、验收和期限，消费方实读后确认或一次列齐缺项；状态与超时处理由既有工具记录，不把发送成功当作业务完成。

- 数据→训练：固定版本输入、表示/模板、数量、未完项、读取入口；训练直接回实际读取结果。
- benchmark 数据准备归数据；评测协议、运行、评分归训练。交叉任务只写一个交付接口，不双重领取。

## 总裁办准入与消息

- 总裁办负责用户目标、必要决策和最终管理验收；消息触发条件按上述STYLE正本执行。决策单写清影响、已采取措施、建议与待决事项。
- **对人类 wzc：**默认 1–3 个短句、尽量 150 个汉字内，先说结果，再说最关键变化或阻塞及必须由用户决定的事；用户要细节再展开。bus/PID/hash/rank/路径和完整日志留在内部，除非它们决定用户选择；不把长报告挤成三长句，也不隐瞒失败或未通过的验收。
- **对内部 AI owner：**交接保留任务身份、版本、证据、预算、owner、依赖、验收条件和下一检查点，保留在原任务材料；给人类的短答不得替代执行合同，也不把内部交接原文发给人类。
- 部门会话只保留本部门目标、在途授权和交付接口；历史留在原 ticket。新 worker 只给目标、输入路径、输出范围和完成条件。
- 窗口与自动压缩点：部门主会话 850k/700k，后勤 400k/320k，执行 worker 250k/200k，复杂设计 worker 800k/650k。用户 2026-11-22 最新要求全部门、driver、worker 和 review 使用 `gpt-6-astra`/`medium`（不是 6.2）；Codex 新启动与恢复由启动器钉住。存量只在原 UUID 空闲、composer 为空、无作业依赖时切换并核实际页脚；旧 Claude 由原部门安全交接，不双启。
- 人读时间统一显示 JST（`Asia/Tokyo`）；机器时间戳保持原格式。

## 版本管理

- 每项代码改动固定共同base/接口与唯一owner，在独立分支或worktree完成；后继分支标依赖提交。分支验过由原维护人合main，正式训练只使用已合main的干净提交，并在准确合并提交上核最小端到端、匹配负载性能与独立恢复；运行回执绑定commit/配置/数据/模型。共享 `training_release_gate.py` 提供检查和受门控命令执行，是否已接实际发射入口须另有证据；验证分支不冒称正式发布，旧dirty改动与活作业保留。
- 每天由代码 owner 看一次待合入分支；只有来源清晰、消费者接口验收和仓库检查通过的改动合入该仓库主分支（`main` 或 `master`）。活作业使用的代码先留原提交，不在运行中改入口。合入后记录提交号与恢复入口。
- 旧 worktree 先核在途消费者和独有改动，归档或清理按精确清单执行；map 的历史票、运行证据和 ID 保留，终态由原 driver 收口。

## 产物

临时产物放 `scratch/<部门>/<任务>/`，授权、运行和验收记在原 map/ticket。可复用结论进主题文档。部门负责人每周盘点临时产物；Infra 与 STORAGE 每月盘点大资产，隔离满 7 天后按批准清单删除。见 [目录职责](../internal/layout.md#产物归位) 和 [产物维护流程](../internal/README.md#产物盘点落盘与回收)。

## 后勤 desk

单一持久会话，处理临时问答、文档与入口查询、工具用法。涉及改配置、启停作业或改变交付的，交原部门；文献库问题交 PAPERQA，SSH/网络问题交 Infra。不设 map、常驻 worker 或定时巡检。

## Herdr 展示与清理

PROJECT 工作区是用户入口；数据、Infra、训练各有工作区，主会话加每张活跃 map 至多一张常驻 tab，不为每张 ticket 长留 tab；任务与资源面板聚合在总裁办 space 的独立“项目总览 Overview”tab；采集和资源服务仍归 Infra。部门显示用 `中文 English`；map tab 用 `M编号｜简短中文名`，旧 T 编号仅显示为同号 M 别名，内部 ID/路径/票号保留，新图使用 M ID。显示映射见 `scratch/agents/herdr-display-names.json`，短名取 `scratch/agents/map-short-names.json`。票级 worker 完成且无作业依赖后及时关 pane；每个 driver 最多保留一个空闲执行 shell。只清理已登记且确认无进程依赖的临时 pane，用户终端、driver、身份不符或有活 SSH/后台依赖的一律跳过。
