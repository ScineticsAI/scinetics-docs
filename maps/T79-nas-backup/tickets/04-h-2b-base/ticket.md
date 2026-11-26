---
id: T79-04
title: H 池 T28 2B 冻结基座包备份
type: task
status: resolved
blocked_by: []
updated: 2026-11-21T06:53:25.920943+00:00
---

## Scope

只读源 `/mnt/h100t-30t/users/wzc/models/t28-20261114-v3/2b-native-base`。目标新 NAS `teams/scinetics/models/base/t28-20261114-v3-2b-native-base`。源版本目录最近修改时间为 2026-11-15；目标独立暂存后发布。

## Answer

9 文件、4,571,189,558 逻辑字节已从旧 H 共享盘复制到新 NAS。rsync exit 0，15.21 秒，模型索引可读、文件大小一致；源保留。目标当前仅管理员可访问，消费者未切换。[机器回执](backup-result.json)。
