# wzc 工作区与项目登记

这里是 wzc 工作区的导航和一次盘点快照。要查实时运行状态，应进入相应项目或实验记录，而不是把本页的旧进程列表当作当前状态。

维护位置：`/nas/nas8/users/wzc`。本页维护个人工作区、独立应用与收拢记录；盘点日期为 2026-10-19，导航于 2026-10-22 更新；项目细节由各代码仓库、数据文档或实验单元维护。目录、Git 状态及进程引用是盘点时观察，不替代运行验收。

## 项目与正本

| 项目 | 源码入口 | 文档与证据归属 |
|---|---|---|
| 科学数据、模型训练与实验评测 | [仓库地图](../../development/reference/projects.md) | scinetics-data / scinetics / AI4AI 的职责、代码与证据入口统一在项目地图维护 |
| 推理网页 | [biomatrix-inference-lab](/nas/nas8/users/wzc/workspace/sites/biomatrix-inference-lab/README.md) | 独立 Git 仓库；源码、冻结 releases 和 runtime 分开登记，现有服务保持原路径 |
| 工具调用实验 | [TechRound](/nas/nas8/users/wzc/code/TechRound/README.md) | 顶层脚本已建独立 Git 基线；verl 是独立依赖仓库，artifacts 不入 Git |
| 服务器监控与文档 | [dashboard](../../server/dashboard/README.md) | 运维源码、部署模板和使用文档在 docs，系统凭据外置 |
| 数据来源与处理状态 | [data](../data/training-history/README.md) | 原始来源、CPT / SFT、带日期状态和冻结证据在 data；已退役的数据前端与扫描器不再运行 |

## 顶层目录职责

| 位置 | 维护规则 |
|---|---|
| `code/` | 项目正本与既有工作区；新增工作区按 `code/<repo>-worktrees/<id>` 创建，当前运行依赖不因规范而搬家 |
| `docs/` | 跨项目导航、数据策略、工程与服务器说明；本页不再复制各项目完整方案 |
| `envs/` | 专用运行环境、工具链和缓存；见 [环境登记](../../development/reference/environment.md) |
| `archives/` | 新增已结束工作区与迁移材料的归档入口，保存恢复清单与哈希 |
| `worktree-archives/` | 既有清理证据的历史实际位置；统一由本页索引，冻结清单中的路径不改写 |
| `migrations/` | 已有迁移控制、同步与训练监控记录；部分仍被进程引用，按实验单元维护 |
| `workspace/` | 现存独立应用和早期工具；推理网页已登记，存储提案/多机脚本仍为历史材料 |
| `share/` | 对外分发包；experiment-lifecycle-v2 源目录与 ZIP 是分发关系，安装正本在 `.codex/skills` |
| `git/` | 历史 bare 仓库；未查清旧工作区、对象库与恢复依赖前不当作缓存删除 |
| `.local/state/`、缓存目录 | 服务运行状态或缓存；按生产者管理，不能因隐藏目录就判定冗余 |

新数据、模型、预测和训练日志按实验登记写入外部 NAS 产物根；已有 `AI4AI/runs`、`data_versions`、网站 runtime 不因本次目录规范而搬迁。`RSI` 和 `AI4AI/training` 有实际运行/接口引用，保留。

## 2026-10-25 已闭环工作区回收

本轮删除 **15 个 worktree**：scinetics 的四个 FP8/0.8B 集成工作区和旧 PRO5000 训练工作区；AI4AI 的 v14/v17 闭环、CPT 汇总、v21 NTP、v14 预热工作区；BBBP D2.2.1、ESOL 两个来源/对照工作区、D2 评测进度与 SGLang 试验工作区；以及旧项目重组暂存工作区。

- **实现与结论已保存：** FP8 性能优化及 Qwen3.5-0.8B 支持保留在本地 scinetics `main` 的 `2942155`；旧 CPT 结论保留在 AI4AI 原实验单元，另核对 44 份已导入慢记忆的原文 SHA。历史实验专用代码保留原分支和 bundle，不将归档描述为全部实现已合入。
- **删除前核验：** 4 台 H100 和 4 台 PRO5000 均未发现待删路径的直接进程引用；检查命令、工作目录、可读文件描述符、Python 路径及用户服务。工作区均无未提交内容，忽略项只有 Python 缓存。两仓库源码、4 个已检出训练子模块和 1 个空目录背后的旧子模块对象库均已独立恢复验证。
- **保留依据：** `token-loss-safety`、`pt-stability` 的独有实现尚未完成主线准入；`pt-stability → AI4AI-spike-v20 → scinetics-spike-v20` 仍是可执行依赖。v22/后继训练的冻结路径、存在未提交修改的工作区、服务其他训练 worktree 的父对象库，以及尚未逐项审阅的旧实验目录继续保留。
- **范围：** 两主仓库注册工作区由 60 减至 45，其中 `code/` 内实际存在的目录由 57 减至 42（均含主工作区；内嵌训练另列）。只回收代码副本和缓存，保留原始数据、权重、checkpoint、日志和实验产物。未推送远端。

[清理与恢复清单](/nas/nas8/users/wzc/archives/worktree-cleanup-20261025/manifest.json)逐项记录原路径、完整提交、保留分支、删除原因、bundle SHA 和恢复命令；[删除前盘点](/nas/nas8/users/wzc/archives/worktree-cleanup-20261025/inventory-before.json)与[子模块盘点](/nas/nas8/users/wzc/archives/worktree-cleanup-20261025/submodules-before.json)保留现场身份。历史脚本中的绝对路径不重写，重放前按清单恢复对应源码及子模块，不以当前 main 替换冻结提交。

## 2026-10-19 已完成收拢

- **文档纳管**：`b0785fa` 保存此前未提交的 Scinetics 文档、数据拓扑与服务器看板源码、来源快照。临时 artifacts、worker.lock 和日志加入忽略规则；历史 CSV/响应证据保留原始字节和换行。
- **数据资料去重**：`data_raw` 的 17 个文件与 `docs/scinetics/data_lake/raw` 逐字节及 Git blob 核对后删除重复目录；[删除回执](/nas/nas8/users/wzc/archives/workspace-consolidation-20261019/raw-deduplication.json)保存每个保留位置与 SHA。
- **旧策略归档**：根目录 strategy-v2 草案作为第六份原文加入 [D1 历史包](../data/d2-20261017/d2-history.md)，逐份验证 SHA 后删除根文件，不保留兼容链接。
- **实验成果纳管**：AI4AI `a3afea5` 保存 36 个变更文件，包括 32 份未跟踪 Markdown；`07adcd5` 收拢实验索引、分支记录和开发职责。索引只导航，实时状态回到单元正本。
- **训练职责修正**：scinetics `edcead0` 明确 scinetics-data / scinetics / AI4AI 三项目分工；仅文档变化，训练源码与配方不变，AI4AI 当前审阅锁已同步。13 份上下文文档和 221 文件历史身份核验通过；63 项 CPU 测试运行成功，其中 6 项因缺少可选 Torch 等依赖跳过。
- **工作区回收**：两个同提交的旧 PR 审阅目录和 v1–v7 准备目录已回收；分支和源码 bundle 保留，并在独立 bare clone 中验证恢复。三个失效 training 链接随目录退役。AI4AI/scinetics 注册工作区从 53 减至 50（含两个主工作区和一个 `/tmp` 工作区，不含本轮已清理的临时维护工作区）。[恢复清单](/nas/nas8/users/wzc/archives/workspace-consolidation-20261019/manifest.json)与[盘点](/nas/nas8/users/wzc/archives/workspace-consolidation-20261019/worktrees.json)保留精确范围。
- **额外源码纳管**：TechRound `180e5ad` 保存六个已有顶层脚本；网页 `9741a93` 保存既有前端、网关与结构后端改动。仅做 Python/Shell/JavaScript 语法检查，没有执行训练或推理；网站冻结 releases、backups、runtime 保持原位并从源码 Git 排除。
- **索引服务路径切换**：确认新旧 scan.py 字节相同后，用原 SQLite 队列在规范路径重新启动磁盘索引服务，原扫描 started_at 保留。[切换回执](/nas/nas8/users/wzc/archives/workspace-consolidation-20261019/service-transition.json)保存前后状态；这不是重新从零扫描或宣称全部 NAS 已扫描完成。

本轮均为本地提交，未推送或触发文档同步；没有改写模型、原始数据、已发布 D1、实验结果或训练配置。旧源码的归档不等于全部提交已经合入当前实现。

## 2026-10-19 后续清单（历史）

| 项目 | 已确认问题 | 下一步及保留依据 |
|---|---|---|
| 剩余 AI4AI 历史分支 | 干净目录仍有独有提交；部分实验材料已进入慢记忆 | 按实验审阅代码差异与输出引用，再决定合并或归档；运行中的 v14/v20/v22 等保持固定代码路径 |
| 旧 training 子模块工作区 | 三个 `RSI-worktrees/training-mol1d-*` 依赖旧 AI4AI worktree 内的 `modules/training` 对象库；另有 d21-esol 恢复目录内嵌 training | 清理父目录前解析并保存嵌套 Git 身份，不能只看两个主仓库的 worktree list |
| 历史运行产物 | AI4AI/runs 约 118.6 GiB，data_versions 约 4.0 GiB；权重未做全量内容去重 | 先登记实验/模型/数据版本和使用者，再规划外置迁移；不能以相同大小判断模型重复 |
| 文件系统索引 | 约 43.1 GiB；NAS2 仍扫描，其余存在 coverage gaps | 定义扫描范围、索引保留与容量预算，保留正在使用的 SQLite |
| 环境与缓存 | envs/llamafactory 的 Python 链接在本机失效；部分环境嵌在代码/网站目录；两处 uv 缓存约 10.8/8.1 GiB | 区分节点依赖、运行读者与可重建缓存，修复/退役前核验引用；硬链接占用不直接等于可释放量 |
| 应用部署快照 | 网站服务使用 `releases/structure-epoch1-v5/`，根目录源码有独立版本 | 为下一次部署固定 commit/源码 SHA 和回滚身份，再迁移路径；本轮源码提交不触发部署 |
| 历史归档入口 | archives、worktree-archives、migration 证据仍有原路径引用 | 新归档进入 archives；旧归档通过本页和恢复清单统一索引，按需要迁移，避免制造失效证据路径 |

容量来自本次本地只读 du 盘点，约数会随进程写入变化，不是承诺释放量。本轮进程核对主要为本机及既有清理回执，没有宣称所有远端节点都已重新审计。
