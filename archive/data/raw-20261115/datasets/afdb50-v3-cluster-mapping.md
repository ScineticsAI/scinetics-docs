# AFDB50 作者 v3 聚类映射

**存储保护（2026-10-30）**：依赖方lsz已声明本页登记路径为现有实验输入，禁止删除、移动或修改权限；重新封装为Parquet不解除此约束。

辅助聚类元数据。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 3 张表；2,987,295,680 B (约 2.99 GB)。 |
| 原始位置 | `/nas/nas3/jiaxianyan/RSI-BioMatrix-dedup-v1/afdb-cluster-reuse-v1/raw/` 下 `2-repId_isDark_nMem_repLen_avgLen_repPlddt_avgPlddt_LCAtaxId.tsv.gz`、`5-allmembers-repId-entryId-cluFlag-taxId.tsv.gz`、`7-AFDB50-repId_memId.tsv.gz`；同目录后续Parquet不在原件范围。 |
| 发布方 | [Steinegger Lab AFDB cluster发布目录](https://afdb-cluster.steineggerlab.workers.dev/)的v3同名三表；聚类映射是作者公开加工品，不是我们生成。 |
| G0 状态 | 当前三文件大小分别40,980,878、1,678,027,433、1,268,287,369 B，合计与登记的2,987,295,680 B相符。2026-10-24独立重算SHA-256分别为`e740aaa36c875bea5d31a0651636a0788a6d4ecdda07dfcc9411ed0059caad46`、`60dbaf19205e1a372a1852c5453ab5ba23e0413c3d4bc54257e5bcd9d9cf6e0e`、`517e01813b996e50afe94d126fc5f97b324fda71ad0ae324da4a9c96026c993a`，全部与[历史下载回执](/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/cpt-dedup-v1/afdb-cluster-reuse-v1/download-complete.json)一致；回执另记录三表gzip CRC与行数通过。发布方未给可核的SHA/MD5，故只验收**当前本地内容＝已登记接收内容及官网同名/大小**，不宣称发布方哈希匹配。 |
| G1 原生表 | [独立全量回源回执](/nas/nas8/users/wzc/audits/afdb50-20261024/receipt.json) PASS：三份gzip均读至EOF并验CRC/ISIZE；2表2,302,908行/8列、5表214,684,311行/4列、7表214,684,311行/3列，逐行列宽异常和空行均0，解压字节数与历史接收回执一致。此G1只验原生行/列形式，不证明聚类键语义、v3标签与本地v4结构版本一致或实体同一。 |

**下一步**：核三表聚类键的重复/冲突及v3标签与本地v4结构关系，再与本地加工Parquet逐项对账；划分与污染隔离由具体[数据版本](../../training-history/README.md)决定。上表的位置指发布原件，不把同根下加工索引重复计为来源。
