# AlphaFold Swiss-Prot CIF v4

**存储保护（2026-10-30）**：依赖方lsz已声明本页登记路径为现有实验输入，禁止删除、移动或修改权限；重新封装为Parquet不解除此约束。

预测蛋白结构。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 2026-10-19 来源登记：542,378 CIF / 167G，部分集合。 |
| 位置 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/afdb-common/swissprot_cif_v4` |
| 状态 | 542,378/542,378 CIF 来源解析及独立 coverage/hash finalizer 已通过；文件名 accession→Swiss-Prot DAT 主/次 accession 与序列桥接的候选覆盖已完成，身份与序列语义仍需后续层验收。仍是预测结构，不是实验结构或 AFDB 全库。 |

来源内解析只确认文件、mmCIF entity/polymer/chain事实；它不等于全局蛋白实体已验证。文件名accession→Swiss-Prot DAT显式候选桥已对542,378条结构文件全量闭合并独立复算。542,195个token命中primary accession，65个仅命中secondary accession，118个未匹配；17条结构文件存在多个Swiss-Prot记录候选。结构文件行分母为542,378，候选边分母为542,277；候选序列关系包括540,393 exact、343结构序列连续片段、279 UniProt序列连续片段和1,262 mismatch，非exact均保留。结果不自动合并身份，也不接受预测结构质量。细节见[桥接实验](../../../experiments/records/20261023-afdb-swiss-accession-bridge.md)与[来源解析记录](../../../experiments/records/20261023-afdb-swissprot-map.md)。

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../../training-history/README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
