# PubChem 单文件流式接续验证

状态：**2026-10-22 21:02 UTC，v5 固定范围验证通过，生产未恢复**。单文件10,004条的对照与提交中断恢复结果一致，10,002条规则通过、2条超时隔离；15项合成测试与独立关闭审计通过。承接[原生 Parquet 验证](20261022-pubchem-parquet.md)，所有输出仍为candidate，不能据此确认化学有效性或生物身份。

## 问题与固定方案

从七个未完成文件按名称排序的第一文件 `Compound_132500001_133000000.sdf` 的已冻结 checkpoint（10,000 条、78,914,262 字节）开始，预先冻结随后 10,004 条的 ordinal、字节范围与原文 SHA。完整源摘要继承 v3.1 回执，运行前后核对 stat；本次不声称重算全源 SHA。原始数据只由规则/RDKit处理。

保持生产严格解析策略、RDKit版本与5秒记录期限。新入口顺序读取原始文件，不依赖预先拆出的逐记录文件；每次最多10,000条及128 MiB原文缓冲，单记录32 MiB上限，过大即失败并保留证据。每个提交使用原生Parquet schema、guard账本和连续原文blob，校验原文/SHA/位置与状态分母后原子提交。恢复逐分片校验，只保留分片元数据，不累计全部结果、不在每次提交重读全部历史。范围固定到预先冻结的终止ordinal；到限仍标PARTIAL_CANDIDATE。

比较不中断对照与提交第一分片后退出、再恢复的分支。两者各处理相同10,004条，最多20,008次RDKit调用；不自动重试解析失败，不改变原有超时/隔离策略。前4条另与v4既有结果全字段比较。成功要求：两分支完整结果与原文摘要相同；10,000+4分片、序号/字节连续、拒绝分母闭合；未提交暂存不计数、损坏拒绝、超时不能通过、锁冲突拒绝等合成测试通过；试验进程退出；生产359份state/progress、分片数、代码和旧worker身份不变。任一失败停止，保留现场，不自动扩大范围。

## 资源、执行边界与产物

独立目录 `/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stream_v5/`，已确认新代码路径此前不存在；生产代码冻结。使用cluster-resource-executor probe/plan/launch，node-3 / h100-nas，2逻辑CPU、0 GPU、4 GiB规划内存、50 GiB磁盘预留。整个验证最多600秒，单分支最多250秒，合成测试60秒；若期限内未完成据实记为不通过。本轮总时限20分钟。

旧主进程3766848使用64-worker共享ProcessPoolExecutor。只读检查进程归属、源文件描述符与锁，制定整池交接边界；本轮不终止旧任务，不改生产输出路径。PMC保持暂停，数据模型调用0，不涉及D0、凭据、open_docs、发布、GPU5/6或监督器配置。该固定范围是工程验证，非独立语义评估或吞吐最优证明。

## Attempt 01：实际结果

任务 `pubchem-stream-20261022-r06-v5` 经8节点probe和启动前复查，在node-3 / h100-nas使用CPU 1、3，0 GPU。应用执行时间为20:59:48–21:01:20 UTC，资源回执COMPLETE / exit 0；应用验证耗时90.66秒。4 GiB为规划值，未测进程树内存峰值。

| 检查 | 结果与分母 |
|---|---|
| 冻结输入 | ordinal 10,000–20,003，共10,004条；原始字节区间[78,914,262, 158,733,575)，79,819,313字节。清单在任何RDKit调用前落盘，SHA为`3427e558fa2fe364bc2172004b4211c1442d251f1b28cf57567bc16cb3a5f007`。 |
| 原生分片与恢复 | 两分支均生成10,000+4两分片；提交第一分片后exit 77，再打开时直接从ordinal 20,000恢复，未重算该分支已提交的10,000条。完整结果逐字段相同，前4条与v4结果相同。 |
| 质量与溯源 | 每分支10,002条source_graph_parsed候选、2条needs_review，后者均为5秒期限隔离；失败原文、SHA、范围和guard状态保留。超时不等于化学无效。合并旧前缀后每分支20,004条、2条needs_review，PARTIAL_CANDIDATE / complete_source=false。 |
| 调用和吞吐 | 共20,008次规则/RDKit调用，独立输入仍为10,004条；数据模型调用0。不中断43.96秒，提交退出43.995秒、恢复1.028秒；规则通过候选的端到端吞吐分别约227.5、222.2条/秒。这是单固定范围工程测量，不能用中断对照选择最优并发。 |
| 合成测试 | 15项通过：增量提交不重读历史、恢复不重放、未提交暂存保留、原文blob损坏、有效Parquet与账本不一致、拒绝账本损坏、进度非提交权威、序号/字节缺口、重复提交、源变化、schema/批量限制、锁冲突与timeout不得通过。 |
| 独立关闭复核 | 两分支全部20,008条新结果及159,638,626字节原文blob逐条核对冻结摘要/范围；两份合并清单的40,008条序号/字节/状态分母闭合；11份执行前绑定文件哈希未变。3个writer、7个解析子进程及入口均退出，托管进程组为空、资源监督进程已退出。 |
| 生产保护 | 359份生产state/progress摘要、分片数、解析代码和7个活动worker身份不变，7个锁仍冲突。生产仍352 COMPLETE / 7 BUILDING、123,190,624条落盘、41,676条needs_review；本轮新增生产行数0。 |

证据：[固定输入](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stream_v5/attempt01/input-freeze.json)、[试验回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stream_v5/attempt01/receipt.json)、[15项测试](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stream_v5/tests.log)、[独立关闭审计](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stream_v5/closure-checks.json)、[进程组关闭](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stream_v5/process-group-closure.json)、[资源回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stream_v5/resource-status.json)。

执行前[版本绑定](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stream_v5/release-manifest.json)SHA为`42780636adf7af86b2d77e0f7413b386435cdb84b4906555cd426fba87bf83a6`，包含v5方案、代码和继承输入证据；[方案快照](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stream_v5/protocol-v5.md)保持原样。数据运行没有失败attempt；辅助进程池检查第一次误用了其他Python版本的方法名，失败记录已保留，按本机3.11实际源码更正后完成，只读检查未影响任务。

## 交接限制与下一步

[只读进程池检查](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stream_v5/handoff-analysis.json)确认旧父进程和64个子进程均属于当前账号且启动身份未变，7个子进程各持一个未完成SDF和run.lock，其余57个子进程采样时休眠。本机Python 3.11的`terminate_broken`会终止池中其他worker；单杀一个worker会影响整池，不能当作独立文件交接。

本轮支持“固定单文件范围的顺序读取、生产分片尺度、原生schema、原文blob与增量提交恢复一致”。入口仍是实验入口：输出限制为独立目录，并使用10,004条冻结清单约束验证；它尚未成为任意剩余范围的生产入口，也未验证全文件EOF、长期资源边界或全局查询注册。旧前缀全量科学解析、全源SHA重算和跨来源身份均未纳入本次。

下一轮最小动作：在新版本方案中把剩余范围绑定到已核验源SHA/总记录数并保留批次上限，冻结全局与七文件checkpoint；重新核对整池PID/归属后受控退出旧池，确认全部进程退出及七锁释放，先进行一个文件的有界candidate接续。不得重跑352个已完成文件、复用旧代码原地热改或在旧锁持有时写生产目录。正式交接尚未执行。

21:02:45 UTC[交接快照](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stream_v5/handoff-status.json)：PMC本地仍13 done / 19 failed / 1,033 pending；API仍335 done / 249 partial / 56 failed，均暂停。API累计640请求、5,774,633已记账token，GPU5未分配、GPU6仍排除且未reset。本轮试验与资源托管已结束，下一轮由外部调度器启动。

后继：2026-10-22 21:36 UTC，[旧池交接与单文件接续](20261022-pubchem-handoff.md)已完成另一冻结文件的59,936条尾部candidate；旧池退出原因未明，原生产统计保留。
