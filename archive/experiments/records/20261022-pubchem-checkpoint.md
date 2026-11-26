# PubChem 断点接续与源文件身份验证

**2026-10-22 20:06 UTC：v3.1影子接续验证通过，生产未恢复。** 7个文件共32,393,447,948字节完成全源摘要及checkpoint边界验证；70,000条最后分片记录的原文SHA一致。固定28条在提交后进程退出、再恢复时与不中断对照完全相同，16项合成测试通过。7个旧worker仍存活并持锁，生产仍352/359。所有结果为candidate，不确认生物身份。

本记录承接[单记录超时隔离验证](20261022-pubchem-timeout.md)。下方方案在执行前保存；首次失败和v3.1修订分别冻结，未覆盖历史证据。

## 问题与判断标准

问题是：既有checkpoint能否作为明确的接续边界，独立接续账本能否在写入中断后保持ordinal、原始字节范围和通过/隔离分母一致？新适配器仅为candidate组件，不确认化学有效性或跨来源身份。

固定范围：2026-10-22本轮开始观察到的7个BUILDING文件、各自checkpoint、全部既有分片元数据及最后分片。程序自动选择每个checkpoint之后4条完整记录，原始数据由Python/RDKit处理，Codex不逐条判断。重用已有严格解析器和5秒进程外超时；绝对路径和SHA绑定导入，原代码不变。

执行前冻结checkpoint与版本。每个原始文件顺序读一次，计算全文件SHA、字节分母、记录分母，确认checkpoint ordinal及字节终点；这一SHA建立本轮源身份，没有历史完整摘要可比较，不能证明历史文件未改变。核对源stat在读前后不变。验证已存在分片的总行数与最后分片内部连续性，不把元数据核验说成所有旧行完整语义审计。

影子输出以不可变批次目录为提交凭据，批次内容含原始字节、输出和哈希。模拟“批次已落盘但进度文件未更新”的中断，再从已提交批次恢复；未提交暂存目录保留为失败证据、重新计算，不覆盖提交产物。相同4条输入另做不中断对照，比较全部结果、ordinal、字节范围及分母。合成测试覆盖损坏/重复/跳号/字节缺口/输入变更拒绝、超时隔离计数、未提交批次与提交后中断恢复、锁冲突拒绝。检查7个生产锁冲突，不尝试接管；本轮不停止旧worker。

成功条件：7/7源文件身份计算完成且checkpoint边界匹配，7/7锁仍拒绝第二写入者，固定28条对照/恢复结果全部一致，合成检查通过，生产359文件state/progress和分片数不变。任一条件失败则保持阻塞并保留证据；不自动重试生产、放宽门槛或扩量。若有时间/资源不足，只报告已经完成的范围。

## 资源与停止条件

独立目录：`/nas/nas7/AI4AI/experiments/data/20261022_pubchem_checkpoint_v3/`。在node-3 / h100-nas运行，2逻辑CPU、0 GPU、2 GiB规划预算，最多640秒托管；数据校验内部600秒期限，50 GiB磁盘预留。固定合成测试和28条原始记录的两种执行方式，不做吞吐优化宣称。先通过资源skill的probe/plan再launch，不修改同池生产代码。

数据模型调用0，PMC两支路维持暂停；GPU5不分配、GPU6排除，不reset。不涉及D0、凭证、open_docs、发布或调度器设置。执行后补写实际观测、限制和下一步，原始日志与失败证据保留在独立目录。

## Attempt 01失败与v3.1修订

20:00:41–20:00:42 UTC首次任务完成15项合成测试后，在首个生产锁探测处以`EBADF`停止，尚未开始全源扫描或RDKit试验。直接原因是该NAS的排他flock不接受只读描述符；本地临时目录的原测试没有覆盖此差异。[失败回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_checkpoint_v3/attempt01/failure.json)保留，初版代码冻结，试验入口及监督PID已退出。

v3.1仅修订锁探测的打开方式为`r+b`：不创建、不截断、不写锁文件，仍为非阻塞探测，取得锁则立即释放并判为不符合本轮预期。增加实际NAS临时目录上的排他/释放/内容不变测试，生产锁检查前后核对stat及内容SHA。副本位于原目录的`revision-v3_1/`，独立输出；数据选择、严格解析策略和成功门槛不变。新一轮托管上限540秒，全源扫描400秒期限，影子阶段开始期限440秒；只允许这一次修订验证，失败则保留证据退出，不触碰生产队列。

## Attempt 02：v3.1实际结果

任务`pubchem-checkpoint-20261022-r04-v3-1`经过8节点probe、node-3重新探测和CPU协作锁，使用h100-nas中的2逻辑CPU（0、1），0 GPU。实际运行20:02:12–20:06:29 UTC，exit 0，256.90秒；应用记录256.15秒。单次进程采样RSS为187,104 KiB、当时VmHWM为196,544 KiB，不代表整个进程树最终峰值。

| 检查 | 实际结果与分母 |
|---|---|
| 源文件身份 | 7/7顺序完整读取，32,393,447,948字节、3,133,582条分帧记录；完整SHA和读取前后stat保留。没有历史全源摘要可对比。 |
| 旧checkpoint分母 | 166个分片元数据共1,660,000条，与7份progress一致；7/7 checkpoint的ordinal及字节终点与全源扫描匹配。 |
| 最后分片原文 | 7个最后分片共70,000条，每条ordinal、起止字节、原始记录SHA均与全源扫描对应；没有对其余旧行重做科学解析。 |
| 固定接续对照 | 每文件checkpoint后4条，共28条；对照和中断恢复各解析一次，共56次解析。7次提交后主动`exit 77`保留成功提交，恢复后无重复遗漏；28/28完整结果一致，均为`source_graph_parsed`候选。 |
| 超时分母边界 | 本次28条没有真实超时；超时不得计通过、隔离分母和未提交暂存保留由合成测试验证，真实超时后继续的证据仍来自上一轮固定14条，不将两个数据集混为一项试验。 |
| 合成与NAS测试 | 16项通过，包括提交后崩溃恢复、暂存未提交、重复/缺口/损坏拒绝、源变化拒绝、严格版本绑定、超时分母和NAS排他锁。 |
| 锁与生产保护 | 7/7旧生产锁拒绝第二持有者；锁文件stat及内容SHA不变。359文件state/progress哈希及分片数量、原生产代码与旧worker身份未变。未执行锁交接。 |
| 独立关闭检查 | 28个提交批次、56份原文证据复核通过；28个解析子进程和入口/监督进程共30个PID均已退出，无本轮遗留作业。 |

证据：[最终试验回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_checkpoint_v3/revision-v3_1/attempt01/receipt.json)、[独立产物与关闭复核](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_checkpoint_v3/closure-checks.json)、[7份checkpoint冻结清单](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_checkpoint_v3/revision-v3_1/attempt01/frozen-checkpoints.json)、[对照结果](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_checkpoint_v3/revision-v3_1/attempt01/comparisons.json)、[16项测试日志](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_checkpoint_v3/revision-v3_1/tests.log)、[资源完成回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_checkpoint_v3/revision-v3_1/resource-status.json)。各文件完整SHA及分帧分母保存在`attempt01/scan-*.json`，原文固定集及身份manifest在`fixed-inputs/`。

v3.1[代码/方案绑定清单](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_checkpoint_v3/revision-v3_1/release-manifest.json)SHA256为`146a90cf1c4e84aef050795dea904909233d77f02d87ec365befbe75f3ad59c2`。原严格解析器SHA仍为`bdf9b497fcbff9cba6eeea8f61f8e7fa9c1246f552a19f6a45445e365405d95f`；首次失败代码及日志保持不变。

## 判断、限制与下一步

该固定范围支持“现有7个checkpoint具有明确源边界，独立提交账本可在提交后进程退出时恢复”。它没有验证生产原生Parquet续写或全文件剩余后缀处理，也没有改变科学质量门槛。新影子实现保存JSON与原文，不能直接替换生产入口；全源SHA建立的是本轮身份，独立关闭审计没有再次全量读取32.39 GB。固定4条是按位置选取的工程验证集，不代表后缀质量或超时率。

下一轮最小动作：以本轮冻结checkpoint和完整源SHA为输入，先将适配器接入与原生产schema一致的Parquet后缀输出，在独立目录验证新旧分片合并清单、通过/隔离分母和中断恢复；通过后再制定并执行一个文件的旧worker归属核对与锁交接。不得直接重启旧入口、重跑352个完成文件或在旧锁持有时写入生产目录。

截至本轮[交接快照](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_checkpoint_v3/handoff-status.json)，生产仍352 COMPLETE / 7 BUILDING，123,190,624条落盘、41,676条needs_review。PMC本地与API队列均暂停；数据模型调用新增0，API累计640请求、5,774,633已记账token。GPU5保持不分配，GPU6继续排除且未reset。本轮任务已结束；下一轮由外部调度器启动。

2026-10-22 20:32 UTC后继进展：[原生Parquet后缀与合并清单验证](20261022-pubchem-parquet.md)通过，166个前缀分片及固定28条两种中断恢复已核验；生产流式入口与锁交接尚未完成。本记录的v3/v3.1代码、方案和证据继续冻结。
