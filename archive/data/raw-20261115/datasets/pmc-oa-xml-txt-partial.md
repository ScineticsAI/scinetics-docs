# PMC OA 官方 XML/TXT（部分采集）

这是独立于已登记 [PMC / Common Pile](pmc-common-pile.md) 的官方 OA 文章 XML、TXT 和元数据采集视图。**原队列大部分版本尚未落地，不能作为完整 PMC OA 数据集验收。**

| 项目 | 当前记录 |
|---|---|
| 原始路径 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pmc-oa-v1/articles`；原采集队列与上游清单位于同级 `queue.sqlite` 和 `inventory/`。 |
| 冻结范围 | 上游 inventory 目标 9,317,770 个版本；05:34 UTC 队列只读快照为 done 51,156、pending 9,262,561、inflight 32、skipped_non_oa 4,017、failed 4。仅对 done 的 **51,156 个版本、153,468 个已落地文件、7,241,861,711 B** 重算路径、大小和 SHA，全部匹配队列记录。逐文件[绝对路径清单](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/pmc-oa/absolute-source-paths.jsonl)和[审计回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/pmc-oa/summary.json)。`pending` 和 `inflight` **不是已验证原始文件**。 |
| 采集状态 | `pause-policy.json` 明确用户已选择 CommonPile PMC 替代，官方 OA 下载标为 `paused_by_user_scope_replacement`，禁止自动恢复；本轮仅审计已落地文件。 |
| 与已有来源的关系 | 51,156 个落地版本属于 49,752 个 PMCID；与 CommonPile 4,068,867 个 PMCID 精确键比较，交集 33,677，尚有 16,075 个本视图 PMCID 不在 CommonPile 当前快照。[交集回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/pmc-oa/pmcid-overlap.json)。两者是不同上游表示；不把相同 PMCID 的文本预设为字节或语义相同，也不把此处未下载的版本算进 CommonPile 行数。 |
| 已落地版本的解析与关联 | 51,156个落地版本G1独立审计通过。PMCID→CommonPile有34,431条版本候选；显式PMID/DOI→PubMed文章自身ID有92,292条精确候选，覆盖44,810个本视图版本，[全量逐边独立复核](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/pmc-oa-to-pubmed-own-id/independent-audit.json)通过。多版本与多PubMed定位保留，不把候选直接合并为同一文章。 |

现阶段对**已落地部分**的G0/G1和上述显式键候选完成验收；不覆盖上游尚未落地的9,262,561个pending版本，也不表示正文语义关联通过质量门槛。
