# 原始数据整理工作清单与验收

> **冻结快照：**最后更新 2026-10-25 UTC，按旧六阶段口径编写。当前数据分层见[四层数据基建](../../../data_lake/design/layers.md)，当前 L1 进度见[转换推进与验收](../data-lake-20261115/01-source-records/snapshots/20261103-conversion-progress.md)。

这页是人工维护的**验收清单**：先看“优先工作与验收包”知道下一步要交付什么，再看“逐来源覆盖清单”判断哪些来源仍有缺口。[42 个来源的 LLM 分流](03-standardization/20261023-llm-routing.md)列明语义处理与规则处理的任务边界。它不随运行自动更新；当前执行进度请看[实时管线](20261025-pipeline.md)。

**A01 来源分母口径（2026-10-24）：**第一步只按[raw 已登记来源](../raw-20261115/raw.md)及其专页所写的具体交付范围核验；[G0/G1 工作队列](g0-g1-source-queue.csv)是调度和发现清单，不能替代来源分母。固定样本、部分交付和已落地的采集视图按登记范围计量，不因未覆盖上游全库而把已登记文件判为 G0 失败。[AFDB50作者v3三表](../raw-20261115/datasets/afdb50-v3-cluster-mapping.md)已定位且G1独立全表格式审计通过，但无发布方哈希；[AlphaFold恢复原包](../raw-20261115/datasets/alphafold-restored-archives.md)的待对账计划项仍未闭合。[STITCH历史字节数](../raw-20261115/datasets/stitch.md)和[PubMed历史记录数](../raw-20261115/datasets/pubmed.md)与本轮实测的口径差异仍需解释，但当前实测源文件及原生解析各有独立审计。[SPICE 2.0.1](../raw-20261115/datasets/w1-nonprotein.md)在独立目录恢复的完整HDF5已与Zenodo发布MD5匹配；全量G1独立审计113,986组，122组review，owner目录仍未落成。[bioRxiv API](../raw-20261115/datasets/biorxiv-abstracts-api-partial.md)第308页另已核对源SHA和JSON，G0通过，但3个重复DOI/version保留G1复核且原采集状态未验收。NAS4 `raw/` 的 19,509 个落盘文件已有 G0 内容指纹；Expression Atlas 四份 H5AD 的截断属于原件质量与 G1 解析缺口，不是路径或文件哈希未登记。以上不代表各源G1全部接受、实体关系或 D1 发布完成。

**覆盖范围已扩大，2026-10-23 10:06 UTC：**42项是先前登记的来源单元，不能再作为“全部原始数据”的固定分母。NAS4新根实际`raw/`共19,509文件、1,227,075,372,073逻辑路径字节；`human-dna`/`human-rna`的19,382个交付路径与manifest逐项大小一致，另发现旧清单未单列的9个上游来源/来源包，以及两个聚合交付视图。全部19,509文件的本地SHA256已读取，1,000个带上游MD5的文件全部匹配，独立清单审计差异0、13个跨来源抽样重算SHA匹配。[新增来源与物理范围](../raw-20261115/datasets/nas4-supplemental.md)、[G0/G1执行与失败修复](../../experiments/records/20261023-all-source-g0-g1.md)。这完成NAS4落盘物理范围和本地内容指纹，不代表九个新增来源均已完成G1或数据清洗；没有上游MD5的文件也未得到外部内容同一性证明。

[G0/G1 来源工作队列](g0-g1-source-queue.csv)现列历史42项、NAS4新增9项、发现式登记的2个项目派生候选、NAS1 W1原11个非蛋白来源ID及新增4个独立本体/通路/互动观察视图，以及bioRxiv API、PMC OA两套文本部分采集视图和一套有界 Europe PMC API 诊断探针，共71行；标出规则/文本LLM语义路线、执行池和待核验状态。这是**动态清单，不是全部来源已发现或已解析的完成率**；新增4项只登记独立的GO本体/Reactome反应或互动事件范围，蛋白注释与参与方身份仍暂缓；项目预测标签/结构不冒充外部原始来源，聚合交付视图不另占来源项，诊断探针不冒充新论文数据集，其他存储域的发现式扫描会继续增补。

队列中的`g1_state`是当前最细可证实的**原生格式阶段**：如`native_parse_audited_types_only`仅限CrossDocked `.types`，`partial_available_scope`仅限可读原包，`unlocated`表示原件未找到。它不等于G0/G1全数据集验收，更不等于实体关系或D1准入；每项以相应回执和来源文档解释实际边界。

状态核对：**2026-10-24 04:50 UTC**。原登记42项（35条来源说明与7类核酸来源）之外还有后续发现的NAS4来源和交付视图，不能用42作已验收分母。ZINC20 2D、3D已完成冻结原始范围的规则解析和独立最终输出审计：2D 8,550/8,550文件、3,860,620,052行；3D 49,799/49,799原包、810,395,542行；分别重核17,100/99,598份正式输出SHA，均匹配。两套NAS1续跑服务因分片COMPLETE正常退出。PubChem CID-SMILES仍RUNNING；PMC宽范围豆包队列因语义抽检不达门槛保持暂停。以上是来源阶段进度，跨来源实体关系、科学质量与D1准入未全量验收。证据见[ZINC20最终覆盖审计](../../../experiments/20261024-zinc20-final-coverage/PLAN.md)与下列来源表。

**并行规则来源，2026-10-23 08:33 UTC：** STITCH四表全量解析、独立源/Parquet审计和精确ID候选覆盖/歧义统计均完成；link→chemicals命中7,018,601,644/7,019,540,872行，byte-span独立抽核通过，全部仍为候选关系而未合并实体。原始文件实测合计 **287,864,706,853 B（287.865 GB）**，而原始总表及专页历史登记为36.02 GB，少 **251,844,706,853 B**（按十进制GB约7.99倍登记值）；这是文件stat与历史登记的差异，不据此推断原始版本完整性。逐表字节数、EOF、ID统计与审计状态见[STITCH四表实验](../../experiments/records/20261023-stitch.md)。这些进度不代表实体身份或D1准入验收。wwPDB来源解析与显式accession投影已全量独立审计通过；PPIRef、AlphaFold Swiss-Prot CIF v4状态见各自实验，具体证据见[wwPDB实验](../../experiments/records/20261023-wwpdb-source-map.md)、[PPIRef实验](../../experiments/records/20261023-ppiref-source-map.md)。

## 本轮范围与完成定义

本轮覆盖全部现有原始来源，按质量优先逐步推进到**可追溯的实体与关系底座**。取消 D0 回连。本清单不把第 05 层 SFT 样本构造或第 06 层训练准入列作拓扑阶段的交付要求；v1 已取消 CPT＋SFT 数据路线。

全库验收必须覆盖登记清单与新增发现的每条实际落盘来源，并解释未定位、权限、损坏和缺失。存在阻塞时只能验收明确范围的子集，不能宣称全库完成。以下原42项为35条来源说明加7类核酸来源，是历史登记单元，不是42份互不重叠的独立下载；NAS4另发现9个待独立核验的上游来源/来源包及两个聚合交付视图。归档、恢复包和同源视图需要去重；后续发现的新来源继续补入，不以当前数字限定“全部现有”。

状态使用：**待接入**＝本清单尚无足以验收的本轮产物；**部分完成**＝仅部分范围或阶段有证据；**处理中**＝当前观察有工作进程；**暂停/阻塞**＝列明原因；**阶段已验收**只适用于明确分母和产物。历史原包交付、旧抽样审计不自动算本轮全量关联完成。

## 优先工作与验收包

| ID / 优先级 | 工作包 | 当前状态 | 下一步与交付物 | 可勾选的验收条件 |
|---|---|---|---|---|
| A01 / P0 | 冻结已登记来源的原件范围 | 部分完成：NAS4 `raw/` 19,509/19,509落盘文件已核G0；AFDB50三表G1格式通过；SPICE/PubChemQC与发布方哈希相符，SPICE G1独立审计后122组review；bioRxiv API第308页G0通过但重复键G1待复核；AlphaFold恢复计划未对账；STITCH/PubMed历史量与实测差异待解释 | 按raw总表逐源关闭剩余缺口；SPICE须处理122组review及owner落点对账，每项明确已落地范围、计划范围和同源视图，不以G1或上游全库覆盖代替G0 | 每条已登记来源有版本、文件分母、路径/内容证据及缺口账本；部分交付只在其明示范围内验收。 |
| A02 / P0 | Swiss-Prot 蛋白身份与注释 | 原DAT 575,748条解析及对照通过；全局身份仍待验收 | 复用解析，核对accession、序列、物种、功能证据；保留次级ID歧义 | 全量来源记录可回查，主次ID与冲突账本完整；不得只以相同序列合并身份。 |
| A03 / P0 | BioLiP 多参与方关系 | 989,058条来源注释；与Swiss有局部跨源桥接 | 核验受体/配体实例、序列—坐标对应、引用与关系类型 | 所有注释分为通过/待复核/失败；多参与方完整；缺失文件、坐标未核验显式可查。 |
| A04 / P0 | BindingDB 实验关系 | 全量回查及Swiss字面证据桥完整性通过；6,890链诊断、5,501多链行核验完成，未发现精确跨链对应；身份与实验质量未验收 | 对5,501次锚点共享的一个签名按来源引用分层核对身份/构建体；保留37链编号歧义，补配体与实验质量验收 | 记录分母闭合；Kd/Ki/IC50不混并，不等号保留；实体无法唯一匹配时隔离。 |
| A05 / P0 | Ensembl、Rfam seed、JASPAR curated | Ensembl四文件关系投影完整性复验通过；1,057条GTF无FASTA链接已有全量规则缺口账本；完整来源验收未完成；其余待专用关联适配 | 保留24,027条范围未匹配、核对四文件发布范围与1,057条缺口原因；补原始读取与剪接核验，再接家族/motif关系 | assembly/物种/坐标约定明确；范围完整；家族和motif不误作唯一实体。 |
| A06 / P0支撑 | 实验结构核验入口 | wwPDB/PPIRef有来源登记，尚无本清单的全量关系验收 | 建立实验结构—链—序列—组分映射；保留各结构版本 | 结构成员可读取，链/残基映射可复验；实验和预测来源严格区分。 |
| A07 / P1 | PubChem 编号—名称—结构 | 2D的v10候选登记359/359来源、124,664,206条；月度SDF 242文件全量规则处理；CID辅助表正在运行，3D可读范围与原包分母待对账 | 接入v10监控与全局查询，继续CID/3D规则投影及跨表关联；身份、盐/立体和构象关系另验收 | 每个冻结输入文件有回执，结构策略版本固定；盐/立体/构象差异不无条件合并。 |
| A08 / P1 | 文献身份与实体证据 | PMC宽范围队列暂停。v4窄修复经12测试、2失败raw+5旧正常响应离线重放通过；fresh holdout-v3：32视图，510 anchors/34拒绝（6.25%），原文与响应独立审计通过，豆包语义14/15（93.3%）。canary-v5定位门槛通过：32视图、480 anchors/41拒绝（7.87%），32/32原文与响应审计闭合、无invalid_segment_id；但语义audit仅13/15（86.7%），低于90%门槛，故后续批次与宽范围队列均暂停。类型问题涉及Pdx-1的gene/protein区别及LOC283507的gene/locus与RNA层级。详见[豆包PMC定位试验](../../experiments/records/20261023-pmc-doubao-pilot-v2.md)。 | 先冻结并验证能区分分子实体类型/层级的语义判定方案，再用新鲜holdout重新验证；未通过前不得启动新PMC有界批或宽范围批。定位门槛仍为拒绝≤10%、请求失败≤20%；semantic audit≥90%；任何本地locator错误或响应证据缺失立即暂停 | 完整/部分/失败分开；分母闭合；accepted候选有原文定位；错误attempt保留raw证据并隔离；locator与语义验收均通过后才继续。 |
| A09 / P2 | 扩展来源逐项覆盖 | UniRef/TrEMBL解析完成，广覆盖来源关联未完成 | 按下表补齐未接入来源，优先补P0/P1实体证据缺口 | 每来源单独过解析与关联门槛；不以大库行数掩盖未接入来源。 |
| A10 / P3 | 网页与通用文本补充 | 有限FineWeb队列，非全库 | 优先完成高质量来源，再安排网页全量范围、相关性和去重 | 保留领域覆盖与拒绝账本；不得仅按总分Top-K替代覆盖核验。 |
| A11 / 跨阶段 | 统一实体、关系和查询契约 | 部分来源SQLite/Parquet可查，尚无全局发布 | 稳定键、来源节点、表示节点、关系/观测、证据、冲突账本和查询入口 | 实体→来源/观测、观测→全部参与方双向可查；模型候选不可混入确认身份。 |
| A12 / 最终验收 | 冻结原始数据关系底座 | 未完成 | 全来源覆盖矩阵、产物manifest、代码/规则版本、完整性审计及查询案例 | 下方阶段门槛全部满足；阻塞未解决则仅标部分覆盖，不发布全库完成。 |

CPU规则支路和豆包文献支路可并行；P1文献运行不表示P0已做完。优先级是新增工作的选择顺序，不是当前资源占用量。当前首要缺口：A01已登记原件的上述未闭合项、A03结构核验、A04实验关系、A05核酸关联；A08为已运行支路的故障修复。

**A04 补充核验，2026-10-23 00:38 UTC：** 3,238分片及8,984,698,089字节原始TSV逐条复核通过，原3,226,651规则通过/10,401隔离不变。3,514,837靶标链中3,136,811同记录双证据、276,111仅编号、10,985仅序列、6,853证据分指、70,815无精确证据、13,262来源隔离；编号歧义37链、序列歧义144,712链均保留。14项测试、142产物摘要、11,419签名独立重算及15项完整性检查通过，六类查询可回查参与方/测量。候选桥已退出，无模型调用、无身份合并；物种/构建体、配体与实验质量仍未验收，A04不整体勾选。证据见[BindingDB—Swiss候选证据桥](../../experiments/records/20261023-bindingdb-swiss.md)。

**A04 补充核验，2026-10-23 01:06 UTC：** 固定15签名/6,890链完成规则诊断，18项测试、6,890次原文回查、34,450字段定位及全部32组目标比较独立复算通过。6,853分指链中5,531链的两侧Swiss taxid集合不相交，其中5,501来自多链记录；37编号歧义链的主引用同时落在两条Swiss来源的次级accession位置，全部目标保留。初次新解析器错误纳入OX证据注释数字的失败已保留，v1.1只修正token边界，未放松阈值。任务已退出，模型调用/身份合并均0，PMC仍暂停；A04不整体勾选。下一步核对链级归属，详见[分指与歧义诊断](../../experiments/records/20261023-bindingdb-conflicts.md)。

**A04 补充核验，2026-10-23 01:33 UTC：** 5,501个多链且两侧taxid不相交的锚点均为同一个签名、链槽位2；所在5,501行共16,502次链出现、10签名、12条Swiss来源目标。原文23,876,564字节、242,032字段定位、11,001对同链对应及全部图性质独立复核通过，跨链对应0，暂不支持简单换序修复。18项测试包含全部512种三链图；715次伴随链序列歧义保留。任务已退出，生产与前序产物未改，模型调用/身份合并0；PMC继续暂停、A04不整体勾选。下一步按该重复签名的来源引用核验身份与构建体，详见[链级诊断](../../experiments/records/20261023-bindingdb-chains.md)。

## 当前明确的暂停项

PMC在本次核对时为 `QUALITY_OR_PROVIDER_PAUSED`：累计335完整通过、249部分通过、56失败，共640文本片段任务，不能算640篇论文。最近512请求中7次整次失败；可解析结果中6987条提及通过、996条拒绝，拒绝率**12.48%**，超过10%门槛。下一步应诊断拒绝原因和长上下文表现，维持原门槛并验证修复，不通过放宽门槛将失败包装成成功。此文档任务未重启该支路。

证据：[状态](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_ark_priority_pmc/state.json)、[提及质量](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_ark_priority_pmc/mention-quality.json)、[批次历史](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_ark_priority_pmc/observations.jsonl)。实时文件会更新，历史批次保留时间与计数。

**A08 补充核验，2026-10-22 18:02 UTC：** 本地 Qwen recovery 首批仍为13通过、19失败、1,033 pending，失败率59.375%，保持暂停。离线冻结重放核对32份响应哈希、29份完整响应结果全部一致；830个完整响应 mention 项中93个拒绝，其中58个精确表面词跨越分句边界（涉及5请求），其余为非原文表面词、词边界、错片段、ordinal或kind问题；另3请求生成截断。7项合成诊断测试通过，不代表模型语义或修复方案通过。零新增模型调用，未修改旧结果或放宽门槛。证据与固定8视图的后继方案见[失败诊断报告](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_pmc_failure_diagnostic_v1/REPORT.md)；后继试验尚未执行，全部结果仍为candidate。

**A08 补充核验，2026-10-23 00:01 UTC：** 独立v2位置协议的21项合成测试通过；八个冻结开发视图的六份完整旧响应中，104个surface（按视图去重）可枚举243处精确位置，含5处跨原分句边界，独立枚举一致；两份截断原样保留。仅验证定位机制，真实v2模型质量未测试。旧本地支路缺少可核验的累计token预算和预留机制，未将模拟账本当作新增额度；新增调用和候选均0。旧13/19/1033、32 attempts、生产代码及Ark计账不变，两支路继续暂停。下一步先核验既有预算契约，再接真实driver并执行固定八视图试验；不得自动扩量。证据见[离线修复验证](../../experiments/records/20261022-pmc-selectors.md)。

## 逐来源覆盖清单

**A07 补充核验，2026-10-23 07:38 UTC：** 五个未完成2D来源的1,343,187条后缀已接续，五源原始SDF的SHA、字节、分片和`needs_review`独立审计通过；v10候选登记覆盖359/359来源、124,664,206条候选记录、42,525条需复核，七源只读查询及21次原文回查通过，旧生产未改。这里仅勾选“2D原始来源规则解析与溯源分母”，不勾选跨表分子身份和D1准入。09:32 UTC CPU只读监控已固定接入v10回执，仍保留旧生产352/359的独立口径。详见[五源接续与登记](../../experiments/records/20261023-pubchem-remaining.md)和[监控接入](../../experiments/records/20261022-pubchem-monitor.md)。

**A07 补充核验，2026-10-22 23:31 UTC：** CPU只读监控已接入固定v9登记，每轮验证365项元数据摘要，分别呈现旧生产352/359与候选354/359；剩五来源1,343,187条，两恢复来源980,395条可查询。10项测试及独立元数据分母核验通过；首个回执格式失败保留，按证据类型修复后接入。旧代码、metadata及60秒频率不变，外部调度器PID/窗口未变；旧快照过期告警继续显示，管线页面生成器仍未接入新字段。本轮新增解析和模型调用均0，全部仍为candidate。证据见[监控接入](../../experiments/records/20261022-pubchem-monitor.md)。

**A07 补充核验，2026-10-22 23:01 UTC：** v9新增10,459条规则通过候选、0新增隔离；与v8前缀合为490,459条/427条needs_review，真实EOF通过。新恢复登记354/359、123,321,019条/41,734条needs_review；相对v7的70,459条/1条增量包含上一轮60,000条/1条，本轮未重算。47项测试、50分片闭合审计、新后缀88,013,199字节回查及两恢复来源99分片/980,395条独立消费核验通过。任务已退出、七锁可同时取得，旧代码与metadata未变；旧自动统计仍352/359，剩五源1,343,187条。全部为candidate，PMC保持暂停、模型调用增量0。详见[EOF与候选登记](../../experiments/records/20261022-pubchem-eof.md)。

**A07 补充核验，2026-10-22 22:31 UTC：** 独立v8固定范围新增60,000条，59,999条规则通过候选、1条5秒超时隔离；所选来源合并480,000/490,459条、427条needs_review，剩10,459条，保持PARTIAL_CANDIDATE。28项测试、48分片全部记录边界/分母及新后缀406,203,165字节原文/Parquet/隔离账本独立审计通过；进程退出、七锁可用，旧生产代码及metadata未变。恢复登记仍353/359，本次后缀尚未登记，六文件真实余量1,353,646条；不能把本范围终点当EOF。PMC继续暂停，新增模型调用0。详见[部分接续记录](../../experiments/records/20261022-pubchem-partial.md)。

**A07 补充核验，2026-10-22 22:01 UTC：** 已登记上一轮合并清单并建立独立查询入口；359来源中352份完成回执继承、1份恢复文件核验、6份未完成。恢复口径为123,250,560条、41,733条needs_review；相对旧统计的59,936条/57条增量均来自上一轮，本轮新增解析0。查询仅覆盖恢复文件489,936条，保留145条needs_review（1条超时）；15项测试、49分片全记录边界/计数审计、5处原文字节回查及独立消费核验通过。旧生产metadata/代码未改，七锁可用、任务已退出，PMC继续暂停。候选恢复登记不是全局实体身份验收；详见[恢复登记与查询记录](../../experiments/records/20261022-pubchem-registry.md)。

**A07 补充核验，2026-10-22 21:36 UTC：** 旧池成员在v6发送任何信号前变化，初次尝试按身份门槛停止；其后旧65个PID全部消失，退出原因未明。v6.1以空池、七锁、未变checkpoint重新冻结并接续一个来源，新59,936条中59,879条规则通过候选、57条隔离（1条超时），与旧430,000条合为489,936条、145条needs_review，EOF与分母闭合。23项测试、独立原文/Parquet/账本审计和进程退出检查通过。旧生产仍352/359，七个BUILDING为遗留状态；新合并清单尚未注册全局查询，不能直接把旧统计改为353。详见[交接与接续记录](../../experiments/records/20261022-pubchem-handoff.md)。

**A07 补充核验，2026-10-22 21:02 UTC：** 单文件v5固定10,004条经顺序读取、10,000+4原生Parquet分片及提交后退出恢复，两分支结果一致；每分支10,002条规则通过候选、2条5秒超时隔离，15项测试及独立产物审计通过。试验进程组已清空，生产state/progress、分片数及旧worker身份未变，生产仍352/359、未增加行数。已确认旧64-worker共享池不能按单worker安全交接；正式剩余范围入口及整池锁交接尚未执行。证据、吞吐与边界见[单文件流式验证](../../experiments/records/20261022-pubchem-stream.md)。

**A07 补充核验，2026-10-22 20:32 UTC：** 原生Parquet v4固定范围通过：166个旧分片、1,660,000条序号/字节范围/状态分母闭合；28条后缀经过暂存后和提交后两种中断，均与对照及v3.1结果逐字段一致。12项合成测试通过，历史14条结果写读一致、7条timeout仍隔离。每个对照/恢复分支的合并清单为1,660,028条、1,034条needs_review，均标PARTIAL_CANDIDATE。7个未提交暂存保留，65个试验相关PID已退出；生产仍352/359，未增加生产行数，未交接锁。当前入口只消费固定manifest，生产流式接续和进程池退出影响仍待核验。证据见[Parquet后缀验证](../../experiments/records/20261022-pubchem-parquet.md)。

**A07 补充核验，2026-10-22 20:06 UTC：** 7个未完成文件共32,393,447,948字节完成全源SHA与checkpoint边界核验；166个旧分片元数据的1,660,000条分母闭合，最后分片70,000条原文SHA匹配。固定28条在7次提交后进程退出、恢复后与不中断对照完全一致；v3.1的16项测试通过。初版NAS只读描述符排他锁探测失败已保留，修订测试通过；7个生产锁仍被旧worker持有。生产仍352/359，未增加落盘行数。影子结果为candidate，不能替代原生Parquet续写或生物身份验收；生产锁交接未执行。证据及下一步见[断点接续验证](../../experiments/records/20261022-pubchem-checkpoint.md)。

**A07 补充核验，2026-10-22 19:31 UTC：** 承接[七文件停滞诊断](../../experiments/records/20261022-pubchem-stall.md)，固定14条完成独立超时隔离验证：7条在5秒期限后隔离并保留原文/位置/SHA，随后7条控制完整结果与原解析器一致；10项合成测试通过，37.23秒真实输入试验及8个解析子进程均已退出。原生产代码、359文件state/progress和分片数量不变，生产仍352/359，7个旧worker存活；PMC继续暂停，新增模型调用0。该探索性固定集不证明化学无效、语义精度或生产接续已通过。下一步先验证checkpoint、全源SHA与锁交接，详见[隔离验证记录](../../experiments/records/20261022-pubchem-timeout.md)。

**A05 补充核验，2026-10-22 18:30 UTC：** Ensembl四文件共11,918,540条既有投影经独立审计，495项哈希、241对输入/输出分片分母、16项完整性检查及四组关系/证据双向差集全部通过。669,547条FASTA转录本记录中645,520条同源字段一致、24,027条未匹配；未匹配的stable ID均不在GTF声明中，contig均不在冻结DNA范围内。另有1,057条GTF转录本无FASTA链接，原因待核验。node-3普通账号对4/4原始路径均无读取权限，与原始登记一致；本次未重算原始文件SHA或执行剪接比对。全部仍为candidate，不标为生物身份确认或全来源验收完成。证据、9项测试及边界见[独立审计记录](../../experiments/records/20261022-ensembl-audit.md)。

表内“待接入”不否认历史上存在下载或抽样处理，只表示本次尚无充分的全量关系验收依据。各来源的范围、路径、历史交付状态以所链接专页和[原始总表](../raw-20261115/raw.md)为准。

| 登记来源 | 优先级 / 工作包 | 当前可确认阶段与主要缺口 |
|---|---|---|
| [FineWeb-Edu sample-10BT](../raw-20261115/datasets/fineweb-edu-sample-10bt.md) | P3 / A10 | 固定样本，不代表全库。G1全量索引与独立审计通过：14/14 Parquet、9,672,101行、28,518,193,415 B、0失败/空ID；源SHA、分母、Parquet行数与首中末ID/URL/WARC路径/元数据/行定位均相符。保留原文的可检索定位，不复制或改写全文。[实验记录](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261023_fineweb_edu_native_g1/record.md)。 |
| [FineFineWeb](../raw-20261115/datasets/finefineweb.md) | P3 / A10 | G0冻结并完成G1原生索引、独立审计：5,220/5,220 JSONL、2,383,968,495,019 B、521,777,947条、0失败/隔离，索引95,250,440,252 B。逐文件SHA、EOF、物理行/字节及输出行数相符；隔离行位置核验；每文件首中尾字段、文本哈希与locator回环通过。只建原文定位索引，不复制全文；Health/Medical重叠和重复ID留待独立分析，未合并。[实验记录](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261023_finefineweb_native_g1/record.md)。 |
| [PMC / Common Pile](../raw-20261115/datasets/pmc-common-pile.md) | P1 / A08 | G1解析与独立审计通过：17/17 JSONL、165,123,099,723 B、4,068,867有效行、0隔离/失败；全源SHA/EOF、逐文件Parquet行数及首中末ID/metadata/text/字节区间/文本span回环均相符。[实验记录](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261023_pubmed_native_g1/pmc-native-g1-record.md)。 |
| [peS2o v3](../raw-20261115/datasets/pes2o-v3.md) | P1 / A08 | G1全量45,200,821行独立闭合，S2AG 34,137,540、S2ORC 11,063,281。S2AG显式DOI/PMCID规则桥到PubMed文章自身ID 10,716,779条、PMC CommonPile严格PMCID 39,031条；源键196文件逐行独立复算、两目标全量多重集0差异。167,054组同一来源键命中多个PubMed原始locator、50个DOI/PMCID双键目标不一致，均保留歧义不合并；598个非法DOI有逐行拒绝账本。S2ORC全量无`external_ids`，且两来源document ID交集0，不能继承S2AG外部键。正文语义与科学身份仍未验收。[规则桥与回执](../../experiments/records/20261024-pes2o-literature-exact-bridge.md)。 |
| [PubMed](../raw-20261115/datasets/pubmed.md) | P1 / A08 | G1全量解析与独立审计通过：1,616 XML / 502,949,121,207 B / 45,381,416条、0失败；SHA/EOF、独立XML计数、逐文件Parquet行数及首中末字段回环全部相符。其中45,381,200 `PubmedArticle`、216 `DeleteCitation`。历史登记41,088,825条，差额4,292,591待对账；不能直接判为重复或解析错误。保留PMID、标题、摘要段落、ArticleId及文件内序号，不合并更新或解释删除语义。[实验记录](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261023_pubmed_native_g1/record.md)。 |
| [bioRxiv / Europe PMC](../raw-20261115/datasets/biorxiv-europe-pmc.md) | P2 / A09 | G1文章定位及摘要字段已全量独立审计：350/350页、700/700源文件、1,371,938,313 B、349,072/349,072记录；所有response SHA与sidecar一致，记录对象逐条回读相等，摘要span核验通过。仅是摘要索引视图，不是全文；不做语义判定或实体合并。[记录](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261023_biorxiv_native_g1/record.md)。 |
| [UniRef50](../raw-20261115/datasets/uniref50.md) | P2 / A09 | 原始解析及38,840,027条FASTA→代表accession逐行审计通过；只验收来源声明的cluster→representative候选边，不证明cluster全成员身份或全局实体同一。[审计证据](../../experiments/records/20261023-uniref50-links.md)。 |
| [UniProt Swiss-Prot](../raw-20261115/datasets/uniprot-swiss-prot.md) | P0 / A02 | 575,748条原DAT解析及独立对照通过；全局身份与注释证据验收待完成。 |
| [UniProt TrEMBL](../raw-20261115/datasets/uniprot-trembl.md) | P2 / A09 | 149,430,635条原始DAT解析完成；保留unreviewed，跨来源身份未全量核验。 |
| [wwPDB mmCIF](../raw-20261115/datasets/wwpdb-mmcif.md) | P0支撑 / A06 | 原源解析阶段已闭合：259,351/259,351文件及32个独立原始样本抽核通过；`_struct_ref*`原生引用全量投影259,351/259,351文件，逐行闭合与64文件独立原文抽核通过。128处accession值冲突、45处无效区间保留；跨来源身份、结构科学质量仍待分别验收。[来源解析](../../experiments/records/20261023-wwpdb-source-map.md)、[显式ref投影](../../experiments/records/20261023-wwpdb-explicit-accessions.md)。 |
| [AlphaFold Swiss-Prot CIF v4](../raw-20261115/datasets/alphafold-swiss-prot-cif-v4.md) | P2 / A09 | 原源解析542,378/542,378及文件名accession→Swiss-Prot DAT候选桥542,378/542,378行均独立闭合。桥接有542,277候选边：540,393 exact、343/279两种连续片段关系、1,262 mismatch；118结构行无候选，17行有多候选。非exact/多候选均保留，不作全局实体合并；预测结构质量及训练准入仍未验收。[来源解析](../../experiments/records/20261023-afdb-swissprot-map.md)、[accession桥](../../experiments/records/20261023-afdb-swiss-accession-bridge.md)。 |
| [AlphaFold 47 蛋白组](../raw-20261115/datasets/alphafold-47-proteomes.md) | P2 / A09 | 来源解析及独立coverage/hash finalizer通过：1,107,224/1,107,224文件、128源文件独立重读哈希一致；文件格式配对闭合。预测结构质量、跨来源身份与训练准入未验收。[证据](../../experiments/records/20261023-afdb-47proteomes.md)。 |
| [Proteina 官方训练索引](../raw-20261115/datasets/proteina-training-index.md) | P2 / A09 | 五成员ZIP全包CRC/字节/语法审计通过；主索引20,874,485 ID与聚类成员、主FASTA非空记录一一对应，2,094,880代表与空标头一一对应；d_FS的588,318 ID中484,225不在主索引，不能当子集。结构实物和训练划分未验，索引不当作新增结构。[证据](../../experiments/records/20261023-proteina-index.md)。 |
| [AlphaFold 原始归档分片](../raw-20261115/datasets/alphafold-original-archives.md) | P2 / A09 | 原始归档对象字节完整性通过：1,520/1,520 source.tar、74,236,965,376 B全部读到EOF，SHA与download.json声明一致；独立核1,520 receipt/源stat及24个分层样本复读通过。仅验收归档字节，不代表tar成员、结构解析或实体桥接。与恢复视图分开计。[实验正本](../../../experiments/20261023-afdb-raw-tar-integrity/PLAN.md)。 |
| [AlphaFold 恢复原包](../raw-20261115/datasets/alphafold-restored-archives.md) | P2 / A09 | 三机恢复视图105,816条、3,184,087,244,288 B manifest/长度对账通过；107,336个原始/恢复路径独立对账、SHA声明跨视图重复0、24/24内容SHA抽核通过。控制面pending计划身份仍因权限未对账，且当前字节总量较旧heartbeat多265,842,480,640 B。 |
| [FoldComp AFDB-v4 D21M](../raw-20261115/datasets/foldcomp-afdb-v4-d21m.md) | P2 / A09 | Parquet载荷G1已闭合：340/340 shard、17,016,219/17,016,219行到EOF、47,925,494,371 blob bytes，0读取错误；全量receipt/output SHA+gzip CRC+行数及340源stat独立核验通过，3 shard抽样138,048行blob SHA复算匹配。已安装 17,016,219 个载荷的全量结构解码、214,683,829 行 index/lookup 全读及已安装载荷直接联查已通过；发布方约 1.101 TB 原生主体未全量验字节，跨源 AFDB 身份和训练准入仍未验收。详见[实验正本](../../../experiments/20261023-foldcomp-g1/PLAN.md)。 |
| [AFDB50 作者 v3 聚类映射](../raw-20261115/datasets/afdb50-v3-cluster-mapping.md) | P2 / A09 | NAS3原始三张`.tsv.gz`已定位，合计2,987,295,680 B；当前全SHA与历史下载回执一致，独立G1三表共431,671,530行读至gzip EOF/CRC、列宽异常0。发布方未给独立哈希；聚类成员关系和v3/v4版本一致性未验，不能替代实体同一性。 |
| [PubChem 全量 2D SDF](../raw-20261115/datasets/pubchem-2d-sdf.md) | P1 / A07 | v10候选登记与CPU只读监控均显示359/359来源、124,664,206条候选记录；五源后缀独立审计及七源只读查询通过，旧生产352/359仍单列。跨表身份、盐/立体合并与D1准入未验收。[证据](../../experiments/records/20261023-pubchem-remaining.md)、[监控](../../experiments/records/20261022-pubchem-monitor.md)。 |
| [PubChem 3D 单构象](../raw-20261115/datasets/pubchem-3d.md) | P1 / A07 | installed目录7,127/7,127展开SDF规则解析及独立审计闭合：101,868,439条（101,865,603通过、2,836隔离），源展开字节738,656,623,206 B；官方包登记字节口径7,127项/178,380,513,687 B另记。284尾部单独attempt及审计通过，未并入6843旧attempt。见[实验](../../experiments/records/20261023-non-llm-chemistry.md)和[原始来源页](../raw-20261115/datasets/pubchem-3d.md)。 |
| [PubChem 月度 SDF](../raw-20261115/datasets/pubchem-monthly-sdf.md) | P1 / A07 | **阶段已验收：242/242文件解析及独立哈希/行数复核通过**；159,145通过、119隔离待复核。后续需与2D全量按版本关联，不重复计实体；不代表全局实体关系已验收。[本次实验记录](../../experiments/records/20261023-pubchem-monthly.md)。 |
| [PubChem CID 辅助表](../raw-20261115/datasets/pubchem-cid.md) | P1 / A07 | 四张新快照属性表的处理状态仍按各自attempt更新（见[化学源实验](../../experiments/records/20261023-non-llm-chemistry.md)）。另：保留 CID-PMID 文件已完成独立 G1：51,878,601行通过、0隔离，第三字段语义未知；它不计入四表attempt。[来源页与边界](../raw-20261115/datasets/pubchem-cid.md)。 |
| [PubChem 描述文本](../raw-20261115/datasets/pubchem-description-text.md) | P1 / A07 | G0已定位并冻结：官方 PUG View live API 431页原始JSON响应、833,034,315 B；逐页本地SHA与采集receipt一致，430,202 annotations、430,588 description strings、335,951 unique CID。规则G1全量430,202条完成、0隔离，逐条独立审计通过；live API snapshot非发布方不可变版本。 |
| [MolTextNet](../raw-20261115/datasets/moltextnet.md) | P1 / A09 | G0已定位并冻结：HF commit `7034d3bdeb2566b9219cf718de55b0ef1e721572`，2,474,584行/5,415,147,110 B，SHA与LFS hash匹配。规则G1与独立逐行回读审计通过：2,474,584行、0隔离，EOF/源SHA一致，保留物理offset及字段哈希。[发现与G1证据](../../experiments/records/20261023-text-source-discovery.md)。 |
| [PCQM4Mv2](../raw-20261115/datasets/pcqm4mv2.md) | P1 / A09 | 原始SDF解析已闭合：EOF 3,378,606条，3,378,550通过、56隔离，输入SHA/字节及输出哈希复核一致；与jglaser配体键的全量候选桥独立审计通过：9,180个jglaser键命中、13,611条候选边，重原子表示差异保留，不能判定实体等价。跨源科学身份和D1准入仍待验收。[原生解析](../../experiments/records/20261023-non-llm-chemistry.md)、[关联](../../experiments/records/20261024-chemistry-source-validation.md)。 |
| [PubChemQC JCIM2017 B3LYP](../raw-20261115/datasets/pubchemqc-jcim2017-b3lyp.md) | P1 / A09 | 隔离 PG12 克隆上的 1,000 行 RDKit pilot 已完成，坐标形状 1,000/1,000 通过，但 SMILES 解析失败32条、源/计算 InChIKey 匹配0/1,000、分子式匹配957/1,000；因此当前不扩大全量，先核查字段/版本及表示兼容性。原始 PGDATA 未触碰；不是全量 G1 闭合。[实验回执与解释](../../experiments/records/20261023-non-llm-chemistry.md)。 |
| [ZINC20 2D](../raw-20261115/datasets/zinc20-2d.md) | P2 / A09 | 冻结原始范围已闭合并独立审计：8,550/8,550文件、331,805,448,341 B、3,860,620,052行（3,859,663,983通过、956,069隔离）；旧NAS6与NAS1正式回执并集完整、交集0，17,100份输出重算SHA均匹配。旧partial保留，不计完成；跨源分子身份与训练准入未验。[最终审计](../../../experiments/20261024-zinc20-final-coverage/PLAN.md)。 |
| [ZINC20 3D](../raw-20261115/datasets/zinc20-3d.md) | P2 / A09 | 冻结原始范围已闭合并独立审计：49,799/49,799原包、541,386,044,372 B、810,395,542行（810,282,160通过、113,382隔离）；旧NAS7与NAS1正式回执并集完整、交集0，99,598份输出字节数及重算SHA均匹配。旧partial保留；构象质量、跨源身份与训练准入未验。[最终审计](../../../experiments/20261024-zinc20-final-coverage/PLAN.md)。 |
| [BindingDB](../raw-20261115/datasets/bindingdb.md) | P0 / A04 | 原始记录全量回查与靶标—Swiss字面证据桥完整性验收通过，保留来源隔离、分指与歧义；生物身份、配体跨源和实验质量待验收。 |
| [STITCH](../raw-20261115/datasets/stitch.md) | P2 / A09 | 四表全量规则解析、独立源/Parquet审计及精确键覆盖/歧义统计通过；关系仍为candidate，无实体合并。四表实测287,864,706,853 B，历史登记36.02 GB，差异251,844,706,853 B；combined score不直接解释为实测结合。[证据与逐表字节数](../../experiments/records/20261023-stitch.md)。 |
| [jglaser/binding_affinity](../raw-20261115/datasets/jglaser-binding-affinity.md) | P1 / A09 | 固定官方commit新快照227,593,647 B/1,836,729行，LFS SHA与独立Parquet EOF审计通过；配体字段全量G1独立审计PASS：1,836,713行有结构键候选、16行review，源canonical与当前规则差异37,920行保留。与STITCH完整化学键表的候选桥独立审计PASS：977,540个不同jglaser键中613,675命中，617,366候选行、3,096个多目标键保留；与PCQM重原子键桥9,180键命中、13,611候选边。均只表示键的候选关系，不是实体合并。蛋白/实验身份、旧D0同一性和训练准入未验。[本轮证据](../../experiments/records/20261024-chemistry-source-validation.md)。 |
| [Open-AlphaSeq](../raw-20261115/datasets/open-alphaseq.md) | P0候选 / A01、A04 | 2026-10-24 按官方 commit 在 NAS1 新建9配置固定原始快照，44,292,448 B/1,705,908行；九文件LFS SHA、独立全文件SHA与Parquet EOF/行数审计通过。不是历史D0副本身份确认；用户本轮暂缓蛋白/PPI关系。[本轮证据](../../experiments/records/20261024-chemistry-source-validation.md)。 |
| [CrossDocked2020 v1.3](../raw-20261115/datasets/crossdocked2020-v1-3.md) | P2 / A09 | `.types` G1 路径关系全源解析及独立审计通过：42/42 文件、45,587,189,604 B、328,442,523 行；656,885,046/656,885,046 个受体/配体路径在NAS5+NAS2互补结构根解析，0隔离。坐标可读性/结构质量、受体序列关系和实验结合证据仍待验收；本结果只表示源路径存在，不升级为实体或结合结论。[实验记录](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261023_crossdocked_relations/record.md)。 |
| [BioLiP3](../raw-20261115/datasets/biolip3.md) | P0 / A03 | 原源解析阶段已闭合：Pro5000-4全量member清单1,976/1,976 tar complete，成员1,225,093（PDB候选1,223,117）；989,058条注释受体/配体键均唯一命中，独立审计通过。坐标G1全量1,223,117/1,223,117成员解析、1,976/1,976归档SHA/EOF及成员集合通过；独立finalizer检查全输出并在32包重解析122成员，差异0。范围止于原始PDB坐标/模型/链/残基事实；注释链语义、6/64试样中的链重编码、序列身份和科学质量仍待单独验收。[坐标G1与回执](../../../experiments/20261023-biolip3-coordinate-g1/PLAN.md)。 |
| [PPIRef](../raw-20261115/datasets/ppiref.md) | P0支撑 / A06 | 原源解析阶段已闭合：2,359,337/2,359,337路径，源/产物覆盖独立finalizer通过；2,095,549 complete、26,644 needs_review、237,144个零字节`.noppi`标记。实体/界面关系尚待验收；6Å/10Å/PDB-REDO分别登记，不当成独立无重合实验。[证据](../../experiments/records/20261023-ppiref-source-map.md)。 |
| [USPTO RXN Interleaved](../raw-20261115/datasets/uspto-rxn-interleaved.md) | P2 / A09 | G1全量完成并独立逐行审计通过：4/4 Arrow、1,588,709/1,588,709行、源Arrow 1,550,850,304 B、0隔离；pid、SMILES列表、原文和文件行号完全回读相等。长篇text仍需文本LLM才能可靠提取角色/反应语义；本阶段未推断。[记录](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261023_uspto_native_g1/record.md)。 |
| [Ensembl 116 human GRCh38](../raw-20261115/raw.md#dna--rna-原始来源2026-10-22-路径恢复核验) | P0 / A05 | 14/14 NAS4原始文件、1,248,029,673 B已有G0 SHA回执；四文件11,918,540条派生关系投影完整性复验通过；24,027条FASTA未匹配、1,057条GTF无FASTA链接。历史node-3检查普通账号无法直接读4个原始路径；本轮未重放Ensembl G1或剪接/身份验收。 |
| [Rfam 15.1](../raw-20261115/raw.md#dna--rna-原始来源2026-10-22-路径恢复核验) | P0 / A05 | 8/8 NAS4文件、177,076,239 B已有G0 SHA回执；seed/CM各4,227家族且accession集合一致，clan151条；full-region v2为10,070,931条接受/0隔离，独立原件/输出行数与EOF闭合，1,008个偏移/ID样本一致。seed/CM/clan其余记录尚无逐条独立字段比较；原生ID不代表已完成实体关联。 |
| [JASPAR 2026 CORE](../raw-20261115/datasets/jaspar-2026-core.md) | P0 / A05 | 3/3原始文件G0 SHA/大小冻结并重核；PFM 2,633/2,633、SQL 375,763/375,763 INSERT 全量规则G1及独立审计通过，0隔离。来源键导出2,564 motif—protein accession候选边，未做跨源实体合并。[实验记录](../../experiments/records/20261023-jaspar-native-g1.md)。 |
| [RNAcentral 27.0 active](../raw-20261115/raw.md#dna--rna-原始来源2026-10-22-路径恢复核验) | P2 / A09 | 46,210,324条解析，326条待复核；跨来源RNA身份和物种需另验。 |
| [SILVA 138.1](../raw-20261115/raw.md#dna--rna-原始来源2026-10-22-路径恢复核验) | P2 / A09 | LSU/SSU限定FASTA解析完成；分类、序列版本和跨来源关系待验收。 |
| [ENCODE SCREEN V4 GRCh38](../raw-20261115/raw.md#dna--rna-原始来源2026-10-22-路径恢复核验) | P1 / A05 | 限定区间文件解析完成；调控区间到基因关系需额外证据。 |
| [FANTOM5 human hg19](../raw-20261115/raw.md#dna--rna-原始来源2026-10-22-路径恢复核验) | P1 / A05 | 限定CAGE/enhancer文件解析完成；表达矩阵覆盖和关系待核验，hg19不可与GRCh38直接合并。 |

核酸目录 `raw/human-dna`、`raw/human-rna` 的manifest与实际文件已完成路径/大小对账；NAS4 `raw/` 的19,509个文件、1,227,075,372,073 B已完成本地SHA256，1,000个带上游MD5的文件全部一致，独立清单对账与13文件抽核通过。内容指纹不等于全部来源G1原生解析；下方新增队列继续跟踪记录级缺口。

**新增NAS4来源G0/G1队列：**Azimuth、DeepSTARR Zenodo、EPDnew human、Change-seq、ENA DeepSTARR、Expression Atlas和3个RNAGenesis UTR GSM，见[公开来源登记](../raw-20261115/datasets/nas4-supplemental.md)。内容SHA已完成；Azimuth、DeepSTARR Zenodo、EPDnew和3个RNAGenesis GSM的限定原生表格已解析，ENA DeepSTARR四文件读段及双端逐对ID核验通过。Change-seq 997/997文件的生产解析闭合，10,958,894,998条FASTQ读段、0格式隔离；独立manifest/回执账本核验通过，并对490/490个双端run的5,274,443,711对读段独立复读两侧mate ID至gzip EOF，0不匹配，逐run mate 计数均与生产回执一致。未配对FASTQ、GEO tar及读段到科学实体关联不在该审计范围。Expression Atlas冻结G0 18,354文件、461,222,218,544 B已闭合；76文件分层pilot完成。串行前缀与两worker shard聚合后恰为18,354条唯一回执、源字节和G0一致；5条旧h5ad解析错误已由修复后的成功记录替换，另4个原始h5ad物理EOF小于文件内部stored_eof，状态保留ERROR。全量529个MatrixMarket回执均读到EOF、entries与declared nnz相符；独立审计覆盖与账本一致性通过：18,354/18,354源文件、461,222,218,544 B闭合；native-ID独立gzip计数442,376,123行一致，55个固定样本通过。4个原始h5ad文件的stored_eof超过物理EOF，故状态保留ERROR，clean_parse=false；不是所有文件解析成功，也未验收细胞/基因科学身份。见[Expression Atlas执行记录](../../../experiments/20261023-expression-atlas-g1/PLAN.md)及聚合summary为`/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/expression-atlas-human-g1-final-v1/summary.json`。Azimuth源码与模型文件不计数据记录。`human-dna`、`human-rna`两份交付视图的manifest路径/大小已闭合（1,023与18,359文件、缺失/额外/字节不符均0），但不是两个新增独立科学来源；24组硬链接不能重复计数。其他存储域的实际raw目录仍须动态补登。

**新增NAS1 W1非蛋白来源队列（2026-10-24 06:17 UTC）：**原11来源ID、2,156个冻结文件中现存2,155个已独立重算内容哈希，SPICE单文件仍在隔离目录续传，全件MD5未通过前不算G0。ChEBI四个SDF视图及PGSQL 14表/16,643,378行、COCONUT四视图、ChEMBL三张主表、ORD 93份Parquet、AqSolDB、MoleculeNet15任务表、Rhea四原件、MassBank/GNPS四份MSP和PubChem BioAssay 2,015份ZIP均已在各自边界内通过全量G1独立审计。已独立复核的关系包括：AqSolDB↔ChEBI 4,089条原生结构键候选、Rhea RDF显式参与链90,303路径、MassBank JSON↔MSP 417,018条原生accession视图候选、GNPS→ChEBI 503,849条原生结构键候选、GNPS两视图15,809条原文同字节候选、MoleculeNet 763,466条来源行计算键候选及120,792个跨任务共享键。ChEBI PG↔SDF 505,514条原生ID候选和ChEBI→ChEMBL37 35,811条外部引用候选也已有独立回执。BioAssay观测G2仍分片运行，SPICE原件恢复中；上述候选均不自动并为同一实体。精确路径与各来源异常见[公开原始来源页](../raw-20261115/datasets/w1-nonprotein.md)和[私有实验记录](../../experiments/records/20261024-w1-raw-extension.md)。

**2026-10-24 06:32 UTC 增量：**ChEBI→PubChem CID-Title 181,219条版本限定外部引用、MassBank两MSP→ChEBI 198,358条原生键候选、ORD 14,623,048参与者→ChEBI 7,970,535条**源SMILES计算键**候选均全量独立PASS；ORD 505,430条无键参与者保留。GNPS→ChEBI的503,849条候选已逐边附同记录RDKit证据，其中435,530条计算键完全一致、130条连接层不同，其余缺字段、解析失败或其他键层差异分列。这些是来源间**候选**，不是化学结构、谱峰或反应实体已确认同一。PubChem CID-SMILES仍在生产，BioAssay G2和SPICE仍未闭合。

**2026-10-24 文本来源 G0/G1 更新：**9个已落地视图8,204个逐文件路径/大小与冻结清单双向闭合；PubChem 描述是 live API 采集快照，MolTextNet 固定到 HF commit。PubMed的NAS5展开XML为1,616个/502,949,121,207 B，另补NAS6同名`.xml.gz`压缩原包1,616个/70,859,131,199 B的绝对路径；全1,616包的gzip EOF/CRC及解压SHA/字节逐包一致并经独立finalizer验收。peS2o的S2ORC和S2AG按原生 `source` 分装在同一批196个ZST中，已纠正先前缺路径误判；两者G2关系另验。NAS4 inventory所列新来源未增加文献文本源。[路径及纠错证据](../../experiments/records/20261024-text-source-paths.md)。

**W1未入队来源复核（2026-10-24）：**在原11来源之外，新增GO本体、Reactome通路/反应、BioGRID和IntAct相互作用观察4行，队列71行；精确原件共10文件：GO 3、Reactome 3、BioGRID 1、IntAct 3。原W1总清单5,101行中仅这10行新增入本轮独立视图，另3份GOA蛋白注释、InterPro/Pfam继续蛋白侧暂缓，ProteinGym 26与PLINDER 2,891保持评测holdout。10/10路径与下载回执匹配，独立G0重哈及ZIP/TGZ CRC/EOF终审10/10 PASS。GO两个OBO视图各48,340个Term已全量投影且块/原生键独立回源PASS；OWL尚未G1，Reactome仅有界G1试跑。BioGRID/IntAct目前仅登记事件原件，蛋白参与方身份与全量解析暂缓。[发现记录](../../experiments/records/20261024-w1-remaining-source-discovery.md)、[10文件路径账本](/nas/nas8/users/wzc/../../../nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/included-absolute-paths.jsonl)。

**2026-10-24 05:57 UTC 补充：**NAS4 16科学来源的19,508/19,508条当前路径均由普通wzc读取首字节，大小/mtime与冻结G0相符、独立清单差集0；另1条原始README使raw/总数为19,509。该探针不替代旧全内容SHA，也不说明各来源G1/G2全部完成。[核酸实验记录](../../experiments/records/20261024-nucleic-source-validation.md)。新增 bioRxiv API 308页、PMC OA 153,468文件是**部分落地**视图；Europe PMC 23文件诊断探针明确非完整采集，均已单独入67行动态队列。旧采集未恢复下载。[来源核验](../../experiments/records/20261024-text-adjacent-views.md)。

**2026-10-24 06:14 UTC 文本 G2 缺口复核：**67行队列中12个非蛋白文本来源/视图均有冻结绝对路径和现有独立G1回执。Europe PMC 有界探针新增10,040/10,040条精确 `(article_id, DOI)` 双侧原始定位候选，独立多重集审计0缺边、0额外；它仍只是23文件诊断部分视图。下一项可用规则完成的明确缺口是PMC OA已落地51,156版本中的显式PMID/DOI到PubMed文章自身ID桥，须审计多版本/一对多后才能验收。PMC正文实体语义canary仍13/15低于90%门槛，保持暂停。[12项矩阵与新桥回执](../../experiments/records/20261024-text-g2-gap-audit.md)。

**2026-10-24 06:20 UTC PMC OA→PubMed完成：**上一项显式键桥已做全量并独立验收：只处理51,156个已落地OA版本，得到92,292条带双侧绝对原始路径/序号的PMID或DOI候选，覆盖44,810个版本；从PubMed 1,616个已验收文章自身边文件独立重算，0缺/0多/0重复。1,390个PMCID有多个OA版本，1,371个版本的PMID与1,373个版本的DOI各命中多个PubMed原始定位，保留歧义；不把候选自动合并为文章身份。约926万pending对象不在分母，旧采集暂停不变。[方案、回执与案例](../../experiments/records/20261024-text-g2-gap-audit.md)。

**2026-10-24 PMC语义新鲜holdout：**已冻结八个PMC原始分片各4篇的32篇/32视图，均与旧568个asset ID互斥且原文逐项回查通过。32次豆包抽取0失败、367个锚点独立定位0错误，拒绝提及14/381（3.67%）；从接受锚点分层抽32项，一条批量豆包语义审核30/32（93.75%）达总体proxy门槛，但RNA仅2/4，且审核与抽取同模型家族。旧canary 13/15不改，**PMC语义生产继续暂停**，需独立盲审和RNA/载体/UTR协议修订。[实验方案、预算与回执](../../experiments/records/20261024-pmc-semantic-fresh-holdout.md)。

**2026-10-24 PMC RNA保守规则离线回放：**仅标载体构建体或PCR-UTR靶区RNA候选为待复核，不自动改类型。首版仅命中新32项错误1/2；在同一holdout上补`targeting`词形后的开发版命中2/2，已审47项中代理误标通过样本0，但旧15项的两错误仍漏2。32视图全部367锚点影子运行标3个RNA候选，其中1个未审核；故**不将该调过holdout的规则投产或宣称独立精度**，宽范围保持暂停。下一步新鲜样本或独立盲审。[回放、分母与版本记录](../../experiments/records/20261024-pmc-rna-review-guard.md)。

## 每个来源的验收勾选模板

以下为可复制的模板，当前没有替任何来源预先勾选。

- [ ] **G0 范围冻结**：原始版本、输入manifest、文件数量/字节数、存储域、哈希、同源副本与缺失清单齐全。
- [ ] **G1 解析闭合**：完整遍历冻结范围；原始记录分母＝成功＋隔离＋失败；记录位置、原始证据与解析器版本可回查；断点续跑无重复遗漏。
- [ ] **G2 身份可解释**：原生ID、序列/结构表示分层；每条合并或关联有依据；歧义、冲突、未匹配单独计数；不靠同名强合并。
- [ ] **G3 关系有证据**：全部参与方、角色、条件、终点、单位与原文/来源记录完整；来源声明与独立核验分开；不存在无证据升级的same_as/结合关系。
- [ ] **G4 可复查交付**：固定产物manifest、哈希、规则/模型版本、全量完整性报告、成功/歧义/失败案例、查询方法；模型语义抽检协议和结果有证据，不能用结构校验率替代语义准确率。

只有G0—G4全部通过，才能勾选该来源的“实体关系底座阶段已验收”。结构/序列专业核验应由规则和领域工具执行；模型语义评估需另定分层样本与评审协议，当前尚无可宣称通过的全库语义精度阈值。禁止使用Codex逐条做数据加工。

## 验收时看哪里

| 证据 | 入口 |
|---|---|
| 原始范围与位置 | [原始总表](../raw-20261115/raw.md)、各来源专页、核酸路径映射与核验回执 |
| 运行计数与进程状态 | [实时管线](20261025-pipeline.md)；时间过期不能视作仍在运行 |
| 原始Swiss/BioLiP及桥接 | `/nas/nas7/AI4AI/experiments/data/20261022_raw_entity_foundation/` 下各任务的验收说明和receipt |
| 核酸、UniRef、TrEMBL、PubChem结构 | `/nas/nas7/AI4AI/experiments/data/20261022_resource_expansion/` 下各任务的state、inputs、receipt及分片 |
| 豆包文本候选 | `/nas/nas7/AI4AI/experiments/data/20261022_ark_priority_pmc/` 下queue、budget、observations、state及代码/方案 |
| 实际查询结果与边界 | [实体示例](../retired-pages/data/v1/02-scientific-evidence/20261024-entity-examples.md) |

本次验收结论：部分解析阶段和局部跨来源桥接已有证据，**全部原始来源的实体关系底座尚未完成**。上述总工作包均不能整体勾选完成。运行记录、静态验收清单和来源清单各自维护，不以文档编辑代替实际产物交付。

本轮资源分配、BindingDB全量解析与PMC复核：[2026-10-22 执行记录](reports/20261022-resource-execution.md)。PMC真实Qwen试验及node-7资源重启：[2026-10-23监督记录](../../experiments/records/20261023-pmc-live-pilot.md)。
