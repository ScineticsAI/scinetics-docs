# h01 集群变更记录与带日期的句子

2026-11-12（UTC）从现状页移出：`reference/server/h100t-pool.md` 的变更记录段与两条带日期的句子。当前页只写现状，这里保留原文。

- 下面“原文”块是整段移出的原字节，未改动一字；相对链接以来源页所在目录为准，从本页点击可能不通。
- “原标题”“原句”表示当前页保留了该处正文，只把标题或句子里的日期去掉；这里存的是被去掉日期的原行。
- 日期是各记录当时的日期；本页不重新核验其中的事实。

---

**来自 `reference/server/h100t-pool.md`，原句**

- 存储网地址只能落在存储端白名单内（`/1102-5t` 允许 `.66–.73`）。h08 原用 `.66` 与 h01 冲突，2026-11-10 改为 `.73`；**新增节点前必须先让存储端把新地址加进导出白名单，否则 `mount` 会 `access denied by server`。**

---

**来自 `reference/server/h100t-pool.md`，原句**

- 主机名 `h01…h08`（旧 `h100t-01…08`，`/etc/hosts` 保留旧名作别名）；原镜像八台 `machine-id` 相同，2026-11-10 已逐台重生成，现唯一。

---

**来自 `reference/server/h100t-pool.md`，原文（整段移出）**

## 2026-11-10 变更记录

1. 八台登录核验通过（7 台 root 密码 + h100t-08 现有密钥）。
2. 主机名、`/etc/hosts`、`machine-id`、挂载点统一（7 台新机 `/mnt/h100t-30t`，h100t-08 迁移 + 旧路径软链）。
3. 12 个账号按权威 UID 建齐、`$HOME` 指向 30T、10 人公钥铺设、`wzc` sudo、`root` 管理密钥、`profile.d/data-workspace.sh`。
4. 关闭密码登录与 root 密码登录（八台均 `passwordauthentication no`）。
5. h100t-08 存储网地址 `.66 → .73`，与 h100t-01 的冲突消解。


---

**来自 `reference/server/h100t-pool.md`，原文（整段移出）**

## 2026-11-10 变更记录（续）

6. 工具层统一：八台接上 `mihomo`（回环 28647 / agent 52947）、`/usr/local/bin` 的 CLI 软链（`codex`/`claude`/`cursor-agent`/`uv`/`glow`/`gpustat` 等）、`/usr/local/libexec/cluster-cli`、`/var/lib/codex/<user>`、`tmux` 等基础包。mihomo 状态目录改为每台本地 `/var/lib/mihomo`，不再共用共享盘上的 SQLite。
