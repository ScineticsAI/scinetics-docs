# PMC / Common Pile

生物医学全文。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 17 个 JSONL；4,068,867 条，其中 4,052,175 条有正文；物理文件 165,123,099,723 B（2026-10-23 stat）。 |
| 位置 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pmc-commonpile` |
| 同源压缩交付包 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pmc-commonpile-v1/raw/data` 有17个 `.jsonl.gz`，45,310,660,997 B，仓库revision `648b8cfc93953ca0663a9c96a8d842a91b98fb64`。[17包逐文件绝对路径及双侧SHA账本](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pmc-gzip-v1/absolute-source-paths.jsonl)、[独立最终对账](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pmc-gzip-v1/independent-finalizer.json)证明17/17包的上游压缩SHA、gzip CRC/EOF、解压SHA/字节与已独立审计的展开JSONL一致，0拒绝；压缩和展开不另计两个科学来源。 |
| 状态 | 固定快照。全量G1解析与独立审计通过：17/17 JSONL、165,123,099,723 B、4,068,867行、0隔离/0失败，与登记分母和字节一致；源SHA、EOF、逐片Parquet行数及每文件首/中/末记录的ID、metadata、text、行号/精确字节区间、文本SHA和空行分隔span都回环相符。保留原生原文，不做LLM语义清洗、改写、去重或实体合并。[实验计划与验收记录](/nas/nas7/AI4AI/experiments/data/20261023_pubmed_native_g1/pmc-native-g1-record.md)。 |

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../../training-history/README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
