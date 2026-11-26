---
id: T79-07
title: N 池不可变资产长期续传与备份队列
type: task
status: running (since 2026-11-21T17:37:46Z)
blocked_by: []
updated: 2026-11-21T18:22:00+00:00
jobs: [t79-r5-shards02-26-stream-r1@n01 PID591867, scinetics-nas-n-backup.service@n01 PID2652104, t79-n-wzc-inventory-r2@n01 PID2330550]
---

首批 T79-06 已完成。RESOURCE 于 bus#4534 向 DATA/PROT 原 owner 请求下一批冻结 N 源精确目录与版本，须排除 `.partial`、在途和其他用户资产；收到后再按每包≤10GB流式复制、独立暂存、成功后发布。N→NAS 直连 2049 仍超时，当前用既有 N→H SSH 单流。尚无第二批 run/PID；不把请求视为启动。

DATA bus#4537 已确认 shard02–26 的逐项不可变 N 源清单 [t55-frozen-backup-sources.json](../../../../scratch/desk/stop-20261122/t55-frozen-backup-sources.json)；下一包 shard02 payload 5,872,134,782 字节，低于10GB。最新用户指定本轮只核 RESOURCE-4520 且“不启动作业”，因此未启动第二批；后续按源清单续做，不复制清单外链或 partial。

2026-11-21T17:37:46Z 用户新授权 N-only 长期备份后，原单流队列 [queue.py](queue.py) 由用户 systemd `t79-r5-shards02-26-stream-r1.service` 后台启动，按 DATA 清单顺序复制 shard02–26（每份≤10GB）到 h01 新 NAS；18:00:49Z 实查 **10/25 完成、正在第12份**，主 PID 591867。第一批 shard01 已在 T79-06 完成，不重传。它不触 H 源、不碰其他用户目录。

长期后续队列 [backup_queue.py](../../backup_queue.py) 是独立用户服务 `scinetics-nas-n-backup.service`，只接 `jobs.json` 中明确授权、原 owner 确认不可变的 N `/users/wzc/` 精确目录，按≤9.5GB／10万文件原始包 `tar.zst` 打包、`rsync --append-verify` 续传到唯一暂存、解包后删临时包，计数与逻辑字节一致后原子发布。单 worker `flock` 防双写，失败只记 `WAITING_ERROR`，不唤醒模型。30个小文件的临时队列实测首传、发布后状态落盘前重启恢复及同目标冲突拒绝见 [test-restart-result.json](../../../../scratch/infra/nas-backup-queue-20261121/test-restart-result.json)；本地策略 3/3 PASS。生产状态以 [queue-status.json](../../../../scratch/infra/nas-backup-queue-20261121/queue-status.json) 为准。

RESOURCE 已向 DATA/STORAGE bus#4542 请求 L1/L2/L3 及其他 wzc 目录的不可变精确根、活写排除与 nas5/nas6 入口诊断。已知 N nas3 L1 `l1-v3-general` 约20G、L3 `training-items-v1` 约35G，但须原 owner 确认后纳入长期队列；L2 登记表当前未给物理发布路径，不能虚构。N nas1 无 `/users/wzc`，nas5/nas6 在 n01 上 stat >6s，nas2/3/4/7/8 可列目录。当前 T55 队列持续运行，后续源缺项仅影响下一阶段。

DATA bus#4550 已交 [N-only 精确清单](../../../../scratch/desk/stop-20261122/n-only-layer-sources-final.json)：L1 14登记版本＋3支撑目录、L2 nas3 实体18版本＋12辅助版本、L3 2发布包＋1仅登记证据，共 **50 个互斥精确目录**。生产 [jobs.json](../../../../scratch/infra/nas-backup-queue-20261121/jobs.json) 已按 L1/L2/L3 轮流入队；持久服务当前 **等待现有 T55 队列终态** 后自动开始，避免同时冲击 n01→h01 链路。L2 外部 nas5/nas6 链接不跟随，源证据缺项未称全备。每包≤9.5GB，NAS 剩余量硬留10TiB，源不删。私人 wzc 资产另用新 NAS `users/wzc` 私有根；已创建0700目录但尚无未经确认的个人作业。

N `/users/wzc` 各卷只读容量盘点在 `t79-n-wzc-inventory-r2@n01`，启动 PID2330550；[inventory.json](../../../../scratch/infra/nas-backup-queue-20261121/inventory.json) 到终态再据实纳入个人区。nas5/nas6 入口待 STORAGE 诊断，不用延迟 N 已确认的50项。18:20:48Z T55 顺序队列 14/25 已完成、正在16；长期队列持久服务 active，按同池顺序门等待前队列终态。实时 PID 以 systemd/queue-status 为准。
