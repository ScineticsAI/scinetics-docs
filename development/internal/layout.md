# 文档目录职责

这是目录归属的唯一维护表；写作、事实核验与访问规则见 [CONTRIBUTING](../../CONTRIBUTING.md)。主题目录保留稳定入口，按读者问题区分文档类型，不按类型新建空目录。

正文只分**知识、档案、计划、记录、总结**五类，定义与写法见[文件类型与写法](document-types.md)。下表的解释、参考、操作指南等旧标签描述具体用途，均归入五类；导航与附件不新增正文类型。

README 只导航；一个事实由最具体的所属页维护。设计正文只写当前契约，状态数字指向票或生成页。已有 L1/L2/L3/L4 页面按章节区分解释与参考，细节路径保持稳定。

根目录 README 是总入口，CONTRIBUTING 是维护规则，AGENTS/CLAUDE 是 agent 路由，STATUS 由 research-status 生成。根目录附件不承载新的说明正文。

## 顶层与二级目录

| 目录 | 服务谁 | 类型 | 唯一维护内容 |
|---|---|---|---|
| `archive/` | 复核者 | 记录 | 退役方案、原文和恢复证据；不作为当前设计 |
| `archive/data/` | 复核者 | 记录 | 该主题的冻结原文与证据 |
| `archive/development/` | 复核者 | 记录 | 该主题的冻结原文与证据；含带日期的工程事件 |
| `archive/experiments/` | 复核者 | 记录 | 该主题的冻结原文与证据 |
| `archive/experiments/records/` | 复核者 | 记录 | 按日期保留的实验报告和证据索引 |
| `archive/models/` | 复核者 | 记录 | 该主题的冻结原文与证据 |
| `archive/server/` | 复核者 | 记录 | 该主题的冻结原文与证据；`reports/` 放迁移、清理、故障与盘点回执 |
| `artifacts/` | 维护者 | 记录 | 工具产物，不作为说明文档 |
| `assignment/` | 受托人、面试者 | 操作指南 | 任务书与面试题，各自路径由 desk 维护 |
| `assignment/tasks/` | 受托人 | 操作指南 | 正式任务书，路径不变 |
| `assignment/technique_round/` | 面试者 | 教程／参考 | 面试练习、题面与参考材料，路径不变 |
| `benchmark/` | 评测开发者 | 解释／参考 | 任务身份、输入与评分协议；成绩归 models |
| `benchmark/protocol.md` | 评测开发者 | 解释／参考 | 评测协议：运行方式、规模、`scinetics-std` 标准格式、七项通用评测的输入与指标；成绩归 models |
| `data_lake/` | 数据维护者、消费者 | 导航 | 来源、L3 资产、L4 交付与模态档案的入口；设计契约保持知识页 |
| `data_lake/*.md` | D1 维护者（root） | 档案／知识 | 平铺页面，按层命名：`l1.md`～`l4.md` 分别是 L1～L4 入口；来源总表、内容库与选择表、训练资产、阶段池与交付档案同级放置 |
| `data_lake/design/` | D1 维护者（root） | 解释／参考 | 当前跨层设计、术语、发布契约与配图 |
| `data_lake/registry/` | D1 维护者（root） | 档案 | L1 到 L4 的产物登记表，一层一张，每个产物一行 |
| `data_lake/milestone/` | 数据维护者 | 计划／索引 | 阶段目标对应的数据版本索引，每阶段一页，指向正本 |
| `archive/data/data-lake-20261115/` | 复核者（root） | 记录 | 归档的数据湖草案、盘点、旧快照；不作为当前状态 |
| `data_lake/by-modality/` | 数据维护者（root） | 档案 | 分模态对象、内容、来源、L1–L4 资产范围、使用与验收限制 |
| `development/` | 开发者 | 操作指南／参考 | 跨仓库工作顺序、代码职责、环境入口 |
| `development/agent.md` | 开发者、agent | 操作指南 | 接任务、绑定协议、验证和交付 |
| `development/*.md` | 开发者、项目介绍读者 | 知识／参考 | framework.md 跨领域职责与接口；projects.md 代码职责；environment.md 环境；workspace.md 工作区 |
| `development/internal/` | 文档维护者、agent | 参考 | 目录职责、工作约定、跨图决定与可复用实验结论 |
| `development/agents/` | agent | 参考 | scope/domain/delegation/issue-tracker：项目级规则 |
| `experiments/` | 原实验负责人、复核者 | 记录 | 过渡目录，仅承接既有契约、脚本和证据入口。新实验进原 map 或 ticket，收口后按下文归位 |
| `maps/` | driver、desk | 状态／记录 | 研究图和票；内部路径固定，汇总由 research-status 生成 |
| `archive/maps/T1-l3-first-release/` | driver、desk | 状态／记录 | 本图 map.md、tickets/ 与证据，路径不变 |
| `archive/maps/T10-l4-stage1-candidate/` | driver、desk | 状态／记录 | 本图 map.md、tickets/ 与证据，路径不变 |
| `archive/maps/T11-storage-inventory-all/` | driver、desk | 状态／记录 | 本图 map.md、tickets/ 与证据，路径不变 |
| `archive/experiments/maps/T12-hostname-rename/` | driver、desk | 状态／记录 | 本图 map.md、tickets/ 与证据，路径不变 |
| `archive/experiments/maps/T13-docs-names-and-gateway/` | driver、desk | 状态／记录 | 本图 map.md、tickets/ 与证据，路径不变 |
| `archive/maps/T14-sci-fm-survey/` | driver、desk | 状态／记录 | 本图 map.md、tickets/ 与证据，路径不变 |
| `archive/experiments/maps/T15-data-site-restructure/` | driver、desk | 状态／记录 | 本图 map.md、tickets/ 与证据，路径不变 |
| `archive/maps/T16-training-framework-stable/` | driver、desk | 状态／记录 | 本图 map.md、tickets/ 与证据，路径不变 |
| `archive/maps/T17-multimodal-tokenizer-in-scinetics/` | driver、desk | 状态／记录 | 本图 map.md、tickets/ 与证据，路径不变 |
| `archive/maps/T2-l1-all-v3/` | driver、desk | 状态／记录 | 本图 map.md、tickets/ 与证据，路径不变 |
| `archive/maps/T3-l4-ntp/` | driver、desk | 状态／记录 | 本图 map.md、tickets/ 与证据，路径不变 |
| `archive/experiments/maps/T4-l3-labeling-handoff/` | driver、desk | 状态／记录 | 本图 map.md、tickets/ 与证据，路径不变 |
| `archive/maps/T5-storage-inventory/` | driver、desk | 状态／记录 | 本图 map.md、tickets/ 与证据，路径不变 |
| `archive/maps/T6-nas8-cleanup/` | driver、desk | 状态／记录 | 本图 map.md、tickets/ 与证据，路径不变 |
| `archive/experiments/maps/T7-eval-task-contract/` | driver、desk | 状态／记录 | 本图 map.md、tickets/ 与证据，路径不变 |
| `archive/maps/T8-lifecycle-policy/` | driver、desk | 状态／记录 | 本图 map.md、tickets/ 与证据，路径不变 |
| `archive/maps/T9-item-card/` | driver、desk | 状态／记录 | 本图 map.md、tickets/ 与证据，路径不变 |
| `models/` | 模型开发者、评测者 | 解释／参考 | 模型身份、配方和绑定模型的结果 |
| `models/init.md`、`models/init/`、`models/reference/` | 模型开发者、评测者 | 解释／参考 | init.md 为说明；目录内是机器可读登记与基线快照（json） |
| `models/milestone/` | 模型开发者、评测者 | 解释／参考 | 阶段目录：`20261204-9b.md` 是阶段目标索引；`v0/` 是第一版权重、配方与结果；`1205/` 是原 v1 更名后的 1205 版本（路线、训练工程）；每阶段指向正本 |
| `scratch/` | 当前任务执行者 | 记录 | 临时产物按 `scratch/<部门>/<任务或票号>/` 落盘，部门目录为 `data`、`train`、`infra`、`hr`、`ops-review`。既有在途路径沿用，HR 等受限资料沿原访问边界保存 |
| `scratch/quarantine/` | Infra、STORAGE | 记录 | 小型临时产物的待清理区及大文件隔离清单 |
| `scratch/T1-07/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scratch/T1-17/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scratch/T1-18/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scratch/T1-20/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scratch/T1-22/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scratch/T1-24/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scratch/agents/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scratch/desk/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scratch/labeling/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scratch/rdma-test/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scratch/review-T9-10/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scratch/review-T9-11/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scratch/review-T9-12/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scratch/review-t905/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scratch/review-t907/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scratch/review-t908/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scratch/review-t914/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scratch/review-t917/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scratch/rmtest-exec/` | 当前任务执行者 | 记录 | 该任务的临时交接与证据，路径不变 |
| `scripts/` | 文档维护者 | 操作指南 | 文档生成、检查与分发实现 |
| `tools/git-hooks/` | 文档维护者 | 操作指南 | 提交审查 hook（post-commit、pre-push）与机械检查脚本；标准见 [提交审查标准](commit-review.md) |
| `server/` | 运维维护者 | 代码／配置 | 运行源码、部署配置、机器规则与运行产物原位保留；正文统一在reference/server |
| `reference/server/` | 集群用户、管理员 | 操作指南／参考 | 平铺页面：`<主题>.user.md` 面向用户，`<主题>.admin.md` 面向管理员，主题含 account、storage、network、gateway、tools、dashboard；时点事件归 `archive/server/reports/`。顶层 `server/` 是运行配置与脚本，不是文档 |
| `server/artifacts/` | 运维维护者 | 运行产物 | 保持原位，不作为服务器参考正文 |
| `server/logs/` | 运维维护者 | 运行记录 | 保持原位，不随正文迁移 |

## 实现与隐藏目录

`.git/` 是版本库，`.github/` 是同步配置，`.claude/` 与 `.cursor/` 是工具配置，`.tmp/` 是待决定的运行临时文件，`.scratch/` 是旧布局记录；它们不作为读者入口，不纳入页面归位，不移动。`__pycache__/` 是可再生执行缓存。任何新增可见顶层或二级目录须在上表指定归属。

## 状态与维护入口

当前研究状态看 [STATUS](../../STATUS.md)，具体证据回到图和票。L1 当前转换状态保留生成器使用的稳定路径；旧生产回执视图由 `scripts/update_data_pipeline_md.py` 写到 `archive/data/data-lake-20261115/reports/legacy-pipeline-status.md`，不得写回设计页。

检查与分发步骤见 [文档维护操作](README.md#检查与分发文档)。

## 产物归位

| 产物 | 维护位置 |
|---|---|
| 草稿、小样、试跑日志、一次性脚本 | `scratch/<部门>/<任务>/`。大型临时产物放在实际执行存储池的临时区，票或 scratch 记录存储域与绝对路径 |
| 在途计划、资源边界、run 回执、验收状态 | `maps/<项目>/tickets/<票>/`。方案、执行与验收沿同一票维护 |
| 稳定结论、使用说明与资产身份 | 跨项目结论进 `development/internal/`，专题正本分别进 `data_lake/`、`models/`、`benchmark/`、`reference/server/` 等所属目录 |
| 正式代码、大数据、权重和 checkpoint | 代码进所属 Git 仓库，资产进实际存储池的版本目录。文档保留版本、清单和读取入口 |
| 有复核价值的旧协议、失败与复现证据 | `archive/<主题>/`，大型证据留存储入口。实验历史入口见[实验归档](../../archive/experiments/records/README.md) |

盘点周期、发布与删除按[产物维护流程](README.md#产物盘点落盘与回收)执行。
