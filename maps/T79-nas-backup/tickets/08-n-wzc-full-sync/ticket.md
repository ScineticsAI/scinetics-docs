---
id: T79-08
title: N 池 wzc 用户全量同步及每12小时盘点
type: task
status: running (since 2026-11-21T19:55:43Z)
blocked_by: []
jobs: [scinetics-n-wzc-full-sync.service@n01 PID3282834, scinetics-n-wzc-full-sync-inventory.timer@n01]
updated: 2026-11-21T20:01:46.438520+00:00
---

## 目标与边界

用户要求 N 池 `/nas/nas1..8/users/wzc` 及所有登记数据长期同步到 h01 新 NAS，由独立 driver 负责，每12小时盘点一次。仅 N 源；不删除/覆盖源，不碰其他用户、训练、现有备份队列或旧已发布目标。团队冻结资产备份在 `teams/scinetics/`；普通 wzc 用户资产到新 NAS `users/wzc/` 私有根（已建0700），不能把 HR/个人目录放进团队区。源正在写入时标 `rolling`，不能声称形成一致冻结快照；需要一致恢复点时等源 owner 冻结或 TOS。

## 已运行与避免重复

- T79-06 首批 shard01 已完成；T79-07 的 shard02–26 顺序队列在 n01 systemd 主 PID591867，于 18:39:07Z **25/25 COMPLETE**。不重传这26份。
- `scinetics-nas-n-backup.service` 已启用，按 DATA 确认的 [50个 L1/L2/L3 精确源](../../../../scratch/infra/nas-backup-queue-20261121/jobs.json)顺序复制；19:41:58Z 至少7/50 COMPLETE，第8项 `l2-008` 正在传。其 [每项状态](../../../../scratch/infra/nas-backup-queue-20261121/jobs/) 是权威入口；服务主 PID 以 systemd 为准，不因队列摘要更新慢就重启。
- [N 用户目录盘点](../../../../scratch/infra/nas-backup-queue-20261121/inventory.json) 已终态：nas2 776.6GiB、nas3 2639.1GiB、nas4 0.4GiB、nas7 946.0GiB；nas1 无用户目录，nas5/nas6 元数据访问超时，nas8 `du` 超时但目录可列。nas5/6 与 nas8 不可用项明确记缺口，不把缺项记为已备份。

## 独立 driver 工作

1. 先据实际完成状态和源盘点形成 N-only 精确队列，避免和 T79-07 已复制目标双写。优先启动可达卷下尚未同步的 wzc 用户目录；长期后台程序限速、单一 owner/锁、每包≤10GB，支持中断续传和重启去重；目的容量保留≥10TiB。对活写目录记录滚动备份范围与时点，不宣称一致快照。
2. 用现有用户 systemd 管理后台作业，并配置**每12小时**实际触发的只读盘点 timer/service：读取运行队列、源/目标占用、失败/缺项及下一批，写固定 JSON/Markdown 回执与下次触发；正常进度不唤醒模型，异常才唤原 driver。留真实 service/PID、timer 下一触发及首轮盘点原件。
3. 继续等待 STORAGE 打通 nas5/nas6、N→新 NAS 直连；没有可达入口时记录具体错误，其他可达卷继续。验收至少一笔新用户目录实际复制/读取回执和一个 12h timer 的真实安装/下次触发证据；未完总量列清。

## 当前用户授权

2026-11-21T19:45Z 用户直接要求“数据同步的工作使用后台程序持续工作，单独启动一个driver，每12个小时盘点同步情况，先全量同步wzc用户和所有登记的数据”，覆盖先前仅先做冻结源的顺序；仍保留 N-only 范围与现有训练资源。driver 只处理 T79 备份，不代管训练/资源分配。

## Log

2026-11-21T19:49:58.115565+00:00 独立 driver 01a1ffa7-6631-77e3-9a03-977f927a5f5a 接续用户授权；实查原 scinetics-nas-n-backup.service active/MainPID=2652104，逐项状态汇总 {'COMPLETE': 7, 'TRANSFERRING': 1}；不重启原服务。

独立执行 worker `/root/sync_worker`（实际派发 `gpt-6-astra` / `medium`），写入范围限本票实现与 `scratch/infra/t79-08-full-sync/`，原图和票由 driver 整合。[认领时原队列实查](../../../../scratch/infra/t79-08-full-sync/baseline.json)保存原服务与逐项状态。

## 执行回执

2026-11-21T19:58:26Z 实查：全量同步已后台运行，85 个顶层入口中 6 个完成本轮滚动复制，453,290,364 逻辑字节；尚未全备。driver 为 `01a1ffa7-6631-77e3-9a03-977f927a5f5a`，独立实现 worker `/root/sync_worker` 使用 `gpt-6-astra/medium`，其结果已由 driver 实读原件。

- 新服务 `scinetics-n-wzc-full-sync.service` active/enabled，主 PID **3282834**；原 T79-07 `scinetics-nas-n-backup.service` active，主 PID **2652104** 未变。原 50 项和 26 份合计 76 个源交原队列负责，本服务精确排除，不重传。
- 目标为 h01 `/root/nfsdata/users/wzc/rolling-n-pool-t79-08/`，用户私有根 0700。首笔 nas4 `triton-v23-24gpu` 4 文件/10 字节已复制并实际读取；其后含约453MB目录，共6入口完成。源保持原位，活写只称 `rolling`。
- 限速 8 MiB/s、Nice=19、idle I/O、CPUQuota=100%、MemoryMax=2G，单锁；每批或分段上限512MiB，保留目标至少10TiB且计入组装峰值。大文件临时段在 `/tmp/t79-08-private-segments/`，避免备份自身缓存。组装后中断恢复、跨轮次源size/mtime未变跳过均经真实NAS小样验证；NAS秒精度时间由私有源stat记录补足。
- `scinetics-n-wzc-full-sync-inventory.timer` active/enabled，UTC 00:00/12:00 触发，下一次 **2026-11-22 09:00 JST**。首次只读盘点于19:56:30Z开始、19:57:26Z完成，service Result=success。固定 [JSON盘点](../../../../scratch/infra/t79-08-full-sync/report.json) / [Markdown盘点](../../../../scratch/infra/t79-08-full-sync/report.md) 包含源/目标占用、原队列、缺项及下一批；普通进度不调用模型。
- 异常定向原 driver，首轮实际投递 **DEFERRED：driver working**，没有成功唤醒证据；后续盘点对未送达异常重试。不把配置完成称为成功唤醒。

[总验收原件](../../../../scratch/infra/t79-08-full-sync/acceptance.json)；[实时队列进度](../../../../scratch/infra/t79-08-full-sync/progress.json)；[首笔远端读取](../../../../scratch/infra/t79-08-full-sync/first-private-read.json)；[恢复测试](../../../../scratch/infra/t79-08-full-sync/large-check/result.json)；[操作与恢复入口](OPERATIONS.md)。

## 剩余与阻塞

nas5/nas6 `discover` 各15秒超时，nas1无用户目录；首盘nas3/nas8 `du` 30秒超时，不能据局部计划推全量。当前剩余总字节未知，未完成入口及原50项剩余以固定盘点和逐项状态为准。可达卷持续同步，不等阻塞卷。

已向 RESOURCE 登记 bus **4619** 阻塞。定向投递真实结果为 **REJECTED：delivery disabled by recipient user; no input sent**，故只确认持久登记，未声称RESOURCE已接单；不改接收方开关、不经PROJECT转发。[交接原件](../../../../scratch/infra/t79-08-full-sync/resource-handoff.json)。下一检查由12h timer触发；STORAGE确认恢复后由driver解除 held-volumes.json 中对应卷的等待标记，再由队列下一轮重发现，异常通知成功触达仍待实际证据。

### 2026-11-21T20:01:46.438520+00:00 RESOURCE 有界复核与停止重探

已实读 [跨节点原件](../../../../scratch/infra/t79-08-full-sync/nas56-pool-probe.json)：n01/n02/n04 对 nas5/nas6 的 stat 均6秒 timeout124；n03 SSH kex exit255，不解释为该节点卷探测结果。按用户要求保留缺项，写 [等待STORAGE清单](../../../../scratch/infra/t79-08-full-sync/held-volumes.json)。两卷不再自动 discover/df/du，不因已知等待重复唤醒；12h盘点继续展示缺项。STORAGE确认链路恢复后由driver明确解除对应标记再接续。

无源I/O的 [停止重探检查](../../../../scratch/infra/t79-08-full-sync/hold-check.json) 通过，当前队列不含两卷。正在运行的父服务每次discover均启动新脚本，故子入口的等待检查立即生效；timer下次启动读取新实现，无须重启服务。实查新同步PID3282834、原07 PID2652104均active，12h timer active且下次00:00Z，全部保持。

### 2026-11-22T00:01:24.650936+00:00 首次定时异常唤醒已消费

00:00Z timer 实际盘点并成功唤醒原 driver；先经 herdr pane current 核对UUID一致再读取原件。告警为 nas1不存在及nas3/7/8容量du超时，目录级复制失败0项。此盘点已有8个目录完成本轮滚动复制，35,251,322,527逻辑字节；当前约209.47GB目录传输于00:00:24Z更新至138批，不能把顶层progress时间未变判断为停滞。原50项完成32项。两服务active且PID3282834/2652104保持，无重启；nas5/6按等待清单跳过探测。timer运行期间回执的下一触发为空，运行结束后实查为2026-11-22T12:00:00Z（21:00 JST）。[告警处理原件](../../../../scratch/infra/t79-08-full-sync/alert-handling-20261122T0000.json)。保留容量缺项，正常复制继续，不为已知盘点超时循环重探或升级PROJECT。

### 2026-11-22T12:01:42.921942+00:00 12:00Z异常处理

已核身份并消费盘点：新增目标目录du 30秒超时，不作为目标不可达的证据；当前datasets传输12:00:44Z更新至232/1131批，比11:30Z的209批继续推进。l1-source-repair目录05:54:37Z因SSH连接超时停在633/642批，断点保留但尚未恢复，不计完成。当前不启动并发第二写入者，不重启两项现有服务（PID3282834/2652104均active）。登记资产49/50完成；nas5/6继续等待STORAGE且不探测。下一timer为2026-11-23 09:00 JST。失败目录续传仍是待办；[本次处理原件](../../../../scratch/infra/t79-08-full-sync/alert-handling-20261122T1200.json)。

### 2026-11-22T13:33:33.681414+00:00 主数据入口请求已接受

原driver经实际UUID核对，已通过agent_delivery正式ACK请求 T79-H01-DATASET-PRIMARY-20261122（accepted非完成）。原50项已全部COMPLETE，现有服务继续；主入口覆盖/访问验收由同图 [09原票](../09-h01-primary-entry/ticket.md) 接续，活训练路径与原writer保持。
