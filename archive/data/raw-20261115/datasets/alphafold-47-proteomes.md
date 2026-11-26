# AlphaFold 47 蛋白组

**当前状态（2026-11-03）：已退出保留范围，补充清理中。** 2026-11-02 的原始来源清理回执未覆盖本次发现的旧 L1 与 `raw-files` 工作目录；2026-11-03 已撤下当前 L1 目录中的残留索引，并按精确数据集路径清理跨 NAS 产物。[补充清理目录与回执](/nas/nas8/users/wzc/audits/l1-alphafold-retirement-20261103/catalog-withdrawal.json)记录当前进度；FoldComp 和其他 AlphaFold 来源均不在本次清理范围。下文规模与路径仅用于历史追溯，不代表当前可用数据。

本次排除了此前误归入同一运行分组的 `swissprot_cif_v4.tar` 及其 L1 产物；Swiss-Prot 和 FoldComp 保留。两个原包的硬链接别名经 inode、链接数、保护路径和消费者核对后，连同对应 pilot/raw 别名一起清理。

两组来源合计删除 29,336 个文件/链接名称、396.436 GiB 逻辑字节（硬链接按名称计数，不保证等于物理释放空间）；899 个处理输入已停用。[清理回执](/nas/nas8/users/wzc/audits/afdb-retirement-20261102/receipt.json)及[精确范围](/nas/nas8/users/wzc/audits/afdb-retirement-20261102/plan.json)保留。

预测蛋白结构。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 2026-10-19 来源登记：553,612 对 CIF+PDB；47 个 UP* 子目录。父目录 515 GiB 包含其他集合，不作为本条独立体量。 |
| 原件与工作视图 | NAS6 `foundation-v1/afdb-v4/raw` 47 件官方交付 tar，83,311,220,224 B → NAS5 `afdb-common` 已安装 CIF/PDB 1,107,224 件，375,722,683,058 B。 |
| 状态 | 47组文件清单及来源解析已闭合：1,107,224/1,107,224文件，CIF/PDB各553,612对；独立coverage/hash finalizer通过。第 02 层 `READY_VIEW`：47 件 tar 的全部 1,107,224 个成员经原件→已安装文件全量内容、路径与 G1 哈希核对，独立终审复核清单并另读 141 个成员。[终审回执](/nas/nas8/users/wzc/audits/d1-l2-afdb47-20261025/finalizer.json)。预测结构质量和跨来源全局身份仍未验收。详见[实验记录](../../../experiments/records/20261023-afdb-47proteomes.md)。不含另列Swiss-Prot CIF v4。 |

**历史后续计划（现已终止）**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../../training-history/README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
