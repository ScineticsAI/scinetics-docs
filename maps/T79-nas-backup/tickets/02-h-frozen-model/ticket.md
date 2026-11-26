---
id: T79-02
title: H 池已冻结 SaProt-650M 模型包备份
type: task
status: resolved
blocked_by: []
updated: 2026-11-20T15:17:59.455489+00:00
---

## Scope

源 H 共享盘 `/mnt/h100t-30t/users/wzc/models/saprot-650m-af2-d9b9ad0`。目标新 NAS `teams/scinetics/models/base/saprot-650m-af2-d9b9ad0`。独立暂存与发布，旧源保留。

## Answer

H SaProt-650M 基座包已复制到新 NAS 暂存并发布。源 `/mnt/h100t-30t/users/wzc/models/saprot-650m-af2-d9b9ad0`，目标 `/root/nfsdata/teams/scinetics/models/base/saprot-650m-af2-d9b9ad0`。耗时 14.5 秒，rsync 退出码 0，发布清单可读。源目录保留。目标目前 root 管理员可访问，消费者路径切换仍待权限和读取验收。 [机器回执](backup-result.json)。
