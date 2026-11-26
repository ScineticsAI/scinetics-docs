# 存储与路径

先确认自己登录的是 N、H100 扩展池还是 Pro5000：各池的同名路径可能指向不同存储域。下文的 nas1–nas8 通用说明针对 N/H100 四节点池及 Pro5000 各自的挂载；h01–h08 的共享卷和访问方式见[H 池说明](overview.md#h01-集群h01h08-八节点池)，不要从路径名推定同一份数据。个人文件放 `$HOME`；多人复用的数据与缓存按下文的共享路径放置。

## h08（原 h100-test） 的目录范围

测试独立池使用 `/mnt/1102-5t`，与下面的 `/nas/nasN` 均不是同一份数据。HOME、缓存、环境和工具的实际位置见 [h08 文件布局](overview.md#文件放在哪里)。

## 资源池路径范围

下文 nas1–nas8、公司专用盘 nas2–nas7 的通用说明适用于 H100 四节点池。H100 的用户家目录为 `/nas/nas8/users/<用户名>`；Pro5000 已扩展为四节点、八盘，用户家目录仍为 `/nas/nas8/users/<用户名>`。两池编号独立，同名路径不代表同一份数据。

接续 [账号与登录](account.user.md)。集群把个人文件和共享文件分开放置，避免每人各下一份 Hugging Face 与 ModelScope 缓存。登录脚本会设置环境变量，使库默认写入共享缓存。访问令牌仍保存在家目录。

`$HOME`（`/nas/nas8/users/<用户名>`）与 `/nas/nas1/shared` 都在共享存储上：各节点将导出盘挂到同一 `/nas/nasN`。作业与多机任务写 `/nas/...`；`/data`、`/data0` 仅用于本机交互。

## 快速开始

前置条件：已用本人账号登录，且 shell 会加载 `/etc/profile.d/`。

1. 在终端执行：

```bash
echo "HOME=$HOME"
echo "PATH_SHARED=$PATH_SHARED"
echo "HF_HOME=$HF_HOME"
ls -ld "$HOME" /nas/nas1/shared
```

预期结果：

- `HOME` 为 `/nas/nas8/users/<用户名>`。
- `PATH_SHARED` 为 `/nas/nas1/shared`。
- `HF_HOME` 为 `/nas/nas1/shared/huggingface`。
- 两个路径均可列出。

失败时：执行 `source /etc/profile.d/data-workspace.sh`，或重新登录后再执行上述命令。变量仍为空时，联系管理员。

## 磁盘拓扑

每台机器上的本地 SSD 同时出现在集群路径 `/nas/nasN` 下。作业脚本、多机任务和文档使用 `/nas/...`。`/data` 与 `/data0` 仅用于本机交互，不要写入跨节点脚本。

本枢纽对应关系如下。其他节点以现场挂载为准。

| 集群路径 | 类型 | 本枢纽入口 | 用途 |
|----------|------|------------|------|
| `/nas/nas1` | 共享盘 | `/data0` | 共享数据与下载缓存。可写范围仅 `shared` |
| `/nas/nas2` … `/nas/nas7` | 公司专用盘 | 枢纽上 `/data` 对应 nas2 | 大体积项目数据 |
| `/nas/nas8` | 用户盘 | `$HOME` 即 `/nas/nas8/users/<用户名>` | 家目录。可写范围仅 `users/<本人>` |

`/nas` 默认只读。普通账号**仅**对以下两处可写：

1. `/nas/nas1/shared`
2. `/nas/nas8/users/<本人>`（即 `$HOME`）

其余路径（含 `/nas` 根、`/nas/nas1` 除 `shared` 以外、`/nas/nas8` 除本人家目录以外、以及 nas2–nas7）均为只读。

白名单账号在上述两处之外，对 `/nas/nas2` … `/nas/nas7`（公司专用盘）可读写。当前 H100 白名单：`wzc`、`yjx`、`xdc`、`lsz`、`lyj`。需要写入公司专用盘时，向管理员申请加入白名单。

轻度使用（代码、环境、日常实验、公共缓存与中小规模共享数据）优先 **用户盘家目录** 与 **共享盘的 shared**。不要把日常项目写到公司专用盘。

枢纽上 `/data` 即 `/nas/nas2`，属于公司专用盘，不是家目录。非白名单不可写。

预期布局：

```text
/nas/nas8/users/<用户名>/     个人：代码、虚拟环境、实验、访问令牌
/nas/nas1/shared/             共享：下载缓存与主动放入的公共模型和数据
├── huggingface/              Hugging Face 缓存（HF_HOME）
├── modelscope/               ModelScope 缓存
├── torch/                    torch.hub 等
├── models/                   放入的公共权重
├── datasets/                 放入的公共数据集
└── tools/                    可选，公共工具
```

减少重复缓存依赖 `/etc/profile.d/data-workspace.sh`：各账号的 `HF_HOME`、`MODELSCOPE_CACHE` 等指向同一棵 `shared` 树。一名普通用户已下载的 Hub 模型，其他账号再次 `from_pretrained` 时读取共享缓存，而不是再下载到各自的家目录。

访问令牌不放入 `shared`。`HF_TOKEN_PATH` 为 `$HOME/.config/huggingface/token`。使用 `huggingface-cli login`。不要把令牌写入系统脚本或共享目录。

## 分步操作

### 个人文件

1. 将代码、uv 环境、实验日志、Cursor 与 CLI 配置保存在 `$HOME`。目录建议见 [账号与登录](account.user.md)。
2. 将未公开的微调权重和数据保存在 `$HOME`，不要复制到 `shared`。
3. 不要在 `/data`、`/data0`、`/nas/nasN` 的盘根下另建家目录。
4. 非白名单账号不要向 `/nas/nas2` … `/nas/nas7` 写入。大体积数据且已在白名单时，再使用这些路径。

### 公共数据

1. 全组使用的权重放到 `/nas/nas1/shared/models/<项目或模型名>/`。
2. 全组使用的数据集放到 `/nas/nas1/shared/datasets/<数据集名>/`。
3. 由 Hugging Face、ModelScope、torch.hub 自动下载的文件无需再指定路径。环境变量已指向 `shared` 下对应缓存目录。
4. 在目录名或文件名中标明版本（例如 `foo-v1`），避免覆盖正在使用的文件。

本机交互可以使用 `/data0/shared/...`（在与 nas1 同树时）。作业脚本使用 `/nas/nas1/shared/...`。

### 权限

`/nas` 整树默认可读、不可写，仅下列例外。

| 路径 | 普通账号 | 已授权白名单（见上文） |
|------|----------|------------------------------|
| `/nas/nas1/shared` | 读写（目录 sticky，不要删除他人文件） | 同左 |
| `/nas/nas8/users/<本人>`（`$HOME`） | 读写；建议 `755`，其他人只读 | 同左 |
| `/nas/nas8/users/<他人>` | 只读 | 只读 |
| `/nas/nas2` … `/nas/nas7` | 只读 | 读写 |
| `/nas` 根、`/nas/nas1` 除 `shared` 外、`/nas/nas8` 除各用户家目录外 | 只读 | 只读 |

不要使用他人账号向其家目录写入。不要请 root 长期向用户家目录堆积文件。

若 SSH 因权限过开而拒绝登录，将 `$HOME/.ssh` 改为 `700`。这是 sshd 在 `StrictModes yes` 时的限制，不是存储约定本身。

检查（普通账号预期：前两处可写，nas2 不可写）：

```bash
[ -w "$HOME" ] && echo "home 可写"
[ -w /nas/nas1/shared ] && echo "shared 可写"
[ -w /nas/nas2 ] && echo "nas2 可写" || echo "nas2 只读"
touch "$HOME/.perm_test" && rm "$HOME/.perm_test"
touch /nas/nas1/shared/.perm_test_$USER && rm /nas/nas1/shared/.perm_test_$USER
```

白名单账号检查 nas2 时，`[ -w /nas/nas2 ]` 应为可写。不要向 `/nas/nas1` 根目录或他人家目录做 `touch` 测试。

### 环境变量

来源：`/etc/profile.d/data-workspace.sh`。新登录会话或执行 `source` 后生效。

当 `HOME=/nas/nas8/users/<用户名>` 时，脚本还会设置 `XDG_*`、`HF_TOKEN_PATH`，并在 `$HOME/.local/bin`、`$HOME/envs/bin` 等目录存在时将其加入 `PATH`。

| 变量 | 值 | 用途 |
|------|-----|------|
| `PATH_USERS` | `/nas/nas8/users` | 家目录根 |
| `PATH_SHARED` | `/nas/nas1/shared` | 共享根 |
| `PATH_SHARED_MODELS` | `/nas/nas1/shared/models` | 公共权重 |
| `PATH_SHARED_DATASETS` | `/nas/nas1/shared/datasets` | 公共数据 |
| `HF_HOME` | `/nas/nas1/shared/huggingface` | Hugging Face 缓存根 |
| `HF_HUB_CACHE` | `$HF_HOME/hub` | Hub 仓库 |
| `TRANSFORMERS_CACHE` | `$HF_HOME/transformers` | transformers |
| `HF_DATASETS_CACHE` | `$HF_HOME/datasets` | datasets 库 |
| `MODELSCOPE_CACHE` | `/nas/nas1/shared/modelscope` | ModelScope |
| `TORCH_HOME` | `/nas/nas1/shared/torch` | torch.hub 等 |
| `HF_TOKEN_PATH` | `$HOME/.config/huggingface/token` | 按账号保存的登录态 |

cron、systemd 与部分 CI 不读取 `profile.d`。在此类任务中设置同等的 `Environment=`。

### 禁止的软链

盘名表示一块盘。下列做法会造成 `/data/data/...`，或使共享根所在磁盘不明确：

1. 在 `/data`、`/data0`、`/nas/nasN` 根下创建名为 `data` 或 `data0` 的目录或软链。
2. 在不是 nas1 的盘根下创建名为 `shared` 的目录或软链，冒充全局共享。
3. 用软链把 A 盘路径伪装成 B 盘路径。

允许使用人名或项目名作为子目录。路径写完整，例如 `/nas/nas1/shared/...`。

### 外网下载

访问 GitHub 与部分镜像站时，使用公司出站代理。见 [出站代理](outbound-proxy.user.md)。同地域 OSS 内网通常直连，不必经过 HTTP 代理。

## lsz 数据权限

H100 的 lsz 已获 `/nas/nas2` 至 `/nas/nas7` 全部现有目录和文件的读写权限，并设置目录默认 ACL。H100 的用户盘 nas8 保持用户家目录规则。

Pro5000 的 lsz 可读写本人专属目录 `/nas/nas2/lsz` 至 `/nas/nas8/lsz`。现有 nas4–nas7 的专属目录属主为 `2106:2106`、模式为 `750`，不授予 Pro5000 公司盘根目录的额外写权限。

lyj 已在两个资源池开通，具备公司数据目录读写权限。个人 HOME、SSH 密钥和令牌仍按个人家目录权限管理。

节点 IP、nas1–nas8 映射及扩容信息统一维护在 [集群概览](overview.md)。

带日期的记录已移到[报告](../../archive/server/reports/20261110-ops-change-records.md)，本页只写现状。

## 存储与路径

整体存储目标见[框架概览](../../development/framework.md#存储与数据接口)；本目录维护现有路径与 NAS 迁移的具体条件。

这里将存储说明分为普通用户的路径选择和管理员的挂载、权限维护。H100 与 Pro5000 的同名 NAS 编号属于不同存储域；先确认资源池和实际挂载，再使用对应页面。可用容量和权限以当前系统核验为准。

### 训练与数据的读写落点

后续模型权重、训练数据、检查点、评测输入与结果等持久资产，读取和写入都使用所在资源池已核验的 NAS 路径；不能把本地盘作为这些资产的唯一副本。虚拟环境、代码及编译缓存等高频读写可放本机盘。H 池的共享训练盘是 `/mnt/h100t-30t`，新 NAS 的训练数据只读入口见[主入口验收](../../maps/T79-nas-backup/tickets/09-h01-primary-entry/ticket.md)；两者不是同一份已自动切换的数据。已有运行作业保持原路径，下一次发射由原 owner 核输入、输出、挂载身份及容量后选 NAS 落点。

### 当前正本

[新 NAS 数据归集与迁移方案](storage.admin.md#新-nas-归集与迁移方案)说明统一目录、资产清单、备份层级和逐项切换条件。当前文档用于方案评审。

迁移、清理与故障的时点记录见[运维记录](../../archive/server/reports/)，不代表当前状态；实时余量以监控和现场 `df` 为准。

待执行的管理员交接：[p01 NFS 开机恢复与 GPU 6 验收](../../archive/server/reports/20261105-pro5000-1-nfs-startup.md)。

**任何清理或权限变更先核对[protbench保护清单](protected-data.md)**；清单覆盖H100四节点实验依赖，不因整理为Parquet而解除。[全局数据台账](../../archive/data/l1-snapshots-20261103/20261030-data-inventory.md)按六类资产记录路径、用途、大小和Owner。

管理员的目录初始化、环境变量与权限验收见 [存储运维](storage.admin.md)。

先按 [账号与登录](account.user.md)确认身份；节点与磁盘映射见 [集群概览](overview.md)。白名单和用户授权以用户说明及管理员配置为准，不在本入口复制名单。
