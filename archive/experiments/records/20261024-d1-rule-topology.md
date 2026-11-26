# D1 限域科学数据拓扑：12 小时规则构建

**状态：冻结候选的来源内拓扑、12 小时原运行监控与 2026-10-25 半小时修复监控均已完成。跨源候选边、ORD 原始量值和 Rhea RDF 原报告系数扩展的技术审计通过；完整科学语义仍有限制，尚未进入 SFT 构造或编码。** 本轮只用规则和已核验原生字段，不调用 LLM，不构造 SFT 样本，不编码。开始基准为 2026-10-24 17:27 UTC；验收窗口至 2026-10-25 05:27 UTC。最终以实际作业启动/停止回执记录时间。

## 问题与范围

在限定时间内，能否把 [D1 首版候选范围](../../data/d1-stage-status-20261025/20261024-training-scope.md)的代表性来源构造成可回查的来源记录、实体/表示、关系/观测和证据拓扑，并在每个已纳入来源内闭合成功、待复核、失败分母？“完成”只指冻结的纳入范围，不指 raw 总表全部来源的全局图。

**分母口径：**原始来源的母范围以 [`docs/data_lake/01-source-records/datasets.md`](../../../data_lake/01-source-records/datasets.md) 已登记的实际交付为准；本运行的 `expected_source_records` 是冻结的**拓扑输入视图行数**，含 Rhea RDF 参与路径、ChEBI PG 关系行等从原始来源派生的关系视图，不能跨来源相加解释成唯一原始记录数。验收必须逐来源列出“登记范围 → 本次纳入 → 通过/review/失败”，并将派生关系视图与原始对象分开报告。

首批按八类模态各选一个已有 G1/独立审计入口：PMC/Common Pile 文本、Swiss-Prot 蛋白、Ensembl 116 核酸、ChEBI 分子、SPICE 构象、MassBank 谱图、Rhea 反应、AqSolDB 观测。输入须绑定 H100 存储域、绝对路径、原 G1 回执/源版本与文件内容指纹；实际文件清单在生产 `inputs.json` 冻结。大来源允许按明确文件/分片子集先推进，剩余量列入 coverage，不冒充全源完成。

## 规则与验收

- 原件只读；源内明确 ID、序列、结构键、反应参与方、谱图字段和观测原值可入拓扑。`candidate`、来源宣称、独立核验分层；跨源同名、相同序列或计算结构键不提升为 `same_as`。模型调用数必须为 0。
- 产物至少包含 `source_record`、`entity/representation`、`relation/member`、`observation`、`evidence/issue` 中适用的分表；没有适用关系/观测的来源可为空表，但必须说明。每条边保留来源记录定位、规则版本和状态，关系成员保留方向、角色和位置。
- 逐分片记录输入 SHA、输出 SHA、读取/通过/待复核/失败数。对纳入文件核 `输入＝通过＋待复核＋失败`，跨分片无重复或漏项；独立审计至少复算计数、关键字段、固定和随机回源样本，并能从实体或关系反查原件。异常原值保留，不静默修复。
- 发布的是**拓扑构造回执**，不是未编码 SFT、编码视图或训练 `READY`。若某来源在时限内未闭合，只报告已完成的文件/记录及阻塞原因，不把其他来源的成功外推。

## 执行和监控

CPU 规则作业靠近 H100 存储域的输入部署，先用互斥分片小试测合格记录/s、RSS 和 NAS 等待，再扩并发；输出按分片单写入者落盘，最终 manifest 单写入者汇总。node-3/node-16 是 2026-10-24 17:27 前后资源初筛候选，正式启动前重新探测，不视为预留。Pro5000 是独立存储域，不凭同名 `/nas/` 路径跨池读取。

作业采用带检查点的前台 worker 和独立监督器。后台资源观察每分钟记录节点 CPU/GPU、内存与磁盘；拓扑观察每分钟记录分片状态、通过/隔离/失败、最近进展和错误。源变更、计数不守恒、输出哈希不符、重复分片或不可回源时停止受影响分片，保留其他独立分片。12 小时后以冻结回执、覆盖矩阵、异常账本和查询样例验收；监控自身的启动、退出及遗漏时间也写入运行目录。

## 实际执行

| Attempt | 启动/结束 UTC | 代码与输入身份 | 产物与分母 | 审计结论 |
|---|---|---|---|---|
| W1-01 | 2026-10-24 17:33 / 17:34 | `control/w1-jobs.json` SHA256 `28b4751711aa07d3421dacf76a60dd9ca396ed795da63bb6f45224c22a4e7f28`; 两个 CPU 分片作业 `d1-topology-w1-20261024-a/b` | 8 来源，1,142,844 来源记录，8 个 Parquet 拓扑分表/分片，逐片回执 | 2026-10-24 17:34:30 独立产物 SHA 与来源记录数复核 8/8 通过；语义与跨片审计待执行 |
| G1-Parquet-01 | 2026-10-24 17:37 / 17:37 | `control/g1-parquet-jobs.json` SHA256 `1c1e9f4a094ee04f41cda8ee644325d8bf2cde1de70246da865ca152ab86c04f`；作业 `d1-topology-g1-20261024-a/b` | 762 输入片，16,563,155 来源记录：PMC 4,068,867；Swiss-Prot 575,748；Ensembl 11,918,540 | 批处理入口清单遍历错误，启动即失败；尚未读写生产分片，已修正、测试并重启 |
| G1-Parquet-02 | 2026-10-24 17:38 / 17:45 | 同一冻结清单；批处理代码 SHA256 `4a1674b9df8e58a746898a4cebe742059e42847ffd3d763fb0639aea23699e19`；作业 `d1-topology-g1-20261024-c/d` | 762/762 输入片，16,563,155/16,563,155 来源记录 | `audit/g1-parquet-global-audit.json` 全量 SHA/引用/重复审计 PASS；其中 Ensembl GTF 5 条源元数据行保留 review，不作为已解析生物记录 |
| wwPDB-01 | 2026-10-24 17:40 / 17:44 | `control/wwpdb-jobs.json` SHA256 `1f9f090b44aba8a5d2d216f0a52593d78e29abf7d9e73f8d3fb6e0d3a794eb89`；node-3 作业 `d1-topology-wwpdb-20261024-b` 和 node-16 作业 `d1-topology-wwpdb-20261024-c` | 507/507 输入片，259,351/259,351 个 mmCIF | node-16 首次因 `/nas`/`/data0` 路径别名预检失败；按逻辑绝对路径修正后续跑偶数半片。首版代码存档于 `control/rule_topology_wwpdb.initial.py`；两半回执各自绑定代码 SHA。`audit/wwpdb-global-audit.json` 全量 SHA/引用/重复审计 PASS |
| ORD/BindingDB-01 | 2026-10-24 17:45 / 17:56 | `control/ord-bindingdb-jobs.json` SHA256 `3609afe70945f3da314dd369b27d5599ebc5627e1dace6531c215b52be5adf24`；代码 SHA256 `2f9eb84fe22718ee0b0a4edbfd3b338b856577da28b0421894eb037ddefbfd7b`；作业 `d1-topology-ordbind-20261024-a/b` | 3,331/3,331 输入片；ORD 2,428,291 条反应及 14,623,048 条原生参与关系；BindingDB 3,237,052 物理行 | `audit/ord-bindingdb-global-audit.json` 全量 SHA/引用/重复审计 PASS；BindingDB 3,226,651 parsed / 10,401 review；ORD 2,428,289 parsed / 2 protobuf review；3,232,938 条候选观测 |
| AFDB-partial-01 | 2026-10-24 17:53 / 17:55 | `control/afdb-jobs.json` SHA256 `66d2603bc6c535a509cad0d62d430bfb56210360de5d5231e3f8c8eded1e14ac`；代码 SHA256 `f34f8519e83d5704f3d14ea289a09479ee2dffc12c1173fb89fd3efcdaa41f74`；作业 `d1-topology-afdb-20261024-a/b` | 1,060/1,060 输入片，542,378/542,378 个已下载的 Swiss-Prot CIF v4 文件 | `audit/afdb-global-audit.json` 全量 SHA/引用/重复审计 PASS；预测结构质量未验；仅构源内候选拓扑，不宣称完整 AlphaFold 数据库或已确认 Swiss 身份 |

运行目录：`/nas/nas7/AI4AI/experiments/data/20261024_d1_rule_topology_v1/`。资源监控 `d1-rule-topology-watch-20261024.service` 与拓扑产物监控 `d1-rule-topology-health-20261024.service` 已启动，间隔 60 秒、时长 43,200 秒；user systemd 已启用 linger。`d1-rule-topology-deadline-20261025.timer` 定于 2026-10-25 05:27:00 UTC 把冻结清单的完成/失败分母和审计状态写入 `audit/deadline-snapshot.json`。`monitor/topology-latest.json` 是当前快照；其状态只代表产物与计数，不能替代最终语义审计。

## 2026-10-24 跨组验收与边界

截至 17:57 UTC，[跨组验收报告](/nas/nas7/AI4AI/experiments/data/20261024_d1_rule_topology_v1/audit/combined-acceptance.json)为 `PASS`：五份冻结清单中的 5,668/5,668 作业、24,173,071/24,173,071 条**拓扑输入视图行**已完成。各家族全量输入/产物 SHA 审计均为 `PASS`；跨组扫描发现 0 个重复 ID、0 个引用完整性错误。跨组扫描没有再次重算全量 SHA，因此报告中的 `verified_artifact_sha256=false`；它逐份绑定已通过的家族 SHA 审计报告及哈希，`all_family_sha256_audits_pass=true`。

拓扑产物包含 49,236,683 条实体、44,294,932 条表示、9,203,818 条关系、34,314,753 条关系成员、3,242,920 条观测、6,074,855 条证据及 18,173 条问题。**这些是分表行数，不能相加当成独立原始数据量或训练样本数。** 例如 ChEBI PG 的 414,215 条和 Rhea RDF 的 90,303 条为派生关系视图；AlphaFold 的 542,378 个 CIF 仅代表已下载的 Swiss-Prot CIF v4 部分集合。原始范围分母仍以 [raw 登记](/nas/nas8/users/wzc/docs/data_lake/01-source-records/datasets.md)的实际交付为准。

| 来源/视图 | 纳入行 | 已解析 | 待复核 | 说明 |
|---|---:|---:|---:|---|
| PMC/Common Pile | 4,068,867 | 4,068,867 | 0 | 科学文本 |
| Swiss-Prot | 575,748 | 575,748 | 0 | 蛋白序列 |
| Ensembl 116 | 11,918,540 | 11,918,535 | 5 | 5 条 GTF 头部元数据未作生物记录 |
| ChEBI SDF / PG 关系视图 | 199,794 / 414,215 | 全部 | 0 | PG 行为派生视图 |
| SPICE | 113,986 | 113,864 | 122 | 原值留存待复核 |
| MassBank MSP | 278,012 | 278,012 | 0 | 谱图视图 |
| Rhea 原生 / RDF 关系视图 | 36,552 / 90,303 | 全部 | 0 | RDF 视图含 7,648 条缺原 RDF 文件定位问题；82,655 条参与关系 |
| AqSolDB | 9,982 | 9,982 | 0 | 溶解度观测 |
| wwPDB mmCIF | 259,351 | 259,351 | 0 | 实验结构 |
| ORD | 2,428,291 | 2,428,289 | 2 | protobuf 解析失败隔离 |
| BindingDB | 3,237,052 | 3,226,651 | 10,401 | 观测候选保留源状态 |
| AlphaFold 部分集合 | 542,378 | 542,378 | 0 | 预测结构质量未验，不代表完整数据库 |

跨源显式 accession 只完成**候选解析**：ChEBI PG→ChEBI SDF 精确字面匹配 488,338 次、未解析 340,092 次；Rhea RDF→ChEBI SDF 为 82,638/17；AlphaFold 文件名 accession→Swiss-Prot 主 accession 为 542,195/183。未物化跨源边，`same_as` 为 0，不能据此宣布生物实体同一。来源内拓扑完整性通过也不等于科学语义、预测结构质量或训练适用性已经验收。

[扩展回源抽检](/nas/nas7/AI4AI/experiments/data/20261024_d1_rule_topology_v1/audit/expanded-spot-audit.json)覆盖 48 个分片、238 个确定性样本：228 `PASS`、0 `FAIL`、10 `LIMITED`。其中 5 个 SPICE 样本受缺少 h5py 的直接 HDF5 回读限制，5 个 Rhea RDF 样本因视图行缺少原 RDF 文件定位受限；未把受限样本记作通过。规则构图与审计的 26 项聚焦测试通过。上述结论只适用于冻结的候选范围，不代表 raw 登记全部来源完成，也不代表 D1 训练数据已生成。

**决定：**保留此拓扑作为后续 SFT 构造的候选输入；先由用户验收本轮拓扑及待复核账本，再单独设计样本构造和配比。是否引入 LLM 辅助拓扑构建，应依据规则方案的具体语义缺口评估，当前未调用 LLM。

## 2026-10-25 12 小时到期复核

05:27:04 UTC 自动生成的[到期快照](/nas/nas7/AI4AI/experiments/data/20261024_d1_rule_topology_v1/audit/deadline-snapshot.json)记录：5,668/5,668 个作业完成，24,173,071/24,173,071 条拓扑输入视图行闭合，失败作业 0；五组全量审计及跨组审计均为 `PASS`。抽检状态为 `LIMITED`，明细仍为 228 `PASS`、0 `FAIL`、10 `LIMITED`，没有把受限样本视作通过。快照记录的两项后台监控服务当时均在运行，告警行数 0。

截至 05:34:30 UTC 的拓扑监控末次快照仍为 5,668 完成、0 失败、0 运行、无告警。17:34:30 至次日 05:34:30 UTC 共记录 654 次拓扑观察，观察间最大间隔约 86.7 秒，无一次带告警，失败作业最大数为 0。监控服务此后按设定时长正常退出，systemd 结果为 `success`。这证明冻结范围在监控窗口内保持产物和作业状态稳定；没有新增原始来源、SFT 样本或训练 `READY`。

## 2026-10-25 独立技术验收

**分项结论：来源内拓扑的范围、产物完整性和可回源链路通过；全字段科学语义及可查询的跨源关联尚未通过。** 这是一份可受限使用的候选拓扑，不应整体标成“科学关系已验收”或“可直接构造所有 SFT 答案”。五份清单与七份审计报告的 SHA256 已再次按到期快照重算匹配。18 条跨模态回链抽检为 16 `PASS`、2 `LIMITED`、0 `FAIL`；另外 9 条 wwPDB/AlphaFold/SPICE 结构链路均通过。回链通过只证明选中字段与定位，不替代语义验收。证据分别见[语义回链抽检](/nas/nas8/users/wzc/audits/d1-topology-acceptance-20261025/semantic-spot.json)和[结构抽检](/nas/nas8/users/wzc/audits/d1-topology-acceptance-20261025/structure-spot.json)。

原冻结抽检报告中的 10 条 `LIMITED` 没有改写。补充原件回放显示：[SPICE 原受限 5 条](/nas/nas8/users/wzc/audits/d1-topology-acceptance-20261025/spice-original-limited-replay.json)的 HDF5 数值数据集值哈希全部匹配；`smiles`、`subset` 两个 object 字段仅核路径、形状和类型，未重算值哈希。[Rhea RDF 原受限 5 条](/nas/nas8/users/wzc/audits/d1-topology-acceptance-20261025/rhea-rdf-original-limited-replay.json)以原 RDF 文件及元素序号回放，4 条完整链路通过，1 条 `RHEA:33367` 的 GenericPolypeptide 在原件中没有 ChEBI URI，仍受限。RDF 记录本身没有直接源文件路径，回放依赖冻结来源回执。

[逐字段复核](/nas/nas8/users/wzc/audits/d1-topology-acceptance-20261025/semantic-field-review.json)发现实质性缺口：ORD 抽样反应的 7 个参与方角色/路径与原 protobuf 相符，但原件的摩尔量、体积和产物 `39.25%` yield 没有进入拓扑；`member.stoichiometry=1` 是出现次数占位，**不能解释为化学计量**。因此 ORD 定量语义为 `FAIL`，须隔离剂量、化学计量、产率任务。BindingDB 抽样 3 条 Ki/IC50/EC50 的原值、比较符及 nM 单位均匹配；Rhea 原生反应的左右侧字面量匹配，计量系数未验收。

其余准入限制见[异常门槛](/nas/nas8/users/wzc/audits/d1-topology-acceptance-20261025/exception-gate.json)：10,530 条 `review` 来源行必须先按 `source_record.status` 排除；其中 Ensembl 的 5 条头部元数据虽为 `review`，仍生成了源内候选实体，单看 `entity.status=candidate` 会误纳入。Rhea RDF 的 7,648 条 `missing_rdf_path` 问题行未生成关系，但来源状态为 `parsed`，需要同时检查 issue/关系及原件证据。AlphaFold 仍是部分集合，模型质量未验。

跨源 ChEBI PG→ChEBI、Rhea RDF→ChEBI 与 AlphaFold→Swiss-Prot 的 accession 命中只记录于审计统计，**物化跨源边为 0**，没有可查询的候选跨源关联，更没有 `same_as`。如果“科学数据拓扑”要求候选数据之间可查询的关联，这一项尚未交付；详见[结构与关联抽检](/nas/nas8/users/wzc/audits/d1-topology-acceptance-20261025/structure-spot.json)。

**技术决定：**对冻结范围的来源内记录、表示、角色和明确原生字段，按上述白名单与异常门槛有条件通过，可作为下一环节设计确定性源内任务的输入。ORD 定量字段、Rhea 计量、Rhea RDF 不完整链、跨源身份/关系、AlphaFold 模型质量均未通过对应语义门槛；相关 SFT 任务不得据此生成确定性答案。完整科学拓扑仍需补可回查的候选跨源边与 ORD 定量字段，再逐项验收。用户最终验收与后续 SFT 构造为独立决定。

## 2026-10-25 缺口规模与修复顺序

[跨源关联只读评估](/nas/nas8/users/wzc/audits/d1-topology-gap-assessment-20261025/cross-edge.json)按冻结拓扑的引用实体到目标实体粒度，统计三组显式编号的精确候选对：ChEBI PG→ChEBI 488,338、Rhea RDF→ChEBI 82,638、部分 AlphaFold→Swiss-Prot 542,195，合计 **1,113,171 个候选对**，统一拓扑中物化数 0。另有 340,092、17、183 次引用未解析；Rhea RDF 另有 7,648 行原件无 ChEBI URI。这些不是独立原始对象数，也不是已确认的科学身份。原始来源项目中已有部分单独审计的桥回执，不等于这份统一拓扑已有边。建议先以冻结 manifest/审计输入做精确 accession join，独立写带双端 ID、原件定位、规则、版本与 `candidate` 状态的 sidecar；不改写旧分片、不生成 `same_as`，对匹配、未解、重复、外键与回源分别验收。

[ORD 全量字段存在性复核](/nas/nas8/users/wzc/audits/d1-topology-gap-assessment-20261025/ord-quantity.json)只读重扫 93/93 原始 Parquet、2,428,291/2,428,291 条 protobuf，耗时约 76.6 秒；全文件范围/内容哈希与冻结 G1 scope 一致。原件中 1,949,256 条反应有至少一项数值输入用量（80.3%），1,095,443 条有带值的产率记录（45.1%）；输入用量数值出现 9,659,112 次，带值产率测量出现 1,630,400 次。上述包含 2 条 G1 `review`；限定于 2,428,289 条 G1 已解析反应后，分别为 **1,949,254** 条有数值用量和 **1,095,441** 条有带值产率。原始参与 occurrence 比 G1 多 26，恰为两条 review 反应的 23 个输入组件和 3 个产物，不计入当前可信拓扑。字段存在不代表数值、单位或产率定义的科学正确性。

ORD 的 G1 中间视图未保留这些定量字段，现有拓扑的 ORD observation 为 0，`member.stoichiometry=1` 固定表示一次参与出现，不是化学计量。建议从已核源路径重读 protobuf，在独立扩展表保留原值、单位、字段路径、参与方 occurrence、产物、来源回执和多次测量；未知化学计量用 `null`，不从反应投料量推断系数。先小文件试跑，再全量计数、哈希、外键和数值/单位回源验收。Rhea 的 `stoichiometry=1` 也应标记为参与出现，计量系数另行核验。


## 2026-10-25 规则修复与半小时监控

本节是对上面 07:11 UTC 前缺口结论的**后续修复**；旧报告保留当时事实。冻结的 2026-10-24 拓扑分片没有被改写。扩展总入口为[修复目录](/nas/nas7/AI4AI/experiments/data/20261025_d1_topology_repairs_v1/catalog.json)，[统一查询 SQL](/nas/nas7/AI4AI/experiments/data/20261025_d1_topology_repairs_v1/query.sql)提供九张视图；[目录审计](/nas/nas7/AI4AI/experiments/data/20261025_d1_topology_repairs_v1/catalog-audit.json)已检查清单绑定和查询行数。

- [跨源扩展清单](/nas/nas7/AI4AI/experiments/data/20261025_d1_topology_repairs_v1/cross_edges/extension-manifest.json)将三个来源的精确 accession 匹配物化为 1,113,171 条可查询的 `candidate` 边：ChEBI PG→ChEBI 488,338、Rhea RDF→ChEBI 82,638、部分 AlphaFold→Swiss-Prot 542,195；另保留 340,292 条未解析引用。独立审计包括全量重复 ID、端点完整性与 15/15 原件回链，均通过。这里不是 `same_as`，也不证明蛋白序列或预测结构质量。
- [ORD 扩展清单](/nas/nas7/AI4AI/experiments/data/20261025_d1_topology_repairs_v1/ord_quantities/extension-manifest.json)从 93/93 原始 Parquet 中为 2,428,289 条 parsed 反应抽取 11,289,487 条报告量值：moles 3,080,434、mass 3,096,635、volume 3,482,020、product yield 1,630,398。两条 review 反应继续隔离。每条保留原值、原单位、字段路径、protobuf 指纹、来源与既有记录/关系/实体 ID；全量 ID 唯一、外键及哈希检查和 40/40 原件数值/单位/路径抽检通过。product yield 中 1,628,728 条是原件 percentage，1,670 条是没有单位的 float_value，后者不得自动解释为百分比。
- [未解析引用复核](/nas/nas8/users/wzc/audits/d1-topology-repair-20261025/unresolved-assessment.json)另外物化 48 条 AlphaFold→Swiss-Prot 次要 accession 唯一候选边，48/48 原件回链通过；统一候选边视图合计 1,113,219 条，ID 全局唯一。原 183 条主编号未命中现在分为 48 条唯一次要编号候选、17 条歧义 claim（34 个目标可能性，均未建立确定边）、118 条无匹配。Rhea 7,648 条缺 ChEBI URI 的路径对应 2,244 个不同 Rhea 原生 `Compound_` URI，已建立来源内参与路径侧表并逐条核对；其中 6,987 条 GENERIC、661 条 POLYMER，不能当作 ChEBI SDF 分子。另 17 条 Rhea→ChEBI SDF 未命中引用只定位到同包 OWL 的 10 个类，单独保留诊断定位，不是图中分子边。
- `ord_reported_quantities` 视图按冻结 `source_records.status=parsed` 再次过滤。ORD 量值没有单位归一或科学正确性复核，旧 `members.stoichiometry=1` 仅表示一次参与出现，化学计量系数仍未知。Rhea 反应 SMILES 视图的计量、部分 AlphaFold 模型质量与其他跨源语义关系仍需独立核验；Rhea 本地编号侧表也不能补出缺失的 ChEBI SDF 分子。上述技术修复不能等同于完整科学拓扑或训练数据验收。

[Rhea RDF 系数扩展](/nas/nas7/AI4AI/experiments/data/20261025_d1_topology_repairs_v1/rhea_rdf_coefficients/extension-manifest.json)从原 RDF 的 `contains*` 谓词定义回连 90,303/90,303 条冻结参与路径，零缺失、零多重匹配；90,107 条整数、196 条符号系数按原文保存。独立全量 RDF 回读 90,303/90,303 PASS，所有来源记录外键通过；7,648 条原无 ChEBI URI 的路径只附来源记录，不虚构图关系。这不等同于反应配平或 Rhea 原生 reaction-SMILES 的计量系数验收。

2026-10-25 07:11:24—07:41:24 UTC 的半小时监控已结束。[监控汇总](/nas/nas8/users/wzc/audits/d1-topology-repair-20261025/monitor/summary.json)为 `PASS`：健康观察 30 次（首次 07:12:23、到期快照 07:41:24），常规观察最大间隔 60.21 秒，告警 0，NAS7 最少剩余 124.29 GiB；资源观察 30 次（首次 07:12:14），最大间隔 62.87 秒。两个主扩展末次状态分别为 `PASS`、`FINISHED`，监控服务正常退出。到期后综合目录九张视图、15 个文件绑定再审 `PASS`；[104 个 Parquet 重新哈希](/nas/nas7/AI4AI/experiments/data/20261025_d1_topology_repairs_v1/output-rehash.json)全部匹配，失败 0。首次实际采样晚于用户要求窗口起点约 50—60 秒，未把这段时间虚报为已观测。上述是技术稳定性证据，不等于全部科学语义验收。
