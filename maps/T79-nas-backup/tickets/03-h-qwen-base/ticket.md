---
id: T79-03
title: H 池冻结 Qwen3.5-9B 基座包备份
type: task
status: resolved
blocked_by: []
updated: 2026-11-20T15:22:19.221139+00:00
---

## Scope

H `/mnt/h100t-30t/users/wzc/models/qwen3.5-9b-c2022362` 到新 NAS `teams/scinetics/models/base/qwen3.5-9b-c2022362`。四路按文件分配，源只读，目标暂存后发布。

## Answer

冻结 Qwen3.5-9B 基座包 17 文件、19,329,399,296 逻辑字节已四路备份。rsync 全部 exit 0，70 秒，目标清单可读，源保留。当前目标仍为管理员入口，消费者尚未切换。[机器回执](backup-result.json)。
