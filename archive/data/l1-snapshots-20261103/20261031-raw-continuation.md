# 全盘核对后的raw补充整理

2026-10-31 04:18 UTC，依据[全盘核对](20261031-full-storage.md)接入已确认的漏项。ZINC20-3D已开始实际压缩，原有半小时检查与失败重启调度继续运行，截止时间保持2026-11-01 15:48:43 UTC。

| 范围 | 文件数 | 原始逻辑大小 | 本轮状态与处理 |
|---|---:|---:|---|
| NAS3 ZINC20-3D | 2,982 | 1,440,703,160,394 B（1.310 TiB） | node-7，32进程；SDF逐文件ZSTD无损归档，NAS3/NAS4各一份。 |
| NAS1 raw-ext已压缩包与Parquet | 2,928 | 62,537,350,866 B（58.242 GiB） | 已在node-3运行，已核验保留1,912个文件；保留原文件为正本，检查SHA及对应格式的完整性。 |
| raw-ext分段文件与零散元数据 | 52 | 见延期清单 | 暂留原位，待分段格式确认与小文件合并；HOLDOUT标签保留。 |
| NAS4 PubChem recovery | 284 | 27,242,460,381 B | 全部存在硬链接，保留，未加入删除队列。 |

后续观察已有218个ZINC文件归档通过（原始102,345,071,650 B，单份产物15,287,317,025 B），本轮尚未观察到新增删除完成回执。首批32个ZINC文件已完整校验：原始15,111,997,857 B，单份ZSTD为2,207,664,013 B；两份合计4,415,328,026 B。这是首批观察，不能作为全量最终压缩率或已删除量。大文件删除跟随器继续运行，仅在两份产物完整解压校验、原件身份和SHA重新验证、保护规则复核全部通过后逐文件删除。恢复使用原有`restore_zstd.py`及每文件回执，保留原路径与元数据。

本轮没有把全部候选目录视为可删除raw。lsz目录及保护依赖不动；用途未明的实验、评测、模型资源继续保留。Pro5000权限缺口仍存在。本次补充接入不表示全局raw全部整理完成。

冻结输入与运行证据：

- [ZINC输入清单](/nas/nas8/users/wzc/audits/raw-48h-20261030/zinc-node-7-20261031-queue.jsonl)、[处理配置](/nas/nas8/users/wzc/audits/raw-48h-20261030/zinc-node-7-20261031-config.json)、[运行状态](/nas/nas8/users/wzc/audits/raw-48h-20261030/archive/zinc-node-7-20261031/status.json)。运行编号`raw48-zinc-node-7-20261031-1793420272`。
- [raw-ext审计清单](/nas/nas8/users/wzc/audits/raw-48h-20261030/rawext-node-3-20261031-queue.jsonl)、[延期52项](/nas/nas8/users/wzc/audits/raw-48h-20261030/rawext-node-3-20261031-deferred.json)。
- [固定截止时间与队列](/nas/nas8/users/wzc/audits/raw-48h-20261030/schedule.json)、[半小时监督回执](/nas/nas8/users/wzc/audits/raw-48h-20261030/watchdog-state.json)、[删除跟随状态](/nas/nas8/users/wzc/audits/raw-48h-20261030/large-delete-status.json)。
