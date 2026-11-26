# AlphaFold 原始归档分片

**当前状态（2026-11-03）：已退出保留范围，补充清理中。** 2026-11-02 的原始来源清理回执未覆盖本次发现的旧 L1 与 `raw-files` 工作目录；2026-11-03 已撤下当前 L1 目录中的残留索引，并按精确数据集路径清理跨 NAS 产物。[补充清理目录与回执](/nas/nas8/users/wzc/audits/l1-alphafold-retirement-20261103/catalog-withdrawal.json)记录当前进度；FoldComp 和其他 AlphaFold 来源均不在本次清理范围。下文规模与路径仅用于历史追溯，不代表当前可用数据。

两组来源合计删除 29,336 个文件/链接名称、396.436 GiB 逻辑字节（硬链接按名称计数，不保证等于物理释放空间）；899 个处理输入已停用。[清理回执](/nas/nas8/users/wzc/audits/afdb-retirement-20261102/receipt.json)及[精确范围](/nas/nas8/users/wzc/audits/afdb-retirement-20261102/plan.json)保留。

预测结构。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 2026-10-23 实际对象清单盘点：三机共1,520个 `download.json` / `source.tar`，实际字节合计74,236,965,376 B；全量source.tar内容SHA与download.json声明1,520/1,520匹配。历史 48 包 / 122,782,310,912 B 已确认为另一套 EBI v4 交付（47 个蛋白组 tar 加 1 个 Swiss-Prot tar），与当前 GCS 的 1,520 个对象文件名无交集，不作为当前对象分母。[独立历史口径核对](/nas/nas8/users/wzc/audits/d1-afdb-l1-history-20261025/receipt.json)。 |
| 位置 | `/nas/nas2/jiaxianyan/RSI-BioMatrix-afdb-raw-v1/objects`；`/nas/nas3/jiaxianyan/RSI-BioMatrix-afdb-raw-v1/objects`；`/nas/nas4/jiaxianyan/RSI-BioMatrix-afdb-raw-v1/objects` |
| 状态 | 已安装 1,520/1,520 个 tar、2,097,474 个成员完成原件回读。699,158 个 CIF 模型的 203,924,083 个残基与 1,579,148,220 个原子完成独立复读；699,158 个 confidence JSON 的逐残基分数与 CIF 对齐；699,158 个 PAE 矩阵的 88,537,412,421 个值完成规则校验。三种表示按同一 tar/model ID 关联。第 01 层为 `READY_LOCAL`，只证明这 1,520 个已登记 GCS 原件的本地完整性；未以独立 GCS 元数据或发布方哈希重验字节身份，也不代表 AFDB 全库完整。accession 身份、预测质量及恢复视图对账另验。详见[坐标全量复读](/nas/nas8/users/wzc/audits/d1-topology-afdb-original-coordinates-20261025/independent-full-finalizer.json)、[confidence 对齐](/nas/nas8/users/wzc/audits/d1-topology-afdb-original-coordinates-20261025/confidence-finalizer.json)、[PAE 全审](/nas/nas8/users/wzc/audits/d1-topology-afdb-original-coordinates-20261025/pae-full-finalizer.json)及[全量 SHA 实验记录](../../../../experiments/20261023-afdb-raw-tar-integrity/PLAN.md)。 |

PAE 全审记录 16,811 个原件矩阵的观测最大值比声明 `max_predicted_aligned_error` 高 0.25，保留原值和字段语义问题；没有把所有残基对矩阵值展开成拓扑边。

**历史后续计划（现已终止）**：核对上游交付完整性、来源版本、预测质量、accession 关系、恢复视图和训练划分污染风险，再由具体[数据版本](../../training-history/README.md)决定是否纳入训练。上表的位置指来源对象或目录；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
