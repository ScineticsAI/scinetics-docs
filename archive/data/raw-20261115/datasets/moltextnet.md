# MolTextNet

分子—描述配对。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 2,474,584 条 train JSONL；5,415,147,110 B。字段为 `id`、`canonical_smiles`、`description`。 |
| 位置 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/moltextnet` |
| 状态 | 已定位 Hugging Face 原始仓库文件并冻结 G0，revision `7034d3bdeb2566b9219cf718de55b0ef1e721572`；JSONL SHA-256 与仓库 LFS hash 相同。规则 G1 已完成：2,474,584/2,474,584行、0隔离；为每行保留来源ID、原始SMILES、物理行号、半开字节范围、原始行SHA、description SHA/长度及来源文件SHA。独立逐行重读2,474,584行、全源EOF与SHA一致，`bad_count=0`、通过；源定位和结构检查不代表描述质量或训练准入。[G0/G1记录](../../../experiments/records/20261023-text-source-discovery.md)。 |

G1索引输出：`/nas/nas7/AI4AI/experiments/data/20261023_moltextnet_native_g1/full-v1/run0`。托管运行 `moltextnet-g1-full-20261023`；独立审计运行 `moltextnet-g1-audit-20261023`。 |

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../../training-history/README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
