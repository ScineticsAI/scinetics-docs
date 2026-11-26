# MassBank JSON 与两种 MSP 表示的原生 ID 对账

状态（2026-10-24 UTC）：方案冻结、pilot 待做。此任务只处理同一 MassBank 2026.03 来源的 JSON 与已审计的 NIST/RIKEN MSP 视图，不重复四份 MSP 的 G1 工作，也不触碰 GNPS。

## 问题、源范围与规则

原始 JSON `/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S22_massbank/2026.03/MassBank.json` 是顶层数组。首两对象分别为 `@type=Dataset` 与 `@type=ChemicalSubstance`，两者都用 `identifier=MSBNK-AAFC-AC000857`；Dataset 的 `about.@id` 指向对应 ChemicalSubstance，后者 `subjectOf.@id` 指回 Dataset。不能把两个对象计为两份独立谱。已通过 G1 独立审计的 NIST MSP 使用原生 `DB#:`，RIKEN MSP 则把 `DB#=...` 放在 `Comment:`；后一字段不能从现有 MSP 投影的 `fields.db#` 空列表推断为无 ID，必须按已审计原始 byte span 只读提取。

先固定首100个 JSON accession 和两种 MSP 对应字节记录作 pilot，核 `@type` 两视图与互指关系、NIST `DB#`、RIKEN `Comment` 的正则提取、名字和结构 InChIKey 的冲突类型。通过后用流式 JSON 解析和两份已审计 MSP 全量投影分别建索引：`accession → [Dataset ordinal, ChemicalSubstance ordinal, NIST ordinal, RIKEN ordinal]`，同一 accession 允许源内重复并单列多值，不按记录顺序强配。正式输出每条同源候选视图关系、四侧原生定位、未命中/重复/键冲突账本；JSON 源 SHA、MSP G1 审计 SHA 和代码版本冻结。

独立验收应复读 JSON 至 EOF、重算 `@type`/accession 分母与源 SHA，重读两份 MSP G1 gzip 至 EOF，并对原 RIKEN byte span 核 `Comment DB#`；输出全量哈希/行数、所有边的 accession 一致，固定抽样源 JSON 对象序号及 MSP 原始跨度一致。只可报告同源视图候选关系，不能据同 accession 推断每个 JSON MolecularEntity、峰谱和结构断言完全一致；化学键冲突须保留。

2026-10-24 05:45 UTC pilot：流式读顶层 JSON 直至前100个不同 accession，共199对象（100个 `Dataset`、99个 `ChemicalSubstance`；第100个配对对象尚未读入，因为达到停止条件），前两对象互用 `about.@id` 与 `subjectOf.@id` 指向同一原生 accession。已审计 NIST/RIKEN MSP 各前100条的原生 ID 均命中这100个 JSON accession，且两种 MSP 的前100条 ID 顺序一致；RIKEN 原文 `Comment: DB#=...` 从审计回执给出的 byte span 读取，不能用投影中空的 `fields.db#` 判为缺失。这只是100 accession 的规则 pilot，尚无 JSON 全量分母和同源关系验收。

**首轮全量失败诊断（05:47 UTC）。** `w1-massbank-json-msp-bridge.service` v1 全量解析 JSON 278,012对象（139,006 `Dataset` + 139,006 `ChemicalSubstance`），NIST/RIKEN MSP 各139,006条，但 RIKEN 的 accession 对 JSON 只命中80,686条。[v1 首轮回执](/nas/nas1/shared/wzc-w1-massbank-bridge-20261024/receipt.json)保留作错误证据，不能作为全量关联结果。原因不是源缺件：原生 ID 可以带下划线，如 `MSBNK-ACES_SU-AS000001`，原 v1 RIKEN `Comment DB#` 提取正则只允许字母、数字和连字符，将其截成 `MSBNK-ACES`；前100条 pilot 恰未覆盖该格式。JSON/NIST 原始 accession 未被改写。后续独立 v2 须把下划线纳入规则，扩大 pilot 覆盖首个此类原文 byte span，完整重新生成、重新对账和独立审计，并报告精确未匹配差集。错误输出不升级到实体图。

**v2 修复与全量首轮（05:48 UTC）。** 扩展 pilot 到首1,000 accession；RIKEN 第951条首次遇到下划线 ID `MSBNK-ACES_SU-AS001113`，修正规则后1,000/1,000均与 JSON 精确命中。旧 v1 服务和审计 timer 已 disable，v1 代码及回执保留。隔离 v2 代码、服务和产物在 `/nas/nas1/shared/wzc-w1-massbank-bridge-v2-20261024/`；[v2 首轮全量回执](/nas/nas1/shared/wzc-w1-massbank-bridge-v2-20261024/receipt.json)显示 JSON 278,012对象、NIST/RIKEN 各139,006条，四个视图的原生 ID 无格式错误，`Dataset`↔`ChemicalSubstance`、`Dataset`↔NIST、`Dataset`↔RIKEN 各139,006条候选边，总417,018条。独立审计正在重新流式读取全部 JSON、两份 MSP 投影及 RIKEN 原始 byte span 并逐边对照；未出 PASS 前只视为首轮结果。

**v2 最终审计（05:49 UTC）。** [独立全量审计](/nas/nas1/shared/wzc-w1-massbank-bridge-v2-20261024/independent-audit.json) PASS、0错误：重新核对 JSON 278,012对象、NIST 139,006条、RIKEN 139,006条，RIKEN 每条原始 byte span 的 `Comment DB#` 规则，以及417,018条候选关系的两端原生 accession、原始行哈希和记录定位。此处验收的是同一 MassBank accession 在来源的 JSON/MSP 表示之间的对应；两种谱表示的数值和结构语义是否完全相同仍须另设检查，不能把两种记录重复计数为不同实验。

## 后续：MassBank MSP 与 ChEBI 原生完整 InChIKey 候选

方案冻结（2026-10-24 06:15 UTC）：只使用已独立 G1 验收的 `msp-full-v2` 中 `massbank-nist` 与 `massbank-riken` 两份原生 MSP 投影，以及 ChEBI `chebi-full-v1/chebi.sdf.gz`（不是四份视图重复相加）。先审计三侧原生 `inchikey` 字段的缺失、多值、格式和重复，再用完整 27 字符 InChIKey 精确等值生成候选边；每边携带 MSP 来源路径、原记录序号/字节区间/SHA、ChEBI 原生 ID/序号/SHA 与键。优先检查源中是否有源 InChI/SMILES 与键冲突；若未验证，键仅作为来源断言，不作为结构真值。小样本至少覆盖 NIST 和 RIKEN 各1000行，以及重复/空键例子；pilot 独立重投影通过后扩大到两份全量139,006+139,006行，并独立复读全部候选边及缺口。GNPS 的同型脚本可参考，但本任务独立版本、路径、代码与审计回执，避免混淆来源。

**字段预检（06:15 UTC）。** 两份 MSP 各139,006行；NIST 投影137,030行有单值格式有效完整键、1,976行没有 `inchikey`；RIKEN 对应137,030行有效、1,976行字段值为 `N/A` 而非空。两视图可能是同一底层 accession 的不同序列化，后续边应保留视图来源，不把278,012条记录解释成278,012个独立分子。此预检只是键格式计数，尚未验证键与原生 InChI/SMILES 的化学一致性。

**完整键候选 pilot（06:23 UTC）。** [1000+1000条 MSP pilot 回执](/nas/nas1/shared/wzc-w1-massbank-chebi-key-v1/pilot1000/receipt.json)和[独立逐边重放](/nas/nas1/shared/wzc-w1-massbank-chebi-key-v1/pilot1000/independent-audit.json)均PASS：ChEBI full SDF 199,794条中188,342条有合法单值原生完整键；NIST/RIKEN 前1000行各993条合法键、7条缺失或 `N/A`，各636条 MSP 记录命中 ChEBI，双视图合计1,272条候选边，0审计错误。两个 MSP 视图在 pilot 的匹配数相同，仍各自保留来源字节证据。全量 `w1-massbank-chebi-key-full.service` 已启动；pilot 命中率不外推为全源比例，正式产物须二次审计后才验收。

**MassBank↔ChEBI 原生完整键全量验收（06:24 UTC）。** [全量回执](/nas/nas1/shared/wzc-w1-massbank-chebi-key-v1/full/receipt.json)与[独立逐边重放](/nas/nas1/shared/wzc-w1-massbank-chebi-key-v1/full/independent-audit.json)均PASS、0错误。NIST/RIKEN 各139,006条 MSP 原生记录，各137,030条有合法单值完整 InChIKey，1,976条缺失或 `N/A` 保留；每视图94,145条记录命中 ChEBI full SDF 原生键，双视图总计198,358条候选边。ChEBI 199,794条中188,342条有合法键，11,452条无可用键。输出同时保留两个 MSP 视图及各自字节区间/原记录SHA，不能把同源 NIST/RIKEN 的边数相加当作独立分子数；完整 InChIKey 等值也只是候选身份线索，源键与化学结构独立一致性未在本桥验收。
