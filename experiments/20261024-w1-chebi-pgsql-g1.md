# W1 ChEBI PostgreSQL 原件 G1 与原生化学关系

状态（2026-10-24 06:03 UTC）：14 表原生记录 G1、源内 typed relation、PG↔四份 SDF 原生 ID 桥均通过独立全量审计。来源 S12 的 `pgsql_allstars.dump` 为 `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S12_chebi/2026-10/pgsql_allstars.dump`，263,328,413 B，W1 冻结下载回执 SHA-256 `4179a966f3fd5413c442e783884beeb3af809c1cd953a9afc8a383ca49e344f2`，`file` 识别为 PostgreSQL custom dump v1.14。此原件和四份 SDF 同属 ChEBI 来源的不同视图，不按五个数据集相加。SDF 原生解析由其他任务负责；本实验仅处理 PG dump，避免重复。

先以 `pg_restore --list`/`--schema-only` 只读检查 archive TOC、表、COPY 数据项、关系约束和完整 EOF，冻结原件 SHA/字节及工具版本。pilot 选化学实体主表和至少一个 ID/关系表，用 `pg_restore --data-only --table` 输出到独立 NAS1 临时文件，先核 `COPY` 头/行数/终止标志、字段数与示例，再设计全库所需表的互斥分片导出。全量 G1 不依赖在线 PostgreSQL 服务；按源表分离所有原生记录，保留 `CHEBI_ID`、来源 PK、字段原值、表/行号和关系类型，检查 FK 守恒、未映射 ID、重复和空值。抽样结构键可用 RDKit，但不覆盖原始 ChEBI 断言。每个选定表正式结果需有输入身份、字节/行数、EOF、独立复读审计；未选表须列在范围差集，不能声称整份 PG 数据的实体关系已验收。

不要对 PG dump 直接按换行粗计记录：它是 custom archive，必须由 `pg_restore` 解档。若 `pg_restore` 版本不兼容，记录精确失败并使用容器/匹配版本工具，不能猜测 payload。原始四份 SDF 与 PG 视图之间只通过 ChEBI 原生 ID 建候选关系，结构键冲突单列。

2026-10-24 05:53 UTC 工具与 pilot：宿主系统没有 `pg_restore`，将 Ubuntu PG14 client 与 `libpq5` 包只读解压到 NAS1 独立工具目录 `/nas/nas1/shared/wzc-w1-chebi-pgtools-20261024/`，不修改系统安装；`pg_restore 14.24` 可读取 PG14 原件。TOC 107项、14张 `chebi_allstar` 数据表，schema-only 输出含 `compounds`、`structures`、`relation`、`database_accession` 及源内 FK。单表 `relation` pilot 414,215行、7列字段数错误0、COPY终止完整。全量方案扩大为14/14表 COPY 全流检查及每表选择来源 ID/关系字段投影，独立再跑一次 `pg_restore` 逐条复核；结构 blob 不重复展开到候选边。

**第一次正式启动失败（05:54 UTC）。** `pg_restore` 命令漏写必需的 `--file=-`，工具立即报 `one of -d/--dbname and -f/--file must be specified`，处理0表。服务已即刻 `stop + disable`，失败保留在 `/nas/nas1/shared/wzc-w1-chebi-pgsql-g1-20261024/failed-attempt.json` 和 journal；用单表 stdout pilot 验证 `--file=-` 后修正生产及独立审计命令，05:54:56 UTC 重新 enable/start。旧失败尝试不计入全量进展，只有14表完整回执和独立审计 PASS 才可验收。

**源内关系诊断计划。** 14表完整 G1 的二次审计通过后，以 `compounds.id → chebi_accession` 为来源身份表，保留 `parent_id`；以 `relation.init_id/final_id` 构造一条双端化学实体关系，`relation_type_id` 必须在 `relation_type` 中可解析，不依据类型名称猜测方向；`structures.compound_id` 是结构表示断言，不是新的化合物；`database_accession`、`names`、`reference`、`compound_origins` 等是来源 xref/别名/引用/出处，均保留原生行号。逐表检查必填 FK 指向存在性、空值及重复，不修复原值；固定示例供验收。随后再以原生 `chebi_accession` 与四份 SDF 的显式 ChEBI ID 做视图候选，SDF G1 尚未独立验收时不提前宣称五视图关系完成。

**PG dump 14表首轮全量（05:57 UTC）。** [全量原生 G1 回执](/nas/nas1/shared/wzc-w1-chebi-pgsql-g1-20261024/receipt.json)记录 `pg_restore` 返回0、源 SHA 与冻结回执一致、14/14 COPY 数据表和16,643,378条原生行。主要分母：`compounds` 242,811，`structures` 215,662，`relation` 414,215，`database_accession` 427,652，`names` 457,171，`reference` 14,359,742；表字段数错误0，各表完整 COPY 内容 SHA 和来源行哈希/行号已落盘。`reference` 行多于 compound 不意味着化合物重复。独立第二次解档/逐行审计 `w1-chebi-pgsql-g1-audit.service` 于05:57:30 UTC启动，14表审计未回执前此处仅是首轮结果。后续源内外键/类型边服务受此独立审计门槛控制。


**独立复读与 SDF 视图桥（06:00 UTC）。** [PG 二次全量审计](/nas/nas1/shared/wzc-w1-chebi-pgsql-g1-20261024/independent-audit.json)对同一 custom archive 重新解档并复核全部14表、16,643,378条原生行，0错误，PASS。四份 SDF 的独立 G1 也已 PASS。以来源原生 `chebi_accession` 精确连接 PG compound 和四份 SDF，产生505,514条视图候选边：full/lite 各199,794，3-star/lite-3-star 各52,963；四份 SDF 未匹配 PG ID 均为0，PG 中43,017个 accession 不出现在任一 SDF。[桥接回执](/nas/nas1/shared/wzc-w1-chebi-pgsql-g1-20261024/sdf-native-bridge-v1/receipt.json)及[独立逐边复核](/nas/nas1/shared/wzc-w1-chebi-pgsql-g1-20261024/sdf-native-bridge-v1/independent-audit.json)均通过，复核505,514/505,514条边、0错误。名称差异列为 review（例如 PG HTML 标记与 SDF 纯文本），不抹平原值；星级差异为0。这里的边是同一来源 ID 的多视图候选，不把五份视图计作额外化合物。

**源内关系进行中。** `w1-chebi-pgsql-native-relations.service` 在 PG 二次审计门槛后启动，读取源内复合身份、structure FK、relation 双端及 relation_type 并保留原行序/哈希；独立关系审计通过前不把源内关系计作验收完成。输出目录为 `/nas/nas1/shared/wzc-w1-chebi-pgsql-g1-20261024/native-relations-v1/`。


**源内 typed relation 完成（06:03 UTC）。** [源内关系回执](/nas/nas1/shared/wzc-w1-chebi-pgsql-g1-20261024/native-relations-v1/receipt.json)投影 242,811 个唯一 compound accession 和 414,215 条有向、带原生 `relation_type` 的关系。`relation.init_id/final_id/relation_type_id` 均可解析，未解析边0；例如 `CHEBI:83944 → CHEBI:83812` 的原生类型为 `is_a`，`CHEBI:28972 → CHEBI:75770` 为 `has_role`。`structures.compound_id` 215,662/215,662 指向已存在 compound，`compounds.parent_id` 19,426 条非空均命中；其他选定 FK 的未命中与非数值均为0，合法空值逐字段保留在回执。独立审计重新复读表投影、复算全部 FK 计数与 [414,215/414,215 条关系边](/nas/nas1/shared/wzc-w1-chebi-pgsql-g1-20261024/native-relations-v1/independent-audit.json)，0错误，PASS。关系方向保持来源 `init_id → final_id`，不根据关系名称擅自反转。PG dump 内 14 表已全部做内容/行数审计；此次语义投影专注主 ID、FK、typed relation，附属字段仍由原生 G1 行保真保存。
