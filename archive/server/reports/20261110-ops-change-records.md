# 运维页的变更记录与带日期的标题

2026-11-12（UTC）从现状页移出：`reference/server/storage/admin.md`、`reference/server/users/admin.md`、`reference/server/dashboard/README.md` 的变更记录段，以及 `tools/user.md`、`storage/user.md`、`network/outbound-proxy.dev.md`、`users/admin.md` 里带日期的标题。当前页只写现状，这里保留原文。

- 下面“原文”块是整段移出的原字节，未改动一字；相对链接以来源页所在目录为准，从本页点击可能不通。
- “原标题”“原句”表示当前页保留了该处正文，只把标题或句子里的日期去掉；这里存的是被去掉日期的原行。
- 日期是各记录当时的日期；本页不重新核验其中的事实。

---

**来自 `reference/server/storage/admin.md`，原文（整段移出）**

## lsz 专属目录实施记录（2026-10-08）

仅创建下表目录，未改变盘根 ACL、其他账号或已有目录权限。源端逐一核实本地 ext4 挂载、UID/GID 2106 无冲突及目标不存在后创建；目录属主数字为 2106:2106、模式 750，无扩展 ACL 或默认 ACL。

| 池 | 客户端路径 | 源端 |
|---|---|---|
| H100 | `/nas/nas2/lsz` | n01 `/data/lsz` |
| H100 | `/nas/nas3/lsz` | n02 `/data0/lsz` |
| H100 | `/nas/nas4/lsz` | n02 `/data/lsz` |
| H100 | `/nas/nas5/lsz` | n03 `/data0/lsz` |
| H100 | `/nas/nas6/lsz` | n03 `/data/lsz` |
| H100 | `/nas/nas7/lsz` | n04 `/data0/lsz` |
| Pro5000 | `/nas/nas2/lsz` | p01 `/data/lsz` |
| Pro5000 | `/nas/nas3/lsz` | p02 `/data0/lsz` |
| Pro5000 | `/nas/nas4/lsz` | p02 `/data/lsz` |

共享源端各创建一次，客户端通过原有挂载访问。n02/n03/n04 没有 lsz 本地登录账号，本次没有新增账号；数字 UID/GID 2106 在这些节点未被其他账号占用，共享存储由 n01 的 lsz 身份访问。源端盘根 ACL 前后核对一致。客户端实际创建、读取、清理独有测试文件及检查属主/750权限均通过，盘根对 lsz 仍不可写；未触碰训练文件。


---

**来自 `reference/server/storage/admin.md`，原文（整段移出）**

## 2026-10-14 扩容记录

Pro5000 已扩展为四节点、nas1–nas8。新增 p03 / 10.0.0.11（nas5、nas6）和 p04 / 10.0.0.3（nas7、nas8）；均采用 ext4、NFSv4.2 / Soft-RoCE RDMA（20049），导出范围为 10.0.0.0/24。用户 HOME 继续统一在 nas4。新增节点复用现有 node_exporter 与 GPU textfile 采集器，n01 的 /opt/cluster-dash/server.py 通过 cvm-3、cvm-4 的 SSH 入口采集。详细节点及路径表见用户文档。


---

**来自 `reference/server/users/admin.md`，原文（整段移出）**

## 2026-10-14 扩容记录

Pro5000 已扩展为四节点、nas1–nas8。新增 p03 / 10.0.0.11（nas5、nas6）和 p04 / 10.0.0.3（nas7、nas8）；均采用 ext4、NFSv4.2 / Soft-RoCE RDMA（20049），导出范围为 10.0.0.0/24。用户 HOME 继续统一在 nas4。新增节点复用现有 node_exporter 与 GPU textfile 采集器，n01 的 /opt/cluster-dash/server.py 通过 cvm-3、cvm-4 的 SSH 入口采集。详细节点及路径表见用户文档。

### yzm 开通记录（2026-10-21）

yzm 已开通 H100 四节点与 PRO5000 四节点，UID/GID 2108，HOME 为各池 /nas/nas8/users/yzm，无 sudo，密码锁定，附加组 lab/video/render。两个资源池均已沿用本池 wzc 账户的共用用户公钥。

### zzx、xmy 开通记录（2026-10-21）

zzx（UID/GID 2109）、xmy（2110）已开通 H100 与 PRO5000 全部八台节点，附加组 lab/video/render，密码锁定，无 sudo，HOME 为各池 /nas/nas8/users/<用户名>，默认沿用本池 wzc 公钥。两账户实际 SSH 登录及家目录可写已验证。

H100 上 /nas/nas8/users/wzc/docs 通过专属 ACL 授予两账户目录 r-x、文件 r--，目录默认 ACL 继承只读授权。ACL 在物理存储节点 n04 的 /data/users/wzc/docs 上维护，原 ACL 备份保存在该节点 /root/docs-acl-before-zzx-xmy-20261021.gz。未开放 wzc 家目录中其它私有内容，也未复制 docs 到 PRO5000；该资源池的 wzc/docs 当前不存在。


---

**来自 `reference/server/users/admin.md`，原标题**

## 4. 资源池分配与新增账号（2026-10-08）

---

**来自 `reference/server/users/admin.md`，原标题**

## 独立用户密钥规则（2026-11-03，替代旧共用公钥规则）

---

**来自 `reference/server/tools/user.md`，原标题**

## PRO5000 工具与代理（2026-10-14）

---

**来自 `reference/server/tools/user.md`，原标题**

## Glow 阅读器（2026-10-21）

---

**来自 `reference/server/storage/user.md`，原标题**

## 资源池路径范围（2026-10-08）

---

**来自 `reference/server/storage/user.md`，原标题**

## lsz 数据权限（2026-10-14）

---

**来自 `reference/server/network/outbound-proxy.dev.md`，原标题**

## Agent 内的集群 SSH 通道（2026-11-07）

---

**来自 `reference/server/dashboard/README.md`，原文（整段移出）**

## 变更记录

- **2026-11-10** 清除旧鉴权链路：删除 `/login`、`/auth/login|logout|session|admin-session` 路由与 12 小时签名会话代码（`server.py` 1235 → 1144 行），删除页面“退出登录”入口；归档 `cluster-dash-tunnel.service`、`cluster-dash.nginx.conf`。归档位置：`dashboard/legacy-20261110/`（代码与 nginx 配置）、node3 `/root/legacy-20261110/`（systemd 单元）。
- **2026-11-08** 入口改为 Cloudflare Access 直连，node3 nginx 与 SSH 隧道转为 inactive。
