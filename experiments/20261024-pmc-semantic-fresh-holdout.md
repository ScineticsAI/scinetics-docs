# PMC 类型语义新鲜 holdout

**执行前方案，2026-10-24 06:23 UTC。** 旧 canary-v5 的来源仅为 `00000_pubmedcentral.jsonl`，15项语义审核13/15（86.7%）未过90%；后续30项是疑难例富集挑战，不能给生产精度。现从已独立G1验收的 PMC CommonPile `00001`–`00008` 八个原始 JSONL 分片各取4篇不同文章、每篇1个不超过24,000字符的原文视图，合计32视图。用固定种子从各分片前200个有正文的G1记录选取，视图位置轮换前部/中部；所有来源路径、原始行偏移、SHA、视图span冻结，逐项从原始JSONL回读，排除所有已执行/旧holdout asset ID。固定样本反映八个来源分片的局部视图，不推断PMC总体精度。

沿用已冻结的 v4 精确quote抽取协议，以豆包 `doubao-seed-evolving` 处理32视图；最大32次抽取请求，每视图最多一次尝试，并发4，最大输出8192 tokens，输入不超过24,000字符。再对抽出的锚点做**一条或少量批量**豆包审核，使用[已冻结的kind rubric](20261024-pmc-semantic-failure-diagnosis.md)：gene须局部基因/位点证据；RNA须指向具体RNA/转录本；protein须局部蛋白证据，RT-PCR/mRNA表达不能单独推出蛋白；无法判定则弃权。审核逐项返回显式实体、kind支持、弃权与理由；不将局部context外的知识填补身份。为避免长响应，预先按每篇最多2锚点、gene/protein/RNA及其他kind分层选至32项，固定排序和随机种子，目标覆盖至少8篇；若任何类无候选，只记真实分母，不替换来源样本。模型审核是proxy而非独立人工金标，结果与原13/15分开报告。

预算：最多32次抽取+2次批量审核，抽取每次预留不超过50,000 provider tokens，总预算上限约1,700,000 tokens；本地共享账本450 RPM/900k TPM上限，实际usage逐次入账。当前不启用本地GPU。生产扩量的门槛预先固定：原文/view/span定位失败≤10%，请求失败≤20%，语义审核“显式且kind支持”≥90%（32项至少29项；若可审核不足32项则不通过）；如任一未过，继续暂停。另记录模型别名与服务版本、输出拒绝率和冲突病例。审核模型同家族可能与抽取偏差相关，因此即使proxy通过，也只允许提出下一步独立金标复核，不据此自动重启全量生产。

## 冻结输入、执行与独立回查

固定种子20261024从PMC G1的`00001`–`00008`八个原始分片各选4篇未进入旧队列/holdout的文章，32篇各1视图，32个asset ID互异；扫描到的旧asset ID 568个均排除。32项逐条从原始JSONL字节偏移回读，原始行SHA、全文SHA、视图SHA和字符跨度全部一致，[冻结清单](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-fresh-holdout-v1/frozen-inputs.json) SHA-256 `4cb5f224f89504af5be587743c2f9e3969a728c19cbd3e168a85bdcf8e8b639f`；[独立输入回查](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-fresh-holdout-v1/independent-input-audit.json) PASS。

32次豆包抽取请求一次尝试，并发4；26个`done`、6个`partial`、0个失败/未完成。得到367个接受锚点、14个拒绝提及（拒绝率3.67%）；共享预算账本实际增加32次、303,352 provider tokens。[绑定及限额](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-fresh-holdout-v1/extract-binding.json)、[抽取回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-fresh-holdout-v1/extract-receipt.json)。独立程序再从32个原始行复核所有视图和367个接受锚点的原词面、quote、Unicode字符span，0定位错误，[独立定位回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-fresh-holdout-v1/independent-extract-audit.json)。`partial`表示可验证锚点之外还保留被拒绝的模型提及，不将其计成请求失败。

从367个接受锚点按固定种子抽32项语义审核：RNA 4、gene 8、protein 8、其他12，每篇至多2项，覆盖18篇与8个来源分片；[冻结语义输入](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-fresh-holdout-v1/semantic-frozen-inputs.json) SHA-256 `d55f952a88f1722902c5c5006737341ffa2bd767b8eb4d7423e27f8e6cf4160a`。独立核每项确实为接受锚点、context与span/来源定位吻合，0差异，[输入审计](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-fresh-holdout-v1/independent-semantic-input-audit.json)。语义抽样中每分片1–6项，**32个原始视图**严格4/分片；不能将语义项误称各分片等额。

一条批量豆包审核请求使用8,002 provider tokens，返回32/32独立判断；[审核回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-fresh-holdout-v1/semantic-receipt.json)与[独立输出/算术复核](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-fresh-holdout-v1/independent-semantic-output-audit.json)完全一致。总计**30/32=93.75%**显式且kind受局部证据支持，达到预设≥90% proxy门槛；分组为RNA **2/4**、gene 8/8、protein 8/8、其他12/12。两项未通过均为RNA：`Oct3/4-Klf4-Sox2-c-Myc-GFP` 在局部指病毒载体构建体，不是RNA转录本；`ZIKV-5′-UTR` 指qRT-PCR靶区，局部不足以确证独立RNA实体。模型理由只是审核输出，尚非人工金标，不在此直接自动改写原候选。

**决策：PMC语义生产继续暂停。** 三个有界数值门槛（请求0/32失败、定位0/367错误、语义proxy30/32）均达到，但旧canary 13/15的失败结论没有被新样本重写；本次审核与抽取同为可变豆包模型家族，而且RNA子类2/4暴露出载体构建体与序列区域的强类型边界。下一步用独立专家/异模型盲审两失败及分层对照，修订明确RNA/载体/UTR的kind协议，再冻结独立测试；完成前不恢复PMC宽范围调用或实体合并。总模型调用33次、311,354 provider tokens，低于预设34次/约1.7M tokens上限。
