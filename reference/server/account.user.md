# 账号与登录

集群有**两套互不相通的身份**：Linux 登录身份（SSH 公钥，管计算与文件）和 Web 身份（Cloudflare Access，管看板与文档）。它们不是同一个账号体系，也没有共享密码。

## 认证模型

**Linux 身份**
- 每名使用者一个独立 Linux 账号，同一登录名在各池所有节点上 UID 与主组 GID 一致，共享盘上的文件权限因此一致。
- 登录只用 **SSH 公钥**：`PasswordAuthentication no`、`PermitRootLogin prohibit-password`，密钥放在 `$HOME/.ssh/authorized_keys`（`$HOME` 在共享盘上，写一次全池生效）。
- `root` 只接受管理员集群密钥（`cluster-root-admin`），不接受密码；日常操作请走 `wzc` 的 `NOPASSWD` sudo。
- 私钥只留在本人终端，集群不保存任何私钥；换机/换钥时更新 `authorized_keys` 并作废旧钥。

**Web 身份**
- 入口 `https://cluster.scinetics.ai/`，由 **Cloudflare Access** 完成人机校验（邮箱/SSO 策略）；后端不再有登录页、账号密码或会话 Cookie（`/login`、`/auth/*` 已下线，返回 404）。
- 应用层文档分级随之失效，`/admin/docs/*` 改由独立令牌 `X-Docs-Admin-Token` 控制，仅用于脚本与运维，不再按网页账号区分。

## 账号清单的唯一事实来源

账号、公钥、sudo 与 sshd 策略不再逐台手工维护，统一由部署机上的清单 `cluster-inventory/` 推导（`inventory.json` + `keys/` + `cluster-sync.py`）。
改账号请改清单，再执行 `./cluster-sync.py --apply`；只读核对用 `--verify`。三个池共 16 台按同一份清单同步，UID/GID、附加组、sudo 归属、禁用策略因此保持一致。
全集群 root 只用一把管理钥；每名使用者一把钥，跨池通用。`~/.ssh/config` 里的主机别名也由清单渲染生成。

## 资源池分配

| 池 | 节点 | `$HOME` | 存储 |
| --- | --- | --- | --- |
| N 池（H100 四节点） | n01、n02、n03、n04 | `/nas/nas8/users/<用户名>` | `/nas/nas8` |
| P 池（Pro5000 四节点） | p01…p04 | `/nas/nas8/users/<用户名>` | `/nas/nas8` |
| H 池（H100 八节点） | h01…h08（原 h100-test 现为 h08） | `/mnt/h100t-30t/users/<用户名>` | 30T，`/mnt/h100t-30t` |

启用账号：`wzc`、`yjx`、`xdc`、`yzs`、`xux`、`lsz`、`lyj`、`zzx`、`xmy`、`ly`；`cqr`、`yzm` 保持禁用（`nologin` + 密码锁定，且无公钥）。附加组统一 `lab`(2000)、`video`(44)、`render`(109)。`wzc` 为管理员（各池 `/etc/sudoers.d/wzc`，`NOPASSWD: ALL`），其余账号无 sudo。UID/GID 权威表见[用户管理规范](account.admin.md)。

H 池的节点、登录入口与共享存储细节见 [h01 集群](overview.md#h01-集群h01h08-八节点池)。旧名与现名的对照见 [集群概览](overview.md#名称对照)。

## 快速开始

用**本人 Linux 账号**登录（`wzc`、`yjx` 等），不要用 `root`。实验室用户私钥不能登录 root。

前置条件：已用本人账号登录当前节点。

1. 在终端执行：

```bash
echo "USER=$USER  HOME=$HOME  UID=$(id -u)"
getent passwd "$USER"
ls -ld "$HOME"
```

预期结果：

- `getent passwd` 有一行输出，说明本机已开户。
- H100 的 `HOME` 为 `/nas/nas8/users/<用户名>`；Pro5000 为 `/nas/nas8/users/<用户名>`，均须与 `USER` 一致。
- `ls -ld` 显示属主为当前账号，模式为 `drwxr-xr-x`（`755`）。

`HOME` 与账号不一致时，联系管理员。不要在 `/data` 盘根另建家目录。

2. 可选：创建建议目录（不创建也不影响登录）：

```bash
mkdir -p "$HOME"/{code,envs,docs,tmp}
ls "$HOME"
```

预期结果：列出 `code`、`envs`、`docs`、`tmp`。

## 分步操作

### 代码位置

1. 将个人仓库、笔记本和实验脚本保存在 `$HOME`，建议放在 `$HOME/code/`。
2. 不要在 `/nas/nas1/shared` 中 clone 作为个人项目。该路径用于共享数据与缓存。
3. 不要在 `/data` 或 `/nas/nasN` 盘根堆放项目目录。
4. 身份以 `USER` 与 UID 为准。不要使用他人账号写入文件。

### 权限

H100 的 `lsz` 已获 nas2–nas7 全部现有文件的读写权限及目录默认 ACL；Pro5000 的 `lsz` 使用 `/nas/nas2/lsz` 至 `/nas/nas8/lsz` 的专属目录。详见 [存储与路径](storage.user.md)。

`/nas` 默认可读、不可写。普通账号仅对 `/nas/nas1/shared` 与 `/nas/nas8/users/<本人>` 可写。白名单额外对 `/nas/nas2` … `/nas/nas7` 可写。细则见 [存储与路径](storage.user.md)。

| 对象 | 普通账号 | 白名单（`wzc`、`yjx`、`xdc`、`lsz`、`lyj`） |
|------|----------|------------------------------|
| `$HOME` | 读写（`755`，其他人只读） | 同左 |
| `/nas/nas8/users/<他人>` | 只读 | 只读 |
| `/nas/nas1/shared` | 读写（sticky） | 同左 |
| `/nas/nas2` … `/nas/nas7` | 只读 | 读写 |
| `/nas` 其余路径 | 只读 | 只读 |
| `/tmp` | 读写 | 读写 |

不要使用他人账号向其家目录写入。不要请 root 长期向用户家目录堆积文件。

若 `.ssh` 权限过开导致无法登录，将 `$HOME/.ssh` 改为 `700`。

检查：

```bash
[ -w "$HOME" ] && echo "home 可写"
[ -w /nas/nas1/shared ] && echo "shared 可写"
[ -w /nas/nas2 ] && echo "nas2 可写" || echo "nas2 只读"
```

### 建议的家目录结构

下列布局不强制。按此划分便于协作和清理。以账号 `wzc` 为例，`$HOME` 为 `/nas/nas8/users/wzc`。若本机仍显示 `/data/wzc`，以 `echo $HOME` 为准。

```text
$HOME/
├── code/     源代码与 git 仓库，例如 code/LlamaFactory
├── envs/     虚拟环境，每个项目一个目录，使用 uv 创建，例如 envs/llamafactory
├── docs/     说明文档
├── tmp/      临时文件与一次性解压结果；可整目录删除
├── .config/  登录态与编辑器配置（Hugging Face 令牌在此，不进入 shared）
└── .local/   用户级可执行文件（目录存在时加入 PATH）
```

| 目录 | 用途 | 不要放入 |
|------|------|----------|
| `code/` | clone、修改代码、提交 git | 虚拟环境、数 GB 权重、下载缓存 |
| `envs/` | `uv venv` 生成的环境，一项目一目录 | 完整 `.git` 仓库 |
| `docs/` | 实验说明与规范 | 数据集 |
| `tmp/` | 可删除的暂存 | 唯一一份原始数据（需保留的放到 `code` 或 `shared`） |

将 `code` 与 `envs` 分开后，同一份代码可对应多个环境。环境损坏时删除 `envs/<名称>` 即可，不必重新 clone。登录脚本在 `$HOME/envs/bin` 存在时将其加入 `PATH`。

### 使用 uv，不使用 conda

使用 [uv](https://docs.astral.sh/uv/) 创建和管理 Python 环境。不要再用 conda 或 Miniconda 铺一套前缀。

原因示例：conda 环境是完整前缀，安装一次 PyTorch 通常再复制数 GB；多个 `conda env` 即多份重复拷贝，依赖求解也较慢。uv 虚拟环境是轻量前缀，wheel 缓存在本用户缓存中复用。已在 `envs/llamafactory` 安装过某一版本的 `torch` 后，再建 `envs/exp2` 并安装同一版本时，通常命中缓存，无需再次从外网下载。外网下载仍须经过出站代理。

集群已在 `/usr/local/bin` 安装 `uv` 与 `uvx`，登录后即可直接执行，不必再按用户安装。其它预装命令（Claude Code、Cursor CLI、Codex CLI、`gpustat` 等）见 [系统工具](tools.user.md)。`uv pip` 仍须能访问外网，见 [出站代理](outbound-proxy.user.md)。

创建环境并安装项目（示例）：

```bash
mkdir -p "$HOME/envs"
uv venv "$HOME/envs/llamafactory" --python 3.11
source "$HOME/envs/llamafactory/bin/activate"
cd "$HOME/code/LlamaFactory"
uv pip install -e .
```

以后启动该环境：

```bash
source "$HOME/envs/llamafactory/bin/activate"
```

不要把 `conda init` 写入 `bashrc` 以抢占默认 Python。不要把系统级工具装进 conda `base`。

### 下一步

1. 存储路径与共享缓存：[存储与路径](storage.user.md)
2. 外网下载与 `uv pip`：[出站代理](outbound-proxy.user.md)（H100 的 Git HTTPS 默认直连，代理须在当前终端显式启用）
3. 预装命令（uv、Claude Code、Cursor / Codex CLI、gpustat 等）：[系统工具](tools.user.md)

节点 IP、nas1–nas8 映射及扩容信息统一维护在 [集群概览](overview.md)。

带日期的记录已移到[报告](../../archive/server/reports/20261110-overview-and-login-dated-headings.md)，本页只写现状。
