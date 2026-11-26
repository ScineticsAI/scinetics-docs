# PubChem 描述文本

化合物自然语言描述。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 431 个 API JSON 响应页；833,034,315 B；430,202 个 annotations；430,588 条描述字符串；335,951 个 unique linked CID。采集时间为 2026-09-11。 |
| 位置 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pubchem-descriptions-v1/raw` |
| 状态 | 已定位直接来自 PubChem PUG View 官方 endpoint 的原始 HTTP 响应页，并冻结文件级 G0 SHA/分母。它是带采集时间的 live API 快照，不是发布方不可变包；本地逐页哈希与接收回执一致，但上游 hash 不可得。规则 G1 已完成：431/431页、430,202 annotations、0隔离；独立逐annotation回读、页/输出SHA、计数审计通过。保留annotation原JSON、ANID、来源字段、LinkedRecords及页内JSON Pointer，不推断角色或化学事实；这不是语义清洗或训练准入结论。[G0/G1记录](../../../experiments/records/20261023-text-source-discovery.md)。 |

G1索引输出：`/nas/nas7/AI4AI/experiments/data/20261023_pubchem_description_native_g1/full-v1/run0`。托管运行 `pubchem-desc-g1-full-20261023`；独立审计 `pubchem-desc-g1-audit-20261023`，审计覆盖431页、430,202条，`bad_count=0`。 |

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../../training-history/README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
