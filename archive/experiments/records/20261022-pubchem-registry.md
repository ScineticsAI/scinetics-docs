# PubChem 恢复候选登记与查询核验

状态：**2026-10-22 22:01 UTC，恢复登记、单文件查询及独立消费核验通过。**登记表覆盖359个PubChem来源：353个候选解析覆盖完成、6个未完成；其中352个沿用原回执，只有本次恢复文件重新核验。旧生产仍为352 COMPLETE / 7 BUILDING，未改写历史状态。本轮新增解析和模型调用均为0，所有结果仍为candidate。承接[单文件接续](20261022-pubchem-handoff.md)。

## 问题与范围

旧目录为352 COMPLETE / 7 BUILDING；其中一个来源已在独立v6.1目录接完59,936条。直接追加整个合并清单会重复计算430,000条前缀，改写旧状态又会失去历史含义。本试验检查能否以明确替换关系登记该来源，分别保留旧统计、候选覆盖和剩余六来源队列，并使候选查询保留145条needs_review及来源字节定位。

冻结输入为359来源生产metadata、v6.1合并清单/完成回执/独立审计，以及v3.1七文件全源扫描回执。注册键为storage_domain、完整来源路径、源SHA和解析策略版本；同路径跨存储域不等同。旧352个完成文件只继承已有回执，不在本轮重新验收其原始数据。新查询视图只覆盖本次已恢复文件的49个分片；其余来源保留可追踪登记入口。

## 协议 v7

- 修改前检查既有worker归属与七锁；新代码仅放独立实验目录，不改生产代码、状态、进度或既有结果。任何锁冲突、输入变化、缺失回执或摘要不符均停止。
- 先核验合并清单、回执与独立审计一致，重算49个分片SHA及本文件源SHA，检查ordinal/字节边界/隔离分母。程序处理结构化记录，Codex不读取原始记录作科学判别。
- 注册表保留每来源的旧状态、已落盘分母、候选覆盖状态、manifest/receipt摘要、源存储域与路径。替换所选来源的430,000条旧前缀计数，以完整489,936条计；净增只记59,936条及57条needs_review。不自动改写生产352/359。
- 创建独立DuckDB查询文件，保留全记录视图与needs_review视图，结果带candidate标识、源路径/SHA、策略/RDKit版本和分片路径；不把图表示相等当作生物实体同一性。
- 合成测试覆盖重复注册、输入/摘要变化、非candidate或未完成清单、分片重复与边界缺口、分母不闭合、隔离保留。真实审计检查49分片完整集合、全489,936条ordinal/字节覆盖及状态计数，测试前缀/后缀交界、末条和超时隔离的查询与原文字节SHA回查。
- 登记采用新目录与原子完成回执；不覆盖旧注册结果。执行前后生产metadata与代码摘要必须一致。失败记录保留，不自动重试或降低门槛。

资源：node-3 / h100-nas，2逻辑CPU、0 GPU、4 GiB规划、50 GiB磁盘余量；运行上限480秒，监督本轮最多20分钟。使用cluster-resource-executor probe/plan/launch复核资源。新增解析、模型/API调用和生物身份合并均为0。PMC维持暂停；Pro5000 GPU5不分配，GPU6排除，不reset。

产物目录：`/nas/nas7/AI4AI/experiments/data/20261022_pubchem_registry_v7/`。成功标准为合成测试、冻结摘要、真实查询审计、生产未变与进程退出均通过。成功只代表本次候选登记/查询完整性，不表示全来源身份或生物语义验收。

## 执行与决定

协议于执行前保存为实验目录中的`protocol-v7.md`，6个代码/协议/测试/输入文件由release-manifest绑定；1,450个既有metadata文件冻结摘要。15项合成测试通过，无失败尝试。资源run `pubchem-registry-20261022-r08-v7`在node-3/h100-nas使用CPU [0, 1]、0 GPU，2026-10-22 22:00:03–22:00:09 UTC完成，exit 0；主程序计时5.37秒。4 GiB为规划值，未测进程树峰值；该时长不能当作RDKit解析吞吐。

| 口径 | 旧生产 | 本次登记后的candidate范围 |
|---|---:|---:|
| 已完成解析覆盖的文件 | 352 / 359 | 353 / 359（352继承回执＋1恢复核验） |
| 已落盘记录 | 123,190,624 | 123,250,560 |
| needs_review记录 | 41,676 | 41,733 |
| 本次登记纳入的既有增量 | — | 59,936条、57条needs_review |

上述增量来自上一轮v6.1产物，不是本轮新增解析；旧430,000条前缀只计一次。新查询文件只包含恢复来源`Compound_171000001_171500000`的489,936条：489,791条规则通过候选、145条needs_review，含1条单记录超时。其余358个来源在source_registry中可追踪回执与范围，尚未进入此查询视图。

真实核验重算本来源3,701,432,715字节完整SHA和49个Parquet摘要，检查全部489,936条连续ordinal/字节边界及状态分母；原生产metadata和代码摘要前后一致。独立消费程序复核1,450个冻结metadata摘要，通过CLI查询首条、前缀末条、后缀首条、超时条和文件末条共5处，逐一回查原始字节SHA；CID查询通过，隔离状态保留。旧65个PID路径不存在，本轮主进程/资源监督进程和进程组均已退出，七锁可同时取得。

证据：[登记回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_registry_v7/attempt01/registration-receipt.json)、[登记与数据审计](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_registry_v7/attempt01/audit.json)、[独立消费与退出核验](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_registry_v7/consumer-audit.json)、[15项测试](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_registry_v7/tests.log)、[冻结版本](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_registry_v7/release-manifest.json)、[资源回执](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_registry_v7/resource-status.json)。

## 查询入口与后继范围

[query.py](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_registry_v7/query.py)以只读方式打开[query.duckdb](/nas/nas7/AI4AI/experiments/data/20261022_pubchem_registry_v7/attempt01/query.duckdb)，查询前核对数据库、登记文件、源stat及49个分片SHA。无筛选参数时显示359来源状态；`--ordinal`、`--cid`或`--status`只查询上述恢复文件，每次最多100条。示例核查后缀首条：

```bash
/nas/nas8/users/wzc/envs/scinetics-data/bin/python -B \
  /nas/nas7/AI4AI/experiments/data/20261022_pubchem_registry_v7/query.py \
  --ordinal 430000
```

`recovered_records`保留全记录，`quarantined_records`保留needs_review；两者均带candidate标识、源路径/SHA、策略/RDKit版本和分片路径。`source_registry`与`recovery_queue`提供全部登记范围及未完成队列。本入口未接入旧自动管线统计，也不构成全局实体身份关联。

本登记版本冻结的剩余六文件共1,413,646条，按剩余量排序为70,459、171,603、171,887、255,135、328,210、416,352。单次接续仍不得超过60,000条；执行前复核注册版本、源stat、checkpoint、锁与资源，不修改既有固定范围或自动重试失败记录。

**后继进度，2026-10-22 22:31 UTC：** [固定范围部分接续](20261022-pubchem-partial.md)已为最短文件新增60,000条并通过独立审计；该源剩10,459条，六文件实际剩1,353,646条。新增后缀尚未纳入本v7登记/查询，本文22:01冻结计数保持不变；下一轮需以已审计的480,000条前缀另冻最后10,459条，再完成新版本登记。PMC两支路维持暂停。
