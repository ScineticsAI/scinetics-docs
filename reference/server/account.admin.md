# 用户管理 · 运维规范

这页说明如何开户并维护用户身份与权限。操作前先核对资源池和现有 UID/GID，再按步骤更新各节点。

用户规范：[账号与登录](account.user.md)。

## h08（原 h100-test） 接入

2026-11-05 已在测试独立池按现有数字 UID/GID 与每人独立公钥创建 9 个启用账号，cqr、yzm 保持禁用；家目录采用新机实际共享卷。登录方式与范围见 [h08](overview.md#h01-集群h01h08-八节点池)。下文较早共用公钥示例已由文末的 2026-11-03 独立密钥规则替代，不得再用于新开户。用户公钥与 root 管理公钥分离。

## 1. 开户

先保证实验室组存在（各节点 GID 必须同为 2000）：

```bash
groupadd -g 2000 lab
# 组已存在则跳过
```

`video`(44)、`render`(109) 为系统组，不要改 GID。

```bash
mkdir -p /nas/nas8/users
chmod 755 /nas/nas8/users

groupadd -g <uid> <name>
useradd -u <uid> -g <name> -d "/nas/nas8/users/<name>" -s /bin/bash \
  -G lab,video,render <name>
# 若目录已由管理员创建，不要使用 useradd -m
chmod u=rwx,go=rx "/nas/nas8/users/<name>"
# shared 保持全体可写（目录 1777 sticky）；勿把用户 HOME 设为他人可写
```

不要求预创建 `code/`、`envs/`。开户与授权公钥是两步：`useradd` 只写本机 `/etc/passwd`，sshd 仍要在该用户 `authorized_keys` 里看到对应公钥。见下一小节。

同一登录名必须在**所有要登录的节点**使用同一 UID 和同一登录组 GID。共享盘按数字鉴权，不按用户名。见第 2 节。

家目录已在 NAS 上时，在新节点开户只补本机账号映射，不要 `chown -R` 整棵家目录（除非确认属主错误）。

### 授权登录公钥

sshd 仅接受公钥（`PasswordAuthentication no`）。`$HOME/.ssh` 须为 `700`，`authorized_keys` 须为 `600`，属主为该用户。

**用户钥与 root 钥分开。** 实验室共用用户公钥注释为 `7-12-16`（指纹 `SHA256:W4cX544pGRfXGg07DETEObj6ZmXNGsphpubs2r5vjWw`），只写在各用户 `$HOME/.ssh/authorized_keys`。管理员 root 钥注释为 `cluster-root-admin`，**只写在四台 `/root/.ssh/authorized_keys`**，不要写入任何用户家目录。jumpserver、节点互信等其它 root 钥保留。

不要把 root 私钥放到普通用户电脑或用户家目录。Cursor / ssh 日常 `User` 为本人账号；运维用单独的 root Host（本机 `node-*-root`）。

自 2026-10-21 起，新建 H100 或 PRO5000 普通用户默认沿用该资源池 wzc 账户已授权的共用用户公钥，无需再次询问；如用户另有指定则按指定配置。只复制 authorized_keys 中的公钥，不复制私钥、令牌或 root 授权。开户时同步完成公钥授权（去重）、属主权限检查和实际 SSH 验证。普通用户也可再追加本人电脑上的其它公钥。

对单个用户（以 `yjx` 为例），在枢纽以 root 执行（`USER_PUB` 为用户公钥文件，不是 root 钥）：

```bash
install -d -m 700 -o yjx -g yjx /nas/nas8/users/yjx/.ssh
umask 077
touch /nas/nas8/users/yjx/.ssh/authorized_keys
grep -F -q "$(awk '{print $1, $2}' "$USER_PUB")" /nas/nas8/users/yjx/.ssh/authorized_keys \
  || cat "$USER_PUB" >> /nas/nas8/users/yjx/.ssh/authorized_keys
chown yjx:yjx /nas/nas8/users/yjx/.ssh/authorized_keys
chmod 600 /nas/nas8/users/yjx/.ssh/authorized_keys
```

对 `/nas/nas8/users` 下已开户的全部登录名：

```bash
KEY_BODY=$(awk '{print $1, $2}' "$USER_PUB")
for home in /nas/nas8/users/*; do
  [ -d "$home" ] || continue
  name=$(basename "$home")
  getent passwd "$name" >/dev/null || continue
  install -d -m 700 -o "$name" -g "$name" "$home/.ssh"
  ak="$home/.ssh/authorized_keys"
  umask 077
  touch "$ak"
  grep -F -q "$KEY_BODY" "$ak" || cat "$USER_PUB" >> "$ak"
  chown "$name:$name" "$ak"
  chmod 600 "$ak"
done
```

检查（须用**用户**私钥，不能再用该钥登 root）：

```bash
ssh-keygen -lf /nas/nas8/users/yjx/.ssh/authorized_keys
ssh -o BatchMode=yes -o User=yjx n01 'echo USER=$USER HOME=$HOME'
ssh -o BatchMode=yes -o User=root -i <用户私钥> n01 true; echo "root 应失败"
```

预期：指纹列表含 `7-12-16`；用户钥可登本人账号，不能登 `root`。

## 2. 跨节点 UID

`/nas/nas8/users`、`/nas/nas1/shared` 等共享卷按 **UID/GID 数字** 做权限，不按登录名。

在 n01 创建 `wzc` 后，若在 n03 再执行不带 `-u` 的 `useradd wzc`，两台机器分到的 UID 通常不同。n01 上该账号写入的文件，在 n03 上不属于该节点的 `wzc`，表现为无法读取或无法写入。

**必须：** 先在一台机器上选定并记录 UID、GID，其余节点执行 `groupadd -g <gid> <name>`（组已存在则跳过）和 `useradd -u <uid> -g <gid> ...`。不要使用各节点自动分配的下一个空闲 UID。

`ls /nas/nas8/users` 把某目录显示成 `2101 2101` 而不是 `cqr cqr`，表示**当前节点**没有该登录名的 passwd 记录。磁盘属主数字仍正确；补开户后名字即恢复。

检查（每台要登录的节点上执行，数字必须一致）：

```bash
id wzc
getent passwd wzc
getent group wzc
getent group lab
```

`getent passwd <name>`：向本机账号库查询该登录名。无输出即本机未开户。`id` 同时列出附加组。

已冲突时：选定权威 UID/GID，确认该数字未被其他账号占用，再在错误节点上 `usermod -u` / `groupmod -g`，并对家目录 `chown -R <uid>:<gid>`。

### 第一批账号（权威数字）

下列数字为跨节点唯一依据。当前已在 `host-10-200-1-3`、`-7`、`-12`、`-16` 开户。

| 登录名 | UID | 主组 GID | 附加组 |
|--------|-----|----------|--------|
| `wzc` | 2100 | 2100 | `lab`、`video`、`render` |
| `cqr`（禁用/保留编号） | 2101 | 2101 | 不开通登录 |
| `yjx` | 2102 | 2102 | 同左 |
| `xdc` | 2103 | 2103 | 同左 |
| `yzs` | 2104 | 2104 | 同左 |
| `xux` | 2105 | 2105 | 同左 |
| `lsz` | 2106 | 2106 | 同左 |
| `lyj` | 2107 | 2107 | 同左 |
| `yzm`（禁用） | 2108 | 2108 | 不开通登录 |
| `zzx` | 2109 | 2109 | 同上启用账号 |
| `xmy` | 2110 | 2110 | 同上启用账号 |
| `lab`（组，非登录用户） | — | 2000 | — |

新节点按表逐个 `groupadd` / `useradd`，不要另分配数字。

## 3. 原则

| 规定 | 说明 |
|------|------|
| `$HOME`：`755`，属主本人 | 其它用户可读不可写 |
| `/nas/nas1/shared`：目录 `1777`，文件可全体读写 | 所有登录用户可写共享树 |
| 禁止 root 长期写入他人 `HOME` | 属主与审计清晰。开户时写入 `authorized_keys` 后属主仍为该用户 |
| 用户钥只写入用户 `authorized_keys`；root 钥只写入 `/root/.ssh` | 旧实验室钥不能再登 root |
| `data-workspace.sh` 只导出变量 | 不 chmod、不开户 |
| 代理与防火墙 | 见 [outbound-proxy.user.md](outbound-proxy.user.md#出站代理--运维规范) |

## 4. 资源池分配与新增账号

此前的资源分配面板只用于展示，现已从看板移除。该面板未实施跨池访问封禁，也未改变账号、存储 ACL 或运行作业。

新增账号 `lsz` 的 UID 和主组 GID 为 `2106`。已在 n01 创建，HOME 为 `/nas/nas8/users/lsz`，附加组为 `lab`、`video`、`render`，没有 sudo；使用上文现有实验室用户公钥，未设置密码。HOME 为 755，`.ssh` 为 700，`authorized_keys` 为 600，属主均为 lsz。

两台 Pro5000（p01（旧主机名 VM-0-5-ubuntu）、p02（旧主机名 VM-0-9-ubuntu））原有 wzc/cqr/yjx/xdc/yzs/xux，UID/GID 为 2100–2105。本次两台均新增 lsz，UID/主组 GID 为 2106，附加组 lab/video/render，无 sudo，密码锁定。共享 HOME `/nas/nas4/users/lsz` 在 p02 的用户盘创建一次，p01 通过 `10.0.0.9:/data` NFS 使用同一目录。共用实验室用户公钥已授权；两台实际 SSH 登录、HOME 与 shared 可写、属主和 755/700/600 权限均已验证。其它 H100 节点未在本次新增 lsz。

带日期的记录已移到[报告](../../archive/server/reports/20261110-ops-change-records.md)，本页只写现状。

## 独立用户密钥规则（替代旧共用公钥规则）

启用用户 wzc、yjx、xdc、yzs、xux、lsz、lyj、zzx、xmy 分别使用独立密钥，八台生产服务器已撤销各账户旧授权。今后新建账户必须生成其专属密钥，不再复制 wzc 或其他人的公钥。私钥按用户单独交付，不写入文档或 Git。cqr、yzm 继续禁用；root 使用独立管理员密钥。节点间无人值守连接使用本用户专属私钥，权限为 600，.ssh 为 700。
