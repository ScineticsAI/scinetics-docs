# UniRef50

蛋白代表序列。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 38,840,027 条；12.1828B 残基。 |
| 位置 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/uniref50` |
| 状态 | 原始解析与独立关系审计通过：38,840,027条记录、12,182,780,325个残基；原FASTA全源SHA256为`4942c5c0d3e5eb239e9258b3593033fef9bf245064f54346ef7d4eeb361027ec`。NAS6 冻结 gzip 8,780,552,383 B 到当前 NAS5 FASTA 16,956,977,214 B 的全字节对照及 gzip EOF/CRC 通过：[第 02 层回执](/nas/nas8/users/wzc/audits/d1-l2-protein-single-20261025/uniref50-mapping-receipt.json)。审计只核验原FASTA头部到产物`cluster_id → representative_id`候选关系、序列/原始记录哈希、长度与字节偏移；不表示cluster所有成员等同代表序列，也不建立全局蛋白实体。 |

**下一步**：如需成员级实体关联，须另接UniRef成员清单并核验，不可从代表序列边外推。划分与污染隔离仍由具体[数据版本](../../training-history/README.md)决定。全量审计记录见[实验正本](../../../experiments/records/20261023-uniref50-links.md)。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
