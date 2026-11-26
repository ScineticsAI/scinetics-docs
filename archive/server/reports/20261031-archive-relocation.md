# 原始数据归档迁回数据盘

**迁移完成（2026-10-31T04:24:36.349844+00:00）：78,423个文件已迁到nas6并逐文件通过完整SHA-256校验，nas8四个源目录已移除，释放源文件分配空间约377.53 GiB。** 原始数据归档应与 NAS2–7 上的盘点整理数据放在一起；nas8 家目录保留代码、文档和操作回执，不承担这四批公共原始数据的大型副本。

本次将以下目录从 `/nas/nas8/users/wzc/archives/` 迁到 `/nas/nas6/users/wzc/raw-organization-20261030/archives/`，与现有 `small/`、`large48h/` 位于同一数据目录体系：

- `raw-global-20261030-parallel`
- `raw-global-20261030-sharded`
- `raw-global-20261030-0724`
- `raw-migration-20261030`

范围为78,423个常规文件，逻辑大小405,203,510,119 B；源文件分配空间405,368,594,432 B（377.53 GiB，未计目录元数据）。没有合并来源版本，也没有删除唯一原始内容。nas1主副本与nas6副本位于不同节点；本次只迁移nas8的指定副本，不改保护数据。

## 校验与路径衔接

已对每个源文件与目标文件重新计算完整SHA-256，78,423/78,423一致，核对文件集合和源身份未变化；五个恢复入口均通过实际恢复测试，测试刻意令主副本不可用并确认从nas6读取，恢复文件哈希一致。随后仅移除清单中的nas8文件并清理空目录。历史batch回执、内容索引和校验哈希保持原样。

现有五个 `raw-delete-*/restore.py` 入口以及删除校验入口增加归档路径解析，历史回执中的旧副本路径通过[当前地址登记](/nas/nas6/users/wzc/raw-organization-20261030/archive-locations.json)定位到nas6。登记已在全量复制校验完成后启用；失效或缺失的新位置报错，不静默使用失效副本。恢复仍保留完整内容哈希验证和拒绝覆盖检查，不建立旧数据路径软链接。

完成回执见[迁移状态](/nas/nas8/users/wzc/audits/archive-relocation-20261031/status.json)，逐文件结果见[SHA-256清单](/nas/nas8/users/wzc/audits/archive-relocation-20261031/verified-files.jsonl)。本次操作记录位于 `/nas/nas8/users/wzc/audits/archive-relocation-20261031/`。

恢复测试见[实际回读结果](/nas/nas8/users/wzc/audits/archive-relocation-20261031/recovery-checks.json)，源文件移除见[精确操作清单](/nas/nas8/users/wzc/audits/archive-relocation-20261031/source-removal.jsonl)。源清理前检查H100四节点的可访问进程，未发现指定归档路径的运行消费者；这不是未登记的未来使用需求证明。本次确认的是归档搬迁字节一致性，不重新宣称全体原始数据科学验收。
