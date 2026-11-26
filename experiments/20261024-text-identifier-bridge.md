# 文献原生标识到来源记录的规则关联

**状态（2026-10-24 05:52 UTC）：PMC、bioRxiv 与 PubMed 显式文章自身标识投影及各自全量独立回源均 PASS；PMC/bioRxiv→PubMed 精确候选桥及独立全量集合验收均 PASS；旧错误 pilot 隔离。** 同标识的不同来源记录仍是候选边，不直接合并成论文实体；多记录、版本或更新保留全部边并另记歧义。

## 问题与验收协议

要回答的是：原始文献中的显式标识能否完整、可复核地投影到记录，并与其他来源做精确键候选连接。单元是 G1 中的一条来源记录，范围固定为 PubMed 45,381,416 条、PMC 4,068,867 条、bioRxiv 349,072 条。原始输入位置分别是 `/nas/nas6/AI4AI/experiments/data/20261023_pubmed_native_g1/full-v2`、同目录 `pmc-full-v1`，及 `/nas/nas6/AI4AI/experiments/data/20261023_biorxiv_native_g1/full-v1`；三者的 G1 独立审计见[工作清单](../archive/data/d1-stage-status-20261025/20261025-work-checklist.md)。输出和原始来源清单留在 NAS1，代码及执行回执与本记录绑定。

原方案拟直接使用 G1 的 PubMed `pmids`/`article_ids` 列；**2026-10-24 pilot 证伪了这个字段范围假设**：G1 解析器遍历整个 XML 子树，也纳入参考文献中的 PMID/ArticleId。单个 2,817,581 行 G1 分片误投影 41,052,647 条候选边，并有 975,313 个字段值被规则拒绝；旧 pilot 路径 `/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pilot-v1` 保留但隔离，不进入生产或实体图。该结果不是有效文章身份分母。

修订协议 v2：PubMed 必须从原始 XML 的 `PubmedArticle` 直接子路径 `MedlineCitation/PMID` 取文章自身 PMID，并只从直接子路径 `PubmedData/ArticleIdList/ArticleId` 取文章自身 DOI/PMCID；`ReferenceList` 中的引用标识另计数、绝不写文章自身边。`DeleteCitation` 的 PMID 是删除目标，输出单独关系类型，不当作文章自身身份。每个源 XML 文件的 SHA、记录数要与既有 G1 逐文件 receipt 相符，并在固定 pilot 中独立抽核 XML 元素路径、文章自身/参考文献/删除目标三类计数后才能全量启动。

PMC 的 `article_id` 仅在 PMCID 严格格式匹配时投影；bioRxiv 的 `article_id` 和 `doi` 分别保留为 Europe PMC 来源 ID 与 DOI。DOI 只去除 DOI URL 前缀、首尾空白并做大小写折叠；PMCID 只接受严格格式，不猜测或用标题相似度补齐。无效值和空值计入拒绝账本。每条边携带来源文件与行序号、字段、原始值、规范键、输入 G1 文件哈希；出版状态和删除语义不由本规则推断。

先对每种格式做小样本测试，再用相同代码全量处理。全量完成的最低条件是每个输入 Parquet 恰被消费一次，输入行数与 G1 分母相符，所有输出分片闭合且哈希记录，逐来源 `有边记录 + 无边记录 = 输入记录`，边数等于接受的字段值数；独立审计复读输入首中尾与随机抽样位置，并复算输出回指。跨来源键连接仅标为 candidate；多对一、一对多和源内部重复均不得静默去重。所有异常保留且统计。

若某一输入或输出校验不符，暂停其来源分片，不把剩余来源标成整体完成。PMC 的豆包语义提及队列仍按独立质量闸门暂停，本协议不调用 LLM、不改变该闸门。S2AG 原始标题摘要视图仍无核实路径，不能用 peS2o 全文视图代替。

## 执行记录

- `pilot-v1`（失败且隔离）：PMC 单分片 416,224 行、416,224 PMCID 边；bioRxiv 单分片 88,000 行、175,999 合法 ID/DOI 边及 1 个无效字段；PubMed G1 错误范围如上。pilot 运行 225.07 秒，旧脚本与输出未进入正式图。
- `production-v1` PMC + bioRxiv：H100 node3 的用户服务 `text-identifier-bridge.service` 于 2026-10-24 05:01:44 UTC 启动，PID 2322864，8 个 Python worker、CPUQuota 800%、MemoryMax 80G；冻结代码 SHA-256 `983a04583600a7d2e6be79dbccc3215d429aea964740dd288f9aa4f9cf49c028`，unit SHA-256 `53411d789884295d7031cc4ce759069c1726d303fec571c98fe2d9e7b43bd4c0`。输入为互斥的 16+4 个 G1 Parquet，输出 `/nas/nas1/shared/wzc-text-identifier-bridge-20261024/production-v1`。每个分片闭合时保存源/输出 SHA、行数和接受/拒绝分母；失败重启会验证完整 receipt 与双方哈希，未闭合的 partial 改名保留后重跑。服务 `Restart=on-failure`，每小时最多三次，持续运行不依赖 Codex 会话。**启动不等于全量通过；独立审计待做。**

- `production-v1` PMC + bioRxiv 已于 05:01:56 UTC 成功退出：20/20 分片；PMC 4,068,867/4,068,867 行、4,068,867 条 PMCID 边、无效字段 0；bioRxiv 349,072/349,072 行、698,143 条 ID/DOI 边、无效 DOI 字段 1。全分片 receipt 有输入/输出 SHA，随后独立复读审计通过，见下方回执。退出是成功完成，并非服务掉线。
- `pubmed-xml-pilot-v2`：两份冻结原始 XML，baseline 30,000 条文章，update 9,760 条文章及 1 条 `DeleteCitation`，源 SHA 与 G1 receipt、EOF、行数一致。输出 114,823 条显式边；独立按 XML 父子路径重读复算 114,823/114,823 条完全相同，差集 0。文章自身 PMID 39,760，直接 `ArticleIdList` 有效值 75,062，删除目标 1；参考文献标识字段 249,627 个全部未写入文章自身边。独立脚本 `/nas/nas1/shared/wzc-text-identifier-bridge-20261024/audit_pubmed_pilot.py`；pilot 输出 `pubmed-xml-pilot-v2`。
- `pubmed-xml-production-v2`：通过上述 pilot 后于 2026-10-24 05:03:32 UTC 启动 `pubmed-xml-identifier-bridge.service`，PID 2327473，H100 node3，12 worker，CPUQuota 1200%、MemoryMax 80G、user linger=yes。代码 SHA-256 `787c8e3aed0413eb05fd8de183e8cf28d9251d19a259dba00cccae0489d39ebf`，unit SHA-256 `c2e460fe4e01365794a1d5ee0dfa6a9a957d6b6e10e562b0e7889b5f32a6ce5a`；输出 `/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pubmed-xml-production-v2`。目标 1,616 原始 XML 文件/45,381,416 G1 记录。每文件先核对原始 SHA/EOF、G1 receipt 行数，再提交输出 SHA/receipt；重启时逐个验证源与输出 SHA 后跳过闭合文件，partial 改名留证后重算。NAS1 可用空间低于 2,500 GiB 时停机，失败一小时最多重启三次。**尚未完成全量和独立审计。**

- `production-v1` 独立审计于 2026-10-24 05:05:04 UTC 通过：复算 20/20 个源 G1 Parquet 与输出 Parquet 的 SHA，逐行对照 PMC 4,068,867/4,068,867 条及 bioRxiv 349,072/349,072 条源记录的所有候选边（分别 4,068,867、698,143），差集 0；无效 DOI 字段 1 保留在拒绝分母。回执 `/nas/nas1/shared/wzc-text-identifier-bridge-20261024/production-v1/independent-audit.json`；此验收只证明显式来源标识投影，不证明论文身份合并或语义提及质量。旧运行版本 `bridge_run_983a.py` 的 SHA 与生产记录一致；服务结束后已将后续入口 `bridge.py` 限制为只接受 PMC/bioRxiv，硬禁用有参考文献污染风险的 PubMed-G1 选项。
- PubMed v2 的完整独立审计由 `pubmed-xml-independent-audit.service` 于 05:17:05 UTC 启动、user systemd 和 linger 持久托管。它等待生产的 1,616 XML/45,381,416 记录 summary，然后使用 12 worker 对原始 XML 全量 EOF/SHA 回读，逐文件对照文章自身 PMID/DOI/PMCID 与 `DeleteCitation` 删除目标的精确边多重集，同时计数参考文献标识以证明没有混入；产物 `/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pubmed-xml-independent-audit-v1/summary.json`，代码 SHA-256 `d98ac0bbed4182bb2aabc06bec7d125df952403823e530120fb037cd2f320d36`。生产和独立审计都闭合前不进行跨库论文实体合并。
- PubMed 原始 XML 生产于 05:26:09 UTC 闭合 1,616/1,616 文件、45,381,416/45,381,416 条原始记录及 140,659,802 条显式边；其中文章 45,381,200 条，`DeleteCitation` 216 条、删除目标 PMID 10,644 条。另计参考文献标识字段 546,907,456 个，不进入文章自身候选边；文章 `ArticleIdList` 中 14,238 个值未通过当前标识规则，保留在计数中。此为生产投影分母，仍需上述全量独立 XML 回读验收。完整[生产汇总回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pubmed-xml-production-v2/summary.json)。
- 05:41 UTC 独立审计已回读 1,100/1,616 XML，质量未见错配。性能诊断发现 96 GiB cgroup `MemoryMax` 已顶满（约 3.4 GiB anon、98.9 GiB 文件缓存），`memory.events max` 达 737,278、oom/oom_kill 均 0；前 100 分片耗时由约 60 秒升至约 128 秒。node3 可用内存约 1.9 TiB，因此 05:41:48 将同一运行中的内存上限提高至 192 GiB，未修改工作线程、原始范围或验收规则。下一 100 分片（1,100→1,200）用时 137 秒，未较此前约 128 秒改善，`memory.events max` 稳定在 737,278、OOM 0；因此不继续为占用率上调内存，审计仍在运行。

### 下一步：仅以精确标识键生成跨来源候选连接

PubMed 独立审计 PASS 后，才将 PMC 的原始 `article_id` PMCID 与 PubMed **文章自身** PMCID 等值连接，以及 bioRxiv 的显式 DOI 与 PubMed **文章自身** DOI 等值连接。输入必须有三来源的全量独立审计回执；PubMed `DeleteCitation`、参考文献标识、无效 DOI 一律不能进入连接。连接输出保存两侧原始 `source_file` 和记录序号、标识类型和值，不合并记录，也不以单键匹配宣布“同一篇论文”。同一标识跨多个版本/来源可产生多条候选边，保留全部重复和歧义。全量分母为 PMC 4,068,867 条记录、bioRxiv 349,072 条记录、PubMed 45,381,416 条原始 XML 记录；验收条件是输入审计 PASS、连接文件可复算 SHA、键值/两端定位独立抽核和匹配/未匹配数量闭合。

上述连接的待机服务 `literature-exact-candidates.service` 于 05:23 UTC 启动，它只等待 PubMed 独立审计 PASS 回执后开始运行；代码 `/nas/nas1/shared/wzc-text-identifier-bridge-20261024/literature_exact_candidates.py` SHA-256 `f783634d092f01b2be6658859bf45ba7c67d370af986151a47b52a3b98fbbbd5`，输出目录 `literature-exact-candidates-v1`。在 PubMed 同一记录同一键可能由主 PMID 和 `ArticleIdList` 重复出现的情况下，连接输入按来源定位和标识键去重，仅去掉同一条记录同一标识的重复投影，不合并不同记录；输出仍完整保留一对多、多对一关系。H100 node3 限制 16 CPU 与 128 GiB cgroup 内存，NAS1 低于 2,500 GiB 时拒绝启动。连接成功只表示精确键候选，不代替文献版本/撤稿/文章身份审核。

05:28 UTC 对单个 PMC 分片和单个 PubMed XML 输出分片的 SQL 试运行成功，验证 DuckDB `COPY` 占位符顺序与输出 schema；此样本中等值匹配 0 条，不能据此推断全量覆盖。仍以两输入独立审计 PASS 和全量连接输出回执为生产验收门槛。

05:45 UTC 另启动持久的 `literature-exact-independent-audit.service`（PID 2481393，user systemd/linger，CPUQuota 1600%、MemoryMax 128 GiB）等待跨来源桥的全量 summary。它使用独立代码 `audit_literature_candidates.py`（SHA-256 `03a70ee1be159c2c4e7accf0831b8c6a50bae58666e1aa4df6652ecba660c13f`；unit SHA-256 `c006f60017ad65a19323884da142ebfce3fffa2c7c81ce5cc16813e059e9474b`），复核输入审计哈希、每条候选的来源端/ PubMed 端原始定位与显式键、输出去重、完整连接计数；产物 `literature-exact-candidates-v1/independent-audit.json`。桥与审计均 PASS 前只视为在执行，不标记跨库关系验收。

05:50:52 UTC PubMed 独立原始 XML 回源闭合且 PASS：[全量审计回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pubmed-xml-independent-audit-v1/summary.json)为 1,616/1,616 文件、45,381,416 条原始记录、140,659,802 条文章自身标识或删除目标边；其中 45,381,200 条文章、216 条 `DeleteCitation` 记录/10,644 个删除目标，另计参考文献标识字段 546,907,456 个、文章自身其他标识无效字段 14,238 个。审计对每个原始 XML 复核 EOF/SHA、文章自身/删除目标边的精确多重集，证明此前 G1 污染路径没有进入本轮正式边。跨来源桥仅在该回执存在后启动，候选关系仍不等于论文实体合并。

05:51:37 UTC 跨来源精确桥生产完成：[连接汇总](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/literature-exact-candidates-v1/summary.json)中 PMC→PubMed PMCID 候选 **4,056,210 条**、bioRxiv→PubMed DOI 候选 **87,932 条**，两侧保留文件与原记录序号。05:52:17 UTC 另一个独立审计逐边查两侧原始显式标识账本、文章自身关系类型和精确键，检查输出无重复并与完整等值连接计数闭合：前者 4,056,210/4,056,210，后者 87,932/87,932，双边缺失、重复均 0，[独立审计回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/literature-exact-candidates-v1/independent-audit.json)。PMC 4,068,867 条左记录中 3,949,516 有 PubMed PMCID 候选、119,351 无；bioRxiv 349,072 条左记录中 46,205 有 PubMed DOI 候选、302,867 无，见[覆盖分母](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/literature-exact-candidates-v1/coverage-counts.json)。一对多候选完整保留，且“相同 DOI/PMCID”不证明文本、版本或文章实体等价。
