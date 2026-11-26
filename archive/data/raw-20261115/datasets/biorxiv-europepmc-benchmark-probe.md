# Europe PMC bioRxiv 有界 API 基准探针

这是 2026-09-11 对 Europe PMC bioRxiv 接口的一次有界性能探针，位于 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/benchmarks/europepmc-biorxiv-20260911-v1`。原采集 `summary.json` 明确写有 `complete_dataset=false`；它不是 bioRxiv 全库快照，也不能与正式 Europe PMC 700 页采集的记录数相加。

当前目录有 **23 个文件、38,804,924 B**：10 个 bulk 响应、10 个 single 响应、1 个 DOI-batch 响应，以及 `requests.json`、`summary.json` 两个控制文件。21 个 JSON 响应包含 10,040 条记录出现次数（bulk 10,000、single 10、DOI-batch 30），对应 10,030 个不同的 Europe PMC ID 和 DOI；同一探针的不同查询组有重复记录。所有 10,030 个不同 ID+DOI 配对均能在已登记的正式 Europe PMC G1 视图中精确找到，但这只证明标识符覆盖，不证明两次响应的字段或文本完全一致。

[23 个已落地文件的绝对路径、字节及 SHA-256 清单](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/europepmc-biorxiv-benchmark-probe/absolute-source-paths.jsonl)、[规则解析回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/europepmc-biorxiv-benchmark-probe/summary.json)和[独立原件回读](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/europepmc-biorxiv-benchmark-probe/independent-audit.json)固定了此次诊断视图。[ID+DOI 配对覆盖回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/europepmc-biorxiv-benchmark-probe/main-view-pair-audit.json)另证明 10,030/10,030 个不同配对存在于正式采集。解析结果保留原文件与页内序号、ID、DOI 和摘要哈希，不作论文实体合并或训练准入判断。

基于每次记录出现的精确 `(Europe PMC ID, DOI)`，另产生10,040条连接到正式视图的**双侧原始文件和页内序号**候选边，并经[全量多重集独立审计](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/europepmc-biorxiv-benchmark-probe/exact-locator-bridge-v1/independent-audit.json)通过。这只是诊断探针的回源关联，重复出现仍保留，也不证明摘要文本完全相同。
