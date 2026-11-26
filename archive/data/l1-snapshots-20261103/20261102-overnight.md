# L1 夜间整理

> **已被替代的时点记录。** 当前 L1 状态见[转换推进与验收](../data-lake-20261115/01-source-records/snapshots/20261103-conversion-progress.md)；本页结论只代表下文观察时间。

状态：10 小时窗口已结束。回执核对：2026-11-02 12:13:25 UTC。

窗口：**2026-11-02 02:13:00 UTC 至 2026-11-02 12:13:00 UTC**。用户已授权将 raw 整理为记录级 L1，并在验收通过后删除对应原件和文件级归档。lsz/protbench 保护规则继续适用。

累计覆盖台账 **58,640 条**；**49,634 条**进入处理队列，**9,006 条**在入队时需格式适配、缺失或输入状态复核。条目不是数据集数量；未宣布全量来源整理完成。

累计通过发布检查的记录单元 **8,369,320 个**，记录 **6,870,279,870 条**。两轮累计删除回执确认 **66,310 个文件、2742.509 GiB**；这是删除文件的逻辑字节数，不保证等于 NAS 实际回收空间。

当前有心跳的整理任务分配 **0 个逻辑 CPU**，在途 **0 个输入**。资源来自 H100 四节点；已占用核心、系统余量和旧任务协作锁会限制新增分配，释放后由弹性调度补充。Pro5000 是独立存储域，未跨池复制数据。

本轮续处理范围见 [续跑清单](/nas/nas8/users/wzc/audits/l1-overnight-20261102/continuation.json)。状态表包含继承的已完成项；累计数不能作为本轮新增量。

| 输入状态 | 条目数 |
|---|---:|
| VERIFIED_DELETED | 27,916 |
| VERIFIED_RETAINED | 12,335 |
| PARTIAL | 5,607 |
| HELD | 3,775 |
| RUNNING | 1 |

`VERIFIED_RETAINED` 表示转换通过但原件保留（权限、保护、使用中或删除条件未满足）；`PARTIAL` 表示混合归档仍有成员未转换；`HELD` 的失败原因保留在逐项回执。运行结束时遗留 RUNNING 不能视作完成，需结合监督器退出状态复核。

## 格式和验收

JSONL/FASTA/SDF 继续复核已有记录级 L1；新增原生 Parquet/Arrow、CSV/TSV、PubMed XML、UniProt DAT、SMILES、MSP 和 PDB/mmCIF 适配。ZIP/TAR 与小文件 Parquet 归档按成员处理，任何成员未闭合都不删除整个归档。HDF5/H5AD、数据库、复杂嵌套包等未被可靠适配的对象保留。

原生表格保留原字段类型；CSV/TSV 暂保留字段的字符串表示，不擅自推断科学单位。其他模态采用公共身份字段加类型化 payload。文本来源保留逐记录恢复字节，源包装信息在 manifest 中；这不是另存一份 raw-files。

删除前全量回读记录与索引，核对原内容和结构化字段、文件哈希、保护路径/硬链接及可读进程的打开文件清单。新输出校验通过并持久化后才发布。原始压缩包的字节级重建与内容保真区分：gzip 头、ZIP/TAR 包装不作为科学记录保留；成员数据与来源元信息保留。

## 工程入口与回执

- 统一记录单元目录：`/nas/nas8/users/wzc/datasets/_catalog/l1-20261101`；只收录 verification=PASS 且有记录索引的单元。
- 读取接口：`/nas/nas8/users/wzc/code/scinetics-data/ops/l1_overnight/reader.py` 的 `read_record(dataset, record_id)`，兼容首批 L1 和本轮模态 schema。
- [逐项范围清单](/nas/nas8/users/wzc/audits/l1-overnight-20261102/inventory.csv)、[实时汇总](/nas/nas8/users/wzc/audits/l1-overnight-20261102/summary.json)、[发布与删除汇总](/nas/nas8/users/wzc/audits/l1-overnight-20261102/release.json)。
- [输入状态](/nas/nas8/users/wzc/audits/l1-overnight-20261102/items)、[删除回执](/nas/nas8/users/wzc/audits/l1-overnight-20261102/deletions)、[弹性资源调度](/nas/nas8/users/wzc/audits/l1-overnight-20261102/elastic.json)。
- [授权与保护边界](/nas/nas8/users/wzc/audits/l1-overnight-20261102/authorization.json)、[代码快照](/nas/nas8/users/wzc/audits/l1-overnight-20261102/code-manifest.json)。

已执行 6 项迁移/删除门槛测试，并完成真实原生表格、TSV、SDF、AqSolDB 归档和历史 L1 复核试跑。科学格式适配通过不等于完成下游单位标准化、实体去重或训练准入。

[返回 L1 方案](../../../data_lake/01-source-records/l1.md)。
