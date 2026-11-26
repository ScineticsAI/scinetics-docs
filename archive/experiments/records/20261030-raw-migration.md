# 全局原始数据无损迁移与删除门槛

状态：第一批完整来源的整理、全量字节恢复和另一挂载设备副本核验已通过，仍为`CONTENT_VERIFIED_HOLD_CONSUMER`；**尚未删除原始数据**。用户于2026-10-30明确要求整理后只保留整理好的数据、保证无损，同时排除lsz/protbench依赖。此授权不解除此前“不删除、不移动、不chmod”保护项。

## 目标与本轮协议

本轮从小文件抽样转为完整目录清单：bioRxiv旧API页目录、20261025增量页目录，以及MoleculeNet 15个原始文件。全量枚举普通文件，无抽样；冻结stat身份和SHA，拒绝软链、不明硬链接、受保护路径和单文件超过32 MiB的对象。其他大型来源先留在全局台账，不能把本轮结果外推为全部原件已迁移。

使用既有Parquet文件封装方案，4进程、16 MiB目标分片、1 MiB目标row group、ZSTD level 3。构建后全量恢复字节与原件逐项比较，再重新枚举目录确认没有遗漏/新增；在另一挂载设备保存整理后副本并再次全量验证。每一步失败则停止，保留原件；两轮副本的字节和索引完整性不代表生产消费者已经切换。

**删除门槛**：保护规则未命中、整源范围闭合、内容字节可完整恢复、新正本及恢复副本验收、现有消费者读取切换并通过验证，才可形成READY_REMOVE_ORIGINAL。当前明确MoleculeNet的既有构造器读取原CSV/CSV.gz路径；bioRxiv的跨节点消费者尚未核清，因此本轮处理器不启用删除。不是要求用户重复授权，而是尚未满足用户“保证数据没有损失”及保持运行依赖的技术条件。

保护清单见[protbench依赖](../../../server/storage/protected-data.md)；范围、责任和状态见[全局数据台账](../../data/l1-snapshots-20261103/20261030-data-inventory.md)。源文件字节、完整目录覆盖和新副本完整性分别核验；原始目录权限、链接语义和所有生产客户端兼容性尚未承诺迁移。

输出：`/nas/nas1/shared/wzc-raw-migration-20261030/`；整理副本：`/nas/nas8/users/wzc/archives/raw-migration-20261030/organized-v1/`。只占用CPU，使用cluster-resource-executor重新探测和托管；无GPU、无其他用户进程终止、无原目录写入。

## 运行证据与结果

2026-10-30 06:12 UTC，cluster-resource-executor任务`raw-full-20261030-01`在node-3完成，4个CPU、无GPU，exit_code=0。任务[配置](/nas/nas1/shared/wzc-raw-migration-20261030/task.json)、[资源探测](/nas/nas1/shared/wzc-raw-migration-20261030/resource-snapshot.json)、[计划](/nas/nas1/shared/wzc-raw-migration-20261030/resource-plan.json)与[迁移回执](/nas/nas1/shared/wzc-raw-migration-20261030/migration-status.json)保留精确范围。耗时与目录大小不能推广到TB级来源。

| 来源目录 | 完整文件数 | 输入逻辑字节 |
|---|---:|---:|
| bioRxiv旧页 | 308 | 18,171,069 |
| bioRxiv增量页 | 15,787 | 1,063,378,493 |
| MoleculeNet | 15 | 59,424,563 |
| 合计 | 16,110 | 1,140,974,125 |

整理目录包含71个内容Parquet分片，含必要元数据和回执共370,977,606 B（353.79 MiB），相对原始逻辑大小减少67.49%。NAS1主产物与NAS8整理副本均16,110/16,110路径逐字节一致；重新枚举源目录与冻结清单完全一致，source stat身份未变。第二副本位于不同挂载设备，只说明已实际验证这份副本，未冒充完整灾难恢复架构验收。当前原始数据和两份整理产物都保留，因此没有释放空间。

[主产物验证](/nas/nas1/shared/wzc-raw-migration-20261030/organized-v1/verification.json)、[副本验证](/nas/nas8/users/wzc/archives/raw-migration-20261030/organized-v1/verification.json)、[完整输入清单](/nas/nas1/shared/wzc-raw-migration-20261030/input-full.jsonl)、[源码快照](/nas/nas1/shared/wzc-raw-migration-20261030/code-v1/raw_file_migration_run.py)可复核。路径保护器另通过3项测试，覆盖后代/祖先、路径边界、软链别名、通配子树与不明硬链接拒绝。

## 阻塞与异常

1. MoleculeNet现有构造器`/nas/nas8/users/wzc/audits/d1-topology-moleculenet-20261025/build.py`仍在原路径打开CSV/CSV.gz表头；bioRxiv原生构建/审计器和SQLite locator也保留旧绝对路径。该事实来自代码与文档检查，不等于已经观测到这些程序此刻在执行。尚未验收新的消费者入口，因此原件删除状态保持HOLD_CONSUMER。
2. **保护路径缺失异常**：06:13 UTC本机H100挂载可读，但`/nas/nas{2,3,4}/jiaxianyan/RSI-BioMatrix-afdb-restore-encoded-v1/`三处根均返回ENOENT；父目录中仍可见`RSI-BioMatrix-afdb-raw-v1`。本轮未删除/移动/改权限这些对象，不能据缺失断言它们被删除或推断执行者。已向用户询问是否由其他任务迁移，待与lsz核实。[只读核验回执](/nas/nas8/users/wzc/audits/global-data-inventory-20261030/protected-missing.json)。

在保护异常与消费者切换未解决前，不启动任何全局删除。后续按整源清单推进，不能把本轮2个来源、3个目录的完成量说成全局迁移完成。
