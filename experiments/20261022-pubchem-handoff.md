# PubChem 旧池交接与单文件有界接续

状态：**2026-10-22 21:36 UTC，v6.1单文件59,936条接续和独立审计通过；旧池退出原因未明。**承接[单文件流式验证](20261022-pubchem-stream.md)，本轮只回答旧池能否按明确归属和七锁交接退出，以及新入口能否接完一个冻结来源的剩余范围。所有产物仍为candidate。

## 固定方案

选择七文件中剩余条数最少的 `Compound_171000001_171500000.sdf`：既有430,000条，v3.1全源顺序读取回执489,936条，尾部59,936条。沿用原严格RDKit策略、2026.09.1版本与5秒单记录期限；保留原前缀Parquet、全部隔离原文和失败记录。范围绑定源stat、继承完整SHA、原checkpoint摘要与全记录分母，执行前重算所选源完整SHA。新代码独立于旧生产代码，使用v5已验证的分片账本/Guard；不改原生产输出。

入口每次最多60,000条、10,000条/128 MiB分片、32 MiB单条、600秒应用上限。分片提交后可恢复，未提交暂存保留；期限或STOP到达时提交已处理的有界缓冲，标PARTIAL_CANDIDATE。达到全源记录数后必须确认EOF、字节长度和源stat，才写COMPLETE_SOURCE_CANDIDATE；该状态只表示冻结文件的解析覆盖。失败不自动重试。优先保留128 MiB内的批次，达到字节限先提交上一批，绝不因扩量突破内存边界。

在任何生产进程信号之前保存全局及359个文件state/progress摘要、七文件inputs/进度/状态副本、旧池65个PID的UID/启动ticks/组身份和七锁状态。必须与既有归属记录吻合且同组无额外进程；用pidfd绑定身份，先终止旧父进程再终止其64个worker。仅SIGTERM，若30秒未退出或锁未释放，本轮停止，不自动升级。未修改生产解析器，未启动352个已完成来源。停止旧池是本次已授权故障修复的执行步骤，七个旧BUILDING状态作为历史证据保留，文档明确它们不再运行。

新worker持所选旧生产锁与独立后缀锁，仅写 `/nas/nas7/AI4AI/experiments/data/20261022_pubchem_handoff_v6/attempt01/`。合并清单引用旧前缀及新后缀，分别记新记录、全文件分母和隔离，不覆盖旧生产计数。资源计划node-3/h100-nas、2逻辑CPU、0 GPU、4 GiB规划、50 GiB余量，资源托管上限660秒；先用skill probe/plan核验。无模型/API调用，不涉及Pro路径、GPU5/6或监督器设置。

## 验收与停止条件

执行前合成测试验证原子分片恢复、锁冲突、错误分母/EOF不能通过、批次上限与续跑无重复。试验后独立逐分片核对原文/Parquet/拒绝账本、连续ordinal/字节、源摘要和前缀哈希；确认旧池与新解析子进程退出、七锁可释放、旧生产状态/进度/分片和代码不变。任一失败记录FAILED或PARTIAL并保留证据，不扩到其余六个文件。新candidate文件不会自动注册全局查询或宣称实体身份已确认。PMC维持两支路质量暂停，模型调用预算增量0。

## 实际执行

v6先行尝试在进程身份集合变化时停止；v6.1按实际空池状态重新冻结操作方案，结果见下文。

## v6.1 修订：旧池已退出后的接续

2026-10-22 21:31 UTC，v6在pool_identity_or_membership_changed门槛处退出，发生在任何信号或数据解析之前。运行前65个旧进程匹配；21:29核查剩31个，21:30核查全部65个PID消失。七把锁可取得，359文件state/progress及分片数量与v5末尾快照相同；退出原因未确定。本账号内核journal不可见，无证据归因为OOM或特定操作者。失败日志、全源SHA回执和未发送信号证据保留。

新操作版本v6.1在独立revision-v6_1目录运行；RDKit/账本/范围/时间/质量门槛均不变。删除发送信号的执行分支，改为两次确认旧65个PID路径全部不存在、旧进程组为空，且同时持有七锁核对冻结metadata；任何新占用均拒绝。随后持所选来源锁做同一59,936条有界candidate接续。此为依据已变化状态人工修订的尝试，不自动重试旧数据失败队列。只有候选产物审计和退出核验全部通过才报告接续完成。

## v6.1 实际结果与决定

2026-10-22 21:36 UTC，单文件剩余 **59,936 条全部接续完成**，59,879条规则通过候选、57条needs_review（其中1条5秒超时隔离）。原430,000条前缀与新后缀合并为489,936条、145条needs_review，EOF/字节长度/分母闭合，状态为COMPLETE_SOURCE_CANDIDATE。超时和严格解析失败仍隔离，不等于已判为化学无效；没有确认生物身份。

资源run `pubchem-handoff-20261022-r07-v6_1` 在node-3/h100-nas使用CPU [0, 1]、0 GPU，实际21:32:25–21:35:50 UTC，COMPLETE/exit 0。解析与重开审计耗时200.41秒，规则通过候选约298.8条/秒；这是单次剩余范围观测，不是最优并发对照。4 GiB为规划值；中途主进程VmHWM为635,160 KiB，未测整个进程树峰值。

23项合成测试通过。执行前重新计算所选3,701,432,715字节完整源SHA，与v3.1一致。独立审计读取全部489,936条合并记录、49个分片；逐条核对新59,936条及568,416,374字节原文blob、原始字节、Parquet、隔离账本和连续ordinal/字节范围；19个冻结文件摘要未变。旧生产359份state/progress、分片数和解析代码未改，新worker及2个解析子进程已退出，资源进程组为空，七锁释放。

旧生产目录仍显示352 COMPLETE / 7 BUILDING、123,190,624条和41,676条needs_review；旧BUILDING已没有原worker，不能当作仍在运行。新增结果单独存为candidate，没有重跑352文件或把旧生产统计改写成353。按旧前缀+新后缀的合并清单计算，本文件解析覆盖已完成，但全局查询注册及其余六文件仍未完成。

证据：[新文件回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_handoff_v6/revision-v6_1/attempt01/receipt.json)、[合并清单](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_handoff_v6/revision-v6_1/attempt01/candidate/merged-manifest.json)、[独立审计](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_handoff_v6/revision-v6_1/closure-audit.json)、[23项测试](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_handoff_v6/revision-v6_1/tests.log)、[19文件版本绑定](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_handoff_v6/revision-v6_1/release-manifest.json)、[七锁交接](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_handoff_v6/revision-v6_1/attempt01/handoff-receipt.json)、[源SHA复核](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_handoff_v6/revision-v6_1/attempt01/source-verification.json)、[资源回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_handoff_v6/revision-v6_1/resource-status.json)、[进程关闭](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_handoff_v6/revision-v6_1/process-closure.json)。失败前继见[v6失败回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_handoff_v6/attempt01/failure.json)与[外部进程变化诊断](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_handoff_v6/concurrent-change-diagnostic.json)。

后继：[恢复登记与单文件查询核验](20261022-pubchem-registry.md)于22:01 UTC通过；旧自动统计仍保留历史状态，全局实体关联尚未完成。下一轮复核源stat、前缀、七锁与真实资源后，优先接续剩余最短的Compound_155500001_156000000（70,459条，须仍分成不超过60,000条的有界调用，并为新范围另冻方案）。当前v6.1清单仅绑定本文件，不能直接改参数扩范围。PMC两支路继续暂停，数据模型/API调用增量0。
