# FineWeb-Edu sample-10BT

通用/教育文本。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 14 个 Parquet；9,672,101 条；物理文件 28,518,193,415 B（2026-10-23 stat）。 |
| 位置 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/fineweb-edu-10bt` |
| 状态 | 固定样本子集，不代表全库。固定发布 revision `87f09149ef4734204d70ed1d046ddc9ca3f2b8f9` 的逐文件发布方 SHA-256 与本地 14/14 Parquet 当前全字节重读完全相符：[L1 独立回执](/nas/nas8/users/wzc/audits/d1-fineweb-edu-l1-20261025/verification.json)。全量原生G1索引解析与独立审计通过：14/14 Parquet、9,672,101条、28,518,193,415 B、0失败/空ID；源SHA、文件/row-group分母、输出行数及每文件首/中/末ID、URL、WARC路径、元数据和行定位均回环相符。原生ID、URL、WARC文件路径、质量字段与精确row-group/行定位已入索引，全文仍直接从只读raw Parquet读取。[实验记录](/nas/nas7/AI4AI/experiments/data/20261023_fineweb_edu_native_g1/record.md) |

**下一步**：已登记样本的来源版本已核；仍需核对记录质量、划分与污染隔离，再由具体[数据版本](../../training-history/README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
