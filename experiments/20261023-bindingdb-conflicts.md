# BindingDB 靶标证据分指与编号歧义诊断

状态：**固定范围诊断及独立完整性审计通过，身份冲突仍待核验**。2026-10-23 01:06 UTC，14 个证据分指签名（6,853 次来源链出现）和 1 个编号歧义签名（37 次链出现）全部完成规则诊断。5,531 个分指链的两侧 Swiss 目标 taxid 集合不相交；其中 5,501 个来自多链记录，整行物种字段不能直接裁决链身份。原关联、歧义和全部目标保留，结果仍为 candidate。前序证据见 [BindingDB—Swiss-Prot 候选桥](20261023-bindingdb-swiss.md)。

## 问题与协议 v1

这 15 个计算签名的编号与序列证据为何不能作为无歧义身份使用？本次只检验可复验的来源字段与字符串关系：Swiss 原始记录声明的物种和版本、主次 accession 角色、完整序列长度/逐字符差异或精确包含，以及 BindingDB 行级物种和构建体词语是否提供后续复核线索。结果是探索性诊断，不是错误来源判定或生物身份确认。

- 固定输入：前序 `20261023_bindingdb_swiss_v1/attempt01` 中 `category=both_different_records OR reference_ambiguous` 的签名及全部 eligible 链；预期 15 签名、6,890 链，不扩大到其他类别。绑定前序审计、manifest、实际输入摘要与 h100-nas 存储域。
- 原始证据：逐条程序回查这批 BindingDB 来源字节、SHA、链序号、主引用与序列；Swiss 按已审计索引定位冻结 Parquet 中的原始 DAT 记录，核对分片摘要、原文摘要、accession、序列、taxid 与行位置。本轮不重新遍历完整 Swiss DAT，只能验收所选原文捕获。
- 规则：Swiss OX 数字 taxid 集合精确比较，缺失单独报告；OS 首个括号前的名称和 BindingDB 行级 organism 仅做空白归一、大小写折叠后的字面比较，不查同义词、不推断 taxonomy。行级 organism 不能自动归属于每条链，尤其多链记录。
- 序列：分别记录完全相同、等长非同序列的逐位置差异、严格连续子串的全部位置，以及长度不同且无精确包含；不做模糊对齐，不把字符串差异解释成已确认变体或构建体。
- 次级引用：保留原字段及其字节位置；只用逗号、分号和空白切分，比较完整 token 与两侧 Swiss 原生 accession。这个诊断不添加关联边、不去 isoform 后缀、不修复编号。保留 token 位置和全部目标。
- 构建体线索：仅报告目标名称中预先固定的英文词 `mutant/mutation/variant/isoform/fragment/truncated/recombinant/domain` 与形如 `A123B` 的词面位置；命中不等于科学判断，未命中不等于不存在构建体。
- 分母：分别报告签名数、来源行数、链出现次数及签名—目标比较数。禁止把重复实验中的链出现数称为独立蛋白数。原始失败、隔离和歧义保留。
- 输出：独立版本代码、来源字段定位、Swiss 声明、序列差异、链/签名诊断、只读查询入口、输入/输出 manifest、汇总与独立审计；只输出程序汇总给监督者，不由 Codex 逐条打标。
- 验收：合成边界/缺失/一对多/字段篡改测试通过；固定队列完整、原文及输入摘要通过、全目标与全链外键闭合；独立实现复算所有 15 签名及链级汇总。任一完整性失败即停止并保留 attempt，不重试旧失败队列。

## 执行边界

独立目录 `/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_conflicts_v1/`，生产代码和前序产物冻结。修改前检查四个 H100 节点没有前序相关 worker，新目录此前不存在。规则任务以 cluster-resource-executor 探测、计划和协作锁托管在 node-3 / h100-nas，最多 4 CPU、8 GiB 内存预算、0 GPU、600 秒；独立验证另设最多 180 秒，受本轮总 20 分钟限制。保留至少 50 GiB 磁盘余量。

不调用数据模型、不读取凭证、不恢复 PMC、不增加预算、不使用 GPU5/6、不访问 D0、不更改监督器、不发布或同步 open_docs。全部输出仍为 candidate。实现和执行后在本页追加结果及局限，不因进程结束宣称身份验收完成。

## Attempt 01 与实现修订 v1.1

2026-10-23 01:01 UTC，首个 attempt 因 `Swiss raw taxids` 检查失败退出，尚未产生候选诊断表。原因是本实验新写的宽泛数字提取错误纳入 OX 证据注释中的数字，不是已确定的来源数据错误。程序对固定范围的 31 条 Swiss 来源记录汇总复核：1 条含 ECO 注释并触发旧解析差异；仅提取 `NCBI_TaxID=` 后完整数字 token 后，31/31 与已审计原生字段一致。失败代码、freeze、日志及 [诊断计数](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_conflicts_v1/attempt01/taxid-parser-diagnostic.json)保留。

v1.1 仅修正字段解析边界：数字须紧随 `NCBI_TaxID=` 且后接分号、空白或行尾；注释中的数字不进入 taxid。新增证据注释和畸形 token 的合成测试。问题、固定 15 签名/6,890 链、匹配与质量标准、预算均不变。新代码在 `code_v1_1/`、新输出在 `attempt02/`，独立 freeze，不覆盖 attempt01。确认首个 worker 已退出后才创建修订，验证仍由独立实现完成。

## Attempt 02：观察与独立验证

**已验证范围：** 6,890 个来源行、6,890 次链出现，回查 27,843,186 字节实际 BindingDB 原文。Swiss 为 18 个冻结分片中的 31 条来源记录，保留原文、OS/OX/DT/AC 字段定位、序列版本及条目版本；31/31 均有这两类版本声明。本轮复核 161 个上游产物摘要，未重新读取完整 Swiss DAT。全部 15 个签名、32 个签名—目标比较及 13,782 条展开证据均可查询。

下表的分母均为 **6,853 次证据分指链出现**，不是独立蛋白数。两项维度分别计数，不应跨维度相加。

| 诊断维度 | 字面观察 | 链出现次数 |
|---|---|---:|
| 两侧 Swiss taxid 集合 | 不相交 | 5,531 |
| 两侧 Swiss taxid 集合 | 相同 | 1,322 |
| BindingDB 序列与编号侧 Swiss 序列 | 等长但不同：分别为1处差异773次、3处差异486次 | 1,259 |
| BindingDB 序列与编号侧 Swiss 序列 | BindingDB 是 Swiss 序列的严格连续子串 | 29 |
| BindingDB 序列与编号侧 Swiss 序列 | 长度不同，互不精确包含 | 5,565 |

6,853 个分指链中 5,734 个来自多链记录；行级 organism 对两侧名称的字面比较为：5,322 个仅匹配编号侧、1,312 个匹配两侧、219 个均不匹配。这不是链级物种真值。目标名称预定词面线索只命中1次；未命中不能排除变体或构建体。对**已有两侧目标**比较次级字段 token：6,851 个仅命中编号侧、2 个均无命中，没有命中序列侧；未执行全库新目标扩展。

**37 次编号歧义：** 同一个 BindingDB 主引用值落在两条 Swiss 来源记录的**次级 accession**位置；两个目标声明相同 taxid，其中一个与来源完整序列相同，另一个长度不同且无精确包含。37 次均来自多链记录，两个目标完整保留，未因序列证据选择身份。

**验证：** 修订后的 [18 项合成测试](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_conflicts_v1/tests-v1_1.log)通过；[独立审计](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_conflicts_v1/verification.json)不导入诊断模块，复算全部 6,890 次原文、34,450 个字段定位、31 条 Swiss 声明、32 组序列比较、全部目标与次级 token、词面线索、分类汇总及查询展开，均一致。完整性通过不代表生物学准确率。

证据：[汇总报告](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_conflicts_v1/attempt02/report.json)、[输入核验](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_conflicts_v1/attempt02/input-verification.json)、[聚合查询及结果](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_conflicts_v1/triage-summary.json)、[输出 manifest](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_conflicts_v1/attempt02/artifact-manifest.json)。汇总依赖的全部明细保存在四份 Parquet，模型未参与逐条处理。

**执行与决定：** node-3 / h100-nas，4 CPU、0 GPU；修订主体6.26秒、峰值RSS 513,688 KiB，独立审计1.94秒、895,416 KiB。两阶段 COMPLETE/exit0，初次失败及后续全部 worker、托管进程均已退出，任务锁可重新取得；两个冻结版本各14个摘要均未变，见[结束核验](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_conflicts_v1/final-checks.json)。接受固定范围诊断的工程完整性，不解除身份冲突、不更改生产关联或A04整体验收。新增数据模型调用0、身份合并0；PMC继续暂停，32/640 attempts及API已记账5,774,633 token不变。

**后继核验，2026-10-23 01:33 UTC：** [多链证据对应诊断](20261023-bindingdb-chains.md)已回查 5,501 个“多链记录且两侧 taxid 不相交”的锚点及所在行全部 16,502 次链出现。锚点仅一个计算签名，精确跨链对应为 0，不支持简单换序修复；下一步按该签名的来源引用分层核对链身份与构建体。另保留1,259次等长差异、29次子串与37次共享次级编号，后续再核对版本、构建体和实验依据。本次只有单一 Swiss 快照，没有证明时间版本变化或序列差异的生物学原因。配体关联及实验条件仍未验收。

## 查询入口

使用 `attempt02/query.duckdb` 的只读连接。`chain_diagnostics` 保存来源行、链序号、字段字节位置与原文SHA；`signature_diagnostics` 保存全部候选目标及taxid集合；`sequence_comparisons` 保存逐目标的精确关系和1起始差异位置；`swiss_claims` 保存Swiss原文定位与声明。`diagnostic_evidence` 双向连接来源链和目标，展开13,782条证据。所有表的 `candidate_only` 为真，任何字符串命中均不等于确认身份。
