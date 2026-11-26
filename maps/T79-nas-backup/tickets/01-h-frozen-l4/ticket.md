---
id: T79-01
title: H 池已冻结的 10B L4 能否备份到新 NAS？
type: task
status: resolved
blocked_by: []
updated: 2026-11-20T15:17:59.455489+00:00
---

## Scope

源 H 共享盘 `/mnt/h100t-30t/datasets/scinetics-tokens/l4-stage1-10b-p2`。目标新 NAS `teams/scinetics/datasets/l4/l4-stage1-10b-p2`。并发四路，源目录只读，目标暂存和发布各唯一；记录 rsync 退出码、传输量与元数据读取。旧源保留。

## Answer

H 冻结 10B L4 发布包已复制到新 NAS 暂存并发布。源 `/mnt/h100t-30t/datasets/scinetics-tokens/l4-stage1-10b-p2`，目标 `/root/nfsdata/teams/scinetics/datasets/l4/l4-stage1-10b-p2`。耗时 88.0 秒，rsync 退出码 0，发布清单可读。源目录保留。目标目前 root 管理员可访问，消费者路径切换仍待权限和读取验收。 [机器回执](backup-result.json)。
