---
id: T79-06
title: N 池冻结小文件资产经 SSH 打包流式复制到 h01 新 NAS
type: task
status: resolved
blocked_by: []
updated: 2026-11-21T17:28:00+00:00
jobs: [t79-nas3-shard01-stream-r1@n01 PID44439 COMPLETE]
---

## 范围

用户要求恢复到 h01 新 NAS 的数据同步，并允许小文件先打包、传输、解包，单包约 10GB。首批取本人已发布的 `1121-scinetics-t55-r5-shard01-full-raw-sa-v1`：N `/nas/nas3/users/wzc/datasets/` 下约 2.9G、约 9,124 个文件。源只读；目标为 h01 `/root/nfsdata/teams/scinetics/datasets/n-pool/` 下同名目录。其余 N 批次须再绑定冻结源，不以此票扫描或复制其他用户资产。

## 执行

N→NAS 直连 2049 于 2026-11-21T17:22Z 仍超时；h01 新 NAS 已挂载、可写、约 50T 可用。原 N→H SSH 路径可用。`transfer.py` 在 n01 的用户 systemd `t79-nas3-shard01-stream-r1.service` 后台运行（主 PID 44439、`RuntimeMaxSec=7200`、`MemoryMax=2G`、低优先级）。它直接 `tar | zstd -1 | ssh h01 | zstd -d | tar`，不落本地打包件，故无需删除打包件；完整解包到唯一 `.incoming` 后读到 `manifest.json` 才原子发布。失败保留 `.incoming` 供恢复判断，源不动。首包小于 10GB；大目录需要分包，不把本脚本用于超过 10GB 的源。

进度与退出码：[status.json](status.json)；标准错误：[tar](tar.stderr)、[zstd](zstd.stderr)、[ssh](ssh.stderr)。

## Answer

17:27:34Z 完成并发布，tar/zstd/ssh 均 exit0，压缩流传输 509,525,986 字节，墙时约48秒。源、h01 目标均为 **9,124 文件、3,033,176,549 逻辑字节**；目标 `manifest.json` 可读，唯一暂存目录已消失，systemd unit `inactive/Result=success/MainPID=0`。源未删。新 NAS 上的 `n-pool` 完整目标路径见 [status.json](status.json)。本票只完成首批，N→NAS 直连问题仍在 T79-05；RESOURCE 已向 DATA/PROT 请求下一批冻结源精确清单，未确认前不扫复制其他候选。
