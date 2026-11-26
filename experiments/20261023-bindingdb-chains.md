# BindingDB 多链记录的链级证据对应诊断

状态：**固定范围诊断及独立审计通过，身份冲突保留**。2026-10-23 01:33 UTC，5,501 次“多链且两侧 Swiss taxid 集合不相交”的锚点链全部来自同一个计算签名，均在链槽位 2；其 5,501 条来源行内共 16,502 次链出现，精确 Swiss 证据图中跨链对应为 0。当前证据不支持通过简单调换链顺序修复这些冲突。前序见 [证据分指诊断](20261023-bindingdb-conflicts.md)。全部仍为 candidate，不裁决物种、构建体或生物身份。

## 问题与协议 v1

同一行中的链编号证据与序列证据，是否支持精确的跨链对应？这是探索性来源诊断：有交叉证据不能证明来源填错，无交叉证据也不能排除版本、构建体或当前 Swiss 范围外的解释。

- 固定锚点：前序 `attempt02` 的 `category=both_different_records`、`multichain_source_row=true` 且签名诊断 `taxon_relation=disjoint_taxid_unions`；预期 5,501 次链出现。扩展仅限这些来源行中实际非空的全部链块，不增加其他来源行。分别统计锚点、来源行、全部链及唯一计算签名，重复实验不计为独立蛋白。
- 原始回查：对全部选定行按冻结位置重读 BindingDB TSV，核验原文摘要、字节范围、链块总数及每条链的序列/Swiss 主引用与前序候选桥一致。保留全部链块 12 字段的字节位置、摘要和来源值。保留行级物种、来源、PMID/DOI 等溯源字段；不由监督模型判别原文。
- 证据图：复用已审计候选桥中每条链的全部编号目标集合 R 和精确序列目标集合 S。仅当 `R_i ∩ S_j` 非空才记录 i→j 的字面对应，保留所有 Swiss 目标；i=j 与跨链分别计数。Swiss 目标从冻结原始 DAT 捕获重算 accession/完整序列并复核，原始完整 DAT 不重扫。缺失、一对多和未匹配保持可见。
- 匹配规则：在来源行的全部链槽位上计算是否存在覆盖所有槽位的完美匹配，以及匹配是否唯一。唯一性用逐个禁止已选边后重新求匹配检验；不枚举指数级排列。报告的仅是当前精确证据图的组合性质，不是身份或链顺序修复建议。锚点另统计编号侧跨链支持、序列侧跨链支持及相互支持的链对。
- 输入/输出：h100-nas 中的前序 audit、manifest、Parquet、原始位置、代码及环境绑定版本；新实验目录 `20261023_bindingdb_chain_assignment_v1`。输出行/链/对应边/锚点诊断表、只读查询入口、摘要、产物 manifest、独立审计。
- 验收：合成测试覆盖同位、交换、多解、缺边、重复序列/编号、一对多、空字段、Unicode 字节位置与原文篡改；完整性失败即停止并保留 attempt。独立实现从原文和冻结桥重算所有锚点及跨链集合，用独立匹配计数/枚举（小链数）或第二算法核验图性质；分母及所有外键闭合、来源摘要和输出摘要通过，才能标记固定范围诊断完成。生物身份验收仍未完成。

## 资源与停止条件

修改前确认四个 H100 节点无相关自有数据 worker；生产代码和前序产物冻结。仅创建独立实验代码，使用本实验排他锁和上游共享读锁。通过 cluster-resource-executor 实时探测、计划与托管，授权目标 node-3 / h100-nas，4 CPU、0 GPU、8 GiB 内存预算；主体最多 600 秒，独立审计最多 180 秒，总体受本轮 20 分钟上限限制。保留 50 GiB 磁盘余量。

模型调用和新增预算均为 0；PMC 旧失败队列保持暂停。GPU5、GPU6 不分配，不 reset；不读取凭证、不访问 D0、不改监督器、不发布、不推送、不外发消息、不同步 open_docs。不把本轮诊断计为新解析来源记录或已确认实体。

## Attempt 01：观察与独立审计

预先冻结的协议、13 项文件绑定和独立代码均未改变，主体与审计一次完成。固定范围实际读取 23,876,564 字节 BindingDB 原文；Swiss 核验 12 条冻结原始 DAT 捕获，未重读完整 DAT。所有实际链块的 12 个字段均保留位置、摘要和值，未重排来源链或添加身份合并。

| 对象 | 实际结果 |
|---|---:|
| 锚点链出现 / 计算签名 | 5,501 / 1 |
| 来源行 | 5,501（5,500 行三链、1 行两链） |
| 全部链出现 / 计算签名 | 16,502 / 10 |
| Swiss 来源目标记录 | 12 |
| 同链 / 跨链精确对应对 | 11,001 / 0 |
| 可覆盖全部链槽位的完美匹配 | 0 / 5,501 行 |
| 编号目标缺失 / 序列目标缺失 | 0 / 0 行 |
| 编号目标歧义 / 序列目标歧义 | 0 / 715 行 |

5,501 个锚点的编号侧、序列侧及相互跨链支持均为 0。715 次序列歧义发生在其余 11,001 次伴随链中，全部候选目标保留；单一计算签名不能视为独立蛋白，更不能把重复实验行当作独立生物学验证。

[18 项测试](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_chain_assignment_v1/tests.log)通过，包括全部 512 种三链二部图与穷举排列对照。[独立审计](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_chain_assignment_v1/verification.json)不导入诊断模块，从原文和冻结候选桥重算全部 5,501 行、16,502 次链出现、242,032 个字段定位、12 条 Swiss 原文及 11,001 对对应；以全部部分单射映射的穷举独立核验每行最大匹配和唯一性。9 个输出摘要、查询分母和汇总一致。完整性通过不代表生物学准确率。

运行后探索性聚合显示：锚点均在槽位 2；来源包含 2 个 `Curation/DataSource` 字面值、121 个 BindingDB Entry DOI、100 个非空 Article DOI、104 个非空 PMID、14 个非空专利编号。Article DOI 缺失 1,151 行，PMID 缺失 1,061 行；这些维度有重叠，不能相加当独立文献数。字段均只做规则计数，没有由 Codex 逐条判别；[SQL 与结果](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_chain_assignment_v1/triage-summary.json)保留。

主体 8.18 秒、峰值 RSS 612,488 KiB；独立审计 2.30 秒、581,592 KiB。两阶段均为 COMPLETE/exit0，worker 与托管进程全部退出，实验锁可重新取得；短时运行不是吞吐最优证明。[结束核验](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_chain_assignment_v1/final-checks.json)确认 13 项冻结文件未变。一次 SSH 状态查询连接重置，改在核实身份的 node-3 本机读取最终状态及进程存在性；没有重试数据任务。初次进程扫描的 NUL 分隔错误与修正记录亦保留，未据误报发送信号。

证据：[主体报告](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_chain_assignment_v1/attempt01/report.json)、[输入核验](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_chain_assignment_v1/attempt01/input-verification.json)、[产物 manifest](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_chain_assignment_v1/attempt01/artifact-manifest.json)、[暂停队列复核](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_chain_assignment_v1/paused-queues-after.json)。模型调用和身份合并均 0；本地/Ark 仍为 32/640 attempts，API 已记账 5,774,633 token 不变，PMC 继续暂停。

## 解释、决定与下一步

接受固定范围诊断的工程完整性，维持全部来源候选、分指和歧义。当前精确 Swiss 证据不支持“同一行内链顺序交换”作为修复；这不证明来源错误，也不排除版本差异、构建体、实验对象或当前快照范围之外的解释。未校验原论文实验声明，不提升 A04 身份与实验质量验收状态。

下一轮可将工作缩到这个重复签名，按来源、论文/专利引用和目标名称分层，先冻结有界证据范围，再核对实际链身份、构建体与字段来源。不能对 5,501 行统一换序、改物种或择一合并；其余分指/共享次级编号、配体与实验条件仍需各自证据。

## 查询入口

通过 `attempt01/query.duckdb` 只读访问：`source_rows` 保存行级来源字段与图性质，`chains` 保存全部链的 12 字段定位和完整目标集合，`correspondences` 保存编号链→序列链的精确共同目标，`anchors` 保存原固定队列及跨链诊断，`swiss_targets` 和 `signature_edges` 保存上游证据。`chain_evidence` 展开 22,718 条来源链—Swiss 目标证据，可从任一来源行回查所有参与链和候选目标。所有表的 `candidate_only` 为真。
