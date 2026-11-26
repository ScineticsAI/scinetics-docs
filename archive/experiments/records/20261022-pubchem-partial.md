# PubChem 固定范围的部分接续

状态：**2026-10-22 22:31 UTC，固定60,000条接续及独立完整性审计通过。**新增59,999条规则通过候选、1条超时隔离；当轮`Compound_155500001_156000000` 达480,000 / 490,459条，剩10,459条，后缀未纳入v7登记。**23:01 UTC后继已完成最后10,459条、真实EOF与v9登记，恢复登记为354/359**，详见[EOF与登记](20261022-pubchem-eof.md)。本页保留v8冻结范围和历史证据。承接[恢复登记](20261022-pubchem-registry.md)，所有结果为 candidate，不确认生物身份。

## 问题与协议 v8

该源全源扫描分母为490,459条，原前缀420,000条、426条needs_review，剩余70,459条。v6.1只接受全源剩余量不超过60,000条，不能直接套用于本源。本版本将本次冻结终止序号与全源分母分开，检查部分接续能否保留连续ordinal、字节位置、隔离证据和可恢复提交。

- 固定输入为h100-nas域原SDF、v3.1全源扫描回执、v4前缀清单、旧生产checkpoint以及v7恢复登记。执行前重算4,014,238,873字节全源SHA，核对源stat、42个前缀分片SHA、登记版本及生产代码/metadata；任何变化或锁冲突即停止。
- 本次只允许零起始ordinal `[420000, 480000)`，最多60,000条；全源分母始终为490,459，不以本次终点假冒EOF。到达480,000即停止并写PARTIAL_CANDIDATE；重复打开同一固定范围不得越界或重复处理，剩余10,459条须另冻范围。
- 保留v6.1的严格RDKit策略、RDKit 2026.09.1、5秒单记录期限、32 MiB单条上限、10,000条/128 MiB提交批次、50 GiB磁盘余量。原有失败不重试、不放宽质量门槛；程序/RDKit处理原始记录，Codex不逐条判别。
- 新代码仅在独立实验目录；修改前核查没有PubChem worker使用相同代码。旧65个PID及进程组必须为空，同时取得七个旧锁核验metadata；执行持本源锁与新输出锁，不发送旧进程信号、不覆盖旧数据。
- 资源使用node-3/h100-nas、2逻辑CPU、0 GPU、4 GiB规划。应用最多600秒，资源托管660秒；STOP、期限或60,000条上限到达时保存已处理的有界批次，禁止自动重试或自动扩大。PMC保持暂停，模型/API调用增量0；Pro5000 GPU5不分配、GPU6排除，不reset。
- 先以合成数据测试冻结范围、超限拒绝、EOF分母、部分提交恢复和二次打开不越界；执行后独立核对全合并ordinal/字节/分母及新后缀全部原文、Parquet和隔离账本，确认代码版本、旧生产未变、进程退出和七锁释放。

产物目录：`/nas/nas7/AI4AI/experiments/data/20261022_pubchem_partial_v8/`。成功定义为上述测试及审计通过；只增加可追溯候选解析范围，不增加完整文件数、不代表生物身份确认或全局查询登记。旧v7查询和生产统计保持其原有范围。若中途停止，按实际提交量报告PARTIAL，不宣称60,000条已完成。

## 执行与决定

协议在执行前保存为产物目录中的`protocol-v8.md`。28项合成测试通过，22个代码/输入/协议文件由release-manifest冻结。修改前未发现PubChem worker；解析器、超时保护和分片账本与v6.1完全相同。全源4,014,238,873字节SHA复核通过，旧65个PID不存在、七锁同时核验通过，未发送任何旧进程信号。

资源run `pubchem-partial-20261022-r09-v8` 在node-3/h100-nas使用CPU [0,1]、0 GPU，实际22:27:06–22:30:07 UTC，退出码0。60,000次解析对应60,000条提交，没有重试；解析与重开审计174.67秒，规则通过候选约343.5条/秒。这是单次固定范围观测，不是最优并发或吞吐对照。4 GiB为规划值，中途主进程VmHWM 491,572 KiB，未测整个进程树峰值。

| 范围 | 记录 | 规则通过候选 | needs_review |
|---|---:|---:|---:|
| 继承前缀 | 420,000 | 419,574 | 426 |
| 本轮新后缀 | 60,000 | 59,999 | 1 |
| 合并候选范围 | 480,000 | 479,573 | 427 |

新隔离原因仅1次`record_deadline_exceeded`；5秒超时后保留原文和位置，不推断为化学无效。六个新分片与42个旧分片衔接，终点为ordinal 480,000、字节3,926,225,674；全源分母仍为490,459条、4,014,238,873字节，状态为PARTIAL_CANDIDATE、`complete_source=false`、`stop_reason=frozen_scope_limit`。

独立审计逐条检查48分片的全部480,000条ordinal/字节/状态分母；新60,000条及406,203,165字节原文与Parquet、原始源字节、隔离账本全部一致。22个冻结文件摘要匹配，旧生产359份state/progress、分片数和解析代码未变；主程序、资源监督器、2个解析子进程及其进程组已退出，七锁可同时取得。新增模型/API调用0，PMC两支路继续暂停，已记账请求/token未变。

证据：[候选回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_partial_v8/attempt01/receipt.json)、[合并清单](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_partial_v8/attempt01/candidate/merged-manifest.json)、[独立审计](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_partial_v8/closure-audit.json)、[28项测试](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_partial_v8/tests.log)、[版本绑定](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_partial_v8/release-manifest.json)、[退出核验](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_partial_v8/process-closure.json)、[资源回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_partial_v8/resource-status.json)。

## 下一轮范围

以下为v8完成时的交接要求，已由[后继v9](20261022-pubchem-eof.md)执行并验收。v8原产物和冻结范围保持不变。

以本次已审计的480,000条合并清单为前缀，另冻 `[480000,490459)` 的10,459条方案，复核源stat/SHA、旧checkpoint、新前缀摘要、七锁及资源。v8范围不可修改，也不能把重新打开v8当作扩大授权范围；v7登记仍只计本源420,000条，后继入口须明确验证v7→v8谱系，避免重算60,000条。全源EOF核验后再纳入新的登记版本。

六文件实际未接续总量降至1,353,646条；v7冻结登记仍为353/359、123,250,560条和41,733条needs_review，本次60,000条/1条隔离尚未写入该登记及查询。旧生产统计仍352/359。机器可读边界和计数见[后续交接](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_partial_v8/continuation-handoff.json)。PMC修复试验、全局身份关联和旧自动统计接入恢复登记仍待后续任务；本轮不扩大范围。
