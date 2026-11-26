# peS2o v3

科学全文候选；科学摘要候选。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 同一原始目录的 196 个 ZST、119,877,529,563 B，含 `pes2o/s2ag` 标题摘要 34,137,540 条与 `pes2o/s2orc` 全文 11,063,281 条，合计 45,200,821 条。两类原生记录由逐条 `source` 字段区分，不是两套单独文件。 |
| 位置 | `/nas/nas3/jiaxianyan/RSI-BioMatrix-data/pes2o-v3` |
| 状态 | 原生 G1 解析与独立审计覆盖 196/196 分片、45,200,821 行、119,877,529,563 压缩 B、424,139,822,036 解压 B，0 隔离/失败。2026-10-24 按全量 G1 `source` 字段复算：S2AG 为 train 33,858,910/30 文件、valid 278,630/30；S2ORC 为 train 10,996,485/106、valid 66,796/30。196 文件均单一 `source`，两个历史分母与本次总数精确相加。12 个分层原始 ZST 读到 EOF，36 个首/中/尾原始行的 ID/source/version/行 SHA 回环通过。[分组与原始抽核回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-source-audit-v1.json)。旧文档将 196 文件全部视为 S2ORC，因查找独立 S2AG 文件未果而误记“路径未定位”；现已纠正，原始路径仍为上表共同目录。G2 分来源命名空间的文档 ID 候选边覆盖 196/196 分片、45,200,821/45,200,821 行、0 拒绝，输入/输出 SHA 与每行边独立复核通过；不等于跨视图论文身份合并或训练准入。[G2全量审计](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/science-g2-production-v1/independent-audit.json)；[G1记录](/nas/nas7/AI4AI/experiments/data/20261023_pes2o_native_g1/record.md)；[修正过程](../../../experiments/records/20261023-text-source-discovery.md)。 |

**原生外部标识边界（2026-10-24）：**S2AG 34,137,540 条中的显式外部 ID 可规则投影为有效 DOI 29,298,069 条、PubMedCentral→PMCID 118,511 条；598 条 DOI 不符合严格格式，保留原值和来源定位于[拒绝账本](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/invalid-doi-ledger-summary.json)。全量 S2ORC 11,063,281 条的原生元数据没有 `external_ids`；S2AG/S2ORC 的原生文档 ID 各自唯一且交集0，不能让S2ORC继承S2AG键。[全量分母与独立回读](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/independent-key-audit.json)、[ID集合复核](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/independent-source-id-overlap.json)。精确键候选可关联PubMed文章自身ID 10,716,779条和PMC CommonPile PMCID 39,031条；同键一对多与50个双键指向不一致的来源记录保留，不合并文章身份，[候选边全量独立复核](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pes2o-literature-bridge-v1/independent-join-audit.json)。这些是来源原始显式字段与关系范围，尚非正文语义或训练准入结论。

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../../training-history/README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
