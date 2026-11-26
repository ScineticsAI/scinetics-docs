# 文本来源规则关联缺口复核

状态：2026-10-24；范围是 G0/G1 队列中 `text_crossmodal` 的 12 个非蛋白来源/视图，排除蛋白结构侧 CrossDocked。原始路径以 [逐文件路径索引](../archive/data/d1-source-archive-20261025/20261024-nonprotein-source-path-index.md) 中冻结的绝对路径清单为准；本轮只读核对清单与独立回执，不重新哈希 TB 级原件。

## 执行前方案

问题：Europe PMC bioRxiv 有界基准探针虽已证明 10,040 次记录出现的 10,030 个 `(source_id, DOI)` 键都在主 Europe PMC G1 中，却没有带两边原始定位的 G2 候选边；这种“已覆盖键”不能充当可回源关系。

方法：从已独立验收的探针 `records.jsonl` 和主 Europe PMC G1 Parquet 读取显式 `article_id`、`doi`、`page`、`page_ordinal`，按规范化精确 `(ID, DOI)` 匹配。为每次探针出现输出左侧绝对源文件与行序、右侧主采集页与页内序；一对多键隔离，不做模糊匹配。另写独立审计程序从两套 G1 原件重建期望多重集，核对输出行数、边键、双侧定位及无孤儿；记录代码 SHA、输入和输出 SHA。预期 10,040 次探针出现均有恰好一个候选，不把诊断探针算独立完整语料，也不宣称摘要正文相同。

资源：约 35 万主 G1 行及 1 万探针行，单 CPU、内存数百 MB；无需 GPU/LLM。若出现键冲突或不匹配，停止并记录拒绝，不降低门槛。

其他待补：PMC OA XML/TXT 的显式 PMID/DOI 到 PubMed 原始文章自身 ID 可做精确候选桥，须另行审计多版本和一对多；网页全文、PMC 正文提及的分子/基因语义关联须过各自质量门槛，当前 PMC canary 13/15（86.7%）未到 90%，保持暂停。MolTextNet 的 14 条 RDKit 拒绝保留隔离，不能猜补。bioRxiv API 第 308 页保留异常隔离。

## 队列、路径与规则边审计

06:06 UTC 的[独立队列—路径回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/text-source-index-audit-v2.json)核对了67个队列行中的12个文本行；原九来源8,204个绝对路径均在[冻结清单](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-v3/absolute-source-paths.jsonl)，另三种部分视图的绝对路径与同源压缩物理表示各有独立清单，详见[路径索引](../archive/data/d1-source-archive-20261025/20261024-nonprotein-source-path-index.md)。下表的 G2 仅指显式来源键候选，不等于语义实体合并；每项 G1/G2 独立回执和边界由[文本关联实验正本](20261024-text-identifier-bridge.md)、[相邻视图实验正本](20261024-text-adjacent-views.md)索引。

| 队列行/视图 | 绝对路径清单数量 | 已独立验收的规则范围 | 尚待处理的精确缺口 |
|---|---:|---|---|
| FineWeb-Edu | 14 | 9,672,101行的原生ID/URL/WARC定位 | 网页正文领域实体与语义质量未验 |
| FineFineWeb | 5,220 | 521,777,947行原生ID/URL定位；重复ID冲突另审 | 正文语义关联未验，重复ID不能直接合并 |
| PMC CommonPile | 17 | 4,068,867 PMCID边；到PubMed精确候选 | 正文提及语义canary 13/15，仍暂停 |
| peS2o S2AG/S2ORC | 196 | 45,200,821条显式文档键；两原生来源分装核清 | 非显式引用、正文实体未验 |
| PubMed | 1,616 XML；另1,616同源gzip | 45,381,416记录的文章自身ID和删除指令分型；精确跨源候选 | 参考文献/删除指令不可误作文章自身关联 |
| bioRxiv Europe PMC | 700 | 349,072篇原生ID/DOI及到PubMed候选 | 摘要语义与版本等价未验 |
| PubChem描述 | 431 | 430,202条注释的ANID/CID候选 | 描述正文的非显式实体未验 |
| MolTextNet | 4 | 2,474,584行来源ID/SMILES边独立闭合 | 14条RDKit拒绝保留隔离；描述语义未验 |
| USPTO RXN | 6 | 1,588,709行PID/分子SMILES槽候选 | 文本里的反应角色及产物语义未验 |
| bioRxiv官方API旧部分视图 | 308页，307页验收 | 8,698条DOI候选到Europe PMC独立闭合 | 第308页异常；旧下载暂停，版本等价未验 |
| PMC OA XML/TXT旧部分视图 | 153,468已落地对象 | 51,156 done版本G1、34,431条PMCID到CommonPile候选 | 显式PMID/DOI→PubMed桥可继续；9,262,561 pending不算原件 |
| Europe PMC有界基准探针 | 23文件 | 10,040次出现G1、10,030个ID+DOI精确键覆盖 | 本轮补双侧locator候选边；非完整来源 |

原九来源清单数量14+5,220+17+196+1,616+700+431+4+6=8,204。额外1,616个PubMed gzip和17个PMC gzip都已完成全包CRC/解压SHA与展开本一致，不另增来源行。以上路径核对复用现有审计回执，没有重新读取TB级原件。

## 执行与独立审计，06:14 UTC

单CPU规则程序从正式Europe PMC G1的349,072行和探针G1的10,040次出现构建精确 `(article_id, DOI)` 双侧定位边；正式视图349,072个键均唯一，输出10,040条候选、0缺键。独立审计程序重新读取两侧G1并构造**多重集**比对：期望10,040、实得10,040、缺边0、额外0、正式键一对一PASS。代码、输出SHA及全量回执保存在[桥目录](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/europepmc-biorxiv-benchmark-probe/exact-locator-bridge-v1/independent-audit.json)；候选JSONL SHA-256 `9537cd986286e653b6268d17d394216085e2cd959ae97453ba893eca57abcb5d`。每条边都含诊断原始响应的绝对路径/页内序和主视图G1 Parquet、原始response绝对路径/页内序；主侧涉及22个不同原始文件，22/22当前存在。它只表达精确来源键候选，不证明两份摘要相同或两个版本可合并。PMC语义支路仍暂停，未调用LLM。

## PMC OA→PubMed 显式键桥：执行前修订方案

输入仅限现存并已独立审计的51,156个PMC OA `done` 版本及PubMed原始XML的45,381,200个文章记录。PMC OA G1中元数据与XML `article-meta/article-id` 对账：PMCID/版本51,156/51,156一致、PMID 44,806/44,806一致、DOI 51,010/51,010一致、冲突均0；这些只证明同一PMC OA包内部一致。PubMed只使用已全XML独立审计的 `relation_type=article_identifier` 的文章自身 PMID/DOI；排除 `DeleteCitation` 和引用列表。PMID数字字符串精确匹配；DOI小写并去首尾空白精确匹配。逐PMC OA版本保留全部候选及其两个原始locator，按键类型分别输出。

先做预检：统计PMC OA同PMCID多版本、相同PMID/DOI是否指向多个PubMed原始locator，以及单个OA版本的PMID/DOI是否命中互斥PubMed记录。若双键指向不同记录或单键一对多，候选可保留但必须显式标歧义，不能自动合并。输出要报告各键总量、命中/未命中、歧义数量、两个键一致性和拒绝数。独立校验程序重新扫描两套已验收G1/边表，重建精确候选多重集并比对全量文件SHA和行数；未经独立PASS不更新正式队列状态。资源预算为DuckDB 16线程、96 GiB内存上限，仅结构化键投影，磁盘临时文件，NAS1空余低于2.5 TiB拒绝启动；不重扫原始XML，不处理约926万未落地PMC OA pending对象，不用GPU/LLM。

### 全量结果与边界，2026-10-24 06:20 UTC

PMC OA输入51,156个已落地版本、49,752个不同PMCID；其中1,390个PMCID有多个已落地版本。原始包XML与元数据内部一致的显式 PMID 44,806个、DOI 51,010个。与PubMed文章**自身**标识精确连接后得到PMID候选46,297条、DOI候选45,995条，共**92,292条**；覆盖44,810个OA版本，6,346个版本两键均未命中。PMID 44,806/44,806个版本有候选；DOI 44,509/51,010个版本有候选，另6,501个带DOI的版本没有命中。双键均命中的44,505个版本没有互斥PubMed记录，但1,371个版本的PMID和1,373个版本的DOI各命中多个PubMed原始locator，全部保留，**不可自动合并成单一文章身份**。

[独立全量审计回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/pmc-oa-to-pubmed-own-id/independent-audit.json)重新读取51,156条OA G1与PubMed 1,616个已验收文章自身边文件，重建92,292条候选并与生产Parquet全量集合核对：缺边0、额外0、重复输出0。候选SHA-256 `6d04e0c89cfeed3a69a382e188e2a6d258d9adb2087a0fb4aef4e70d78a642f8`；候选所涉44,810个OA XML和295个PubMed XML的绝对路径当前均存在。服务仅用已验收G1和边表，未重读约926万pending对象或调用模型。

例：`PMC7729886.1` 的OA XML含PMID `33256146` 与DOI `10.3390/molecules25235554`，两键均候选到PubMed `baseline/pubmed26n1060.xml` 第13,151条文章记录。`PMC7761224.1` 的PMID候选同时出现在PubMed baseline `pubmed26n1060.xml` 第17,343条与updatefiles `pubmed26n1440.xml` 第324条：这是保留来源版本差异的多定位候选，不能二选一或重复计为两篇独立论文。两侧绝对原始路径与文件内序号均保存在[候选Parquet](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/pmc-oa-to-pubmed-own-id/candidates.parquet)。
