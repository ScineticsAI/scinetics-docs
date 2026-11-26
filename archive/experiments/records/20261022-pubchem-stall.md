# PubChem 七个未完成文件是否仍有有效进度

状态：**诊断完成，生产停滞待修复**。2026-10-22 19:03 UTC，七个 BUILDING 文件的生产 worker 均持续占约一个 CPU 核，采样期间没有读取或落盘进展；七个固定尾部窗口均在严格 SDF 解析调用内复现超时。当前仍为 352/359 文件完成，不能把存活进程解释为有效吞吐。本轮未修改生产代码、结束生产进程或自动恢复任务。产物保持 candidate，不能确认生物身份。

## 问题与协议 v1

区分三种解释：正常但尚未落盘、输入 I/O 等待、RDKit 单记录长时间计算。生产脚本每 10,000 条落盘，使用严格 SDF 解析和 canonical/isomeric SMILES，未设置单记录超时；仅凭 BUILDING 或存活 PID 无法判断有效吞吐。

1. 固定父 PID 3766848 及其自有子进程，记录进程启动标识、CPU ticks、I/O 计数、打开的原始 SDF 文件位置及输出分片状态。前后两次采样之间完成诊断准备，不 sleep。仅收集白名单字段，不读环境或凭据。
2. 每个 BUILDING 文件固定最后持久化字节位置至 worker 文件描述符位置，最大 256 MiB、10,000 条未持久化记录。用冻结的分隔符规则扫描，只选末尾已读取 4 MiB 内结束的完整记录；末尾不完整记录和恰好在缓冲区末尾的分隔符不纳入。原始 stat、窗口 SHA、每条字节位置和 SHA 保存到独立目录。若 worker 前进、输入改变、边界或范围不满足则保留限制，不猜测当前记录。
3. 七个固定尾部窗口由规则/RDKit 回放，最多七个诊断子进程并行。严格沿用 sanitize=True、removeHs=False、strictParsing=True、canonical=True、isomericSmiles=True 与原 RDKit 版本。分别记录解析和 SMILES 转换阶段；每记录总时限 5 秒，每个文件到首个超时立即停止，不重试。只终止本诊断创建的子进程，绝不碰生产进程。
4. 先用合成 SDF 验证边界、字节定位和冻结解析器结果等价，用合成忙循环验证超时可清理。诊断限 360 秒，资源托管限 480 秒；node-3 / h100-nas，最多 8 CPU、8 GiB 预算、0 GPU，磁盘预留 50 GiB，无模型调用。
5. 成功标准是七文件状态分母闭合、现场采样可比较、固定输入和阶段结果可追溯。超时仅表示在本阈值内未完成，不证明死循环或化学无效；不得将超时转换成通过。若定位到阻塞阶段，仅形成后继修复方案，本轮不扩量或重写旧结果。

独立目录：`/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stall_diagnostic_v1/`。既有生产目录：`/nas/nas7/AI4AI/experiments/data/20261022_resource_expansion/pubchem-graphs/`。生产脚本 SHA256 为 `bdf9b497fcbff9cba6eeea8f61f8e7fa9c1246f552a19f6a45445e365405d95f`；H100 与 Pro5000 不共享路径假设。

本记录仅在内部 docs，未同步 open_docs。无 D0 回连，不修改 PMC 暂停、质量阈值、预算或监督器期限。

## Attempt 01 与协议 v1.1

19:00 UTC 首次执行在输入冻结阶段失败，未进入 RDKit 回放。第六个文件的已读取窗口包含 10,082 条完整记录，其中末尾 4 MiB 前有 9,620 条、尾部有 462 条。文件描述符位置包括预读数据，因此“窗口内全部完整记录必须少于 10,000 条”不是正确的未落盘上限。原代码、五个已冻结窗口、现场快照、失败日志和资源 FAILED 回执全部保留在原目录。

协议 v1.1 只修正此诊断口径：要求末尾读取块之前的完整记录数少于 10,000，且实际选入的 ordinal 严格小于最后 checkpoint ordinal + 10,000；因此自动排除预读到下一次落盘边界之后的记录。不改变 256 MiB、七文件、5 秒、360 秒或严格 RDKit 语义。新代码与输入写入 `attempt02/`，加入预读越界及过期 checkpoint 的合成测试；这是有明确修订的再次诊断，不恢复任何生产或 PMC 失败队列。

## Attempt 02：观察与结果

资源任务 `pubchem-stall-20261022-r02-v11` 在 node-3 / h100-nas 使用 8 CPU、0 GPU，19:03:11–19:03:24 UTC 执行，exit 0；资源监督器、诊断主进程与全部诊断子进程均已退出。资源规划内存预算 8 GiB，不作为实测峰值或硬限制。RDKit 版本 `2026.09.1`，诊断代码 SHA256 `940c82055187a5ad1475e63f6243252093d68e3b9ca657d579a433f94ebedf55`。输入冻结后回放约 6.14 秒；9 项合成测试通过。

| 检查 | 实测结果与分母 |
|---|---|
| 生产进度 | 359 个文件中 352 COMPLETE、7 BUILDING；累计 123,190,624 条落盘进度、41,676 条 needs_review。本次没有增加生产完成数。 |
| 现场进程 | 11.79 秒窗口内，七个自有 worker 各使用单核的 99.73–99.90%；读取字符、读取字节、SDF 文件位置和输出分片增量均为 0。最近落盘距采样已 5.95–6.82 小时。 |
| 固定输入 | 7 份尾部快照、3,343 条选入记录的 SHA 和字节长度全部复验；原始 stat 与最后已写分片 SHA 保持一致。 |
| 诊断分母 | 3,343 条中实际尝试 1,429 条：1,422 条正常返回、7 条超时；遇到每文件首个超时后停止，余下 1,914 条未尝试。正常返回项均通过原规则，不代表生物学准确率。 |
| 阻塞阶段 | 7/7 超时均停在 `next(ForwardSDMolSupplier(... sanitize=True, removeHs=False, strictParsing=True))` 调用，未出现对应 `parse_end`，未进入 canonical SMILES。不能再细分为文本解析或具体 sanitization 算子。 |
| 生产保护 | 全部 359 文件的 state/progress 哈希不变，生产代码 SHA 不变；没有写回诊断结果，没有生产重试或新模型调用。 |

证据：[汇总及逐文件 CPU/I/O 差分](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stall_diagnostic_v1/summary.json)、[固定输入总清单](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stall_diagnostic_v1/attempt02/inputs.json)、[回放回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stall_diagnostic_v1/attempt02/attempt01/receipt.json)、[阶段事件](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stall_diagnostic_v1/attempt02/attempt01/events.jsonl)、[9 项测试](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stall_diagnostic_v1/attempt02/tests.log)、[进程清理检查](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stall_diagnostic_v1/attempt02/closure-checks.json)。v1 的[失败日志](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stall_diagnostic_v1/failed-capture-task.log)保留。

## 判断、边界与后继方案

证据支持“七个生产分支没有可见有效进度，并在相应已读取尾部存在可复现的 RDKit 严格解析长计算”，不支持将其解释成等待 NAS 读取。未采集生产进程堆栈，因此不能断言每个超时记录就是生产 worker 当下执行的同一条，也不能把 5 秒超时证明为无限循环、化学无效或来源损坏。没有完成余下文件或跨表身份验收。

19:03 UTC提出的后继修复方案v2：使用这七条冻结超时记录和各自紧邻的已返回控制记录，共14条固定输入，验证独立进程硬超时、超时原文/偏移/哈希隔离、子进程清理后继续处理下一条。控制记录必须与冻结原解析器全部字段一致；超时记录不得记为通过，不降低sanitize、立体或组分规则。**19:31 UTC补充：该固定集已通过独立试验**，见[后继隔离验证](20261022-pubchem-timeout.md)；生产接续与锁交接仍未执行。

本诊断结束时，这14条[固定输入及控制结果哈希](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stall_diagnostic_v1/successor-fixtures-v2/manifest.json)仅由规则生成，当时未再次调用RDKit；后继执行另见上文链接。它们由本次结果选择，只能用于探索性修复验证，不能宣称独立留出评测或全库语义通过。

恢复生产前还需验证最后已写分片和 ordinal 连续性、全源 SHA 计算方式及锁交接，确保既有 352 个完成文件不重跑、七个未完成文件不丢弃已写分片。旧生产 worker 仍存活；本轮未停止它们，后继必须确认归属和停止/接续协议，不能在旧锁被持有时起第二个写入者。PMC 两条失败队列仍暂停；本轮至此完成，不新增运行队列。
