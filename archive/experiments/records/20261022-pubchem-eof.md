# PubChem 部分后缀的接续、EOF与候选登记

状态：**2026-10-22 23:01 UTC，10,459条接续、真实EOF、独立审计和候选登记均通过。**本源490,459条完整，保留427条needs_review；恢复登记升至354/359，两份恢复来源共980,395条可追溯查询。承接[部分接续](20261022-pubchem-partial.md)，结果仍为candidate，不确认生物身份。旧自动统计仍352/359，尚未接入新登记。

## 问题与协议 v9

验证v7登记的420,000条、v8已审计的480,000条和本轮EOF能否构成不重复、不遗漏的连续来源谱系，并将此前未登记后缀纳入新的可追溯查询版本。

- 固定来源为h100-nas域`Compound_155500001_156000000.sdf`；全源490,459条、4,014,238,873字节。v8前缀48分片、480,000条、427条needs_review、字节终点3,926,225,674。本次零起始ordinal仅`[480000,490459)`；不重算v8新增60,000条，不重试旧失败。
- 冻结v7登记、v8 range/receipt/merged-manifest/closure-audit及交接回执的SHA；核验v7→v8→v9来源、策略、RDKit、原checkpoint和分片前缀谱系。执行前重算全源SHA、检查stat及48分片SHA，任一变动或锁冲突即停止。
- 复用已验证的严格RDKit 2026.09.1解析器、5秒单条期限、32 MiB单条上限和10,000条/128 MiB提交；原始记录由规则/RDKit处理。新代码只放独立实验目录，生产代码及历史产物保持冻结。修改前核查无同代码worker；七锁及旧池退出条件沿用既有门槛。
- node-3/h100-nas，2逻辑CPU、0 GPU、4 GiB规划，解析应用最多300秒、整项托管600秒，磁盘保留50 GiB。先测试谱系不匹配、前缀断裂、重复登记、错误EOF和提交后恢复等拒绝路径。无自动重试；STOP或期限到达按实际提交记录PARTIAL。
- 解析完成后独立审计全50分片（预期）ordinal/字节/分母及新10,459条原文、Parquet和隔离账本；EOF必须同时满足全源记录数、字节终点和无额外记录。旧production metadata及代码摘要必须未变，任务和子进程退出、七锁释放。
- 只有EOF与独立审计通过，才写新的版本化候选登记：继承v7的359来源，对本来源以已核验完整清单替换其部分计数，并保留旧生产计数及证据级别。查询覆盖两份已恢复来源，使用source_key+ordinal避免混淆不同文件。登记必须核对计数增量、剩余5来源、分片摘要和实际读取；不宣称其余352份已重新逐记录审计，也不修改旧自动统计。
- PMC两支路保持暂停，新增模型/API调用0；GPU5不分配，GPU6排除且不reset。无D0回连，无凭证读取、发布、推送、外发消息或open_docs同步。

产物：`/nas/nas7/AI4AI/experiments/data/20261022_pubchem_eof_v9/`。成功标准为固定范围、EOF、独立完整性审计、版本化登记及独立查询消费核验全部通过。失败或中断保留attempt和证据，不绕过门槛；已通过的子阶段与尚未完成的登记分别报告。该固定输入延续已有探索性验证，不是生物学准确性或性能最优证明。

## 执行与结论

协议在执行前保存为产物目录中的`protocol-v9.md`。47项测试通过，涵盖合成拒绝路径、冻结谱系、错误EOF、提交恢复、重复登记、查询来源区分及文件/数据库变更检测。36个代码、协议与输入引用文件冻结；解析器、RDKit保护与提交账本沿用上一版，生产代码未改。

资源run `pubchem-eof-20261022-r10-v9` 在node-3/h100-nas使用CPU [2,3]、0 GPU；实际执行22:59:24–23:00:07 UTC，退出码0。全源4,014,238,873字节SHA重新计算匹配；48个前缀分片与v7→v8谱系核验通过，七锁取得，未向旧进程发送信号。管线41.47秒，其中解析及重开审计31.78秒，约329条规则通过候选/秒；这是单次范围观测，不证明最优吞吐。4 GiB为资源规划值，未测进程树内存峰值。

| 来源范围 | 记录 | needs_review | 本轮是否重算 |
|---|---:|---:|---|
| v7登记的旧前缀 | 420,000 | 426 | 否 |
| v8已审计、当时未登记后缀 | 60,000 | 1 | 否 |
| 本轮v9后缀 | 10,459 | 0 | 是，一条一次 |
| 完整来源 | 490,459 | 427 | 合并清单 |

本轮10,459条全部为规则通过候选，新增超时/隔离0条。末尾两分片为10,000+459条，50分片合并到ordinal 490,459、字节4,014,238,873，迭代器确认无额外记录，`stop_reason=verified_eof`。全部旧隔离保留；其中v8的一次超时未重试，也不将超时判为化学无效。

独立闭合审计检查全50分片490,459条序号、字节和状态分母，新10,459条共88,013,199字节与原始源、Parquet、逐条SHA及隔离账本一致。独立消费审计检查两份恢复来源共99分片、980,395条，10处边界/超时原文字节回查及两次CLI正向查询通过，缺少source_key的ordinal查询被拒绝。两源分别保留145和427条needs_review，共572条；`source_key+ordinal`为查询定位组合，不等于确认实体身份。

新恢复登记继承v7的359来源，仅更新本来源的候选范围：123,321,019条、41,734条needs_review、354份完整、5份未完成。相对v7登记增加70,459条/1条needs_review，其中60,000条/1条来自上一轮，本轮新增解析仅10,459条。其余352份沿用生产回执，未在本轮重新逐记录审计。剩余五源合计1,343,187条；旧生产state、metadata、解析代码及旧自动统计保持原样。

23:01 UTC核验，主任务、解析进程、RDKit子进程及资源监督进程共4个PID已退出，任务进程组为空，七锁可同时取得，36文件摘要未变。PMC本地仍13通过/19失败/1,033 pending，API仍335通过/249部分/56失败；API累计640请求、5,774,633已记账token未变。GPU5未分配；GPU6仍0 MiB/100%无进程，未分配或reset。新增模型调用0。

证据：[候选回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_eof_v9/attempt01/receipt.json)、[完整合并清单](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_eof_v9/attempt01/candidate/merged-manifest.json)、[闭合审计](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_eof_v9/closure-audit.json)、[新登记回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_eof_v9/registration/registration-receipt.json)、[独立消费审计](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_eof_v9/consumer-audit.json)、[47项测试](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_eof_v9/tests.log)、[版本清单](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_eof_v9/release-manifest.json)、[进程与锁关闭](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_eof_v9/process-closure.json)、[资源回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_eof_v9/resource-status.json)。

## 查询与下一步

独立登记及查询入口位于`20261022_pubchem_eof_v9/registration/`，尚未替换生产全局入口。读取器会验证登记、数据库、清单和引用分片的摘要；按ordinal查询必须提供来源键。例如本源最后一条的定位命令：

```bash
/nas/nas8/users/wzc/envs/scinetics-data/bin/python -B \
  /nas/nas7/AI4AI/experiments/data/20261022_pubchem_eof_v9/query.py \
  --source-key 27d1e0c7a177235742056642171a8c2b4362e240be0f7e900acad23c3176c78a \
  --ordinal 490458 --limit 1
```

下轮最小动作是让旧自动进度读取版本化恢复登记并明确区分旧生产与候选口径，消除7个BUILDING的遗留误报；此次不修改监控器。剩余五源按新冻结范围继续，最短来源仍余171,603条，不自动重试或扩大。PMC新版本固定输入验证、BindingDB跨来源身份及Ensembl原始读取/剪接问题仍待后续；本轮不处理这些独立任务。
