# 集群概览

本页集中维护资源池、节点、存储和登录路径的介绍。实时 CPU、内存、GPU、网络和磁盘占用见 [资源监控](/)。

## 资源池

| 资源池 | 节点 | GPU |
|---|---|---|
| N 池（H100 四节点） | n01、n02、n03、n04 | 每节点 8 张 H100 |
| P 池（Pro5000 四节点） | p01、p02、p03、p04 | 每节点 8 张 RTX PRO 5000 |
| H 池（H100 八节点） | h01–h08，见 [h01 集群](#h01-集群h01h08-八节点池)；h08 即原 [h100-test](#h01-集群h01h08-八节点池) | 每节点 8 张 H100 80GB |
| DSW 独立开发环境 | [dsw / dsw-vps](#dsw-独立开发环境) | 尚未确认 GPU 配额 |

原 H100 与 Pro5000 的用户目录均为各池 `/nas/nas8/users/<用户名>`，存储编号独立。H 池的 HOME 和公共缓存使用独立共享卷 `/mnt/h100t-30t`，路径与登录见 [h01 集群](#h01-集群h01h08-八节点池)；h08 在并入前的单机记录见 [h100-test](../../archive/server/h100-test.md)。H 池未接通 N 池内网和 NAS。

## 名称对照

主机名统一为 n01–n04、h01–h08、p01–p04，旧名在过渡期内仍作别名保留（`/etc/hosts`）。**执行器 `cluster-resource-executor` 的节点编号没有改**，`run-id@node` 仍写 node-3/7/12/16 与 pro5000-1…4。

| 现名 | 旧名 | 内网地址 | 用途 |
|---|---|---|---|
| n01 | node-3（主机名 `host-10-200-1-3`） | 10.200.1.3 | N 池；出站代理枢纽、资源看板与 [AI 中转站](gateway.user.md#ai-中转站网关) 所在机；shell 主机 |
| n02 | node-7 | 10.200.1.7 | N 池计算节点 |
| n03 | node-12 | 10.200.1.12 | N 池计算节点 |
| n04 | node-16 | 10.200.1.16 | N 池计算节点；`/nas/nas8/users/wzc/docs` 的 ACL 所在存储节点 |
| h01 | h100t-01 | 172.16.0.4 | H 池计算节点 |
| h02 | h100t-02 | 172.16.0.5 | H 池计算节点 |
| h03 | h100t-03 | 172.16.0.6 | H 池计算节点 |
| h04 | h100t-04 | 172.16.0.7 | H 池计算节点 |
| h05 | h100t-05 | 172.16.0.8 | H 池计算节点 |
| h06 | h100t-06 | 172.16.0.9 | H 池计算节点 |
| h07 | h100t-07 | 172.16.0.88 | H 池计算节点 |
| h08 | h100t-08；更早 h100-test | 172.16.0.99 | H 池计算节点；`mihomo` 与 `node_exporter` 本机依赖 |
| p01 | pro5000-1（`VM-0-5-ubuntu`） | 10.0.0.5 | P 池计算节点；`/data0`→nas1、`/data`→nas2 |
| p02 | pro5000-2（`VM-0-9-ubuntu`） | 10.0.0.9 | P 池计算节点；`/data`→nas8，用户 HOME 的 NFS 服务端 |
| p03 | pro5000-3（`VM-0-11-ubuntu`，bioclawtest1） | 10.0.0.11 | P 池计算节点 |
| p04 | pro5000-4（`VM-0-3-ubuntu`，bioclawtest2） | 10.0.0.3 | P 池计算节点 |

处理旧文档、脚本或日志里的旧名时按此表换算；h100t-0N-metrics 等 SSH 别名与 `/mnt/h100t-30t` 等路径仍沿用旧写法，是实际标识，不属于主机名。

账号、存储、代理及工具的操作说明分别见 [账号与登录](account.user.md)、[存储与路径](storage.user.md)、[出站代理](outbound-proxy.user.md)、[系统工具](tools.user.md)。前后端源码和维护说明见 [资源监控项目](dashboard.md)。

## H100 网络接口

n01、n02、n03、n04 每台均有 9 个单端口 `mlx5` RDMA HCA 和 2 个 1 Gbps 以太网端口（组成 `bond0`），不是单网卡节点。四台的 `ibp218s0` 分别使用 `10.10.10.3/.7/.12/.16`，映射 `mlx5_8:1`；所有 H100 的 NAS NFSv4.2 挂载使用 RDMA（20049），并经该接口路由。集群资源页现在按接口显示实时收发速率；接口与训练配置的核验细节见[资源监控项目](../../archive/server/reports/20261110-overview-and-login-dated-headings.md#h100-网络接口2026-10-26-核验)。

## Pro5000 四节点与存储扩容

| 节点 | 公网 IP | 内网 IP | 本机磁盘对应编号 |
|---|---|---|---|
| p01 | 42.192.205.139 | 10.0.0.5 | `/data0` → nas1，`/data` → nas2 |
| p02 | 124.221.97.180 | 10.0.0.9 | `/data0` → nas3，`/data` → nas8 |
| p03（bioclawtest1） | 111.229.7.78 | 10.0.0.11 | `/data0` → nas5，`/data` → nas6 |
| p04（bioclawtest2） | 124.222.176.200 | 10.0.0.3 | `/data0` → nas7，`/data` → nas4 |

四台 Pro5000 均可访问本池 `/nas/nas1` 至 `/nas/nas8`。每块盘约 3.5 TiB，总容量约 28 TiB；实际可用空间以看板为准。新增节点已接入 CPU、内存、GPU、网络及磁盘实时监控。

本池共享数据与缓存继续放在 `/nas/nas1/shared`，所有用户的 `$HOME` 统一为 `/nas/nas8/users/<用户名>`。nas2–nas7 为公司数据盘，nas8 为用户盘。新增服务器先前的本机 HOME 已保留为 `/home/<用户名>.before-shared-<时间>`，`/home/<用户名>` 为共享 HOME 的兼容链接；已有终端需重新登录以刷新 `$HOME`。

H100 和 Pro5000 是两套独立存储，两个资源池的同名 `/nas/nasN` 不共享数据。

### PRO5000 用户盘编号对齐

nas4 与 nas8 已在四节点交换整盘映射：nas8 为 p02 的 /data（含 users），nas4 为 p04 的 /data。HOME 与 PATH_USERS 均使用 /nas/nas8/users。上一轮新增的 users 兼容软链接已撤销，/nas/nas4/users 不再提供旧入口。文件未搬迁；原 nas8 上已有 lyj 项目及模型数据，现通过 nas4 访问，并非空盘。

### 网络与流量规范

集群主页迁至 [bwg-0913 入口](https://23.106.154.45:8443/)。H100 代理默认关闭，需要时在当前终端显式启用；大流量下载须事先向管理员申请。入口与使用方法见 [出站代理与流量使用规范](outbound-proxy.user.md)。

带日期的记录已移到[报告](../../archive/server/reports/20261110-overview-and-login-dated-headings.md)，本页只写现状。

## DSW 独立开发环境

2026-11-05 已验证 SSH 登录。别名为 `dsw`、`dsw-vps`，公网入口 `8.130.187.242:1024`，VPC 地址为 `192.168.0.211:22`。跨云内网未验证，当前使用公网入口。

本机及 n01、p01～p04 的 wzc 可执行 `ssh dsw`。目标系统账号为 root，使用 wzc 现有独立密钥；主机指纹已固定并启用严格验证。

DSW 使用独立存储，未接入原 H100 / PRO5000 NAS，未纳入自动训练任务分配。现场未发现 nvidia-smi，GPU 配额和实时监控尚未核实；容器可见 CPU、内存和文件系统容量不等同于套餐配额。

## h01 集群（h01–h08 八节点池）

本集群由 h01–h08 八台 H100 节点组成，共用一块 30T 共享存储；原单机 `h100-test` 现为 h08。主机名对照：

| 现名 | 旧名 |
| --- | --- |
| h01…h07 | h100t-01…h100t-07 |
| h08 | h100t-08，更早称 h100-test |

所有名称对照另见 [集群概览](overview.md#名称对照)。所有节点硬件一致：2×Xeon Gold 6530 / 128 核 / 2015 GiB / 8×H100 80GB HBM3 / 2×3.5T NVMe / Ubuntu 22.04.5（内核 5.15.0-83）；GPU 两两 NV18，整机 NVLink 全互联；10 个 mlx5 HCA 全 `PORT_ACTIVE`。

### 节点与入口

| 现名 | 内网 | 公网（SSH） | 存储网卡 / RDMA |
| --- | --- | --- | --- |
| h01 | 172.16.0.4 | 221.237.209.240:1604 | ibs6 / 10.212.198.66 |
| h02 | 172.16.0.5 | 221.237.209.240:1605 | ibs6 / 10.212.198.67 |
| h03 | 172.16.0.6 | 221.237.209.241:1606 | ibs12 / 10.212.198.68 |
| h04 | 172.16.0.7 | 221.237.209.241:1607 | ibs6 / 10.212.198.69 |
| h05 | 172.16.0.8 | 221.237.209.242:1608 | ibs6 / 10.212.198.70 |
| h06 | 172.16.0.9 | 221.237.209.242:1609 | ibs6 / 10.212.198.71 |
| h07 | 172.16.0.88 | 221.237.209.176:16088 | ibs6 / 10.212.198.72 |
| h08 | 172.16.0.99 | 221.237.209.176:16089 | ibs12 / 10.212.198.73 |

- 管理网 `172.16.0.0/24` 八台互通；`/etc/hosts` 已写入八节点映射（内网名解析不依赖 DNS）。
- **登录只用公钥**。`wzc` 用本人密钥（SSH 别名 `h08` 默认就是 `wzc`；旧别名 `h100-test` 是否仍可用未核实）；`root` 用管理员集群密钥，`PermitRootLogin prohibit-password`。
- 存储网地址只能落在存储端白名单内（`/1102-5t` 允许 `.66–.73`）。h08 使用 `.73`；**新增节点前必须先让存储端把新地址加进导出白名单，否则 `mount` 会 `access denied by server`。**

### 共享存储

```text
导出：dzymib.sfs:/1102-5t（NFSv4.1/TCP，存储端 10.212.198.13）
挂载：/mnt/h100t-30t，容量 30T（已用约 356G，可用 29T）
fstab：dzymib.sfs:/1102-5t /mnt/h100t-30t nfs defaults,vers=4.1,_netdev,nofail,x-systemd.automount,x-systemd.mount-timeout=30s 0 0
```

- 统一挂载点 `/mnt/h100t-30t`；旧名 `/mnt/1102-5t` 在 h08 上保留为**软链**指向新路径，因为 `mihomo` 与看板采集脚本仍写死旧路径。
- `/mnt/h100t-30t` 只在 h01–h08 上是这块 NFS。N 节点 n01–n04 上的同名路径只是本机系统盘 `/` 下的普通目录，写进去不会到 H。从 N 侧读写或核容量用桥接子路径 `/mnt/h/<用户>/users/<用户>/...`；桥接根 `/mnt/h/<用户>` 报的是 h01 系统盘容量。执行器会拒绝落在 `/` 上的 `output_mount`。
- 顶层目录：`admin`、`apps`、`services`、`shared`(1777, `lab:2000`)、`users`。
- 各用户 `$HOME=/mnt/h100t-30t/users/<用户名>`；`shared` 下放模型/数据集/HF 缓存，路径由 `/etc/profile.d/data-workspace.sh` 统一定义（`PATH_USERS`、`PATH_SHARED`、`HF_HOME`、`HF_HUB_CACHE`、`MODELSCOPE_CACHE`、`TORCH_HOME`，并设 `umask 0002`）。
- 共享盘上写用户文件要用**该用户身份**执行（`sudo -u <user>`），root 直接 `chown`/覆盖在部分节点上会因 root squash 失败。

### 账号

UID 与老池对齐：`wzc` 2100、`cqr` 2101、`yjx` 2102、`xdc` 2103、`yzs` 2104、`xux` 2105、`lsz` 2106、`lyj` 2107、`yzm` 2108、`zzx` 2109、`xmy` 2110、`ly` 2111。组：`lab` 2000、`video` 44、`render` 109，所有账号附加这三组。`cqr`、`yzm` 为 `nologin` + 锁定密码。仅 `wzc` 有 `/etc/sudoers.d/wzc`（`NOPASSWD: ALL`）。

公钥只放在 `$HOME/.ssh/authorized_keys`（700/600），一次写入全池生效——**不要并发多台写同一个用户的 `authorized_keys`**，共享盘上会互相踩踏。

### 节点状态与加固

- 主机名 `h01…h08`（旧 `h100t-01…08`，`/etc/hosts` 保留旧名作别名）；八台 `machine-id` 各不相同。
- sshd：`PasswordAuthentication no`、`KbdInteractiveAuthentication no`、`PermitRootLogin prohibit-password`。注意 cloud-init 的 `50-cloud-init.conf` 若带 `PasswordAuthentication yes` 会抢先覆盖 drop-in，已在各机删除该行，并用 `/etc/cloud/cloud.cfg.d/99-h100t-ssh.cfg`（`ssh_pwauth: false`）固定。
- 每台备份在 `/root/backup-20261110/`：`fstab`、`hostname`、`machine-id`、`passwd`、`group`、`shadow`、`sudoers`、`sshd_config`、`05-storage-ib.network`。

### 日常检查

```bash
# 八台一次巡检（本机 ssh config 里按 IP:端口 直连，root 用管理员密钥）
for t in 221.237.209.240:1604 221.237.209.240:1605 221.237.209.241:1606 \
         221.237.209.241:1607 221.237.209.242:1608 221.237.209.242:1609 \
         221.237.209.176:16088 221.237.209.176:16089; do
  ssh -p ${t#*:} root@${t%:*} 'hostname; findmnt -t nfs4 -o TARGET | tail -1'
done
```

- 存储挂了先看 `findmnt -t nfs4`；若 `access denied` 检查存储网地址是否在白名单内。
- `wzc` 登录自检：`ssh -p <port> wzc@<ip> 'echo $HOME; bash -lc "echo \$PATH_SHARED"'`。
- h08 额外依赖：`mihomo.service`（`/mnt/1102-5t/apps/bin/mihomo`，靠软链解析）与 `node_exporter`(9104)。改挂载点前先确认这两条路径仍可用。

### 文件放在哪里

| 路径 | 用途与权限 |
|---|---|
| `/mnt/h100t-30t/users/<用户名>` | 本人 HOME，755；代码、环境、日志、个人配置保存在这里 |
| `$HOME/code`、`$HOME/envs` | 个人项目和 uv 虚拟环境 |
| `$HOME/.ssh`、`$HOME/.config`、编码助手配置目录 | 个人私有内容，目录 700；`authorized_keys` 为 600 |
| `/mnt/h100t-30t/shared` | 公共数据入口，1777；含 models、datasets、huggingface、modelscope、torch、tools |
| `/mnt/h100t-30t/apps` | 管理员统一部署的工具，普通用户只读 |
| `/mnt/nvme0`、`/mnt/nvme1` | 本机 NVMe；不作为默认家目录、公共缓存或跨机共享目录 |

- `/home/<用户名>` 只是实际共享 HOME 的兼容链接，不复制数据，也不把本卷伪装成 N 池、P 池的 `/nas/nasN`。
- 该卷不支持 POSIX ACL：公共缓存子目录用 `lab` 组、setgid 和登录 umask 0002，私有目录以 700 隔离。HF token 在本人 `$HOME/.config/huggingface/token`。
- 系统账号库、SSH 配置和系统包留在系统盘。Codex 的 SQLite 与临时可执行状态放 `/var/lib/codex/<用户名>/`，避免 NFS 文件锁问题；认证、会话、项目和常规日志仍在共享 HOME。不要把个人令牌放进公共 `shared`。

本节承接[迁移前的单机记录](../../archive/server/h100-test.md)（冻结的历史页），路径已换成现在的 `/mnt/h100t-30t`。

### 代理与工具

- 普通终端默认直连，开关只影响当前终端：`eval "$(cluster-proxy-on)"`、`eval "$(cluster-proxy-off)"`。流量政策见[出站代理](outbound-proxy.user.md#大流量任务)，管理员维护见[代理运维](outbound-proxy.user.md#出站代理--运维规范)。
- 每台节点有本机 `mihomo` 实例（回环 28647，agent 52947），状态目录为本地 `/var/lib/mihomo`；监听和控制面都限本机回环，不是公网代理，也不依赖到 n01 的内网路由。
- 系统 `codex`、`claude` 入口走 proxy-guard 网络隔离：专用代理不可用时退出 78，不回退直连。`/usr/local/bin` 下有 `codex`、`claude`、`cursor-agent`、`uv`、`glow`、`gpustat` 等 CLI 软链，程序在 `/usr/local/libexec/cluster-cli`。工具版本以现场 `--version` 为准。
- HTTPS 可达不等于已登录个人模型服务；各 CLI 首次使用仍需本人登录，不复制或代用他人的模型凭据。

### 网络与监控边界

- H 池未接通 N 池（n01–n04）的内网和 NAS，不能当作 N 池的内网训练节点；数据迁移须经明确的公网入口或另行打通网络。
- 看板把 H 池单列，展示 GPU、CPU、内存、网络及共享卷和 NVMe；采集由 n01 经受限制的只读 SSH 公钥执行固定命令，不开放新的代理或监控公网端口。
- 资源执行器的节点清单仍是原八节点（N 池与 P 池），未自动扩展到 H 池；调度 H 池须显式选择并确认输入数据位置。存储运维见[存储运维](storage.admin.md)，面板运维见[面板运维](dashboard.md)。

带日期的记录已移到[报告](../../archive/server/reports/20261110-h01-pool-changelog.md)，本页只写现状。

### 新节点上架流程（顺序别乱）

1. **先申请存储放行**：把节点将使用的存储网地址（`10.212.198.x`）报给存储端加入导出白名单。
   现有导出 `dzymib.sfs:/1102-5t` 的白名单是 **`10.212.198.66–.73`**（8 个地址，已用满），
   另有两个导出：`/1106-2t`（`.70–.72`）、`/0929-5t-production`（`.21–.24`）。
   **扩容第九台之前必须先加地址**，否则 `mount` 只会报 `access denied by server`，看不到原因。
   上架前用 `showmount -e dzymib.sfs` 复核一遍白名单，别信记忆。
2. 加地址后必须**重挂 NFS**（clientaddr 变了），再确认 `findmnt /mnt/h100t-30t` 与依赖它的服务（h08 的 `mihomo`）仍正常。
3. 建账号与公钥：改 `cluster-inventory/inventory.json`，跑 `./cluster-sync.py --apply --cluster h100t`。
4. 装工具层：`bash cluster-inventory/tooling/node-bootstrap.sh`（代理 mihomo、CLI 软链、`/var/lib/codex`、tmux 等）。
5. 记录公网入口：在云控制台确认端口映射（每台一个公网端口），并写回 `inventory.json` 的 `host/port`。
