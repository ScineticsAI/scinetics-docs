# D1 第 02 层：本地副本与工作视图状态

状态时间：2026-10-25 UTC。本页逐数据集回答：若处理程序使用解包、复制、硬链接、恢复或索引视图，能否从已登记原件定位并核对这个工作视图。与[第 01 层原件状态](../d1-source-archive-20261025/stage01-status-20261025.md#逐数据集状态表)分别验收；原件 READY 不自动让副本 READY，反过来也一样。例如 PubMed 现有 gzip→XML 副本对账通过，但第 01 层仍有历史记录分母冲突。

本次是已有来源专页、路径账本和独立回执的**证据盘点**，没有重新扫描全部副本。逐行机器清单见[状态 CSV](02-local-copies/20261025-copy-status.csv)，生成依据和计数见[核对回执](/nas/nas8/users/wzc/audits/d1-layer2-status-20261025/status-receipt.json)。71 行来自第 01 层分类索引，包含项目派生与同源诊断视图；它不是副本文件数分母。每个真正的副本须按 `原件版本/成员范围 × 工作视图` 冻结文件、字节与哈希分母。

## 状态是什么意思

| 状态 | 条目数 | 含义 |
|---|---:|---|
| `READY_VIEW` | 4 | 原包/成员到工作副本的当前冻结范围已全量内容核对，有独立回执；只对所列视图成立。 |
| `DIRECT_INPUT` | 6 | 当前已记录处理程序直接读取原始交付格式，**当前输入路径不依赖副本**；不声称全系统没有其他副本，也不等于备份通过。 |
| `HOLD_CONTENT_MAPPING` | 16 | NAS5 解包/工作视图存在，但尚未找到覆盖当前范围的原包成员→工作文件完整内容等值回执。 |
| `HOLD_ALIAS_SCOPE` | 16 | NAS4 聚合视图总清单已核路径/大小；逐来源的别名范围、重建方式与消费者尚未冻结。硬链接不算独立备份。 |
| `HOLD_RESTORED_VIEW` | 1 | AlphaFold 恢复视图的当前对象与历史计划范围未对账。 |
| `HOLD_CACHE_MAPPING` | 1 | BioLiP 缓存有构建记录，缺全量原件成员↔缓存内容双向审计。 |
| `HOLD_OWNER_REMAP` | 1 | SPICE 恢复原件已验，但登记 owner 工作路径仍缺文件，须固定路径映射。 |
| `HOLD_VIEW_INVENTORY` | 23 | 尚无足够的逐来源视图清单，无法判断是否需要验收副本；这是**证据缺口**，并不表示已发现坏文件。 |
| `OUT_OF_STAGE` | 3 | 两项项目派生和一项有界诊断探针不属于第 02 层的生产副本验收分母；各自按血缘或诊断用途处理。 |

这里 **HOLD** 的意思是“当前不能给第 02 层验收通过”，原因可能是映射未做、范围冲突或没有证据；不等于文件一定损坏。解除 HOLD 时应固定上游原件/成员、目标路径、生成方法和参数，核对数量、字节及内容哈希，记录缺失/额外/失败项、当前消费者和独立复核回执。`DIRECT_INPUT` 只为当前直接读取路径免除复制映射工作；如以后新增副本，要另登记并验收。

## 当前严格 READY 的四项

| 来源与工作视图 | 已核范围 | 独立证据 |
|---|---|---|
| [PubMed](../raw-20261115/datasets/pubmed.md)：NAS6 gzip → NAS5 XML | 1,616/1,616 包，gzip EOF/CRC、解压字节与 SHA 逐包一致，0 拒绝 | [最终回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pubmed-gzip-v1/full-audit/independent-finalizer.json) |
| [PMC / Common Pile](../raw-20261115/datasets/pmc-common-pile.md)：NAS6 gzip → NAS5 JSONL | 17/17 包，压缩与展开 SHA/字节逐包一致，0 拒绝 | [最终回执](/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-pmc-gzip-v1/independent-finalizer.json) |
| [PubChemQC JCIM2017 B3LYP](../raw-20261115/datasets/pubchemqc-jcim2017-b3lyp.md)：NAS6 tar.xz → NAS5 解包 | 1,432/1,432 普通成员、75,116,671,922 解包字节逐块一致，XZ 至 EOF | [最终回执](/nas/nas1/shared/wzc-pubchemqc-archive-audit-20261024/member-full-a2/independent-finalizer.json) |
| [ChEMBL 37](../raw-20261115/datasets/w1-nonprotein.md)：tar.gz → SQLite | 3 个成员重读；抽取 DB 的字节与 SHA 与原包一致，0 错误 | [独立回执](/nas/nas1/shared/wzc-w1-chembl37-g1-20261024/independent-audit.json) |

四项 READY 仅证明列出的物理映射。它们不能推出内容语义、训练准入、OSS 备份或可以删除副本。尤其 PubMed 的第 01 层仍是 HOLD，须分别查看两个阶段的状态。

## 逐数据集状态表

下表完整覆盖同一批 71 个分类条目。`DIRECT_INPUT` 与 `OUT_OF_STAGE` 单列，以免把“本阶段不需要复制”或“其他层产物”误当作副本 READY。每行给出第 02 层为何 HOLD 或现有 READY 证据，以及下一步。

<!-- copy-status-table:start -->
| 来源 | 第 02 层状态 | 工作视图/范围 | 为什么 HOLD 或当前边界 | 解除条件/后续 |
|---|---|---|---|---|
| [FineWeb-Edu sample-10BT](../raw-20261115/datasets/fineweb-edu-sample-10bt.md) | DIRECT_INPUT | 当前来源解析直接读取原始交付格式，不依赖另一个工作副本。 | 当前无副本映射验收任务；尚未证明其他物理视图完全不存在。 | 如新建副本，登记目标路径、重建规则和全量内容对账。 |
| [FineFineWeb](../raw-20261115/datasets/finefineweb.md) | DIRECT_INPUT | 当前来源解析直接读取原始交付格式，不依赖另一个工作副本。 | 当前无副本映射验收任务；尚未证明其他物理视图完全不存在。 | 如新建副本，登记目标路径、重建规则和全量内容对账。 |
| [PMC / Common Pile](../raw-20261115/datasets/pmc-common-pile.md) | READY_VIEW | NAS6 gzip → NAS5 JSONL，17/17 包逐字节对账 | 当前冻结视图全量内容映射独立复核通过。 | 新增或迁移视图时另立映射回执。 |
| [peS2o v3](../raw-20261115/datasets/pes2o-v3.md) | DIRECT_INPUT | 当前来源解析直接读取原始交付格式，不依赖另一个工作副本。 | 当前无副本映射验收任务；尚未证明其他物理视图完全不存在。 | 如新建副本，登记目标路径、重建规则和全量内容对账。 |
| [PubMed](../raw-20261115/datasets/pubmed.md) | READY_VIEW | NAS6 gzip → NAS5 XML，1,616/1,616 包逐字节对账 | 当前冻结视图全量内容映射独立复核通过。 | 新增或迁移视图时另立映射回执。 |
| [bioRxiv / Europe PMC](../raw-20261115/datasets/biorxiv-europe-pmc.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [PubChem 描述文本](../raw-20261115/datasets/pubchem-description-text.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [MolTextNet](../raw-20261115/datasets/moltextnet.md) | DIRECT_INPUT | 当前来源解析直接读取原始交付格式，不依赖另一个工作副本。 | 当前无副本映射验收任务；尚未证明其他物理视图完全不存在。 | 如新建副本，登记目标路径、重建规则和全量内容对账。 |
| [USPTO RXN Interleaved](../raw-20261115/datasets/uspto-rxn-interleaved.md) | DIRECT_INPUT | 当前来源解析直接读取原始交付格式，不依赖另一个工作副本。 | 当前无副本映射验收任务；尚未证明其他物理视图完全不存在。 | 如新建副本，登记目标路径、重建规则和全量内容对账。 |
| [UniRef50](../raw-20261115/datasets/uniref50.md) | HOLD_CONTENT_MAPPING | NAS5 解包/工作视图；原件按来源专页登记。 | 已登记工作视图，但尚未见当前冻结范围原包/成员→工作文件全量内容等值及独立终审。 | 冻结双向路径和成员映射，核文件数/字节/SHA、EOF 与失败项，保存独立回执。 |
| [UniProt Swiss-Prot](../raw-20261115/datasets/uniprot-swiss-prot.md) | HOLD_CONTENT_MAPPING | NAS5 解包/工作视图；原件按来源专页登记。 | 已登记工作视图，但尚未见当前冻结范围原包/成员→工作文件全量内容等值及独立终审。 | 冻结双向路径和成员映射，核文件数/字节/SHA、EOF 与失败项，保存独立回执。 |
| [UniProt TrEMBL](../raw-20261115/datasets/uniprot-trembl.md) | HOLD_CONTENT_MAPPING | NAS5 解包/工作视图；原件按来源专页登记。 | 已登记工作视图，但尚未见当前冻结范围原包/成员→工作文件全量内容等值及独立终审。 | 冻结双向路径和成员映射，核文件数/字节/SHA、EOF 与失败项，保存独立回执。 |
| [wwPDB mmCIF](../raw-20261115/datasets/wwpdb-mmcif.md) | HOLD_CONTENT_MAPPING | NAS5 解包/工作视图；原件按来源专页登记。 | 已登记工作视图，但尚未见当前冻结范围原包/成员→工作文件全量内容等值及独立终审。 | 冻结双向路径和成员映射，核文件数/字节/SHA、EOF 与失败项，保存独立回执。 |
| [AlphaFold Swiss-Prot CIF v4](../raw-20261115/datasets/alphafold-swiss-prot-cif-v4.md) | HOLD_CONTENT_MAPPING | NAS5 解包/工作视图；原件按来源专页登记。 | 已登记工作视图，但尚未见当前冻结范围原包/成员→工作文件全量内容等值及独立终审。 | 冻结双向路径和成员映射，核文件数/字节/SHA、EOF 与失败项，保存独立回执。 |
| [AlphaFold 47 蛋白组](../raw-20261115/datasets/alphafold-47-proteomes.md) | HOLD_CONTENT_MAPPING | NAS5 解包/工作视图；原件按来源专页登记。 | 已登记工作视图，但尚未见当前冻结范围原包/成员→工作文件全量内容等值及独立终审。 | 冻结双向路径和成员映射，核文件数/字节/SHA、EOF 与失败项，保存独立回执。 |
| [Proteina 官方训练索引](../raw-20261115/datasets/proteina-training-index.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [AlphaFold 原始归档分片](../raw-20261115/datasets/alphafold-original-archives.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [AlphaFold 恢复原包](../raw-20261115/datasets/alphafold-restored-archives.md) | HOLD_RESTORED_VIEW | 现存 105,816 恢复对象；历史计划 178,933 项。 | 现存对象与计划差额及父归档成员映射尚未闭合。 | 取得计划 manifest 并逐对象对账父来源、成员/内容哈希和未交付项。 |
| [FoldComp AFDB-v4 D21M](../raw-20261115/datasets/foldcomp-afdb-v4-d21m.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [AFDB50 作者 v3 聚类映射](../raw-20261115/datasets/afdb50-v3-cluster-mapping.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [PubChem 全量 2D SDF](../raw-20261115/datasets/pubchem-2d-sdf.md) | HOLD_CONTENT_MAPPING | NAS5 解包/工作视图；原件按来源专页登记。 | 已登记工作视图，但尚未见当前冻结范围原包/成员→工作文件全量内容等值及独立终审。 | 冻结双向路径和成员映射，核文件数/字节/SHA、EOF 与失败项，保存独立回执。 |
| [PubChem 3D 单构象](../raw-20261115/datasets/pubchem-3d.md) | HOLD_CONTENT_MAPPING | NAS5 解包/工作视图；原件按来源专页登记。 | 已登记工作视图，但尚未见当前冻结范围原包/成员→工作文件全量内容等值及独立终审。 | 冻结双向路径和成员映射，核文件数/字节/SHA、EOF 与失败项，保存独立回执。 |
| [PubChem 月度 SDF](../raw-20261115/datasets/pubchem-monthly-sdf.md) | HOLD_CONTENT_MAPPING | NAS5 解包/工作视图；原件按来源专页登记。 | 已登记工作视图，但尚未见当前冻结范围原包/成员→工作文件全量内容等值及独立终审。 | 冻结双向路径和成员映射，核文件数/字节/SHA、EOF 与失败项，保存独立回执。 |
| [PubChem CID 辅助表](../raw-20261115/datasets/pubchem-cid.md) | HOLD_CONTENT_MAPPING | NAS5 解包/工作视图；原件按来源专页登记。 | 已登记工作视图，但尚未见当前冻结范围原包/成员→工作文件全量内容等值及独立终审。 | 冻结双向路径和成员映射，核文件数/字节/SHA、EOF 与失败项，保存独立回执。 |
| [PCQM4Mv2](../raw-20261115/datasets/pcqm4mv2.md) | HOLD_CONTENT_MAPPING | NAS5 解包/工作视图；原件按来源专页登记。 | 已登记工作视图，但尚未见当前冻结范围原包/成员→工作文件全量内容等值及独立终审。 | 冻结双向路径和成员映射，核文件数/字节/SHA、EOF 与失败项，保存独立回执。 |
| [PubChemQC JCIM2017 B3LYP](../raw-20261115/datasets/pubchemqc-jcim2017-b3lyp.md) | READY_VIEW | NAS6 tar.xz → NAS5，1,432/1,432 成员逐块对账 | 当前冻结视图全量内容映射独立复核通过。 | 新增或迁移视图时另立映射回执。 |
| [ZINC20 2D](../raw-20261115/datasets/zinc20-2d.md) | DIRECT_INPUT | 当前来源解析直接读取原始交付格式，不依赖另一个工作副本。 | 当前无副本映射验收任务；尚未证明其他物理视图完全不存在。 | 如新建副本，登记目标路径、重建规则和全量内容对账。 |
| [ZINC20 3D](../raw-20261115/datasets/zinc20-3d.md) | HOLD_CONTENT_MAPPING | 49,799 压缩原包；46,993 配对展开 SDF，2,806 archive-only。 | 压缩/展开路径分母已核；尚未见 46,993 配对项全量解压内容 SHA 等值回执。 | 只对 46,993 配对项核全量内容哈希；2,806 archive-only 单列且不要求展开。 |
| [BindingDB](../raw-20261115/datasets/bindingdb.md) | HOLD_CONTENT_MAPPING | NAS5 解包/工作视图；原件按来源专页登记。 | 已登记工作视图，但尚未见当前冻结范围原包/成员→工作文件全量内容等值及独立终审。 | 冻结双向路径和成员映射，核文件数/字节/SHA、EOF 与失败项，保存独立回执。 |
| [STITCH](../raw-20261115/datasets/stitch.md) | HOLD_CONTENT_MAPPING | NAS5 解包/工作视图；原件按来源专页登记。 | 已登记工作视图，但尚未见当前冻结范围原包/成员→工作文件全量内容等值及独立终审。 | 冻结双向路径和成员映射，核文件数/字节/SHA、EOF 与失败项，保存独立回执。 |
| [jglaser/binding_affinity](../raw-20261115/datasets/jglaser-binding-affinity.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [Open-AlphaSeq](../raw-20261115/datasets/open-alphaseq.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [CrossDocked2020 v1.3](../raw-20261115/datasets/crossdocked2020-v1-3.md) | HOLD_CONTENT_MAPPING | NAS5 解包/工作视图；原件按来源专页登记。 | 已登记工作视图，但尚未见当前冻结范围原包/成员→工作文件全量内容等值及独立终审。 | 冻结双向路径和成员映射，核文件数/字节/SHA、EOF 与失败项，保存独立回执。 |
| [BioLiP3](../raw-20261115/datasets/biolip3.md) | HOLD_CACHE_MAPPING | pairs.sqlite 与结构分片缓存。 | 缓存构建完成不等于原件成员到缓存内容的全量双向验收。 | 逐成员核上游归档与缓存的内容、覆盖和失败账本，固定重建规则。 |
| [PPIRef](../raw-20261115/datasets/ppiref.md) | HOLD_CONTENT_MAPPING | NAS5 解包/工作视图；原件按来源专页登记。 | 已登记工作视图，但尚未见当前冻结范围原包/成员→工作文件全量内容等值及独立终审。 | 冻结双向路径和成员映射，核文件数/字节/SHA、EOF 与失败项，保存独立回执。 |
| [Ensembl 116 human GRCh38](../../experiments/records/20261024-nucleic-source-validation.md) | HOLD_ALIAS_SCOPE | NAS4 human-dna/human-rna 聚合交付视图；聚合 manifest 已核路径/大小。 | 聚合总账有 24 组硬链接，但未证明本来源具体别名/消费者及逐源重建契约；不能当独立备份。 | 固定本来源原路径↔聚合路径、是否硬链接、内容身份、重建方式和当前消费者。 |
| [Rfam 15.1](../../experiments/records/20261024-nucleic-source-validation.md) | HOLD_ALIAS_SCOPE | NAS4 human-dna/human-rna 聚合交付视图；聚合 manifest 已核路径/大小。 | 聚合总账有 24 组硬链接，但未证明本来源具体别名/消费者及逐源重建契约；不能当独立备份。 | 固定本来源原路径↔聚合路径、是否硬链接、内容身份、重建方式和当前消费者。 |
| [JASPAR 2026 CORE](../../experiments/records/20261024-nucleic-source-validation.md) | HOLD_ALIAS_SCOPE | NAS4 human-dna/human-rna 聚合交付视图；聚合 manifest 已核路径/大小。 | 聚合总账有 24 组硬链接，但未证明本来源具体别名/消费者及逐源重建契约；不能当独立备份。 | 固定本来源原路径↔聚合路径、是否硬链接、内容身份、重建方式和当前消费者。 |
| [RNAcentral 27.0 active](../../experiments/records/20261024-nucleic-source-validation.md) | HOLD_ALIAS_SCOPE | NAS4 human-dna/human-rna 聚合交付视图；聚合 manifest 已核路径/大小。 | 聚合总账有 24 组硬链接，但未证明本来源具体别名/消费者及逐源重建契约；不能当独立备份。 | 固定本来源原路径↔聚合路径、是否硬链接、内容身份、重建方式和当前消费者。 |
| [SILVA 138.1](../../experiments/records/20261024-nucleic-source-validation.md) | HOLD_ALIAS_SCOPE | NAS4 human-dna/human-rna 聚合交付视图；聚合 manifest 已核路径/大小。 | 聚合总账有 24 组硬链接，但未证明本来源具体别名/消费者及逐源重建契约；不能当独立备份。 | 固定本来源原路径↔聚合路径、是否硬链接、内容身份、重建方式和当前消费者。 |
| [ENCODE SCREEN V4 GRCh38](../../experiments/records/20261024-nucleic-source-validation.md) | HOLD_ALIAS_SCOPE | NAS4 human-dna/human-rna 聚合交付视图；聚合 manifest 已核路径/大小。 | 聚合总账有 24 组硬链接，但未证明本来源具体别名/消费者及逐源重建契约；不能当独立备份。 | 固定本来源原路径↔聚合路径、是否硬链接、内容身份、重建方式和当前消费者。 |
| [FANTOM5 human hg19](../../experiments/records/20261024-nucleic-source-validation.md) | HOLD_ALIAS_SCOPE | NAS4 human-dna/human-rna 聚合交付视图；聚合 manifest 已核路径/大小。 | 聚合总账有 24 组硬链接，但未证明本来源具体别名/消费者及逐源重建契约；不能当独立备份。 | 固定本来源原路径↔聚合路径、是否硬链接、内容身份、重建方式和当前消费者。 |
| [EPDnew human release 006](../../experiments/records/20261024-nucleic-source-validation.md) | HOLD_ALIAS_SCOPE | NAS4 human-dna/human-rna 聚合交付视图；聚合 manifest 已核路径/大小。 | 聚合总账有 24 组硬链接，但未证明本来源具体别名/消费者及逐源重建契约；不能当独立备份。 | 固定本来源原路径↔聚合路径、是否硬链接、内容身份、重建方式和当前消费者。 |
| [DeepSTARR Zenodo 5502060](../../experiments/records/20261024-nucleic-source-validation.md) | HOLD_ALIAS_SCOPE | NAS4 human-dna/human-rna 聚合交付视图；聚合 manifest 已核路径/大小。 | 聚合总账有 24 组硬链接，但未证明本来源具体别名/消费者及逐源重建契约；不能当独立备份。 | 固定本来源原路径↔聚合路径、是否硬链接、内容身份、重建方式和当前消费者。 |
| [Azimuth git 84eb013](../../experiments/records/20261024-nucleic-source-validation.md) | HOLD_ALIAS_SCOPE | NAS4 human-dna/human-rna 聚合交付视图；聚合 manifest 已核路径/大小。 | 聚合总账有 24 组硬链接，但未证明本来源具体别名/消费者及逐源重建契约；不能当独立备份。 | 固定本来源原路径↔聚合路径、是否硬链接、内容身份、重建方式和当前消费者。 |
| [Change-seq PRJNA625995](../../experiments/records/20261024-nucleic-source-validation.md) | HOLD_ALIAS_SCOPE | NAS4 human-dna/human-rna 聚合交付视图；聚合 manifest 已核路径/大小。 | 聚合总账有 24 组硬链接，但未证明本来源具体别名/消费者及逐源重建契约；不能当独立备份。 | 固定本来源原路径↔聚合路径、是否硬链接、内容身份、重建方式和当前消费者。 |
| [ENA DeepSTARR PRJNA762359 human](../../experiments/records/20261024-nucleic-source-validation.md) | HOLD_ALIAS_SCOPE | NAS4 human-dna/human-rna 聚合交付视图；聚合 manifest 已核路径/大小。 | 聚合总账有 24 组硬链接，但未证明本来源具体别名/消费者及逐源重建契约；不能当独立备份。 | 固定本来源原路径↔聚合路径、是否硬链接、内容身份、重建方式和当前消费者。 |
| [Expression Atlas human](../../experiments/records/20261024-nucleic-source-validation.md) | HOLD_ALIAS_SCOPE | NAS4 human-dna/human-rna 聚合交付视图；聚合 manifest 已核路径/大小。 | 聚合总账有 24 组硬链接，但未证明本来源具体别名/消费者及逐源重建契约；不能当独立备份。 | 固定本来源原路径↔聚合路径、是否硬链接、内容身份、重建方式和当前消费者。 |
| [RNAGenesis UTR GSM3130435](../../experiments/records/20261024-nucleic-source-validation.md) | HOLD_ALIAS_SCOPE | NAS4 human-dna/human-rna 聚合交付视图；聚合 manifest 已核路径/大小。 | 聚合总账有 24 组硬链接，但未证明本来源具体别名/消费者及逐源重建契约；不能当独立备份。 | 固定本来源原路径↔聚合路径、是否硬链接、内容身份、重建方式和当前消费者。 |
| [RNAGenesis UTR GSM3130443](../../experiments/records/20261024-nucleic-source-validation.md) | HOLD_ALIAS_SCOPE | NAS4 human-dna/human-rna 聚合交付视图；聚合 manifest 已核路径/大小。 | 聚合总账有 24 组硬链接，但未证明本来源具体别名/消费者及逐源重建契约；不能当独立备份。 | 固定本来源原路径↔聚合路径、是否硬链接、内容身份、重建方式和当前消费者。 |
| [RNAGenesis UTR GSM4084997](../../experiments/records/20261024-nucleic-source-validation.md) | HOLD_ALIAS_SCOPE | NAS4 human-dna/human-rna 聚合交付视图；聚合 manifest 已核路径/大小。 | 聚合总账有 24 组硬链接，但未证明本来源具体别名/消费者及逐源重建契约；不能当独立备份。 | 固定本来源原路径↔聚合路径、是否硬链接、内容身份、重建方式和当前消费者。 |
| [caiqingran lig_labels project predictions](../../experiments/records/20261023-all-source-g0-g1.md) | OUT_OF_STAGE | 项目派生物或有界诊断探针；非独立生产工作副本。 | 不纳入第 02 层公开来源工作副本验收。 | 在其处理层或诊断记录中核父来源和血缘。 |
| [caiqingran complex project structures](../../experiments/records/20261023-all-source-g0-g1.md) | OUT_OF_STAGE | 项目派生物或有界诊断探针；非独立生产工作副本。 | 不纳入第 02 层公开来源工作副本验收。 | 在其处理层或诊断记录中核父来源和血缘。 |
| [ChEBI 2026-10](../raw-20261115/datasets/w1-nonprotein.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [COCONUT 2026-10](../raw-20261115/datasets/w1-nonprotein.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [SPICE 2.0.1](../raw-20261115/datasets/w1-nonprotein.md) | HOLD_OWNER_REMAP | Zenodo MD5 匹配的完整恢复原件位于独立恢复目录；owner 登记路径 0/1。 | 来源可读，但登记 owner 路径仍缺文件，正本/工作位置未正式映射。 | 更新登记路径或补 owner 副本，绑定恢复回执并核字节等价。 |
| [MassBank 2026.03](../raw-20261115/datasets/w1-nonprotein.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [GNPS libraries](../raw-20261115/datasets/w1-nonprotein.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [AqSolDB official](../raw-20261115/datasets/w1-nonprotein.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [MoleculeNet DeepChem](../raw-20261115/datasets/w1-nonprotein.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [ChEMBL 37](../raw-20261115/datasets/w1-nonprotein.md) | READY_VIEW | tar.gz → SQLite，3 成员重读且 DB SHA/字节一致 | 当前冻结视图全量内容映射独立复核通过。 | 新增或迁移视图时另立映射回执。 |
| [PubChem BioAssay CSV](../raw-20261115/datasets/w1-nonprotein.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [ORD](../raw-20261115/datasets/w1-nonprotein.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [Rhea 142](../raw-20261115/datasets/w1-nonprotein.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [GO ontology](../../experiments/records/20261024-go-reactome-graph-plan.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [BioGRID MITAB](../../experiments/records/20261024-w1-remaining-source-discovery.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [IntAct MITAB](../../experiments/records/20261024-w1-remaining-source-discovery.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [Reactome pathways](../../experiments/records/20261024-w1-remaining-source-discovery.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [bioRxiv official API abstracts partial](../raw-20261115/datasets/biorxiv-abstracts-api-partial.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [PMC OA XML TXT partial](../raw-20261115/datasets/pmc-oa-xml-txt-partial.md) | HOLD_VIEW_INVENTORY | 当前来源专页尚无可确认的完整工作视图清单。 | 未能证明存在需验收的副本，也未能证明仅直接读取原件；属于视图登记证据缺口。 | 登记 primary_input_path、consumer_path、view_inventory；若有副本再核映射，若无则转 DIRECT_INPUT。 |
| [bioRxiv Europe PMC benchmark API probe partial](../raw-20261115/datasets/biorxiv-europepmc-benchmark-probe.md) | OUT_OF_STAGE | 项目派生物或有界诊断探针；非独立生产工作副本。 | 不纳入第 02 层公开来源工作副本验收。 | 在其处理层或诊断记录中核父来源和血缘。 |
<!-- copy-status-table:end -->

## 后续维护

每次新增/迁移一个工作视图，先在来源专页或副本清单登记上游、目标、生成规则、消费者和独立回执，再更新本表；不要从第 01 层状态自动复制 READY。统一 OSS 备份与恢复尚未验收，属于单独的持久化检查，不能用本页 `READY_VIEW` 代替。
