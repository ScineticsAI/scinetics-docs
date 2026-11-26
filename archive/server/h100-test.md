# h08（原 h100-test）单机记录

> 后继页：[h01 集群](../../server/h100t-pool.md)。现用内容见该页，本页冻结，仅作迁移前的历史记录。

> **本机现为 h08，已并入 [h01 集群](../../server/h100t-pool.md)**（旧名 `h100t-08`，更早 `h100-test`；名称对照见[集群概览](../../server/overview.md#名称对照)），共享挂载点迁移到 `/mnt/h100t-30t`（旧路径 `/mnt/1102-5t` 保留为软链），账号体系与本池其余七台一致。下文保留迁移前的单机记录，仅作历史参考。


`h100-test` 已按现有独立用户密钥、共享家目录、按需代理和编码助手防直连规范纳管。它有 8 张 H100 80GB，使用自己的共享存储；与原 H100 四节点池、Pro5000 池均不共享数据。以下为 2026-11-05 的现场核验结果，实时占用见[资源监控](https://23.106.159.223:8443/)。

## 登录

SSH 入口为 `221.237.209.176:10099`，使用本人现有的独立用户私钥。账号与 UID/GID 沿用[用户管理规范](../../server/users/admin.md)；启用账号为 wzc、yjx、xdc、yzs、xux、lsz、lyj、zzx、xmy，cqr、yzm 保持禁用。wzc 保留管理员 sudo，其他普通账号无 sudo。只接受公钥登录；用户私钥不能直接登录 root。

以 wzc 为例：

```bash
ssh -p 10099 -i ~/.ssh/id_ed25519_wzc wzc@221.237.209.176
```

管理员本机的 `ssh h100-test` 使用 wzc，`ssh h100-test-root` 保留独立 root 运维入口。已交付的各用户 SSH 配置补充了同名主机，换成其他账号时使用其本人的私钥。

新机家目录是全新的个人目录，未复制旧节点的项目、私钥、GitHub 密钥或模型服务登录态。各 CLI 首次使用仍需本人登录。

## 文件放在哪里

| 路径 | 用途与权限 |
|---|---|
| `/mnt/1102-5t/users/<用户名>` | 本人 HOME，755；代码、环境、日志、个人配置保存在这里 |
| `$HOME/code`、`$HOME/envs` | 个人项目和 uv 虚拟环境 |
| `$HOME/.ssh`、`$HOME/.config`、编码助手配置目录 | 个人私有内容，目录 700；authorized_keys 为 600 |
| `/mnt/1102-5t/shared` | 公共数据入口，1777；含 models、datasets、huggingface、modelscope、torch、tools |
| `/mnt/1102-5t/apps` | 管理员统一部署的工具，普通用户只读 |
| `/mnt/nvme0`、`/mnt/nvme1` | 本机 NVMe；不作为默认家目录、公共缓存或跨机共享目录 |

共享卷挂载源为 `dzymib.sfs:/1102-5t`，NFSv4.1/TCP，通过 `ibs12` 的 `10.212.198.66` 访问存储端 `10.212.198.13`。挂载已在 fstab 配置网络自动挂载。`/home/<用户名>` 仅为实际共享 HOME 的兼容链接，不复制数据，也不将新卷伪装成旧集群的 `/nas/nasN`。

登录环境中的 `PATH_USERS`、`PATH_SHARED`、HF/ModelScope/Torch 公共缓存均指向本机共享卷；HF token 位于本人 `$HOME/.config/huggingface/token`。用户缓存、npm/uv 缓存也留在本人共享 HOME。该卷不支持 POSIX ACL，公共缓存子目录使用 lab 组、setgid 和登录 umask 0002；私有目录继续以 700 隔离。

系统账号数据库、SSH 配置和系统包留在系统盘。Codex 的 SQLite 与临时可执行状态使用 `/var/lib/codex/<用户名>/`，避免 NFS 文件锁及临时文件问题；认证、会话、项目和常规日志仍在共享 HOME。不要把个人令牌放入公共 shared。

## 代理与工具

普通终端默认直连，开关只影响当前终端：

```bash
eval "$(cluster-proxy-on)"
eval "$(cluster-proxy-off)"
```

新机有独立 Mihomo 实例，沿用现有域名分流与 BWG 优先顺序。所有代理监听和控制面均限本机回环，不是公网代理，也不依赖到 node3（现 n01）的内网路由。大流量任务仍执行[现有申请规则](../../server/network/outbound-proxy.user.md#大流量任务)。

系统 Codex、Claude 入口使用相同的 proxy-guard 网络隔离：专用代理不可用时退出 78，不回退直连；IPv4、IPv6 与 UDP DNS 直连均已核验被阻止。Cursor Agent 沿用现有系统包装器行为。已核验工具版本：Codex 0.155.0、Claude Code 2.1.308、Cursor Agent 2026.09.15-d2fe57e、uv/uvx 0.12.13、gpustat 1.1.1、Glow 3.0.0；另有 git、rsync、tmux、htop、rg、nvtop 等常用工具。工具版本以现场 `--version` 为准。

工具从 node3（现 n01）当前系统安装直接同步，2,017 个文件完成 SHA256 核验。已验证 9 个账号的实际 SSH 登录与目录写入、wzc/普通账号的 sudo 区分、代理开关、工具启动、离线 uv 环境创建、代理 HTTPS 返回预期 401，以及故障代理拒绝启动。HTTPS 可达不等于已登录个人模型服务；未复制或代用其他用户的模型凭据。

## 网络与监控边界

从新机访问 node3（现 n01）的 `10.200.1.3`、`10.10.10.3` 均超时，Ping 全丢包；公网 SSH 可用。因此当前不能当作原四节点池的内网训练节点，也不能直接访问其 NAS。数据迁移须经明确的公网入口或另行打通网络。

资源面板将它单列为“H100 测试独立池”，展示 8 张 GPU、CPU、内存、网络及本卷和两块 NVMe。采集由 node3（现 n01）经受限制的只读 SSH 公钥执行固定命令，不开放新代理或监控公网端口。原有八节点资源执行器未自动扩展到该池，任务调度仍需显式选择并确认输入数据位置。

管理员维护入口见[代理运维](../../server/network/outbound-proxy.dev.md)、[存储运维](../../server/storage/admin.md)和[面板运维](../../server/dashboard/README.md)。
