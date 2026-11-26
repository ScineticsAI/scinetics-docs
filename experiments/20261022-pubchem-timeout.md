# PubChem 单记录超时后能否安全继续解析

状态：**固定14条的超时隔离验证通过，生产尚未迁移**。2026-10-22 19:31 UTC核验：7条超时完整隔离，之后7条控制结果与旧解析器全部字段一致；10项合成测试通过。本试验承接[停滞诊断](20261022-pubchem-stall.md)，生产仍为352/359文件完成、7个旧worker存活。所有结果保持candidate，不构成生物身份确认。

## 问题与协议 v2

问题：保持原 RDKit 化学规则，能否在单条记录超过 5 秒时结束本试验创建的解析进程，完整隔离该条，再由新解析进程继续处理下一条？

- 输入固定为上一轮的[14 条 manifest](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_stall_diagnostic_v1/successor-fixtures-v2/manifest.json)：7 条超时记录和各自前一条已返回控制记录。逐项复核原始字节范围、SHA、源 stat 和冻结解析器 SHA；不增加新记录。这是诊断选择的探索性修复集，不是独立留出评估。
- 串行按 manifest 中“超时→控制”顺序处理。该测试顺序故意与源 ordinal 顺序不同，只证明超时后可继续，不证明生产断点接续或连续 ordinal。
- 解析子进程复用原冻结 `parse_record`，RDKit 版本 `2026.09.1`、sanitize=True、removeHs=False、strictParsing=True、canonical/isomeric SMILES 与全部组分策略不变。正常记录复用子进程；只有超时或异常才清理并另建子进程。父进程不在进程内调用 RDKit 处理真实记录。
- 解析前有 ready 握手，进程启动独立上限 30 秒；单记录从父进程发出任务开始限 5 秒，超时仅记为 `needs_review` / timeout。保留原文、源位置、SHA、版本、子进程退出状态和超时耗时；清理失败立即停止，不允许继续。退出/协议错误同样留失败证据，不能计为通过。
- 成功条件：14/14 输入闭合；7/7 控制完整结果 SHA 与旧解析器一致；7/7 原超时条在本阈值内隔离，原文哈希一致；7/7 后继控制成功；全部试验子进程退出；生产代码及359文件 state/progress 哈希未变。任一不满足则保留失败，不扩量。
- 合成测试先覆盖正常/拒绝结果等价、进程复用、忙循环硬超时、异常退出、清理后继续、输入损坏拒绝与输出留证。合成异常不得用于真实输入路径。测试只证明机制，不代表生物学准确率。
- node-3 / h100-nas，最多2 CPU、2 GiB规划预算、0 GPU，试验整体180秒、资源托管240秒，磁盘预留50 GiB。14条量小，不做吞吐最优宣称。数据模型调用为0，不改变PMC暂停或API预算。

独立目录：`/nas/nas7/AI4AI/experiments/data/20261022_pubchem_timeout_guard_v2/`。执行前保存方案快照、代码/输入哈希、测试日志与资源probe/plan。只写内部docs和独立产物，不同步open_docs，不回连D0，不停止旧生产进程，不改变监督器期限。

## Attempt 01：观察与结果

任务 `pubchem-timeout-20261022-r03-v2` 经8节点probe及node-3预检、CPU协作锁启动；实际使用node-3 / h100-nas的2个逻辑CPU（0、2），0 GPU。2 GiB为规划内存预算，不是实测峰值或硬限制。命令运行19:29:10–19:29:51 UTC，exit 0，共41.32秒；其中固定真实输入试验37.23秒。没有重试或扩量。

| 检查 | 实测结果与分母 |
|---|---|
| 输入血缘 | 14/14冻结原文SHA、字节长度、源stat及原始对应字节区间一致；只读这些区间，没有重新计算7个完整源文件SHA。 |
| 超时隔离 | 7/7到5秒期限仍未返回，父进程在5.0018–5.0050秒判定超时，全部保持needs_review；原文、位置、SHA、规则/版本及退出状态完整留存。 |
| 超时后继续 | 7/7控制记录均在新子进程返回；控制完整结果SHA与上一轮旧解析器结果一致。每个控制调用耗时7.37–10.01毫秒，不含子进程启动。 |
| 进程清理 | 真实试验创建8个解析子进程；7个因超时结束、1个正常退出。全部子进程、试验入口及资源监督进程均已退出，独立/proc复核通过。 |
| 合成机制测试 | 10项通过，含立体/组分结果等价、缺CID/未终止记录保持拒绝、正常进程复用、忽略SIGTERM的忙循环经SIGKILL清理并继续、异常退出、输入SHA/字节范围/版本不符拒绝及禁止覆盖。 |
| 生产保护 | 从准备到执行后的359文件state/progress哈希和分片数量不变，生产解析器SHA不变；7个旧worker的PID与启动标识仍一致。没有写回生产。 |

解析器SHA256为 `bdf9b497fcbff9cba6eeea8f61f8e7fa9c1246f552a19f6a45445e365405d95f`；隔离器SHA256为 `f4e660753dfc79f7b526bdb898fc237a4ed2be86353a59f9a456b2453b1c439c`；输入manifest SHA256为 `f35c2c5d9e384aa70169764298cc62036ec6839bf819b9283e1164ec2fcc7bdd`。执行前的[方案快照](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_timeout_guard_v2/protocol-v2.md)和[代码绑定清单](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_timeout_guard_v2/release-manifest.json)保留。

证据：[试验回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_timeout_guard_v2/attempt01/receipt.json)、[独立关闭与完整性检查](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_timeout_guard_v2/closure-checks.json)、[输入验证](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_timeout_guard_v2/attempt01/input-verification.json)、[10项测试日志](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_timeout_guard_v2/tests.log)、[资源完成状态](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_timeout_guard_v2/resource-status.json)。逐条outcome及7份隔离回执保存在attempt01中；本页不展开原始记录。

## 判断与决定

该固定集支持“进程外期限能够隔离长计算并继续处理，控制字段保持一致”。超时仍只意味着5秒内未返回，不证明化学无效、来源损坏或无限循环；本次没有继续定位具体sanitization算子。该集有一半记录预先选自超时项，37.23秒及0.188条控制/秒不能外推为生产吞吐或全库超时率。

当前隔离器是独立试验组件，没有生产checkpoint恢复、锁交接或全源摘要接续能力。只读观察helper会把旧attempt02目录放到导入路径前部，后验核对该处冻结解析器与本试验副本SHA完全相同；集成前仍应改成绝对路径与SHA绑定，消除隐含导入依赖。本轮不改已经执行的冻结代码。

PMC两条支路保持暂停，新增模型调用为0；API累计仍640请求、5,774,633已记账token。GPU5不分配，GPU6继续排除且未reset。完整来源及跨表实体关系验收未完成。

## 后续边界

下一轮最小动作是独立实现并测试checkpoint接续适配器：冻结7个现有checkpoint和最后分片元数据，在隔离目录验证ordinal/字节连续性、超时隔离分母、全源SHA计算、模拟中断后无遗漏/重复及锁冲突拒绝。先固定绝对导入与SHA，再形成明确的旧worker归属核对和锁交接方案。旧352个完成文件不能重跑，旧worker持锁时不能起第二个生产写入者。本轮已结束所有试验进程，不自动扩大范围。

2026-10-22 20:06 UTC后继进展：[断点接续与源文件身份验证](20261022-pubchem-checkpoint.md)已核对7文件全源SHA、checkpoint及70,000条末分片原文，固定28条在中断恢复后与对照一致。生产Parquet续写及锁交接仍未执行，本记录的固定14条试验和原版本保持冻结。
