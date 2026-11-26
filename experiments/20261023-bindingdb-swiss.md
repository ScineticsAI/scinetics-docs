# BindingDB 靶标链与 Swiss-Prot 的候选证据桥

状态：**候选证据桥的工程完整性验收通过，生物身份未确认**。2026-10-23 00:37 UTC，BindingDB 202609 全部 3,237,052 条物理记录的原始字节回查通过；3,514,837 个靶标链中，3,136,811 个具有同一 Swiss-Prot 来源记录上的编号与精确序列双证据，6,853 个的两类证据分指不同记录。全部结果仍为 candidate；不合并不同实验终点、靶标链或来源记录。

## 问题与协议 v1

BindingDB 原始解析已完成，但尚无覆盖该快照的跨来源靶标证据验收。本试验只回答可复验的字面证据问题：来源主 accession 与完整序列各自命中哪些 Swiss-Prot 来源记录，两类命中是否相交，是否存在一对多或分指不同记录的情况。

- 输入冻结：BindingDB 3,237,052 条物理记录及 3,238 个 Parquet 分片；Swiss-Prot 使用已审计桥索引中的 575,748 条来源记录和原生 accession 发生位置。输入均在 H100 / h100-nas；核对回执、代码与内容摘要。
- 先校验再关联：逐分片核对 SHA、行数与全部实际原始 TSV 字节；独立按列位置重建靶标链的序列及原生引用，与既有投影比较。完整源 SHA、字节边界、来源行数、隔离分母必须闭合。失败即保留证据并停止，不修改旧产物。
- 匹配规则：只使用 BindingDB 的 Swiss-Prot **Primary ID 完整字段**与 Swiss-Prot 全部原生 accession 的精确相等，以及完整序列逐字符相等。次级列表、TrEMBL、isoform 去后缀、序列对齐、物种推断和名称推断均不在 v1 范围内。Swiss 主/次 accession 角色和发生位置保持可查。
- 同一原始靶标链单独计量；相同引用/序列的计算签名仅用于复用匹配计算，不合并实体。分别报告来源隔离、无精确证据、仅编号、仅序列、两类命中分属不同记录、同记录双证据，以及各类歧义。原有 needs_review 行不进入候选消费视图。
- 输出：来源行、靶标链、计算签名、逐 Swiss 来源证据边及被引用 Swiss 来源定位表；独立只读查询入口、内容 manifest、完整分母与规则核验回执。原文、实验参与方和测量仍由原 observations 回查。
- 资源：node-3 / h100-nas，1 个任务、4 CPU 配额、16 GiB 内存预算、0 GPU，600 秒上限，至少 50 GiB 磁盘余量。资源技能实时探测、计划、协作锁和托管；本轮总期限仍为 20 分钟。不调用任何数据模型，不恢复 PMC 队列。
- 通过标准：合成故障与歧义测试通过；全部冻结输入摘要及原始记录投影闭合；独立消费检查来源行/链/签名/证据外键、分类分母、双证据同目标及隔离规则；输出有完整血缘。匹配率不是准确率门槛，零命中和不一致均保留。

## 执行边界与证据

本任务仅新增独立代码和产物到 `/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_swiss_v1/`，生产仓库保持冻结。修改前检查相关 worker，Swiss 索引持共享读锁。既有模型预算未获新额度；新增模型调用上限为 0。GPU5/6 不分配，不访问 D0，不同步 open_docs，不发布或推送。

本方案属于工程证据完整性验证，不能替代物种、构建体、变体、实验真实性与测量质量验收。执行 attempt、实际分母、失败和决定在本页追加，不以运行结束宣称全来源验收完成。

## Attempt 01：全量核验与独立消费审计

原方案在实现前保存为[冻结协议](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_swiss_v1/protocol-before.md)。四个 H100 节点的相关进程检查无匹配 worker，独立输出目录此前不存在；Swiss 索引持共享读锁。12 个代码、协议与输入回执绑定于[freeze](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_swiss_v1/freeze.json)，运行结束摘要均未变，生产仓库未编辑。

**观察：** 3,238 个 BindingDB 分片逐一验 SHA、行数和隔离分母；8,984,698,089 字节实际 TSV 与保存的每条原文全部相等，源 SHA 仍为 `66bb5f955bd88d2970636764603f8c26c0e010a58b46276ac27d85656a9aa8fb`。靶标链的序列、主次引用、链序号与序列摘要由独立列位置读取复验，3,226,651 条原规则通过、10,401 条原隔离记录均保留；6 条物理记录没有靶标链。Swiss 575,748 条来源及 825,533 个 accession 发生位置继承既有独立审计索引，本次复核其数据库摘要、上游回执和所有序列摘要，未重新解析 Swiss 原始 DAT。

下表单位为**来源靶标链出现次数**，分母 3,514,837；同一靶标在多条实验行中出现多次，不能称为独立蛋白数或实验数。

| 证据类别 | 链出现次数 |
|---|---:|
| 同一 Swiss 来源记录具有编号与完整序列双证据 | 3,136,811 |
| 仅完整编号字段命中 | 276,111 |
| 仅完整序列命中 | 10,985 |
| 两类证据都有命中，但分属不同 Swiss 来源记录 | 6,853 |
| 没有本协议定义的精确证据 | 70,815 |
| 原来源需要复核，排除于候选消费视图 | 13,262 |

11,419 个计算签名只复用匹配计算，未合并来源实体；13,202 条签名证据边引用 11,508 个 Swiss 来源记录，展开为 3,735,886 条候选链—来源证据出现。1 个签名有多个编号目标、876 个签名有多个精确序列目标，完整目标集合均保留；没有双证据同时落在多个目标的签名，也不能据此确认身份。

**验证：** [14 项合成故障与歧义测试](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_swiss_v1/tests.log)通过。独立审计重算全部 11,419 个签名的完整目标集合与主/次 accession 发生位置；142 个产物摘要、3,238 个分片分母、15 项来源/链/签名/证据完整性检查均通过。六类自动选择的查询案例均可回查原文摘要、全部参与方和测量数量，隔离案例没有候选边。详见[完整报告](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_swiss_v1/attempt01/report.json)、[输入核验](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_swiss_v1/attempt01/input-verification.json)、[独立审计](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_swiss_v1/verification.json)和[产物 manifest](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_swiss_v1/attempt01/artifact-manifest.json)。测试和规则一致性不衡量生物学准确率。

**执行：** node-3 / h100-nas，4 CPU 配额、0 GPU；主体 293.38 秒、峰值 RSS 2,078,044 KiB，独立审计 6.17 秒、峰值 RSS 3,061,160 KiB。两阶段托管均 COMPLETE/exit 0、任务 PID 已退出、协作锁已释放，见[结束核验](/nas/nas7/AI4AI/experiments/data/20261023_bindingdb_swiss_v1/final-checks.json)。没有将此单次测量宣称为最优吞吐。

**决定：** 接受上述有限协议下的来源证据桥与查询完整性，不勾选 A04 全部身份或实验质量验收。新增模型调用 0、生物身份合并 0；原 PMC 本地 13/19/1,033、32 attempts 和 Ark 335/249/56、640 attempts 均维持暂停，API 已记账 token 仍为 5,774,633。生产代码、监督器期限/频率、GPU5/6、open_docs 均未改动。

**后继进展：** 6,853 个证据分指链及37个编号歧义链已完成[固定范围规则诊断](20261023-bindingdb-conflicts.md)，身份冲突仍保留。下一步优先核对多链来源中的链级序列与引用归属；不能直接择一合并或把不一致认作来源错误。配体跨来源关联与实验终点/条件质量仍未验收；PMC 的预算契约阻塞仍独立保留。

## 查询契约

执行成功并通过独立审计后，使用实验目录 `attempt01/query.duckdb` 的只读连接。`source_rows` 保留所有物理记录，包括没有可关联靶标链的记录；`chains` 保留每个来源靶标链及其隔离标记。`candidate_evidence` 仅展开 eligible 链，`reference_equal` 与 `sequence_equal` 分别表示两种证据，任何一列为真都不等同于身份确认。原 BindingDB 的全部参与方、终点和条件仍在 `observations`。

以下参数查询从 BindingDB 行与链回查两侧来源定位；按 `e.swiss_record_id = ?` 查询可反向找回来源链。关联会保留一对多结果，调用者不得任取第一条当作身份。

```sql
SELECT e.*, r.byte_start, r.byte_end, r.raw_sha256,
       s.snapshot AS swiss_snapshot, s.part AS swiss_part,
       s.row_index AS swiss_row_index, s.raw_sha256 AS swiss_raw_sha256
FROM candidate_evidence e
JOIN source_rows r USING (source_record_id)
JOIN swiss_records s ON e.swiss_record_id = s.record_id
WHERE e.source_record_id = ? AND e.chain_index = ?;
```
