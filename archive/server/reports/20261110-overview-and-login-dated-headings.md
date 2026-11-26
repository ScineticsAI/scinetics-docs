# 集群概览与账号登录页带日期的标题和句子

2026-11-12（UTC）从现状页移出：`reference/server/overview.md`、`reference/server/users/user.md` 里带日期的标题和一条带日期的句子。当前页只写现状，这里保留原文。

- 下面“原文”块是整段移出的原字节，未改动一字；相对链接以来源页所在目录为准，从本页点击可能不通。
- “原标题”“原句”表示当前页保留了该处正文，只把标题或句子里的日期去掉；这里存的是被去掉日期的原行。
- 日期是各记录当时的日期；本页不重新核验其中的事实。

---

**来自 `reference/server/overview.md`，原标题**

## H100 网络接口（2026-10-26 核验）

---

**来自 `reference/server/overview.md`，原标题**

## Pro5000 四节点与存储扩容（2026-10-14）

---

**来自 `reference/server/overview.md`，原标题**

### PRO5000 用户盘编号对齐（2026-10-18）

---

**来自 `reference/server/overview.md`，原标题**

### 网络与流量规范（2026-10-18）

---

**来自 `reference/server/users/user.md`，原标题**

## 认证模型（2026-11-10）

---

**来自 `reference/server/users/user.md`，原标题**

## 资源池分配（2026-11-10）

---

**来自 `reference/server/users/user.md`，原句**

- 入口 `https://cluster.scinetics.ai/`，由 **Cloudflare Access** 完成人机校验（邮箱/SSO 策略）；后端不再有登录页、账号密码或会话 Cookie（`/login`、`/auth/*` 已于 2026-11-10 下线返回 404）。
