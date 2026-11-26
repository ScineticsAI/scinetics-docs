# 出站代理与流量使用规范

普通终端默认直连。只有当前任务确实需要代理时，才在当前终端开启；大文件下载需要事先向管理员申请。下面先给出日常开关方式，再说明流量边界。

适用于 H100 与 PRO5000 集群，自 2026-10-18 起执行。

## 默认接入

H100 集群的普通终端和 Git HTTPS 默认直连；系统 Codex、Claude Code 入口自动进入专用代理网络隔离，代理不可用则拒绝启动且不回退直连。Cursor Agent 沿用系统包装器加载代理配置。需要代理时，在当前终端显式执行 `eval "$(cluster-proxy-on)"`；完成后执行 `eval "$(cluster-proxy-off)"`，或关闭终端。Git SSH 不使用 HTTP 代理。PRO5000 有独立枢纽，不能套用下述 H100 地址。

H100 枢纽的内网 HTTP/SOCKS mixed 入口为 `10.200.1.3:28647`，只向授权集群内网开放；它不是个人电脑在公网可直接连接的地址。管理员维护的入口配置见 [运维规范](#出站代理--运维规范)。个人电脑使用 Hiddify 时，其远端 VLESS + REALITY 节点为 `23.106.159.223:443`；本机 HTTP/SOCKS 监听端口以 Hiddify 设置为准。订阅、UUID、密钥和面板凭据不进入文档或 Git 仓库。已打开的旧终端若保留代理环境变量，应执行关闭命令或重新登录。

## h08（原 h100-test）

[h08（原 h100-test，H 池）](overview.md#代理与工具) 沿用相同开关和流量政策，但代理只监听本机回环；不能套用原 H100 的内网入口。普通终端不自动注入代理，Codex/Claude 的系统入口仍强制防直连。

## 大流量任务

模型权重、数据集、镜像、软件发布包和批量文件下载默认直连或使用公司批准的国内镜像。禁止通过代理执行下载器、批量抓取、长时间传输、同步或分享给其他机器使用。

确需代理下载时，必须事先向管理员申请，说明申请人、目标地址、用途、预计数据量、时间范围和落盘位置。管理员审批后按目标与时段临时放行，任务完成立即撤销。未经批准不得改写规则或绕过限制。

GitHub 可用于正常代码仓库和 Agent 工作流；大型仓库、Git LFS、Release 资产及批量克隆同样适用大流量申请规则。工具能够联网不代表获准执行大流量操作。

## 实施与审计

代理仅向已授权的集群内网开放，控制面仅限本机；默认路由与普通应用的直连行为保持不变。分流按目的域名执行，不能精确识别同一用户发起连接的程序身份，也不能按请求体积自动判定审批。管理员结合连接源、目标和流量记录核查异常，必要时暂停访问。

编码助手的认证信息只属于本人 Linux 账号，不共享令牌。异常耗流应立即停止相关任务并联系管理员；现有历史记录不足时，不将总流量推定为某个用户或程序所为。

集群主页：[资源监控](https://23.106.154.45:8443/)。

## 出站代理 · 运维规范

用户政策见本页前半部分。

H100 的非凭据配置源文件保存在本目录：`cluster-proxy.env`（入口与端口）、`listen.env`、`clients.allow`（允许的内网来源）、`apply-firewall.sh`、`mihomo.service`、`mihomo-firewall.service`、`cluster-proxy-on`、`cluster-proxy-off` 和 `cli-with-proxy`。部署副本仍保存在 `/etc` 和 `/usr/local`，供系统服务及各账号读取；修改源文件后须由管理员同步并验证。PRO5000 使用独立枢纽，不能照搬 H100 地址。

H100 四节点的客户端设置可在每台机器上以 root 执行本目录的 `deploy-h100-client.sh`，部署入口环境与按需启用脚本。旧的全局 Git 代理和登录说明副本已在迁移时移除。枢纽 n01 还需要同步 `listen.env`、`clients.allow`、`apply-firewall.sh` 与 `mihomo*.service` 到 `/etc`；服务单元或防火墙规则变更后执行 `systemctl daemon-reload` 并核对监听与访问控制。看板前后端继续在 `../dashboard/` 中维护，`/etc/systemd/system/cluster-dash.service` 是其服务模板的部署副本。

普通终端默认不注入代理环境变量，系统 Git 不设置全局 `http.proxy`。需要通用代理时执行 `eval "$(cluster-proxy-on)"`，结束后执行 `eval "$(cluster-proxy-off)"`；入口由受保护的系统配置管理，不在文档中公布端口。系统 Codex/Claude 包装器会自动加载集群配置并进入 `proxy-guard.py` 网络隔离，经专用入口强制走 BWG-AUTO，不允许直连回退。已经启动的旧会话需要退出重启。部署时以 `/usr/local/libexec/cluster-cli/` 当前实现为准，不得用旧版脚本覆盖防直连保护。

`/etc/mihomo/config.yaml` 是服务运行时必须读取的配置，含上游认证与控制面密钥，继续仅存于受保护的系统目录；订阅 URL 和 VPS 凭据同理。它们不得复制到本目录或 Git 仓库。该文件中的 `mixed-port` 应与本目录的入口端口一致。

变更须先校验规则，限制内网来源并同步已批准工具的配置。停用旧监听与兼容入口，控制面仅绑定本机；设置开机启动与失败恢复。普通终端不注入通用代理环境，手动启用只影响当前终端。

仅将已批准的模型服务及 GitHub Agent 工作流域名纳入代理分流，下载域名默认直连。大流量代理申请按用户政策审批，临时授权须注明来源、目标、数据量和到期时间。检查累计流量及突增来源；日志不得保存令牌、Cookie 或完整敏感请求内容。没有历史明细时不得猜测责任用户。

故障验收包含：主页、实时监控、工具启动、模型接口 HTTPS、GitHub HTTPS、旧端口关闭、内网来源限制。不要将仅通过 HTTPS 连通测试描述为模型账号登录成功。

### h08（原 h100-test） 独立实例

新机与 n01 内网不通，使用本机 Mihomo，沿用已核验分流及 BWG fallback 顺序。工具部署于 `/mnt/1102-5t/apps`，服务配置/规则位于 `/mnt/1102-5t/services/mihomo`，凭据仅 root 和服务账号可读；不复制到 docs。服务单元正本为该目录的 `mihomo.service`，系统路径是其部署链接；已配置 RequiresMountsFor、开机启动与失败重启。普通、专用和控制面监听均绑定 127.0.0.1。`cache.db` 使用本地 `/var/lib/mihomo`，其余规则/缓存尽量留共享卷。

`/etc/cluster-proxy.env`、`/etc/cluster-agent-proxy.json` 与系统包装器链接至共享 apps 中的非凭据配置；运行时仍以系统入口为准。已完成 HTTPS、IPv4/IPv6/UDP DNS 隔离和故障代理拒绝启动验证；未复制模型服务登录态。具体用户操作及边界见 [h08](overview.md#h01-集群h01h08-八节点池)。

### 主站管理流量预留

bwg0918为主站，0913与1009优先承载代理流量。0918的 `bwg-quota-guard.service` 使用KiwiVM实际账期计数，不以3x-ui历史累计量代替套餐流量；此前设置的2.7TB累计入站上限已由该守护替代。达到保护阈值或API持续失联时，仅暂停代理，并限制公网收发速率，保留公网网页、面板与SSH。正常账期重置后自动恢复。当前阈值与预留以主站 `bwg-quota-guard.service` 的部署配置为准；[资源面板运维说明](dashboard.md)负责现役链路，不在多处手工维护动态用量。


### Agent 内的集群 SSH 通道

H100 四节点、PRO5000 四节点与 h08 的系统 Codex/Claude 保护层已增加 SSH 白名单桥接。Agent 继续处于无外网路由的独立网络空间；其中的 OpenSSH 经每会话私有 UNIX socket，由外层同 UID 进程连接 root 维护的指定 IP/SSH 端口。白名单在 /etc/cluster-agent-ssh-allow.json，桥接程序在 /usr/local/libexec/cluster-cli/ssh-agent-bridge；不创建或共享账号密钥，远端认证与权限仍由原 SSH 配置及目标服务器决定。外层不会开放任意 TCP 代理。

允许目的包括原 H100 内网及公网映射、PRO5000 四节点、h08、DSW 与三台 BWG 的既有 SSH 端口。目的列入白名单不代表目标在线或调用者已有密钥。h08 的 wzc 当前没有原八节点别名配置；使用实际地址可到达 SSH 认证阶段。

系统 Codex 入口关闭 daemon_auto_start，避免脱离前台保护进程的后台 daemon 继续引用已销毁的代理/SSH socket。已有运行会话未被停止，须退出后从系统 codex 入口重启；仍连接旧后台进程时，应在确认无运行任务后停止该用户 daemon，再重新启动。

验收：八台生产节点在隔离内以 wzc SSH 登录 p02 成功；n01 额外登录 n02、h08、DSW 成功，并由真实 Codex 工具调用 SSH 到 n02 返回 wzc。h08 通过实际地址到达 PRO5000 SSH 认证阶段。外网 IPv4/IPv6 直连、非白名单 SSH 目标继续被阻止，模型 HTTPS 代理仍返回正常鉴权响应。

带日期的记录已移到[报告](../../archive/server/reports/20261110-ops-change-records.md)，本页只写现状。


### 2026-11-18 Codex cluster SSH host bridge

Cluster SSH now runs outside the agent namespace under the same user through a session-owned Unix socket. The host parses SSH configuration and performs existing public-key/hostbased authentication; no sudo grant or key copying. TCP proxy-only isolation remains enabled.

Files: `/usr/local/libexec/cluster-cli/host-ssh.py`, `ssh-agent-bridge`, `proxy-guard.py`; targets in `/etc/cluster-agent-ssh-allow.json`, source-specific routes in `/etc/cluster-agent-ssh-routes.json`. H03-H06 use H01 for N/P public endpoints that do not reliably accept direct connections. Includes H01-H08 private and public SSH endpoints.

Exit and restart Codex/Claude to get the new session socket. Existing sessions are not killed by deployment. Normal SSH commands and stdio/subsystem transport use the bridge; forwarding/control-master modes are deliberately unsupported. Native terminal SSH remains available for interactive TTY needs. Original host SSH config ownership stays root:root 644.

Validation: wzc mesh test and xux H01/P01 tests recorded in local delivery artifacts. Direct external sockets and unlisted SSH destinations were denied from all 16 source namespaces. P-pool self-SSH authentication is a separate existing limitation; inter-node connections are the scope of this change. Root backups are in `/root/cluster-host-ssh-*`. No training processes were stopped.


### 2026-11-22 订阅域名独立入口

- 管理后台继续使用 https://panel.scinetics.ai，保留 Cloudflare Access。
- 订阅使用 https://sub.scinetics.ai，标准 HTTPS 443；保留原订阅路径和个人 token。旧地址仅替换协议、域名并移除 2096 端口。
- Cloudflare Tunnel scinetics-cluster-panel → n01 127.0.0.1:2096 → SSH loopback 转发至 BWG0918 订阅服务。该入口不配置邮箱验证，使用原个人订阅 token。
- n01 systemd 单元：/etc/systemd/system/scinetics-subscription-tunnel.service，开机启动、断线自动重连。
- 3x-ui 的 subURI/subClashURI/subJsonURI 已指向新 HTTPS 域名及对应原路径；JSON 订阅启用状态不变。
- 验收：普通订阅和 Clash 订阅均返回 HTTP 200，Clash 保留 OpenAI/Codex、Claude/Anthropic 路由；管理后台返回 Access 302。

## 出站代理 · 管理员

**适用范围：** 上游中继 VPS、3x-ui / Xray、与枢纽 mihomo 的对接。  
**集群入口与防火墙：** 见上节[运维规范](#出站代理--运维规范)。  
**普通用户：** 见本页开头的使用规范。

**禁止**将订阅 URL、VLESS UUID、面板路径口令、SSH 私钥、API `secret` 写入文档树。这些只放在 VPS `/etc/x-ui/` 与枢纽 `/etc/mihomo/`。

---

### 1. 上游机器（搬瓦工 / KiwiVM）

集群出站经枢纽 mihomo，默认节点为这台美国 VPS 上的 VLESS+REALITY，而不是计算节点各自翻墙。

| 项 | 值 | 备注 |
|----|-----|------|
| 厂商 | BandwagonHost（搬瓦工），面板 KiwiVM | 购买约 3 个月 |
| VEID | `2202335` | 面板 URL：`https://kiwivm.64clouds.com/2202335/main.php` |
| Node | `v2718` | 物理位置 US, California |
| 公网 IPv4 | `23.106.154.45` | 旧中继（月流量已用尽，保留作备用） |

#### 1b. 新中继（当前默认）

| 项 | 值 | 备注 |
|----|-----|------|
| 厂商 | BandwagonHost（搬瓦工），面板 KiwiVM | 2026-09-19 新购 |
| 公网 IPv4 | `23.106.159.223` | 枢纽默认 REALITY 入站 |
| SSH | 端口 22，用户 `root` | 本机钥匙 `~/.ssh/id_rsa_banwagong`（Host `bwg-new`） |
| 系统 | AlmaLinux 9.7 | hostname `perfect-nodes-2` |
| CPU / 内存 / 盘 | 4 vCPU，约 4 GiB，约 80 GB | 与旧机同档 |
| 面板 | 3x-ui **v3.8.5**，内核 **Xray 26.6.27**（勿升 26.7+） | 当前入口以该机 3x-ui 数据库和 Caddy 配置为准；安装记录中的旧 URL 不再有效，凭据不进入文档树 |
| 入站 | VLESS + REALITY + TCP **443**，dest `www.cloudflare.com`，`minClientVer=1.0.0` | 客户端 email `wzc`（个人）、`node3`（枢纽） |
| SSH | 端口 22，用户 `root` | 本机钥匙 `~/.ssh/id_rsa_banwagong`（注释 `id_rsa_banwagong`） |
| 系统 | AlmaLinux 9.7 | hostname `vital-ponies-1` |
| CPU | 4 vCPU（AMD EPYC-Genoa） | 与电商 4G 档规格一致 |
| 内存 | 约 4 GiB + 1 GiB swap | |
| 磁盘 | 约 80 GB ext4（`/`） | |
| 虚拟化 | KVM | |

**带宽与流量（两层，不要混用）**

| 层 | 限制 | 说明 |
|----|------|------|
| VPS 套餐（KiwiVM Bandwidth） | 按机内资源对应电商 **4C / 4G / 80G** 档：官方常见为 **端口 2.5 Gbps、月流量约 3 TB** | **以 KiwiVM 面板当月已用/剩余为准**。机器上未装 `vnstat`。超套餐流量会由厂商限速或停机，与 3x-ui 无关 |
| 3x-ui 客户端配额 | `total_gb = 0`、无到期 | **未**按用户再切流量。Mac 的 `wzc` 与枢纽的 `node3` 共用 VPS 月流量池 |
| 入站计数 | 3x-ui inbound `up`/`down` | 仅面板统计，不是套餐合同 |

应用层实测为**下行（下载）**（**2026-09-14 15:52 CST，枢纽 node-3（现 n01）** `host-10-200-1-3`，`curl -x （代理连接信息由管理员管理）` 拉取远端文件，出口 IP `23.106.154.45`）。**未测上行。**

| 源 | 大小 | 耗时 | 平均速度 |
|----|------|------|----------|
| Cloudflare | 20 MB | 2.57 s | 7.8 MB/s（约 **62 Mbps**） |
| Cloudflare | 50 MB | 3.79–4.20 s | 11.9–12.6 MB/s（约 **95–105 Mbps**） |
| Cachefly | 10 MB | 1.88 s | 5.6 MB/s（约 **45 Mbps**） |
| GitHub Release（git-lfs tarball，约 4.7 MB） | 4.7 MB | 2.61 s | 1.9 MB/s（约 **15 Mbps**） |

代表线路下行能力的是 Cloudflare 50 MB：**约 100 Mbps**。这是集群经中继把文件拉到枢纽 n01（实测当时称 node-3）的速度，远低于 2.5 Gbps 端口标称。小文件（GitHub 单包）会明显更低。枢纽 `url-test` 延迟约 **1.1 s**。本机 Hiddify 同日 Cloudflare 50 MB 约 70 Mbps，低于枢纽（NAT 与个人 Wi-Fi 不同）。

KiwiVM 网页密码与 VPS root 密码不是同一套。SSH 以公钥为准，不要把 root 密码写进文档。

---

### 2. 中继软件

| 项 | 规定 |
|----|------|
| 面板 | 3x-ui v3.x，systemd `x-ui` |
| 内核 | **Xray 26.6.27**（路径 `/usr/local/x-ui/bin/xray-linux-amd64`） |
| 入站 | 一条：VLESS + REALITY + TCP **443**，flow `xtls-rprx-vision` |
| dest / SNI | `www.cloudflare.com`（不要用空的 `minClientVer`） |
| `minClientVer` | 显式 `1.0.0` | Xray 26.7.x 若留空会默认 `26.3.27`，Hiddify/sing-box/mihomo 表现为 `reality verification failed` |
| 订阅服务 | 面板 `2096`，路径 `/sub/`，明文（`subEncrypt=false`） |
| 管理面板 | Caddy HTTPS `55029` + 随机 base path；3x-ui 本体仅监听 `127.0.0.1:57849` | 完整 URL 与账号留在 VPS；旧 `2053` 入口已停用 |
| 二进制备份 | `xray-linux-amd64.bak-26.7.28` | 曾装 26.7.28，因第三方内核不兼容而降回 |

**不要**在未改 `minClientVer=1.0.0` 的情况下把内核升到 26.7.x。升内核后必须 `x-ui restart` 并确认 `config.json` 里仍有 `minClientVer` 与两个 client 的 `flow`。

#### 客户端（同一入站，两个 UUID）

| 3x-ui email | 用途 | 枢纽侧名称 |
|--------------|------|------------|
| `wzc` | 本机 Hiddify 等个人客户端 | 不进 mihomo |
| `node3` | 集群枢纽出站 | `vless-bwg-node3`，provider `bwg-node3` |

增客户端：在 3x-ui 同一 inbound 上加 client + `flow_override=xtls-rprx-vision`，**不要**再开一条 443 入站。然后 `x-ui restart`，确认 `/usr/local/x-ui/bin/config.json` 的 `clients` 数组变长。

REALITY 公钥、shortId、UUID、订阅 ID 以面板/数据库为准，不写入本文。

2026-11-04 06:47 UTC 核验：`x-ui` 服务正常，Caddy 的新面板入口及数据库中当前 base path 返回 HTTP 200；旧 `2053` 端口未监听。面板入口路径以数据库 `webBasePath` 为准，不使用旧安装记录中的链接。

---

### 3. 与枢纽 mihomo 的对接

运行时配置文件：`/etc/mihomo/config.yaml`（`640`，含密钥）。非凭据配置源与部署说明见[运维规范](#出站代理--运维规范)。H100 客户端入口为 `10.200.1.3:28647`（HTTP/SOCKS mixed）；默认终端和 CLI 不自动启用代理。

| 项 | 现状 |
|----|------|
| 默认 `PROXY` | `vless-bwg-new`（`23.106.159.223`） |
| 备用 | 旧搬瓦工 `vless-bwg-node3`（`23.106.154.45`，月流量已满）；静态 `vless-35102`；机场 `SUB-AUTO` |
| provider | `bwg-node3` → 旧 VPS 订阅（`proxy: DIRECT`）；种子文件 `/var/lib/mihomo/providers/bwg-node3.yaml` |
| 直连中继 IP | `IP-CIDR,23.106.154.45/32,DIRECT` 与 `IP-CIDR,23.106.159.223/32,DIRECT` |
| 分流 | 仍为 Loyalsoldier `rule-providers`（jsdelivr，`proxy: DIRECT`） |

面板订阅在 UA=`clash.meta` 时仍可能返回 `vless://` 单行，而不是 Clash YAML。因此 **静态节点 + 本地 provider 文件** 必须保留；不要只依赖 HTTP provider 自动转换。

改出站后：

```bash
systemctl restart mihomo
# 确认默认节点（9090 仅本机，需 secret）
curl -sS -H "Authorization: Bearer <secret>" http://127.0.0.1:9090/proxies/PROXY
curl -sS -x （代理连接信息由管理员管理） https://api.ipify.org   # 期望 23.106.159.223
```

API `secret` 在 `config.yaml`，不要贴进文档。

---

### 4. 本机 Hiddify（对照枢纽规则）

个人流量走客户端 `wzc`，**不要**用 `node3` 的 UUID。规则应对齐枢纽：国内/苹果/iCloud 直连，Google、GFW、非国内 TLD、Telegram 走代理；中继 IP `23.106.159.223` 与旧机 `23.106.154.45` 均直连。

Clash 规则副本（不含集群密钥）：枢纽文档机上的 Hiddify 目录 `node3-rules-clash.yaml` 由管理员在工作站维护。Hiddify 图形界面里换订阅再连接会覆盖 raw 配置，需要时按副本重新导入。

日志：`~/Library/Application Support/app.hiddify.com/data/box.log`。`outbound/direct` 为直连，`outbound/vless` 为走节点。

---

### 5. 端口与防火墙（VPS）

| 端口 | 进程 | 暴露 |
|------|------|------|
| 22 | sshd | 公钥登录 |
| 443 | xray REALITY | 公网入站 |
| 55029 | Caddy 转发 3x-ui 面板 | 公网 HTTPS，依赖秘密路径；勿写入用户文档 |
| 2096 | 订阅 | HTTP；勿对无关方传播 URL |

集群代理不得直接暴露公网；计算节点仅使用管理员预配置的工具入口。

---

### 6. 验收与排障

| 检查 | 期望 |
|------|------|
| `ssh -F /dev/null -i ~/.ssh/id_rsa_banwagong -o IdentitiesOnly=yes root@23.106.159.223` 或 Host `bwg-new` | 免密进入新中继 |
| VPS `ss` | `*:443` 为 xray；`*:55029` 为 Caddy 面板入口；`x-ui` 在 `127.0.0.1:57849` 和 `*:2096` |
| `xray-linux-amd64 version` | 26.6.27 |
| `config.json` clients | 含 `wzc` 与 `node3`，均有 `flow` |
| REALITY | `minClientVer` 为 `1.0.0`；dest 为 `www.cloudflare.com:443` |
| 枢纽出口 | `curl -x （代理连接信息由管理员管理） https://api.ipify.org` → `23.106.159.223` |
| 国内站 | 枢纽规则下百度等应 `DIRECT`，不应消耗 VPS 月流量 |

| 现象 | 处理要点 |
|------|----------|
| `reality verification failed` | 核对 SNI/pbk/sid/flow；Xray≥26.7 检查 `minClientVer` |
| Hiddify 一直超时 | 系统代理不要把中继 IP 再送进本机代理；更新订阅 |
| 枢纽仍出旧 IP | `PROXY` 未选中 `vless-bwg-node3`；用 Clash API `PUT` 或重启后确认 `now` |
| KiwiVM 登录失败 | 网页密码 ≠ root 密码 |
| 月流量耗尽 | 只看 KiwiVM，不看 3x-ui `total_gb` |

---

### 7. 日常

| 动作 | 做法 |
|------|------|
| 看套餐流量 | KiwiVM → Bandwidth / usage |
| 看面板流量 | 3x-ui inbound / client 统计（非合同配额） |
| 重启中继 | VPS：`x-ui restart` |
| 重启集群入口 | 枢纽：`systemctl restart mihomo` |
| 换 REALITY dest | 改 inbound `stream_settings` 后重启；客户端必须更新订阅（SNI 一并变） |
