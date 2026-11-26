# 系统工具

四台 H100 节点（n01 / n02 / n03 / n04）和四台 PRO5000 节点（p01 / p02 / p03 / p04）已预装统一的核心命令行工具，登录后可直接执行，不必再按用户往 `$HOME` 里装一份系统级副本。Python 环境仍用 [账号与登录](account.user.md) 里的 `uv venv`，装在本人 `$HOME/envs/`。调用外网 API 的 CLI 依赖 [出站代理](outbound-proxy.user.md)。

版本会随运维升级变动；以本机 `命令 --version` 为准。下表为整理时的快照（2026-09-18）。

## h08（原 h100-test）

测试独立池已同步 n01 的当前管理工具，实际版本、共享安装位置和验证边界见 [h08](overview.md#代理与工具)。该机使用自己的共享 HOME，不直接复用原池环境或登录凭据。

## PRO5000 工具与代理

p03、p04 已按 p01、p02 安装 Codex 0.155.0、Claude Code 2.1.267、Cursor Agent 2026.09.15-d2fe57e、uv 0.12.13、gpustat 1.1.1、nvtop 1.2.2，以及 git、curl、wget、rsync、tmux、htop、ripgrep、tree、ncdu、unzip、iotop、sysstat、build-essential、python3-pip 和 python3-venv。系统包使用 Ubuntu 当前可用的安全更新版本。

H100 的 Git 和普通终端默认直连；需要通用代理时在当前终端显式启用。系统 Codex/Claude 入口使用专用代理防直连保护，代理失败即拒绝启动；Cursor Agent 沿用系统包装器配置。PRO5000 使用独立枢纽。大流量下载必须事先申请，详见 [出站代理与流量使用规范](outbound-proxy.user.md)。

代理入口按域名分流：OpenAI、Claude 等已配置的模型服务走代理，其余默认直连；常见模型、软件包和数据下载域名直连。分流依据域名，不按单次请求大小判断。H100 的代理入口仍为其独立枢纽；下文较早记录中的 Git 包装脚本说明适用于 H100。

新节点已验证普通用户 CLI 版本、8 张 GPU 查询及代理 HTTPS 连通；模型服务登录仍使用本人账号，未复制其他用户的凭据。

## 快速开始

前置条件：已用本人账号登录任意已配置节点。

1. 在终端执行：

```bash
command -v uv uvx claude cursor-agent agent codex gpustat nvtop git rg
uv --version
claude --version
cursor-agent --version
codex --version
gpustat --version
```

预期结果：上述命令均在 `PATH` 中（`uv` / `uvx` / `gpustat` / `claude` / `cursor-agent` / `agent` / `codex` 均在 `/usr/local/bin`；`claude` 包装脚本再调用 `/usr/bin/claude`）。

2. 不要执行 `curl … | sh` 再装一遍官方安装脚本到家目录，以免 `PATH` 里出现两套、版本互相覆盖。

## 清单

### 语言与环境

| 命令 | 位置 | 用途 |
|------|------|------|
| `uv` / `uvx` | `/usr/local/bin`（0.12.13） | 创建虚拟环境、装包。不要用 conda |
| `python3` | `/usr/bin`（3.10） | 系统 Python；项目代码用 `uv venv` 另建环境 |

H100 的 Git 和普通终端默认直连；需要通用代理时在当前终端显式启用。系统 Codex/Claude 入口使用专用代理防直连保护，代理失败即拒绝启动；Cursor Agent 沿用系统包装器配置。大流量下载必须事先申请，详见 [出站代理与流量使用规范](outbound-proxy.user.md)。

### 编码助手 CLI

登录态与密钥只放在本人 `$HOME`（如 `~/.claude`、`~/.cursor`、`~/.codex`），不要写入 `shared` 或他人家目录。首次使用按各 CLI 自己的登录流程，用**本人**账号。

| 命令 | 说明 |
|------|------|
| `claude` | Claude Code（约 2.1.x）。交互式助手 |
| `cursor-agent` | Cursor CLI（版本号形如 `2026.09.15-…`） |
| `agent` | 与 `cursor-agent` 同一二进制的别名 |
| `codex` | OpenAI Codex CLI（约 0.155.x） |
| `gemini` | Google Gemini CLI（约 0.71.x），经代理防直连保护启动，程序在 `/usr/local/share/gemini-cli/<版本>/`。个人 Google 账号（含 Google AI Pro / Ultra）已不能登录，只能用 `GEMINI_API_KEY`、Vertex AI 或企业 Code Assist 许可；个人订阅请用 `agy` |
| `agy` | Google Antigravity CLI（约 1.5.x），个人 Google 账号和 Google AI Pro / Ultra 订阅用它。经代理防直连保护启动，程序在 `/usr/local/share/antigravity-cli/<版本>/`；程序目录归 root 管理，自动更新不会生效，升级由运维统一替换。不要按官方 `curl … \| bash` 另装到 `~/.local/bin`，会绕过代理入口 |

H100 的 Git 和普通终端默认直连；需要通用代理时在当前终端显式启用。系统 Codex/Claude 入口使用专用代理防直连保护，代理失败即拒绝启动；Cursor Agent 沿用系统包装器配置。大流量下载必须事先申请，详见 [出站代理与流量使用规范](outbound-proxy.user.md)。

### GPU 与进程观察

| 命令 | 用途 |
|------|------|
| `gpustat` | 每张卡的利用率、显存、占用用户（1.1.1） |
| `nvtop` | 交互式 GPU 监视（1.2.2） |
| `nvidia-smi` | NVIDIA 官方查询 |

整机占用总览也可用站点 [资源监控](/)。作业前先看卡是否已被占用。

```bash
gpustat -cpu
```

### 日常系统命令

各节点 apt 已装，登录即可用：

| 命令 | 用途 |
|------|------|
| `git` | 版本管理。H100 的 HTTPS 远程默认直连；需代理时在当前终端执行 `eval "$(cluster-proxy-on)"`，SSH 远程不走 HTTP 代理 |
| `rg`（ripgrep） | 代码搜索 |
| `tree` | 目录树 |
| `ncdu` | 交互式磁盘占用 |
| `unzip` | 解压 zip |
| `tmux` | 终端复用 |
| `htop` | 进程 |
| `iotop` / `iostat` | 磁盘 I/O |
| `nethogs` / `iftop` | 本机网络流量（部分功能可能需要额外权限） |

H100 的 Git 和普通终端默认直连；需要通用代理时在当前终端显式启用。系统 Codex/Claude 入口使用专用代理防直连保护，代理失败即拒绝启动；Cursor Agent 沿用系统包装器配置。大流量下载必须事先申请，详见 [出站代理与流量使用规范](outbound-proxy.user.md)。

## 约定

1. 系统工具由节点统一提供。缺命令时联系运维，不要在 `$HOME` 再铺一套全局安装前缀。
2. 项目依赖装进 `$HOME/envs/<项目>`，不要 `sudo pip install` 到系统 Python。
3. CLI 的 token、会话只属于当前 Linux 账号。
4. 不要把 `conda init` 写入 `bashrc` 抢占 `PATH` 里的 `uv` / `python3`。

## Glow 阅读器

八台 H100 / PRO5000 节点已统一安装 Glow 3.0.0，保留 wzc 的静态阅读和目录选择优化。执行 `glow README.md` 阅读 Markdown，执行 `glow .` 浏览目录；方向键或 j/k 选择、Enter 打开、q 退出、点号切换隐藏文件。普通文本直接查看，二进制内容拒绝显示。Markdown 静态渲染后交给 less，不启动原生 Glow TUI、文件监听或后台服务；默认暗色主题并适配终端宽度。

系统入口为 /usr/local/bin/glow，程序位于 /usr/local/libexec/cluster-glow，默认配置为 /etc/glow/glow.yml。可用 --style、--width、--config 临时覆盖；--pager=false 适用于管道和非交互输出。wzc 原有个人安装保持不变。已用普通账户验证文本、Markdown、二进制拒绝，并在两资源池验证目录浏览退出。

## 按任务分配空闲资源

[集群资源执行器](#集群资源探测与任务执行-skill)提供双存储域探测、CPU/GPU分配计划、实测配置选择和授权任务托管，默认H100优先训练、Pro5000优先推理。

带日期的记录已移到[报告](../../archive/server/reports/20261110-ops-change-records.md)，本页只写现状。

## 集群资源探测与任务执行 skill

本节记录资源执行器的部署与验证入口；具体工具契约保留在技能目录。它是维护记录，不是集群用户的通用工具清单。

2026-10-22：已安装 [cluster-resource-executor](/nas/nas8/users/wzc/.codex/skills/cluster-resource-executor/SKILL.md)。工具实现与运行契约维护在skill目录，本节只登记入口、部署与验证。此工具不会分发到open_docs。

执行器的节点编号（`cluster.json` 的 id，即 `run-id@node` 里的节点）没有随主机名改名，仍为 node-3/7/12/16 与 pro5000-1…4，分别对应主机 n01–n04、p01–p04；写 `run-id@node` 时用这些编号。新增 [h08（原 h100-test）](overview.md#h01-集群h01h08-八节点池) 已纳入账号、代理与资源面板管理，但本执行器的节点清单仍为原八节点；未据此自动扩展任务分配或跨池数据访问。

### 能做什么

| 步骤 | 已实现的行为 |
|---|---|
| 探测 | 8节点并行SSH；两次采样CPU/GPU，记录GPU进程所属用户、显存、计算利用率、CPU亲和性/配额、内存和磁盘；未知或占用不算可新分配。 |
| 规划 | 默认H100优先训练、Pro5000优先推理，CPU靠近输入数据；每个输入绑定独立存储域。输出分配、排除原因和明确分片，180秒过期。 |
| 选择配置 | 比较相同工作负载的实测合格吞吐，拒绝质量失败、错误率或延迟超限、测量太短的配置。不会凭空生成性能结果，也不会自动改应用参数。 |
| 执行 | 显式argv、cwd与时长；启动前重新探测和校验输入，取得本账号同节点CPU/GPU协作锁；CPU亲和性与GPU UUID可见性绑定。 |
| 托管 | 记录进程身份、状态、应用指标和退出原因；STOP、时长上限或磁盘余量触发本作业进程组退出。 |
| 持续监控 | 普通Python每60秒采集，保存最新快照与轮换历史；无模型调用，不会发现空卡就自动启动训练。 |

“吃满”以合格任务吞吐为目标，保留系统与显存余量。资源探测不代表占有权，明确任务授权决定可用节点/卡号。既有模型服务有显存占用时优先复用，不能因计算利用率为0就当作空卡。

### 使用

可以直接对模型说：

> 使用 $cluster-resource-executor，检查空闲资源，按输入所在存储池为当前任务制定计划；在当前授权范围内验证、调优并执行，留下吞吐、质量和资源使用记录。

具体task JSON、输入哈希、分片、命令与效率检查见[运行契约](/nas/nas8/users/wzc/.codex/skills/cluster-resource-executor/references/workflow.md)。新环境的真实任务仍需提供或确定数据、模型、代码入口及预算；不能仅凭“填满GPU”编造任务。

### 已部署的监控服务

H100 n01（执行器节点编号 node-3；执行器的节点编号未随主机名改动，仍为 node-3/7/12/16 与 pro5000-1…4），wzc用户服务：`cluster-resource-watch.service`，已启用。每60秒采样，单次watch时长上限一年；异常退出由systemd重启，主动正常停止不自动重启。用户服务是否随节点重启运行仍依赖该机user manager生命周期，不据enabled状态承诺跨重启存活。

```bash
systemctl --user status cluster-resource-watch.service
systemctl --user stop cluster-resource-watch.service
systemctl --user start cluster-resource-watch.service
```

配置：[节点与独立存储域](/nas/nas8/users/wzc/.codex/skills/cluster-resource-executor/references/cluster.json)。

运行目录：`/nas/nas8/users/wzc/.local/state/cluster-resource-executor/watch/`。

- `latest.json`：最近8节点快照，逐节点含观察时间和错误。
- `watch-status.json`：监控程序状态与可达节点数。
- `observations.jsonl`、`observations.previous.jsonl`：约16MiB轮换，保留当前与上一份历史。
- `STOP`：停止监控下一轮；重新启动前需移除此文件，否则程序正常退出。

每个任务的监督器、输入绑定、日志和状态留在**目标存储池**的`~/.local/state/cluster-resource-executor/runs/<run-id>/`。查看时必须同时指定节点和run ID；两池同名目录不互通。

### 验证证据与限制

- 首轮8节点探测全部成功；快照是短窗口观察，不是长期可用承诺。
- 12项测试通过：偏好路由、跨池同名路径拒绝、未绑定哈希的副本拒绝、占用GPU排除、过期/不可达、CPU配额/负载、GPU范围限制、分片约束、质量优先配置选择、输入变更检查等。
- 实际CPU小任务通过：输入SHA校验、仅1个逻辑CPU、GPU不可见、正常退出及状态记录。
- 实际超时用例通过：前台父进程退出后，仍持有同组子进程的资源锁；时长到限结束残余子进程，不提前释放运行配额。
- 证据：[CPU验证](/nas/nas8/users/wzc/.local/state/cluster-resource-executor/validation/result.json)、[超时验证](/nas/nas8/users/wzc/.local/state/cluster-resource-executor/validation/runtime-result.json)。未为验证部署GPU模型或运行训练，不能声称GPU生产任务吞吐已测得。

它是同账号协作执行器，不是跨用户排他调度器；其他用户或外部调度器可能在复查后启动任务。跨用户硬隔离、多机DDP调度、自动跨池数据搬运、任意应用的自动调参均未实现。应用必须前台运行并遵守分片/CPU配额协议；自行daemonize并脱离进程组的工作负载不支持此托管器。
