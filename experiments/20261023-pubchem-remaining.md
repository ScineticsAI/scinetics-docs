# PubChem 五个未完成来源的后缀接续方案

状态：**2026-10-23 07:38 UTC，五源接续、独立源审计、v10候选登记及只读consumer审计全部通过。**v10候选登记为359/359个完整来源候选、124,664,206条候选记录、42,525条保留`needs_review`；原v9登记仍保留，不确认化学实体身份，也不视为D1训练准入。

## 问题与冻结范围

按已验证的严格RDKit规则，补完五个来源的剩余记录，并保留历史候选前缀、来源字节证据和needs_review账本；随后独立审计全文件和新版候选查询。当前清单冻结在[机器可读范围回执](/nas/nas7/AI4AI/experiments/data/20261023_pubchem_remaining_v1/scope-freeze.json)，SHA-256为`58698c6338b8acab1c3572e55e15f7a058f3729abffc836a7e0e63ba1b28de23`。

| 来源文件 | 已登记候选前缀 | 剩余条数 | 完整源SHA-256 |
|---|---:|---:|---|
| Compound_132500001_133000000 | 10,000 | 255,135 | `73ff39ed059ad7d3b5034ca5b48fdda65eb7424795726eafb81fab52d2027744` |
| Compound_134500001_135000000 | 310,000 | 171,603 | `7bebe85798fd59c566d2c3509356f97841fcdeb78257aac03971cebf43d92c3c` |
| Compound_157500001_158000000 | 250,000 | 171,887 | `12aba7cdf659472c07825c3e5c937e92f3f1834eb1f97be7e40573d0a5c08712` |
| Compound_164500001_165000000 | 170,000 | 328,210 | `4df76a5bc781ece6fd2a82702a92fef401e5b5d4dc526e04c4c7c071b086a344` |
| Compound_168000001_168500000 | 70,000 | 416,352 | `1483d745d943733d7ce8453aab196716d63e895288c94cc3c9fb3fc65c8bf3e0` |
| **合计** | **810,000** | **1,343,187** | |

源文件和输出均属`h100-nas`；原始路径在该域的`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-2d/`。本方案不复制跨池数据或模型。冻结输入还绑定v9注册表、登记回执、续接交接回执，以及解析器、入口和checkpoint/guard代码摘要。任一摘要不符、源stat变化、来源前缀/分片无法闭合或锁冲突时停止，不改写既有产物。

## 执行协议与门槛

1. 先对最短后缀做固定10,000条试验：`Compound_134500001_135000000.sdf`零起始ordinal `[310000,320000)`。执行前重新计算全源SHA，核验继承的310,000条前缀、checkpoint、分片和文件身份；确认无旧worker/锁冲突，并按资源技能重新探测与规划。
2. 复用`RDKit 2026.09.1`及`rdkit-sanitize-strict-removeHsFalse-canonical-isomeric-all-components-v1`。每条5秒上限、单记录32 MiB上限、每次提交最多10,000条或128 MiB；每次worker最多新增60,000条、运行600秒。超时与失败保留在隔离/失败账本，不自动重试，不以通过率门槛掩盖失败。
3. 试验仅在每个ordinal恰好出现一次、无漏项/重复、原始字节边界及receipt审计通过、全部review记录保留时通过。任何摘要漂移、锁冲突、进程错误或无法核算记录均停止；不直接扩至全量。
4. 试验通过后按冻结登记续完全部五源。每次从已验证checkpoint恢复；每源完成后独立核对原文、Parquet、ordinal与字节连续性、needs_review、分母和真实EOF。五源都通过后才生成新版本候选登记及只读consumer审计，保留旧生产统计和历史登记。

计算由规则/RDKit在CPU上完成，规划每worker 2核、4 GiB、至少保留50 GiB输出空间、0 GPU。H100节点须在执行时通过资源探测/计划选定；GPU不适合这类分子图解析，不为提高利用率部署模型或空转GPU。模型/API调用预算增量为0。

## Attempt 01：固定试验启动失败，未处理记录

2026-10-23 07:02–07:04 UTC，资源执行器探测显示 node-7 的8张H100无GPU进程，但CPU短窗idle 51.89%、load1 212.8（192有效核）；计划按资源技能拒绝该节点。node-3同属`h100-nas`，短窗idle 94.43%、load1 10.6，计划为2核/4 GiB/0 GPU并可读取冻结输入，因此用作CPU备选。启动run `pubchem-remaining-v10-pilot-20261023-0702` 后，运行器在读取SDF、重算SHA或解析数据前因`NameError: EXPECTED_RUNTIME_CODE is not defined`退出，exit code 1；运行约1.2秒。未创建`preflight.json`、candidate分片或receipt，记录处理数为0；资源执行器只核验了输入路径/stat及已绑定文件SHA，完整源SHA和前缀内容审计未发生。失败日志保留于`/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/pubchem-remaining-v10-pilot-20261023-0702/task.log`，资源计划、快照与任务请求在本attempt目录。

这属于运行器自检缺陷，不是RDKit结果或记录级失败；按冻结停止门槛，本轮不重试。未修改v9生产代码、生产metadata、旧候选前缀或PubChem登记，也未调用模型/API。

## Attempt 02：修复自检并完成固定10,000条

同日后续另一次启动（run `d1-no-vlm-pubchem-remaining-pilot-20261023`）复现同一`NameError`，也在读源前退出、处理0条。随后仅补入缺失的`EXPECTED_RUNTIME_CODE`常量，逐项用实际文件SHA验证六个运行时组件；修复后`runner.py`的SHA-256为`7262f4bb7d2d9bd4d730a11dcd799d6ff08082c5b1d277e7c5a1650fa13dba6a`。冻结来源、RDKit规则、窗口和判断门槛未变。因前两次失败都未创建候选文件，本次在原`attempt01/candidate`输出位置首次写入后缀，但使用独立的资源run ID与重新生成的任务、快照、计划；前两份失败日志均保留。

新run `d1-no-llm-pubchem-remaining-pilot-v2-20261023`在node-3使用2个CPU核心、0 GPU执行，exit code 0。运行器重新核对完整源SHA、310,000条旧候选前缀、checkpoint、锁和代码摘要后，读取零起始ordinal `[310000,320000)`的**10,000条**，耗时47.58秒。独立重开候选账本得到1个提交、10,000行、末端ordinal 320,000与字节偏移2,813,216,730；累计`needs_review=4`，比旧前缀新增2条，其中新超时2条，原始字节和异常记录保留，解析子进程均已退出。证据见[试验回执](/nas/nas7/AI4AI/experiments/data/20261023_pubchem_remaining_v1/attempt01/pilot-receipt.json)和[候选进度](/nas/nas7/AI4AI/experiments/data/20261023_pubchem_remaining_v1/attempt01/candidate/progress.json)。该文件还剩161,603条；按试验候选计算，五源合计剩1,333,187条，但旧v9登记未更新，仍报告1,343,187条。

## 当前决定与下一步

固定窗口和独立账本复核通过。接续控制器在每个最多60,000条的独立范围冻结输入、源SHA、继承前缀、代码摘要和输出；完整来源还需真实EOF验收。候选可追溯性不等于PubChem CID与分子实体已确认关联。

## Attempt 03：五源并行接续并通过源级审计

首个60,000条接续 `d1-no-llm-pubchem-scope-320000-380000-v2b-20261023` 已在node-16完成，所选来源推进到380,000/481,603条，累计8条`needs_review`。跨节点启动初次遇到源stat中的设备号`st_dev`不同（node-3为57、node-16为53），在读取记录前停止；修复为跨节点比较文件大小、mtime、ctime及inode，并在各节点本地保持完整stat核对，同时保留完整源SHA校验，重新冻结代码后才启动成功。该差异不作为来源内容变化处理。控制器位于[continue_v2.py](/nas/nas7/AI4AI/experiments/data/20261023_pubchem_remaining_v1/continue_v2.py)，首段回执在[候选目录](/nas/nas7/AI4AI/experiments/data/20261023_pubchem_remaining_v1/attempt01/continuation-v2/Compound_134500001_135000000/000320000-000380000/candidate/merged-manifest.json)。

五个完整来源的接续任务随后在node-16各申请2个CPU核心、0 GPU：`d1-pubchem-full-Compound_134500001_135000000-20261023`、`d1-pubchem-full-Compound_132500001_133000000-20261023`、`d1-pubchem-full-Compound_157500001_158000000-20261023`、`d1-pubchem-full-Compound_164500001_165000000-20261023`、`d1-pubchem-full-Compound_168000001_168500000-20261023`。五个run最终均为`COMPLETE`、exit code 0，并各自产生`COMPLETE_SOURCE_CANDIDATE`源回执。

独立审计脚本[ audit_continuation.py ](/nas/nas7/AI4AI/experiments/data/20261023_pubchem_remaining_v1/audit_continuation.py)只读重新计算五份原始SDF的完整SHA-256，核对源文件实际字节数与末端字节、每个Parquet分片的SHA-256、ordinal与字节无缝连续、累计行数及`needs_review`账本。结果为**5/5来源、2,153,187/2,153,187条、24,677,776,360/24,677,776,360源字节通过**；其中1,311条`needs_review`保留。五源原有前缀共810,000条，此次接续补足1,343,187条。审计产物见[机器回执](/nas/nas7/AI4AI/experiments/data/20261023_pubchem_remaining_v1/attempt01/continuation-v2/independent-audit.json)。这些指标只证明五源候选解析与溯源闭合；旧v9登记尚未改写，下一步仍需新版候选登记和consumer只读审计。

## Attempt 04：v10候选登记和只读消费验收

以v9登记的359项为不可变前缀，仅把五项`PARTIAL_SOURCE_CANDIDATE`更新为完整候选，并新增五份经审计的合并manifest。首次试建数据库时，node-16回执中的`/data0/AI4AI/`分片路径在本机不可访问，DuckDB建视图失败；失败stage目录保留为`registration-v10.failed-paths`，未影响旧登记。第二次在查询manifest中将该路径规范到同一`h100-nas`存储的`/nas/nas7/AI4AI/`，保留原始manifest的SHA和来源回执，顺利生成[新登记回执](/nas/nas7/AI4AI/experiments/data/20261023_pubchem_remaining_v1/registration-v10/registration-receipt.json)。

v10登记含**359/359个完整来源候选、剩余记录0、候选记录124,664,206条、`needs_review`42,525条**，相对v9新增1,343,187条记录；其中七个有单独回收视图的来源合计3,133,582条、1,883条`needs_review`。独立只读consumer重新校验登记三个产物的哈希、359项状态、七源逐源记录与唯一ordinal、隔离行数，并从七源首/中/末各一条回读原始SDF字节，共21/21次通过；仅五个目标来源记录改变，旧生产修改0。[消费审计回执](/nas/nas7/AI4AI/experiments/data/20261023_pubchem_remaining_v1/consumer-audit-v10.json)与[登记脚本](/nas/nas7/AI4AI/experiments/data/20261023_pubchem_remaining_v1/register_v10.py)、[审计脚本](/nas/nas7/AI4AI/experiments/data/20261023_pubchem_remaining_v1/audit_v10_consumer.py)可复查。`COMPLETE_SOURCE_CANDIDATE`只说明原始SDF分母闭合，不能替代科学身份、盐/立体关系和D1准入判断。

[v10只读查询入口](/nas/nas7/AI4AI/experiments/data/20261023_pubchem_remaining_v1/query_v10.py)会先校验登记产物哈希，并按同一`h100-nas`的跨节点挂载路径核对来源及分片。已实测按`source_key`与ordinal=0查询一个新完成来源的原生CID和原文字节位置；`--verify-content`可在读取前重新哈希所有查询来源和分片。无过滤条件时返回359项来源登记状态；按CID/状态查询只覆盖七个独立回收视图，不应误当359项全库记录索引。

例如来源`Compound_132500001_133000000.sdf`的零起始ordinal 0，可回查原生CID `132500001`、原文半开字节区间`[0,12493)`、`source_graph_parsed`状态和原记录SHA；这只是来源记录定位，不把CID与其他结构版本自动合并。
