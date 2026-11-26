# PubChem 月度 SDF

月度增量/关联。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | PubChem Compound Monthly/2026-09-01/SDF 冻结增量：242 件官方 `.sdf.gz`，原包压缩合计 191,948,446 B（历史登记约 0.192 GB）；242 件本地展开 SDF 合计 1,426,639,536 B。 |
| 位置 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-monthly` |
| 状态 | 2026-10-23 已完成 242/242 文件的规则解析与独立核验；共159,264条记录，159,145条通过、119条隔离待复核。与全量 2D SDF 是不同时间/用途视图，不能无条件累加成独立化合物量。 |

**本轮核验**：242/242 件本地 SDF 经确定性重压缩后与官方 `.sdf.gz.md5` 和压缩字节数匹配，解释了历史 0.192 GB 与展开后 1.426 GB 的不同口径：[L1 官方校验回执](/nas/nas8/users/wzc/audits/d1-pubchem-monthly-l1-20261025/receipt.json)。242 件原包到展开文件的文件名双射、当前文件全字节 SHA-256 与解包台账及 G1 冻结输入均匹配：[L2 独立映射回执](/nas/nas8/users/wzc/audits/d1-pubchem-monthly-l1-20261025/l2-receipt.json)。逐文件输出行数与哈希独立复核无差异；119 条 RDKit 解析/清理失败保留来源 CID、字节证据并隔离，不作为通过记录。实验回执：[PubChem 月度 SDF 全量解析记录](../../../experiments/records/20261023-pubchem-monthly.md)。这只是来源解析与 CID 字段核验，不代表实体全局去重或训练准入。

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../../training-history/README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
