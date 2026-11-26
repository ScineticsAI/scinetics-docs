# W1 ChEBI 外部 accession 语义审计

状态（2026-10-24 06:26 UTC）：ChEBI 外部引用语义分桶、ChEMBL37 与 PubChem CID-Title 版本限定候选桥均通过独立全量审计；PubChem CID-SMILES 的结构视图仍待生产 EOF。

目标：在已独立验收的 ChEBI PostgreSQL G1 投影中识别真正可用于跨来源候选的原生外部 ID。`source_id` 是引用来源，不自动说明 `accession_number` 的命名空间；`database_accession.type` 也是必需条件。绝不把来源名 ChEMBL/COCONUT/PubChem 与另一库 ID 字符串直接等同。

输入：`/nas/nas1/shared/wzc-w1-chebi-pgsql-g1-20261024/{source,database_accession,reference}.jsonl.gz` 及其原件全量二次审计；只读逐行处理。第一步核 `source.id/name/prefix`，再按 source_id、type 统计 `database_accession` 全量427,652行；记录原 accession 格式抽样、空值、重复与显式命名空间匹配。第二步核 `reference` 全量14,359,742行中 source_id=16/68/93 的数量与模式，区分文献引用和化学库实体 ID。只有值格式、版本语义和目标库原生主键同时满足时，才生成来源行可追溯候选；不能仅因 `source_id` 命中就生成边。输出统计与示例，独立二次复读核分母与分桶计数，再决定是否启动跨来源桥。无合格候选时明确记录零结果。

05:05 UTC 快速发现：`database_accession` 全量427,652行里 source_id=16 (ChEMBL) 仅1行，type=CAS、accession=`2410-60-8`；source_id=93 (COCONUT) 0行；source_id=68 (PubChem Compound) 207行，152条CAS、55条MANUAL_X_REF。原先拟按 source_id 直接连接 ChEMBL/COCONUT 的方案在正式生成边之前取消。保留原值，转为语义审计。 

**首轮全量结果（06:07 UTC，待独立复读）。** [回执](/nas/nas1/shared/wzc-w1-chebi-pgsql-g1-20261024/xref-semantic-v1/receipt.json)覆盖 database_accession 427,652行及 reference 14,359,742行。后者 source_id=16 的35,948个 accession 全为 `CHEMBL[0-9]+` 格式，source_id=68 的181,221个全为纯数字，source_id=93 为0。前者 source_id=68 的207行中124个值为 CAS 形式、83个纯数字形式；`type` 标签并不与格式完全相同，仍不可直接解释为目标 CID。独立二次分桶统计 `w1-chebi-xref-semantic-v1-audit.service` 已启动；审计通过前暂不把35,948/181,221视为验收结论。

**ChEBI→ChEMBL37 候选桥方案（待审计门槛）。** 使用 `reference.source_id=16` 且 `accession_number` 精确匹配 `CHEMBL[0-9]+` 的源行，连接已独立全量审计通过的 ChEMBL37 `molecule_dictionary.molecule_chembl_id` 投影。输出每条源 `reference.id/compound_id`、ChEBI accession、ChEMBL `molregno/molecule_chembl_id`、来源行号与 SHA，并单列目标未命中、重复目标 ID、一个 ChEBI 指向多个 ChEMBL ID、反向多对一。只建候选 xref，不以此宣称结构相同；若两侧结构键存在，再列一致/冲突但不覆盖原值。pilot 先固定前1000个 ChEBI xref，与目标全表 join，核输出和无遗漏；全量后独立复读全部35,948源行及2,921,148目标分母，复核每条候选与差集。PubChem CID 的181,221条另等 PubChem CID 原生目标身份/来源版本完全闭合后处理。


**独立二次复读通过（06:08 UTC）。** [复核回执](/nas/nas1/shared/wzc-w1-chebi-pgsql-g1-20261024/xref-semantic-v1/independent-audit.json)重新读取 `database_accession` 427,652行和 `reference` 14,359,742行，重算所有 source_id/type 分母与目标命名空间格式桶，0错误，PASS。现可确认 `reference` 表的 ChEMBL 格式35,948行、PubChem 数字格式181,221行。格式和出处足以进入精确原生 ID 候选桥，但仍需目标库主键存在性和版本校验；候选不等于分子结构等价。

**ChEBI→ChEMBL37 固定 pilot（06:10 UTC）。** 以前1,000条 `reference.source_id=16` 为冻结 pilot，目标是已独立全量审计的 ChEMBL37 molecule 2,921,148行；[pilot 回执](/nas/nas1/shared/wzc-w1-chebi-pgsql-g1-20261024/chembl-reference-bridge-v1/pilot1000/receipt.json)与[独立逐行重放](/nas/nas1/shared/wzc-w1-chebi-pgsql-g1-20261024/chembl-reference-bridge-v1/pilot1000/independent-audit.json)均PASS，1,000/1,000源行、2,921,148/2,921,148目标行，992条精确 ID 候选，8条目标版本中未出现，0错误。8条保留 `target_absent`，不能擅自改写为别的 ChEMBL ID。受此门槛控制的全量 `w1-chebi-chembl-reference-full.service` 于06:10 UTC启动，独立审计托管给 `w1-chebi-chembl-reference-full-audit.timer`；最终回执与独立审计均PASS前，35,948源行只算待验候选范围。


**ChEBI→ChEMBL37 全量候选桥验收（06:13 UTC）。** [全量回执](/nas/nas1/shared/wzc-w1-chebi-pgsql-g1-20261024/chembl-reference-bridge-v1/full/receipt.json)与[独立逐行审计](/nas/nas1/shared/wzc-w1-chebi-pgsql-g1-20261024/chembl-reference-bridge-v1/full/independent-audit.json)均PASS：`reference.source_id=16` 的35,948/35,948行与 ChEMBL37 molecule 2,921,148/2,921,148行按 `CHEMBL[0-9]+` 原生ID复核，35,811条来源行有精确目标候选，137条在此版本目标库中缺失，0审计错误。ChEMBL目标主键重复0；无一 ChEBI accession 对应多个不同 ChEMBL ID，但369个 ChEMBL ID 被多个 ChEBI accession 引用。例如 `CHEMBL113178` 同时被 `CHEBI:30021` 与 `CHEBI:62621` 引用。这369组应列入身份/结构复核，不由精确外部引用自动合并。每条输出均含 ChEBI原生 reference ID/行序/行SHA、ChEBI accession、ChEMBL molregno/ID及状态；目标缺失行原值保留。PubChem CID 的181,221条显式 reference 目前仅完成来源格式审计，仍等待目标原生视图版本和生产 EOF 后再作候选桥。

**COCONUT 边界。** 本次 ChEBI `reference` 与 `database_accession` 中 source_id=93 均为0；按原生外部 ID 无 ChEBI↔COCONUT 可生成候选。未来若用双方结构键比对，须单独冻结盐、立体、互变异构体和 RDKit 口径，并作为结构相似/等值候选，不借本次 source_id 结论跨越身份门槛。

**ChEBI→PubChem CID-Title 版本限定存在性桥方案（06:14 UTC，执行前冻结）。** 目标不等 CID-SMILES 完成：CID-Title 原生文件 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-cid-current/CID-Title` 已有独立 SHA/EOF 审计，124,664,206行、review=0。取 ChEBI `reference.source_id=68` 且纯数字的181,221条，保留原始数字字符串、reference ID/原行序/哈希、ChEBI accession；以 CID-Title 每行第一个 tab 前的十进制 CID 检验“该版本 PubChem CID 是否出现”，记录目标行序、原行SHA、字节区间与标题作为回指证据。标题不用于化学身份或结构证明。若 CID-Title 同一 CID 多行，保留所有命中及多重性；若一个 CID 被多个 ChEBI accession 引用，列 review，不自动合并。目标无命中、源格式异常均单独输出。pilot 取源前1000个符合条件的 reference，**仍完整扫描 CID-Title 源文件至 EOF**，核124,664,206分母及冻结SHA，之后独立二次全量扫描复核；通过后扩为181,221条全量。若独立审计失败，保留失败回执并隔离产物，不提升状态。CPU 流式扫描、无 LLM、无 Codex 逐条清洗。

**CID-Title pilot 独立审计首次失败（06:17 UTC）。** 首轮生产 pilot 已读到 CID-Title 124,664,206行、原件 SHA/字节吻合，前1,000条 ChEBI 引用均有 CID-Title 回指；但独立审计脚本在读取第一条目标原始字节行时对 `bytes` 调用了不存在的 `.isdecimal()`，抛 `AttributeError`，并未产出审计结果。这是审计代码错误，不能据此判断数据通过或失败。保留首次 systemd journal 与未改动的 pilot 原回执；仅将独立审计的 ASCII CID 判别修为 `bytes.isdigit()`，编译检查后以 `w1-chebi-pubchem-title-pilot1000-audit-v2.service` 从头重扫整个原件。首次失败服务已 reset-failed，旧日志仍留存。二次 PASS 前不启动181,221条全量桥。

**CID-Title 固定 pilot 二次审计通过（06:21 UTC）。** 修正审计比较器后，[独立回执](/nas/nas1/shared/wzc-w1-chebi-pgsql-g1-20261024/pubchem-title-reference-bridge-v1/pilot1000/independent-audit.json)从头复读全部124,664,206条目标原始行，验证源 SHA/字节/EOF，并重建前1,000条 ChEBI reference 的全部1,000条候选，0错误，PASS。998个不同CID均有目标记录，2个CID被多个 ChEBI accession 引用。此结论仅针对固定 pilot；181,221条全量桥于06:21 UTC 以 `w1-chebi-pubchem-title-full.service` 启动，仍需独立复读才可验收。

**CID-Title 全量首轮（06:23 UTC，独立审计进行中）。** [首轮回执](/nas/nas1/shared/wzc-w1-chebi-pgsql-g1-20261024/pubchem-title-reference-bridge-v1/full/receipt.json)覆盖 ChEBI 181,221/181,221条显式数字引用和已冻结 CID-Title 124,664,206条原始行；原件 SHA/字节/EOF吻合，目标格式异常0。181,219条来源引用命中该版本目标CID，2条未命中（`CHEBI:137772 → CID 135512534`、`CHEBI:136807 → CID 135760586`）；目标不同CID 179,620个，1,314个CID被多个 ChEBI accession 引用。多对一保留审查，不能合并化合物。独立二次完整扫描 `w1-chebi-pubchem-title-full-audit.service` 已启动；回执通过前此段只是首轮统计。


**CID-Title 全量独立审计通过（06:26 UTC）。** [独立复读回执](/nas/nas1/shared/wzc-w1-chebi-pgsql-g1-20261024/pubchem-title-reference-bridge-v1/full/independent-audit.json)重新完整读源124,664,206行与 ChEBI reference 181,221行，逐条对照181,219条CID存在性候选，2条目标缺失、0审计错误，PASS。此桥证明引用 CID 在冻结的 PubChem CID-Title 版本里是否存在；不证明标题文本、SMILES 或化学结构一致。CID-SMILES 仍处 `.partial` 生产阶段，未来若要结构候选须单独复核来源与版本。

**ChEBI→PubChem CID-SMILES 结构证据桥方案（06:34 UTC；执行前冻结）。** 只在同一冻结 `pubchem-cid-current` 范围的 CID-SMILES 正式生产回执及独立源 SHA/EOF/gzip CRC 审计均 PASS 后启动；`.partial` 不能作为输入。ChEBI 一侧使用已独立审计的 `reference.source_id=68` 181,221条纯数字 CID，和已审计的 ChEBI full SDF 原生 `INCHIKEY`，SDF 仅按精确 `CHEBI:<compound_id>` 回连引用。PubChem 一侧按**精确 CID**读完整 CID-SMILES 正式 accepted 和 review 两流，保留目标源行号、原行 SHA、原文 SMILES、RDKit 版本及计算 InChIKey；按 CID-Title 已验的存在性状态一起报告，特别列出标题未命中的2个 CID 在 SMILES 中是否出现。每条引用独立输出，目标同 CID 多行与 ChEBI SDF 同 ID 多行都保留，不按键聚合或覆盖。

结构证据分桶为双方完整键一致、双方有键但冲突、ChEBI 无原生键、PubChem 无计算键或解析 review、目标 CID-SMILES 不存在、ChEBI SDF 不存在；另记录来源 ID 多对一。键一致只支持此化学表示与本版 RDKit 口径下的候选一致，不能自动认定盐型、立体化学、互变异构或实验观测等价。先固定1,000条来源引用做 pilot，完整扫描 CID-SMILES accepted/review 两流，并核每条候选两端 locator、行 SHA、键值与各桶守恒；pilot 独立复读 PASS 后跑181,221条全量，最终独立审计重新扫描全部目标流、ChEBI SDF 和候选输出，复算来源分母、命中/未命中/冲突及多值。输出和脚本保留输入审计回执 SHA、代码 SHA、失败/续跑状态；任一门槛失败只写错误账本，不提升标题引用为结构证据。

**门控服务部署（06:35 UTC）。** 已编译检查并安装 `w1-chebi-pubchem-smiles-bridge.timer`（每10分钟复查）与对应 oneshot 服务；[工作流状态](/nas/nas1/shared/wzc-w1-chebi-pubchem-smiles-bridge-v1/workflow-state.json)当前为 `waiting_for_cid_smiles_independent_audit`，不会读取仍在写入的 `.partial`。服务只在 CID-SMILES 正式生产回执、正式 accepted/review 文件和独立全量审计 PASS 后依次执行固定1,000条 pilot、pilot 独立复读、181,221条全量、全量独立复读；每一步失败即停止，回执与产物留在独立目录。生产、独立审计、门控脚本 SHA-256 分别为 `672526a850206b41b41c6d489e6024a5144dbe1e7807f492026bfa4d7452d76e`、`b38783cc182c7897995cff173ecb37e9ecf3b10ad854c7801bdb924ff3fe8742`、`233e616f5230c4e5398dd9285966b9b16e25a85bbcc5f8a690fae39ae675b11a`。此刻只是部署，**没有**CID-SMILES 结构关联结果。

部署检查：`py_compile` 通过；标题桥正式候选文件独立枚举181,221条（181,219个版本内 CID 候选、2个 Title 缺失），字段齐备；6种结构状态案例在生产分类器和独立审计分类器之间一致。定时器为 active/waiting，当前门控状态确认为等待 CID-SMILES 独立审计，而非错误退出。
