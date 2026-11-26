# PMC canary-v5 语义失败诊断与受控修订方案

**执行前方案，2026-10-24 06:07 UTC。** 目标是解释已冻结15条语义抽查中 `Pdx-1` 与 `LOC283507` 两个失败，判定是来源/跨度/实体身份映射错误、审核标注协议模糊，还是生成模型把局部语义类型判错。既有 canary-v5 的15条分母与13/15结论固定，不修改原回执、不重抽样本提高既有成绩，也不由Codex逐条清洗原始语料。

先只读核对冻结输入、审核输出、生产候选与原文定位链：source file/ordinal→全文SHA→view/segment→span/surface→候选kind；分别记录两例的原始模型kind、审核模型判断和可定位的最小上下文。再审查 schema 对 gene、protein、RNA、locus 的定义：若标签层级含混，提出保守的规则状态（例如 `ambiguous_biological_name` 或 `gene_locus_reference`）和不确定性传播，不把猜测的类型强行映射为蛋白/RNA。规则只可保留为待复核候选或拒绝下游强类型边；原13/15不因规则重新命名而变为通过。

若两例能由确定性的局部显式证据修复，先在旧失败样本做**离线开发**，另外选择与旧所有canary互斥的冻结新来源视图作为新holdout；调用前写明规则代码SHA、输入、请求数上限、随机种子、审核分母和独立核查方式。新有界试验仍按定位失败≤10%、请求失败≤20%、语义抽查≥90%的原门槛；低于门槛继续暂停PMC批处理。优先使用已有豆包API，一次请求尽量批量包含多条审核上下文，遵守共享账本、450 RPM/900k TPM本地上限；不为了空闲GPU部署模型或扩大生产队列。

本轮先完成离线归因与规则试跑。是否值得发起新 API canary 由已冻结新holdout和独立规则/人工核查条件决定，不能仅凭旧15条得分变化启动。

## 离线归因与下一有界挑战集方案（2026-10-24 06:09 UTC）

两失败的原始JSONL字节/SHA、view SHA、候选精确span和来源job均吻合；抽查manifest描述中的“canary-v3 outputs only”为字符串笔误，15条实际均来自v5（7个unique jobs、4篇原始记录），v3/v4队列job交集0。两条均是显式实体但候选强类型错误：`Pdx-1`附近为RT-PCR/mRNA表达标志物，不能由这段文本断定蛋白身份；`LOC283507`作为gene/locus标记出现在mRNA注释名称里，不能将该表面名称直接等同RNA分子。原13/15不能追改为通过。

冻结一个**不进入生产**的保守后处理guard：`LOC`+数字且被强标为RNA/DNA/protein，标 `gene_locus_name_needs_review`；protein候选若±300字符含RT-PCR/mRNA且无显式蛋白检测用语，标 `gene_protein_context_needs_review`。guard只产生复核状态，不重命名实体、不丢弃原始候选、不把候选接到强类型分子/序列实体。旧v5 480个accepted锚点中该规则标14个（7+7）；两失败均在其中，旧15条中其余13条未标。v3 485中标15、v4 128中标0；这说明规则还有误报/覆盖问题，需要新的独立审核，不能直接作为自动修复上线。[只读诊断与规则影响范围](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-diagnosis-v1/diagnosis.json)，代码SHA-256 `bb00456c859c59550ca92496ba48c8c2d902176322348dec634a208485abdea0`。

下一试验仅对既有v5输出中**未进入旧15条抽查**的锚点做30项离线挑战：纳入其它被guard标记的不同surface，再以冻结随机种子504从未标项目抽取对照，优先覆盖不同原始记录、每篇最多2个对照；保留每项source/job/span、kind、局部±300字符和guard状态，冻结清单与SHA后只发**一条批量豆包审核请求**。审核明确沿用抽取prompt的gene/protein/RNA定义，要求分别判断显式实体、强类型是否被局部证据支持；输出每项独立判断和简短理由。全30项另由确定性代码独立核原始行SHA、view SHA、span和guard复算。此集合富集疑难例，用于检验guard是否把未错类型过度降级，**不估计全库语义准确率，不改变旧13/15闸门**。若调用/独立核验失败保留原始请求和响应并继续暂停；即使挑战成功，生产恢复仍须新来源32视图holdout、来源平衡语义抽查≥90%、定位及请求原门槛全部通过。

06:10 UTC 挑战集冻结并独立原件回源PASS：30项（9个未审过的guard命中surface、21个未标对照），来自12篇来源记录；与旧15项按job/kind/surface互斥。输入SHA-256 `951c05f2c10ddc6d39eb59e9af55fd24c8552b43adbeb13799146698ca80135b`，[冻结输入](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-diagnosis-v1/challenge-v1/frozen-inputs.json)、[独立逐项原行/文本SHA/跨度/规则复算回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-diagnosis-v1/challenge-v1/independent-input-audit.json)。冻结器代码SHA-256 `03a3bd6d7642ddb1fdbf271bf79efa0fdff40c0d251d037021ec76fb00c87df8`，独立核查代码SHA-256 `b12ef9402287e237959b83f908a2827bff13ac39bbcaf16d97ba15a4330cc3bb`。下一步仅允许一次批量豆包语义审核，审核须覆盖30/30、记录每项kind判断；guard命中/对照的错误率只作诊断，不以富集样本的总分代替≥90%生产门槛。

06:11 UTC 批量审核器已冻结，代码SHA-256 `ceaaf815c0353ea13f5cdad39d5127e3b2fcd07014f608846b63f8b3c3e39c64`；仅允许对上述输入SHA发一条豆包请求，30项同一请求、无自动重试。审核prompt明确 protein/gene/RNA边界与“局部证据不足即kind不支持”，guard状态不传给审核模型，避免标签泄漏；结果分guard标记9项和对照21项分别报告，不计算富集挑战集的生产精度。账户本地共享预算仍由原 `Budget` 持久账本限制，原始响应、usage及实际模型别名保留；旧canary语义闸门保持暂停。

## 有界挑战结果与决策（2026-10-24 06:12 UTC）

豆包单次批量审核完成，模型返回30/30项、8,447个provider计量token，raw response与receipt已保存；独立脚本逐项核对输出索引、两组分母、response/receipt SHA与usage，差集0。[审核回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-diagnosis-v1/challenge-v1/receipt.json)、[独立输出对账](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-diagnosis-v1/challenge-v1/independent-output-audit.json)。9个未审过的guard命中中，审核仅判2个kind不支持，另7个kind得到支持；21个未标对照中20个被判显式且kind支持、1个kind不支持。guard目前**过宽**，不能据旧样本两失败都被命中而自动降级或投入生产。尤其±300字符的RT-PCR/mRNA词可能来自相邻段落，而目标本身在蛋白定位/表面蛋白语境；`LOC`符号在某些mRNA reference-sequence注释中的指代，审核模型前后判断不稳定。新挑战仍用相同可变豆包模型家族，审核不是金标准；富集的9+21也不能给全库精度估计。

两条旧失败的身份链没有错误：`Pdx-1`、`LOC283507`原行SHA、view SHA及精确span回源均PASS，故本轮观察为**类型解释与标注协议问题**。原旧15条13/15低于90%门槛，保持失败。审核manifest的“canary-v3 outputs only”仅是元数据字符串笔误，15条中的7个job ID全部属于v5，v3/v4交集0；冻结输入和旧审计结果不改，[溯源勘误回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/pmc-semantic-diagnosis-v1/provenance-correction.json)。

下一修订应先给审核方和抽取方同一份kind判定rubric，明确“基因符号出现在mRNA参考序列标题里”与“蛋白名在RT-PCR/蛋白定位混合段落”何时可强类型、何时必须`ambiguous_entity`；保留单项审核理由、要求不能确定时弃权。可把较窄的“mRNA表达检测列表”规则作为待复核提示，但本轮无独立金标，不能把任何规则作为自动纠错。新生产canary须从从未处理的PMC原始记录重新冻结32视图和来源平衡的语义抽查（例如每篇至多2锚点、预先覆盖gene/protein/RNA歧义），按原定位≤10%、请求失败≤20%、语义≥90%门槛独立验收；通过前PMC后续有界批与宽范围任务继续暂停，不为GPU占用率启动模型扩量。

### 下一版 kind 判定草案（未投产）

| 候选kind | 可支持的局部证据 | 应弃权/转待复核的情况 |
|---|---|---|
| `gene` | 该表面名称在文中明确作为基因/位点/等位基因或表达目标使用 | 仅凭邻近有mRNA或蛋白实验，不推断具体转录本或蛋白产物 |
| `rna` | 文中明确以该名称指代某个RNA/转录本，最好有转录本accession或构建体证据 | gene/locus符号只作为参考序列条目的标题组成部分，指代不清时不强标RNA |
| `protein` | 明确作为蛋白/亚型出现，或蛋白检测、定位、免疫染色、Western blot等同一局部叙述直接支持 | RT-PCR、mRNA表达、基因敲除或分化标志物列表本身不足以推断蛋白出现 |
| `ambiguous_entity` | 名称确实指向生物实体，但当前局部证据不能区分gene/protein/RNA | 保留原词面、来源坐标及歧义原因，不连接具体序列/结构身份 |

判定单位应是**具体出现位置**而不是全篇同名实体：同一符号可在不同句子表示gene、RNA或protein。审核上下文至少包括目标句和直接说明检测模态的邻句；若窗口跨不同结果段落，不能用远处的RT-PCR词否定本句显式蛋白定位。审核输出需把“实体是否显式”和“kind是否可证”拆开，并保留abstain/低置信度。以上是待审协议，不倒改历史标签或已有13/15分数。
