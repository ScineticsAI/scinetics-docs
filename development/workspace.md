# wzc 工作区与项目登记

这里维护个人工作区的职责与项目入口。实时状态由所属项目或实验记录维护；旧盘点和回收过程见[工作区收拢记录](../archive/development/workspace-consolidation.md)。

`code/` 的当前目录名和用途统一见[项目目录总览](/nas/nas8/users/wzc/code/README.md)。项目目录使用小写英文和短横线；包名、服务名及历史运行身份保持原接口。

## 项目与正本

| 项目 | 源码入口 | 文档与证据归属 |
|---|---|---|
| 科学数据、模型训练与实验评测 | [仓库地图](projects.md) | scinetics-data / scinetics 的职责及代码入口；AI4AI 历史项目另行归档 |
| 推理网页 | [biomatrix-inference-lab](/nas/nas8/users/wzc/workspace/sites/biomatrix-inference-lab/README.md) | 独立 Git 仓库；源码、冻结 releases 和 runtime 分开登记，现有服务保持原路径 |
| 工具调用实验 | [TechRound](/nas/nas8/users/wzc/code/TechRound/README.md) | 顶层脚本已建独立 Git 基线；verl 是独立依赖仓库，artifacts 不入 Git |
| 服务器监控与文档 | [dashboard](../reference/server/dashboard.md) | 运维源码、部署模板和使用文档在 docs，系统凭据外置 |
| 数据来源与处理状态 | [data](../archive/data/training-history/README.md) | 原始来源、CPT / SFT、带日期状态和冻结证据在 data；已退役的数据前端与扫描器不再运行 |

## 顶层目录职责

| 位置 | 维护规则 |
|---|---|
| `code/` | 项目正本与既有工作区；新增工作区按 `code/<repo>-worktrees/<id>` 创建，当前运行依赖不因规范而搬家 |
| `docs/` | 跨项目导航、数据策略、工程与服务器说明；本页不再复制各项目完整方案 |
| `envs/` | 专用运行环境、工具链和缓存；见 [环境登记](environment.md) |
| `archives/` | 新增已结束工作区与迁移材料的归档入口，保存恢复清单与哈希 |
| `worktree-archives/` | 既有清理证据的历史实际位置；统一由本页索引，冻结清单中的路径不改写 |
| `migrations/` | 已有迁移控制、同步与训练监控记录；部分仍被进程引用，按实验单元维护 |
| `workspace/` | 现存独立应用和早期工具；推理网页已登记，存储提案/多机脚本仍为历史材料 |
| `share/` | 对外分发包；experiment-lifecycle-v2 源目录与 ZIP 是分发关系，安装正本在 `.codex/skills` |
| `git/` | 历史 bare 仓库；未查清旧工作区、对象库与恢复依赖前不当作缓存删除 |
| `.local/state/`、缓存目录 | 服务运行状态或缓存；按生产者管理，不能因隐藏目录就判定冗余 |

新数据、模型、预测和训练日志按实验登记写入外部 NAS 产物根。停维护的 AI4AI/RSI 项目已集中到 [archives/code/ai4ai](/nas/nas8/users/wzc/archives/code/ai4ai/README.md)，包含原仓内的历史 runs 和 data_versions；外部数据、模型、环境及网站 runtime 保持原位。code 顶层的旧 AI4AI 工作区和 RSI 别名已移除，Git 工作树关系及内部 training 链接已适配新位置。ADT/PPI 旧项目统一在 [protein_fold_grpo/legacy-projects](/nas/nas8/users/wzc/code/protein-folding/legacy-projects/README.md)，不在原位置保留占位或软链。

## 新任务与恢复入口

项目启动登记在 [projects.toml](/nas/nas8/users/wzc/research-harness/tools/local/projects.toml)，沿用 Research Desk 的 `[projects.<name>]` 格式。`path` 与 `checkout` 都是实际工作副本；`docs`、`tracker` 独立指向文档与任务记录。部门 lead、协作部门及路由不改变源码归属，任务 owner 仍以原契约/claim 为准。

| 登记名 | 默认 checkout | 预期分支 | lead / 协作 |
| --- | --- | --- | --- |
| `scinetics-docs` | `~/docs` | `main` | DATA / TRAIN、INFRA |
| `scinetics` | `~/code/scinetics` | `main` | TRAIN / DATA、INFRA |
| `scinetics-t65-packed-release` | `~/code/scinetics-worktrees/t65-packed-release-20261119` | `codex/t65-correct-packed-release-20261119` | TRAIN / T65-07 独立实现 |
| `scinetics-t72-online-saprot` | `~/code/scinetics-worktrees/t72-online-saprot-20261120` | `codex/t72-online-saprot-20261120` | TRAIN / T72-09 在线 SaProt 独立接入 |
| `scinetics-t72-9b-throughput` | `~/code/scinetics-worktrees/t72-9b-throughput-20261120` | `codex/t72-9b-throughput-20261120` | TRAIN / T72-05 9B 稳态吞吐独立窗 |
| `scinetics-t73-02-27b-steady` | `~/code/scinetics-worktrees/t73-02-27b-steady-20261120` | `codex/t73-02-27b-steady-20261120` | TRAIN / T73-02 27B 稳态吞吐（packing v3 放行 27B 最小改动） |
| `scinetics-t65-cpt-sidecar` | `~/code/scinetics-worktrees/t65-cpt-sidecar-20261119` | `codex/t65-cpt-sidecar-20261119` | TRAIN / T65-08 独立实现 |
| `scinetics-data` | `~/code/scinetics-data` | `master` | DATA / TRAIN、INFRA |
| `research-harness` | `~/research-harness` | `main` | INFRA / DATA、TRAIN |
| `scinetics-spike-v20` | `~/code/scinetics-spike-v20` | `codex/spike-diagnosis-v20` | TRAIN / INFRA |
| `scinetics-packmix-v22` | `~/code/scinetics-packmix-v22` | `codex/packmix-v22` | TRAIN / INFRA |

从对应 checkout 启动 `codex-run <run目录> --project <登记名>`；恢复同一任务用 `codex-run <run目录> --resume --project <登记名>`。启动前核对实际 Git 根、common-dir、分支及保存的任务绑定；错仓或错分支直接失败，不自动切分支、stash 或替换工作副本。合法 worktree 单独登记，软链按真实目标核对。历史任务缺少绑定时明确失败，不猜测原身份。

旧任务接入由原 owner 核对精确 UUID、原 checkout 和分支后执行；目录必须已存在：

```bash
python3 ~/research-harness/tools/checkout_guard.py \
  --run-dir /absolute/task-dir --cwd /absolute/original-checkout \
  --project 登记名 --adopt-session 精确UUID
```

这一步只读取该 UUID 的公开 session 首行元数据并建立绑定，不调用模型、不覆盖旧 `codex.log`。缺少元数据、cwd/branch 不符或已有不同绑定均拒绝；不支持 `--last` 或任意历史选择。`codex-run` 从原日志恢复精确 ID；raw CLI 可在原 checkout 设置 `CODEX_RUN_DIR=/absolute/task-dir CODEX_PROJECT=登记名 codex resume 精确UUID`，其保护效果以实际 raw 包装器部署状态为准。team 启动器使用 `--run-dir /absolute/task-dir --project 登记名 --resume 精确UUID`。这些步骤不替换 owner、重置预算或延长截止。

默认搜索仅限任务 checkout 和任务明确引用的路径；`read_paths`、`write_paths`、历史只读入口描述协作范围，实际权限仍由执行环境控制，指令或 ignore 不是沙箱。早期 `~/code/harness` 及其工作树已退役删除，对应服务已停用；[Git 恢复包](/nas/nas8/users/wzc/archives/code/harness-retired/harness.bundle)及旧任务记录保留。它与 `~/research-harness`、`~/.hermes/hermes-agent` 是不同项目，后二者继续保留。AI4AI/RSI 的历史名称通过只读登记指向归档仓库，不再提供原 code 路径。

`codex-run`、Codex team 启动器和 Research Desk 的 Codex 启动共用 `checkout_guard.py`。team/GUI 在创建任何 pane 前校验，在 daemon 启动的子进程里再次校验并清除继承的 `GIT_*`，再进入核实后的 checkout；只清理调用者环境无法约束 daemon 的 shell。GUI 远程 Codex 启动在建 pane 前明确拒绝，须在已登记的远端入口操作。已运行会话不会因源码更新而自动接入；旧 GUI backend 需要重启后消费新实现，不能把前端刷新视为后端升级。

raw CLI adapter 由 `tools/codex_entry.py` 消费 `CODEX_RUN_DIR` / `CODEX_PROJECT`，保留原代理包装器；help/version/login 不要求项目绑定。系统及用户 raw 包装器的实际部署状态、验证与阻塞见[完整整改结果](../scratch/agents/operations-review/home-workspace-optimization/full-remediation/t60-report.md)，不能仅因 adapter 文件存在就声称所有直接 `codex` 已受保护。

可控 native 派发先运行 `tools/native_dispatch.py --run-dir … --project … --cwd … --write-path …` 生成有界契约，父会话将返回 prompt 与具体任务交给 worker，worker 先执行 guard。当前平台的内建派发工具未暴露逐子会话 cwd/权限覆盖；继承父会话实际沙箱，契约写入范围不是额外操作系统隔离，也不能强制拦截任意未经过该入口的 native 派发。

全局指令从 `~/.codex/AGENTS.md` 指向 `~/research-harness/STYLE.md`，项目入口保留本仓库 `AGENTS.md`。机器配置目录创建返回只读错误时使用上述 `tools/local`，不声称已写入 `~/.config/research-harness`。
