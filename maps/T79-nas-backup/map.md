---
id: T79
title: 新 NAS 的 Scinetics 资产备份
status: paused (human, 2026-11-23: overnight quota protection; only essential formal training continues)
outcome:
updated: 2026-11-21T19:59:23.584787+00:00
---

## Destination

用户2026-11-22追加授权：沿原T79将h01新NAS作为未来训练数据主发布/消费入口；先做资产覆盖与实际消费访问验收，活训练冻结路径不热切换。见 [主入口接续](tickets/09-h01-primary-entry/ticket.md)。

按已确认的资产范围，逐批将冻结发布物复制到新 NAS 并留下可读取备份入口。旧源保留。N 池迁移依赖直连路由和导出许可，见 [T77-02](../T77-nas-migration-throughput/tickets/02-n-pool-path/report.md)。

## Contract

每批由原 owner 确认源版本。复制到唯一暂存目录，完成后发布目标路径，记录源、目标、字节、文件数、实际耗时、失败和读取入口。持续写入作业按现有方案等待 TOS。只处理本人和 Scinetics 授权资产。

## Decisions so far

- [T79-01](tickets/01-h-frozen-l4/ticket.md)：冻结 10B L4 已在新 NAS 形成备份，93 个源文件、42,751,864,928 逻辑字节，四路 87.96 秒。
- [T79-02](tickets/02-h-frozen-model/ticket.md)：SaProt-650M 基座模型已备份，权重文件 2,608,650,256 字节，14.52 秒。

- [T79-03](tickets/03-h-qwen-base/ticket.md)：冻结 Qwen3.5-9B 基座包 17 文件、19,329,399,296 字节，四路 69.93 秒。

- [T79-04](tickets/04-h-2b-base/ticket.md)：T28 2B 冻结基座包已备份，4,571,189,558 字节，15.21 秒。
- [T79-06](tickets/06-n-stream-first/ticket.md)：N nas3 r5 shard01 原结构资产已通过小于10GB的 tar.zst 单流备份到 h01 新 NAS；9,124 文件／3,033,176,549 逻辑字节两端一致，约48秒。
- [T79-12](tickets/12-dataset-inventory/ticket.md)：全集群数据盘点已完成并对齐旧登记与 M96 盘点；迁移清单 1177 行、建议迁移 15.4 TB，新 NAS 预览目录已建，1123 SFT 训练读 H 池。

## Fog

- [T79-09](tickets/09-h01-primary-entry/ticket.md)：h01–h08已交付只读raw候选主入口、wzc reader8/8通过及版本化映射；DATA正式发布清单/sidecar、TRAIN容器loader验收待交接，未切换活训练或默认配置。

- [T79-07](tickets/07-n-next-source/ticket.md)：N-only shard02–26 已25/25完成；DATA确认的50个L1/L2/L3精确源已全部COMPLETE，逐项状态在原队列，不重启/重传旧批。
- [T79-08](tickets/08-n-wzc-full-sync/ticket.md)：独立私有滚动同步已运行，首6/85入口约453MB；12h盘点timer已安装并完成首轮。原07 PID保持，nas5/6跨节点超时已确认并停止自动重探，待STORAGE恢复，00:00Z定时异常唤醒已由原driver实际消费，复制继续。

[T79-05](tickets/05-n-link/ticket.md) 记录 N 池直连 NAS 的存储端许可与网络路径未就绪。现有 SSH 别名经公网 `221.237.209.240:1604`，N 内网到 H 内网 `172.16.0.4:22` 无应答。大批量 N 迁移须先打通直连或高带宽内网中继，再按本轮 H 备份流程逐批复制。目标普通用户入口及权限仍待落实。

## Freeze

用户 bus4453/4454 暂停备份与迁移计算及新派发；本轮用户明确要求恢复 h01 新 NAS 同步，仅解除 T79 有界复制，不解除其他计算冻结。既有四批备份原位保留。
本轮后续范围按用户最新指令仅从 N 池 `/nas/nasN/users/wzc` 读取；H 池历史四批不续扫。个人资产归新 NAS `users/wzc/` 私有区，团队已确认发布物归 `teams/scinetics/`。

## 续传结论

[T79-06](tickets/06-n-stream-first/ticket.md) 已将 N nas3 的 r5 shard01 原结构小文件包 9,124 文件／3,033,176,549 字节复制到 h01 新 NAS，tar.zst 流 509,525,986 字节、约48秒，源目标逻辑字节和文件数一致。N 直连仍不可用，下一批由原 DATA/PROT owner 绑定冻结版本后续做。

## Log

2026-11-21T19:49:58.115565+00:00 独立 driver 01a1ffa7-6631-77e3-9a03-977f927a5f5a 接续用户授权；实查原 scinetics-nas-n-backup.service active/MainPID=2652104，逐项状态汇总 {'COMPLETE': 7, 'TRANSFERRING': 1}；不重启原服务。
