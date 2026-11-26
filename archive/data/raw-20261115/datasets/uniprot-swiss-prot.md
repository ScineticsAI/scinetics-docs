# UniProt Swiss-Prot

reviewed 序列及注释。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 冻结 DAT 来源；575,748 条；历史登记 487,476 条不同序列。 |
| 位置 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/swissprot` |
| 状态 | 2026-10-22：原 DAT 4,209,346,516 B / 575,748 条完整解析及独立 Biopython 对照通过，见[原源验收](/nas/nas7/AI4AI/experiments/data/20261022_raw_entity_foundation/uniprot-dat-streaming-v3/RESULT.md)。序列表示和原生编号不自动等于生物实体；次级 accession 可指向多个记录。NAS6 官方交付 gzip 为 700,301,138 B，解压至当前 NAS5 DAT 的 4,209,346,516 B 完整字节比对及 gzip EOF/CRC 通过：[第 02 层回执](/nas/nas8/users/wzc/audits/d1-l2-protein-single-20261025/swissprot-mapping-receipt.json)。 |

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../../training-history/README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
