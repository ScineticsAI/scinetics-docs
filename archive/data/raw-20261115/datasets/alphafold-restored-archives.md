# AlphaFold 恢复原包

**位置异常（2026-10-30 06:13 UTC）**：H100本机对NAS2、NAS3、NAS4登记的恢复根均返回ENOENT，父目录及挂载可读。当前路径变化原因尚未确认，下文的存在性、对象数和字节数是历史观察，不代表此刻仍可读。依赖保护仍有效；本轮未对这些路径执行删除、移动或权限修改。

**存储保护（2026-10-30）**：依赖方lsz已声明本页登记路径为现有实验输入，禁止删除、移动或修改权限；重新封装为Parquet不解除此约束。

恢复已编码对象的原始归档。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 历史计划范围 178,933 包 / 4.561 TB，按固定对象/generation；不是完成量。 |
| 位置 | `/nas/nas2/jiaxianyan/RSI-BioMatrix-afdb-restore-encoded-v1/objects`；`/nas/nas3/jiaxianyan/RSI-BioMatrix-afdb-restore-encoded-v1/objects`；`/nas/nas4/jiaxianyan/RSI-BioMatrix-afdb-restore-encoded-v1/objects` |
| 状态 | PARTIAL / 路径存在。仅 manifest/receipt 成功确认的原始归档；排除 .part、临时文件。 三机存放同一来源的不同分片；来源报告零重合，不按三份副本计数。2026-10-23 当前物理对象核验：NAS2 40,378 tar / 1,272,693,367,296 B；NAS3 19,008 / 637,208,997,888 B；NAS4 46,430 / 1,274,184,879,104 B。合计105,816条均complete，manifest声明字节与实际长度一致；跨三机SHA声明重复组0，24个确定性文件内容哈希复核通过。旧heartbeat字节量与当前stat合计差265,842,480,640 B；控制面计划manifest路径权限不足，73,101 pending计划身份仍未对账。恢复视图是同一上游来源的恢复/编码状态，不与原始归档物理量相加。详见[当前对象盘点](../../../experiments/records/20261023-protein-source-discovery.md)。 |

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../../training-history/README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
