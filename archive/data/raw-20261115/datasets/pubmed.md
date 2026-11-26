# PubMed

文献摘要/索引。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 1,334 个 baseline + 282 个 update XML；41,088,825 条为历史登记记录基线。当前展开 XML 物理视图：1,616 文件，502,949,121,207 B（2026-10-23 stat）。 |
| 位置 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubmed` |
| 同源压缩原包 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pubmed`：1,616 个 `.xml.gz`（baseline 1,334、updatefiles 282），70,859,131,199 B。[压缩包逐文件绝对路径及与展开XML的1:1名称/回执配对](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pubmed-gzip-v1/absolute-source-paths.jsonl)已冻结；全量 1,616/1,616 包均流式读至 gzip EOF、通过CRC/ISIZE，并且解压字节数与SHA-256逐包等于已独立审计的展开 XML 来源回执；0拒绝。[全量工作回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pubmed-gzip-v1/full-audit/worker-summary.json)、[独立最终对账](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pubmed-gzip-v1/full-audit/independent-finalizer.json)。2026-10-25 又按 NLM 官方目录逐件获取同名 MD5，当前 1,616/1,616 压缩包全字节匹配，并对 24 件分层样本再次重算；[官方 MD5 回执](/nas/nas8/users/wzc/audits/d1-pubmed-publisher-md5-20261025/receipt.json)、[独立账本复核](/nas/nas8/users/wzc/audits/d1-pubmed-publisher-md5-20261025/independent-ledger-replay.json)。压缩与展开不另计两个科学来源。 |
| 状态 | G1全量解析及独立审计通过：1,616/1,616 XML、502,949,121,207 B、45,381,416条（45,381,200 `PubmedArticle` + 216 `DeleteCitation`）、0失败。[逐文件回执再汇总](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pubmed-baseline-update-reaggregation.json)：baseline 1,334文件/39,994,988条，updatefiles 282文件/5,386,428条；故历史登记41,088,825条也**不是当前baseline单独计数**，与当前总物理出现次数相差4,292,591。另按当前 G1 PMID 主键字符串统计，41,095,689 个不同文章 PMID，比历史登记多 6,864；[计数回执](/nas/nas8/users/wzc/audits/d1-pubmed-publisher-md5-20261025/pmid-count-receipt.json)。历史 41,088,825 是 2026-09-15 旧管线按 PMID 最新 upsert/delete 事件得到的存活记录数：当前 41,095,689 个不同文章 PMID 中，6,864 个最后为删除，精确相减为 41,088,825；旧 1,616 XML 与当前文件大小、mtime_ns、inode 均一致。[历史口径独立回执](/nas/nas8/users/wzc/audits/d1-pubmed-publisher-md5-20261025/historical-count-reconciliation.json)。因此第 01 层只对当前安装的 1,616 件官方文件为 `READY_PUBLISHER`；未来更新、摘要质量与 SFT 准入另验。独立审计复读全源并核对SHA、行计数、Parquet分片与逐文件首/中/末字段回环，全部相符。旧469G台账未说明压缩/展开口径，不与当前展开XML字节直接比较。解析保留PMID、标题、摘要段落、ArticleId及源文件序号；不做更新合并、删除解析或实体合并。[实验记录](/nas/nas7/AI4AI/experiments/data/20261023_pubmed_native_g1/record.md) |

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../../training-history/README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
