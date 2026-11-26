# PMC 的豆包实体提及能否稳定回连原文？

状态：**v4修复通过全新32视图holdout及独立定位/语义审计；v5互斥32视图批定位审计通过但语义抽查13/15未达阈值，后续批次与宽范围PMC队列均暂停。**v2首次holdout拒绝率10.44%超限；后续修复只用精确字符串锚点，不做归一化或放宽阈值。

## 问题与门槛

问题是：更明确地要求模型返回较长、唯一且精确的原文引句，并避免把医学缩写中的句点当作分句边界，能否让候选实体提及稳定定位到 PMC 原始文本？模型结果只作为候选，不表示科学实体身份或语义准确。

两个批次均限制为32次 API 请求、每样本一次尝试、最多8并发。保持现有双重限流与持久额度账本：本地上限450 RPM、900,000 TPM；账户控制台中的实际配额没有本地可验证证据。达到生产门槛需同时满足：请求失败不超过20%，且收到的可解析候选中，不能回连唯一原文位置的提及比例不超过10%。新原文批次是泛化验收；即使通过也只允许继续下一小批，不直接等同全库验收。

协议v2做两处限定改动：模型按每个类型/表面形式给一个代表证据，引句应包含一个且仅一个目标名称、在本输入内唯一，并尽量提供足够的局部上下文；解析器不在单字母或短学术缩写后的句点处分段。原始标点、大小写和文本均不做规范化，仍要求原文精确回指。可执行版本及冻结输入、binding、SQLite结果和receipt保存在 NAS7 任务目录；文档不复制原文或模型响应。

## Attempt 1：旧失败案例定位回放

UTC 2026-10-23，固定32条此前为 `partial` 或 `failed` 的 PMC 文本视图，覆盖旧错误中的重复引句、同一引句内重复名称和分句边界问题。调用前逐条回读原始 JSONL 行，原始行SHA、全文SHA及文本视图均匹配；32条来自32个来源记录。旧队列和回执未被覆盖，回放写入独立队列。

[输入manifest](/nas/nas7/AI4AI/experiments/data/20261023_ark_pmc_quote_precision_pilot_v2/frozen-inputs.json)、[binding](/nas/nas7/AI4AI/experiments/data/20261023_ark_pmc_quote_precision_pilot_v2/binding.json)和[receipt](/nas/nas7/AI4AI/experiments/data/20261023_ark_pmc_quote_precision_pilot_v2/receipt.json)记录冻结范围及结果。32次请求使用369,146个本地账本实际返回token；输出有11条完整、19条部分、2条失败；641条提及回连、44条被拒，拒绝率6.42%，请求失败率6.25%，达到预设门槛。同一32条输入的旧结果为546条通过、110条拒绝（16.77%）；这只是针对已知困难输入的复测，不能据此宣称新文献也通过。所有保留候选在程序中精确回指输入，独立抽账本检查确认原文行与视图SHA无误。

## Attempt 2：未处理原始文献 holdout

随后从旧生产游标之后选取32条从未入队的PMC原始JSONL记录，来自32个独立来源记录且至多每个文件2条；固定文本视图为每篇原文前24,000字符以内的一个片段。提交前逐条重读源行并复核原始行SHA、全文SHA、游标和视图边界。与旧生产队列的 job ID、asset ID 重叠均为0。完整清单见[holdout输入manifest](/nas/nas7/AI4AI/experiments/data/20261023_ark_pmc_quote_precision_pilot_v2/holdout-v1/frozen-inputs.json)，运行参数见[holdout binding](/nas/nas7/AI4AI/experiments/data/20261023_ark_pmc_quote_precision_pilot_v2/holdout-v1/binding.json)，输出见[holdout receipt](/nas/nas7/AI4AI/experiments/data/20261023_ark_pmc_quote_precision_pilot_v2/holdout-v1/receipt.json)。

32次请求消耗398,083个本地账本实际返回token，全部收到响应；18条完整、14条部分、0条失败。489条提及回连，57条因证据定位规则被拒，拒绝率 **10.44%**，较10%门槛高0.44个百分点。拒绝原因为27条 `quote_not_unique_in_source`、30条 `surface_not_unique_in_quote`。对输入源行、文本视图及所有通过项的引句和名称跨度做独立回环检查，错误均为0；这是引用定位门槛，不是语义正确率评估。

## API与执行边界

2026-10-23两次试验后，本地共享额度账本累计704次请求、6,490,906个实际返回token；其中703次收到计量响应，1次较早的传输失败保留50,956 token预留，实际是否计费未知。两次新试验共64次调用，没有401、403或429响应。凭证配置文件可读且权限为0600，调用程序加载密钥但从不打印或写入密钥。450 RPM/900,000 TPM是本地账本配置，不是账户控制台的实时余额或提供商侧配额；其他未接入共享账本的调用方也可能消耗账户额度。

## 判断与下一步

Attempt 1说明v2在已知失败集合上改善了定位拒绝率，但 Attempt 2 未通过预设门槛，故该修订**未通过泛化验收**。PMC 生产状态仍为暂停；本轮没有重试旧队列、没有放宽拒绝率门槛，也没有开始全量文献调用。

离线诊断显示新文献的剩余拒绝主要来自同一引句在输入中重复、以及模型给出的引句含有目标名称多次。下一轮需要进一步限制模型一次只返回一个局部提及并选择可唯一回连的上下文；修订后须使用另一批未处理原文做新的32条 holdout，继续使用原门槛。规则提取已有PMID、DOI和其他显式引用仍可独立推进，不依赖该模型任务。

## Attempt 3：规则化精确锚点修复与新 holdout

对 Attempt 2 的57个拒绝项离线逐项复核：可安全修复的只限于模型引句或同一引句内的表面名称有多个**完全相同的字面位置**。协议v3逐个列举所有引句命中和其中所有精确surface命中，全部保留为候选锚点，不择一；任何规范化、模糊匹配或无精确字面证据的项目仍拒绝。旧困难样本与holdout-v1仅用于开发诊断，规则冻结后另取32条未处理原文验证。

v3含7项单测，全通过；冻结prompt SHA为`56de128b…b1ecd`。新holdout来自32篇不同原始记录：17条完整、15条部分、0失败；518条保留锚点、56条拒绝，拒绝率 **9.756%**，0 API错误，32 calls / 422,478 实际token，达到≤10%拒绝及≤20%请求失败门槛。4个原始歧义项规则扩展为8个精确候选位置。该结果只验证定位门槛，不是实体语义准确率或全库覆盖结论。

## Attempt 4：协议绑定错误及隔离

第一版32视图canary在代码中误把v3 requester绑定到v1 prompt，执行22个请求后发现并终止；该attempt保留在`production-canary-v1/stopped-receipt.json`，不纳入验收、不重试其样本。账本实际支出21个完成计量调用、212,252 token；剩余1个请求预留/计量状态按共享账本记录。错误smoke版本因复用来源扫描器时自动把扫描候选写入执行队列，实际调用没有命中其冻结manifest样本，也隔离为失败尝试：1 call / 11,352 token，不纳入质量统计。

修复后先做真实单条smoke：独立执行队列恰为1条；原始JSONL偏移、原行SHA、全文SHA、文本视图均吻合；17条mention的segment id、segment范围、字符跨度和surface全部精确回源通过。provider prompt SHA与冻结v3一致，0拒绝、0请求错误，1 call / 11,790 token。失败attempt样本全部加入排除清单。

## Attempt 5：首个限量 canary

新的32视图canary使用独立扫描库和仅含冻结样本的执行队列，提交前校验协议版本、组件SHA和prompt SHA。32条视图来自19篇原始PMC记录、单一原始JSONL文件。完成后独立复核32/32原始行/全文SHA与原文offset/view；346个保留mention的segment id、segment范围、字符跨度和surface全部回源一致。结果为26条完整、6条部分、0失败；20/366个锚点被拒（**5.46%**），32 calls / 305,836实际token，API请求错误0，双门槛通过。另以固定随机种子抽15条已接受提及，由本 Codex agent 只读检查局部语境与类型标签，15/15看起来属于显式实体且类型合理；这不是数据清洗或模型调用，也不估计全体语义准确率。后续不扩大 Codex 逐条检查，语义验收改用独立豆包批量审计规则或用户抽验。独立审计见[canary-v2 audit receipt](/nas/nas7/AI4AI/experiments/data/20261023_ark_pmc_quote_precision_pilot_v2/production-canary-v2/audit-receipt.json)。

## Attempt 6：第二个互斥有界批次与模型语义spot-check

32个新视图来自19篇新原始PMC记录；与前序 canary 的asset ID和扫描失败attempt均排除。独立审计确认32/32原始行、全文SHA和offset/view回环一致；485条保留mention的segment ID、segment范围、surface字符跨度逐项回源有效。结果22条完整、10条部分、0失败；24/509条拒绝（**4.72%**），0 API错误，32 calls / 319,898实际token，双定位门槛通过。证据见[canary-v3 receipt](/nas/nas7/AI4AI/experiments/data/20261023_ark_pmc_quote_precision_pilot_v2/production-canary-v3/receipt.json)与[独立审计](/nas/nas7/AI4AI/experiments/data/20261023_ark_pmc_quote_precision_pilot_v2/production-canary-v3/audit-receipt.json)。

语义抽查由独立豆包 audit prompt 对固定随机种子的15个候选作一条批量请求（1 call / 3,760 token），不是 Codex 逐条判别。14/15同时判为明确实体且类型合理（93.3%，预设门槛≥90%）；1条“red wine”被指出是饮品混合物，不应作为分子实体，保留为误报案例。豆包 audit 使用同一可变模型别名，故不是独立模型家族或金标准；样本也不足以估计全库语义精度。证据见[semantic audit manifest](/nas/nas7/AI4AI/experiments/data/20261023_ark_pmc_quote_precision_pilot_v2/production-canary-v3/semantic-audit-v1/frozen-inputs.json)与[receipt](/nas/nas7/AI4AI/experiments/data/20261023_ark_pmc_quote_precision_pilot_v2/production-canary-v3/semantic-audit-v1/receipt.json)。前一批15条由Codex agent做过只读的有限语境检查；不把它当作生产语义验收，不再扩大Codex逐条检查，后续继续使用豆包批量审计或用户抽验。

## Attempt 7：v4协议修复与新鲜稳定性holdout

canary-v4的两条 `invalid_segment_id` 均由本地定位/恢复逻辑引起，非模型JSON schema错误。第一条是 `An. gambiae`：旧segmenter把“An.”句点作为句界，导致生物学名称落在分段边界；v4只在大写短属名后紧接小写种加词时保护句点，通用标题缩写如 `Dr. Smith` 仍正常切分。第二条是 all-rejected 恢复分支将未定位原始mention留在accepted列表；v4把它们仅放入rejected，逐项核算 `原始mention项数 = 已修复原始项数 + 未解决rejected项数`，生成的精确锚点数可以大于原始项数。失败响应实际已在attempt表保存raw response、SHA和usage；此前“未保存”的判断是查询范围不完整，已更正。

v4的12项回归测试通过；两条失败raw response与5条旧正常响应共7条离线重放全部通过，0次API调用，精确锚点回环有效。协议、segmenter和组件SHA见[protocol-v4-frozen.json](/nas/nas7/AI4AI/experiments/data/20261023_ark_pmc_quote_precision_pilot_v2/protocol-v4-frozen.json)及[离线回放receipt](/nas/nas7/AI4AI/experiments/data/20261023_ark_pmc_quote_precision_pilot_v2/repair-protocol-v4-replay-receipt.json)。

新的互斥holdout-v3通过启动断言，32视图来自14篇原始记录；排除此前537个已用asset ID且无交集。结果18条完整、13条部分、1条失败（`all_mentions_rejected`，raw response/SHA/usage完整持久化）；510个accepted anchors、34个rejected，拒绝率 **6.25%**，32 calls / 319,718账本实计token。独立审计确认32/32原始行offset、行/全文SHA及视图匹配，510/510锚点的span/surface/segment回环通过，32/32 API attempt均有response SHA与usage；没有 `invalid_segment_id`。错误项的原始响应保留且可复查，作为拒绝/请求失败分母计入，不伪装成有效输出。豆包语义audit为1 call / 3,842 token，14/15同时判为明确实体且类型合理（93.3%，≥90%门槛）。

## Attempt 8：v4互斥有界批次与语义闸门暂停

fresh holdout-v3的定位、响应持久化和语义门槛通过后，启动32条互斥原始视图，run ID为 `pmc-quote-anchor-expansion-v4-bounded-canary-v5-20261023`。样本来自17篇原始记录；排除了此前551个asset ID，prompt及冻结组件SHA通过启动检查，每个视图至多一次请求、并发8。批次完成18条完整、13条部分、1条 `all_mentions_rejected`；480个accepted anchors、41个rejected（**7.87%**），32 calls / 361,514账本实计token，定位拒绝率≤10%、请求失败≤20%的数值门槛通过。

独立审计确认32/32原始行offset、行/全文SHA与视图回环，480/480 accepted anchors精确落在对应segment中，32/32 attempts均有raw response SHA和usage。唯一失败请求的raw response、SHA和usage均持久化；未出现 `invalid_segment_id` 或响应证据缺失。证据见[canary-v5 receipt](/nas/nas7/AI4AI/experiments/data/20261023_ark_pmc_quote_precision_pilot_v2/production-canary-v5/receipt.json)与[独立审计receipt](/nas/nas7/AI4AI/experiments/data/20261023_ark_pmc_quote_precision_pilot_v2/production-canary-v5/audit-receipt.json)。

本批独立豆包语义audit使用15条accepted anchors、1次请求、4,111 token，仅13/15同时判为显式实体且kind合理（**86.7%**），低于≥90%门槛。两个不通过项均提示实体层级/类型不清：`Pdx-1`不能从局部语境区分蛋白与gene/transcript；`LOC283507`是gene/locus标记而非明确RNA分子。该小样本不是总体精度估计，但按预设闸门必须暂停下一批；不通过后不换seed重抽来规避。记录见[semantic audit manifest](/nas/nas7/AI4AI/experiments/data/20261023_ark_pmc_quote_precision_pilot_v2/production-canary-v5/semantic-audit-v1/frozen-inputs.json)与[receipt](/nas/nas7/AI4AI/experiments/data/20261023_ark_pmc_quote_precision_pilot_v2/production-canary-v5/semantic-audit-v1/receipt.json)。当前所有后续PMC有界批和宽范围队列均暂停，直到语义分类规则通过新的冻结开发/holdout方案；不能把本次定位门槛通过等同语义门槛通过。

共享Ark预算账本会包括此处失败attempt和之前任务池调用；以上各批token用量以各自binding前后差额为准，不能用账本总额归因给PMC本实验。提供商账户剩余额度仍无法从本地读取；450 RPM / 900,000 TPM仅为本地限流设置。

