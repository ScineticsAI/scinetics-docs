# 第 01 层来源验收历史快照（2026-10-25）

2026-11-03 从[第 01 阶段入口](../../../data_lake/01-source-records/README.md)移出。本页保留 2026-10-25 的旧六阶段来源验收口径（A/B/C/V 分类、71 项 READY/HOLD、2026-10-24 路径索引），只用于复核历史引用；旧 READY 不等于新版记录级 L1 完成。当前 L1 状态见[转换推进与验收](../data-lake-20261115/01-source-records/snapshots/20261103-conversion-progress.md)。

## 历史方案与验收口径

D1 要从现有数据构造科学数据拓扑和训练样本。在读取、关联或筛选记录之前，我们先要知道：**每份数据是谁发布的、我们实际拿到了哪一部分、原件在哪里、文件是否完整，以及允许怎样使用**。这就是六层管线的第 01 层。它的交付物是可追溯的来源与原件清单，以及每个已登记交付范围的 G0 状态；许可与用途边界另随来源卡保留。

现有存储同时包含官网或作者发布的原件、只下载了一部分的数据集、压缩包的展开副本、同源恢复文件和本项目的二次加工结果。它们可能有相似的目录名，却不能按目录直接相加。若跳过这一层，后续的记录数可能没有可靠分母，损坏文件可能被当作缺失数据，项目加工品也可能被误记为新的公开来源。因此，第 01 层先固定**来源、发布版本、实际交付范围和证据**，再把可用范围交给后续层。

这一层的 READY 仅说明某个明确范围的原件可作为下一层输入；它不表示上游全库下载完毕，也不表示原生记录、科学关系或训练准入已通过。[raw 总登记](../raw-20261115/raw.md)和[数据集专页](../raw-20261115/datasets/README.md)是原件范围与路径的正本。状态统计的分母按这些登记的实际交付文件分别计算；跨来源的 71 条索引不是文件完成率分母。

## 历史来源验收结论

状态时间：2026-10-25 UTC。依据[raw 登记](../raw-20261115/raw.md)、来源专页、[71 项状态 CSV](20261025-source-status.csv)和逐源回执复核。早期盘点未重读全部原包；后续对 PubMed、PubChem 2D、PPIRef、STITCH 和 PCQM4Mv2 做了明确范围的新增全字节审计，并将 AlphaFold 当前 GCS 分片与历史 EBI 交付分母独立拆开。[初始状态回执](/nas/nas8/users/wzc/audits/d1-layer1-status-20261025/status-receipt.json)与[v30 更正回执](/nas/nas8/users/wzc/audits/d1-stage4-existing-scope-20261025/layer1-layer2-layer3-v30-afdb-wwpdb-correction.json)保留输入、状态变更和哈希；[v32 PubChem CID 回执](/nas/nas8/users/wzc/audits/d1-stage4-existing-scope-20261025/layer1-layer2-layer3-v32-pubchem-cid-correction.json)闭合六件冻结原包的本地字节核验；本次没有重新审查训练许可。初始 15 个 HOLD 的逐项缺口另有[独立审计](/nas/nas8/users/wzc/audits/d1-layer1-hold-closure-20261025/initial-hold-audit.json)，当前以本页 71 项状态表为准。

67 个 A/B 公开来源条目中，**63 个在整个当前登记交付范围 READY**（16 个有独立发布方版本证据、47 个仅有本地完整性证据），2 个只在明列的发布文件子范围 READY，2 个 HOLD；另 4 个 C/V 项目派生或同源视图不独立计源。来源条目数不是文件完成率。下方有全部 71 项状态和解除条件。

## 来源类别

先区分来源身份，再判断交付范围与状态。A/B 是本项目需验的公开原件；C/V 保留血缘但不增加公开来源分母。2026-10-24 的[逐项分类 CSV](20261024-source-classification.csv)含 A 46、B 21、C 2、V 2 项；原说明已[归档](20261024-source-classification.md)。

| 类别 | 定义 | 注意 |
|---|---|---|
| A 发布方数据库/档案原件 | 数据库维护者或官方档案站直接交付的发布文件/API原始响应。 | “原件”指该数据库发布版本的交付，不声称是未经整理的实验原始读数。 |
| B 第三方公开加工品 | 外部作者或项目公开发布的选取、聚类、基准、建模、压缩或任务表，包括作者在Zenodo/Dataverse发布的原文件。 | 对我们仍是公开来源原件，但已经经过上游加工。 |
| C 本项目二次处理 | 我们的 G1 索引/Parquet、G2 候选关系、项目预测、去重筛选、缓存及本版 SFT 视图。 | 必须回指 A/B 原件和处理规则；不能算官网原件。 |
| V 同源物理视图 | 压缩/解包、恢复副本、硬链接聚合、有界诊断探针。 | 与来源逐项对账，不重复计源。 |

## 判断单位和 READY 含义

第 01 层回答：来源发布版本和**实际登记的交付范围**是什么，原件在哪里，冻结范围内的文件和字节是否有可复核的 G0 证据。分母以 raw 总登记及来源专页的交付范围为准；71 条是跨来源/视图的**状态索引**，其中有同源视图和项目加工品，不是原件文件分母。文件数、字节数及原生记录数必须分别计算，不能用 50/71 当作数据完成率。

`READY_PUBLISHER` 表示整个本次登记交付范围已有本地完整性及同版本发布方校验值或官网重取证据。`READY_LOCAL` 表示已登记范围的本地字节/接收回执足以固定 G1 输入，但发布方逐字节身份尚未独立证明。`READY_SCOPED_PUBLISHER` 只对明列的发布文件子范围成立，整项目录仍有未归属文件。所有 READY 都只覆盖已交付的冻结范围；例如 AlphaFold 已下载的一部分可以作为本地输入，不能称 AFDB 全库已完成。READY 仅是 **G1 可读取的原件门槛**，不意味着 G1 解析、科学拓扑、训练样本或许可准入已通过。

`HOLD` 的意思是**当前登记范围还不能通过第 01 层验收**，不是断言整份数据都坏了。它可能是发布版本没绑到本地文件、原包和展开文件没有对账、历史登记分母冲突、部分文件损坏，或正本路径未登记。每项都在下面给出具体原因和解除条件；完好子范围可以单独冻结验收，不能悄悄删掉失败项后把整项改成 READY。

| 状态 | 条目数 | 含义与下一动作 |
|---|---:|---|
| `READY_PUBLISHER` | 16 | 登记交付范围的发布身份有独立证据；保留发布方校验/重取回执。 |
| `READY_LOCAL` | 47 | 登记交付范围已有本地 G0 证据；补同版本官网哈希、元数据或独立重取后才可升级。 |
| `READY_SCOPED_PUBLISHER` | 2 | 官网证据只覆盖明确子范围；补齐其余登记文件的归属和证据。 |
| `HOLD_VERSION_BINDING` | 0 | USPTO 的固定发布 revision 与六件交付文件已对账。 |
| `HOLD_ORIGINAL_ARCHIVE` | 0 | PCQM4Mv2 与 PPIRef 的发布原包已定位并核验；PPIRef 展开视图映射仍单列第 02 层 HOLD。 |
| `HOLD_PUBLISHER_IDENTITY` | 1 | 本地原包和解包关系已闭合，但缺发布方内容哈希以证明原包字节身份。 |
| `HOLD_RELEASE_RECONCILIATION` | 0 | AlphaFold 旧 48 包已确认为另一套 EBI v4 交付；当前 1,520 件 GCS 原件仅按本地完整性放行。 |
| `HOLD_DELIVERY_OR_DAMAGE` | 1 | 登记交付未齐或原件内部损坏；失败对象留在分母。 |
| `HOLD_REGISTERED_PATH` | 0 | SPICE 已将官网校验通过的恢复原件正式登记为当前原件路径；旧 owner 路径缺失保留为历史事实。 |
| `NOT_INDEPENDENT_SOURCE` | 4 | C 类项目派生或 V 类同源视图；核血缘/等价，不另计公开来源。 |

因此 67 个 A/B 公开来源条目中，**63 个在整个当前登记交付范围达到第 01 层 READY，2 个只在官网核验子范围 READY，2 个 HOLD**。63 个之中有 47 个仅有本地证据，不能称为已核实的官网原件。此口径是来源项状态盘点，逐文件完成率仍须各来源自己的 manifest 和回执。

## 已有发布方证据的范围

整个登记交付范围 `READY_PUBLISHER`：MolTextNet、PubChemQC JCIM2017 B3LYP、jglaser/binding_affinity、Open-AlphaSeq、ENA DeepSTARR PRJNA762359 human、AqSolDB official、ChEMBL 37、SPICE 2.0.1、FineWeb-Edu sample-10BT、FineFineWeb、PubChem 月度 SDF、Change-seq PRJNA625995、USPTO RXN Interleaved、PubMed、PCQM4Mv2、PPIRef。FineWeb-Edu 仅覆盖 14 件已登记样本文件，FineFineWeb 仅覆盖四域 5,220 件已登记文件，PubChem 月度仅覆盖 2026-09-01 的 242 件 SDF；Change-seq 仅覆盖已登记的 996 件 ENA FASTQ 与 1 件 GEO tar；PCQM4Mv2 仅含 train SDF；PPIRef 仅含三件结构 ZIP。FineFineWeb 的固定版本 LFS 元数据经 HF 镜像 API 获取，直连 Hugging Face API 在本机 TLS 失败；元数据快照、冻结下载清单、既有全源独立字节审计和本次四域整文件复核均在[证据回执](/nas/nas7/AI4AI/experiments/data/20261023_finefineweb_native_g1/publisher-binding-v1/receipt.json)中。USPTO 固定发布 revision 的四件 Arrow LFS SHA-256 与两件元数据 Git blob 均由[镜像固定版本快照和冻结下载清单](/nas/nas8/users/wzc/audits/d1-uspto-l1-20261025/receipt.json)核对；其官网 API 直连同样遇到 TLS EOF。SPICE 仅覆盖[当前登记的一份恢复原件](/nas/nas8/users/wzc/audits/d1-layer1-hold-closure-20261025/spice-path-remap.json)；旧 owner 路径缺失保留为历史事实。jglaser 和 Open-AlphaSeq 对应新固定 commit，不推断与历史 D0 输入相同。ENA 的 4/4 官方 MD5 匹配见[发布方矩阵](/nas/nas8/users/wzc/audits/publisher-matrix-a-20261024.json)，逐文件直接回执仍需在来源卡显式挂接。

两个限定范围：Ensembl 116 human GRCh38 的官网 BSD 校验只覆盖 4 个核心 FASTA/GTF，不能扩展到已登记的全部 14 文件；DeepSTARR Zenodo 的 8/8 官方发布文件 MD5/大小匹配，但落地目录还有 4 个辅助文件，须明确分类或从发布原件分母排除。SPICE 2.0.1 的完整恢复原件已完成当前路径重映射，不再计入 HOLD。[十项初次范围审计](/nas/nas8/users/wzc/audits/d1-layer1-status-20261025/strict-ready-audit.json)保留原时点文件口径和证据。

## HOLD 项及解除条件

| 问题 | 条目 | 解除条件 |
|---|---|---|
| 版本绑定（已闭合） | USPTO RXN Interleaved | 固定发布 revision 与六件当前交付文件的大小、LFS SHA-256/Git blob 身份已对账；反应角色仍在第 04 层边界内。 |
| 原包映射（第 01 层已闭合） | PCQM4Mv2、PPIRef | 两项发布原包均已定位并核官网 MD5；PCQM4Mv2 唯一 train SDF 成员的第 02 层映射也已通过，PPIRef 2,359,337 个成员的第 02 层全量内容映射也已通过。 |
| 发布方字节身份 | CrossDocked2020 v1.3 | 本地两件原包及其 52,126,979 + 42 个展开成员已全量对账；官方 `.types` 全包 3,732,736,912 B 和坐标包前 20,904,411,136 B 官方分块已逐字节匹配。坐标包剩余 33,131,034,506 B 仍需同版本官方重取或发布方哈希，才可解除整项 HOLD。[原 32 MiB 分块与吞吐回执](/nas/nas8/users/wzc/audits/d1-crossdocked-publisher-proof-20261025/route-benchmark-disposition.json)之外，[12 路独立试验](/nas/nas8/users/wzc/audits/d1-crossdocked-publisher-proof-20261025/route-independent-disposition.json)另证实 46,137,344 B 字节相同，但 1/12 超时、有效仅 0.612 MB/s；新增字节尚未并入原分块账本，整项继续 HOLD。 |
| API 捕获边界 | bioRxiv official API abstracts partial | 155/155 计划月窗本地快照已核；后续新增页须另立回执，发布方不可变全集与跨源身份仍未证明。 |
| 版本/历史分母冲突 | AlphaFold 原始归档分片 | 旧 48 包/122.78 GB 属 EBI v4 另一交付；当前 GCS 1,520 tar/74.24 GB 是独立已登记冻结范围，已本地 READY。PubMed 的 41,095,689 个不同文章 PMID 减去最后状态为删除的 6,864 个，等于旧登记 41,088,825；STITCH 36.02 GB 是四件原包压缩字节，287.86 GB 是四张展开表；PubChem 2D 的 354/359 是旧解析进度，359 件原包本地 SHA 已核。后三项第 01 层已解除 HOLD。 |
| 交付或损坏 | Expression Atlas human | 重取或隔离 4 个内部截断 H5AD，再定义完好子范围。 |
| 登记路径（已闭合） | SPICE 2.0.1 | 恢复原件已正式登记为当前路径，并再次全读匹配 Zenodo 2.0.1 MD5；旧 owner 路径缺失仍有记录。 |

剩余 2 个第 01 层 HOLD 是 CrossDocked 的发布方字节身份和 Expression Atlas 四件 H5AD 的内部截断问题。PubChem CID 五张当前表加一张保留表已逐文件核验，但不构成共同发布快照。两个 HOLD 来源的第 04 层已安装子范围可以单列可查询，不解除第 01 层缺口。逐源分母与原始缺口见[初始 15 项审计](/nas/nas8/users/wzc/audits/d1-layer1-hold-closure-20261025/initial-hold-audit.json)，当前结论以本页状态表和[四层 HOLD 清单](/nas/nas8/users/wzc/audits/d1-stage4-existing-scope-20261025/four-layer-hold-reasons.csv)为准。

`NOT_INDEPENDENT_SOURCE` 四项是 AlphaFold 恢复原包、两个 caiqingran 项目预测/结构视图、bioRxiv Europe PMC benchmark API probe partial。它们分别回指父来源或项目处理规则；不能因副本可读而增加公开来源完成数。

## 与其他层的交接

第 02 层继续检查副本位置、压缩包到解包文件的对应；第 03 层检查全量原生记录；第 04 层检查科学实体和关联。第 01 层的 `READY_LOCAL` 和限定范围 READY 都可作为**带身份风险和明确范围标签**的后续工作输入，不能被后续报告简写为“全部官网数据已验证”或“D1 可训练”。每次改变登记范围、修复 HOLD 或升级发布身份时，更新[逐项状态 CSV](20261025-source-status.csv)并留下新日期回执，不覆盖本次快照。

## 2026-10-24 路径与回执索引

下表收录当时的非蛋白逐文件路径账本及原包/展开视图回执，供从当前状态追溯实际文件。**表内路径数是 2026-10-24 的物理清单，不作为 2026-10-25 READY 计数或独立科学记录数。** 各来源正本范围和新证据仍以[raw 总表](../raw-20261115/raw.md)及来源专页为准；路径可读不能单独提升第 01 层状态。原路径页已[归档](20261024-nonprotein-source-path-index.md)。

| 范围 | 逐文件绝对路径正本 | 路径校验边界 |
|---|---|---|
| 已登记文本9来源 | [8,204行路径及当前stat账本](/data0/shared/wzc-text-identifier-bridge-20261024/path-audit-v3/absolute-source-paths.jsonl)、[差集摘要](/data0/shared/wzc-text-identifier-bridge-20261024/path-audit-v3/summary.json) | 九来源分别为14、5,220、17、196、1,616、700、6、431、4个交付文件，合计8,204；其中 MolTextNet 的4个含README/元数据/审计文件、USPTO的6个含2个元数据文件、Europe PMC的700个含响应和回执，不能把8,204全当内容分片。冻结视图可读性和大小无差集；内容/标识须看各来源独立审计。 |
| PubMed 同源压缩原包 | [1,616个 `.xml.gz` 绝对路径及展开XML回执配对](/data0/shared/wzc-text-identifier-bridge-20261024/path-audit-pubmed-gzip-v1/absolute-source-paths.jsonl)、[1,616包全量gzip CRC/解压SHA独立对账](/data0/shared/wzc-text-identifier-bridge-20261024/path-audit-pubmed-gzip-v1/full-audit/independent-finalizer.json) | NAS6交付压缩包70,859,131,199 B，与上述NAS5解包XML按相对文件名和已验收回执1:1对应；1,616/1,616包均读到gzip EOF并通过CRC，解压SHA/字节逐包等于已独立审计的展开XML来源回执，0拒绝。它是同一来源的另一物理表示，不新增队列行或文献记录分母。 |
| PMC CommonPile 同源压缩交付包 | [17个 `.jsonl.gz` 绝对路径、上游及展开SHA配对](/data0/shared/wzc-text-identifier-bridge-20261024/path-audit-pmc-gzip-v1/absolute-source-paths.jsonl)、[17包全量最终对账](/data0/shared/wzc-text-identifier-bridge-20261024/path-audit-pmc-gzip-v1/independent-finalizer.json) | NAS6官方仓库revision的45,310,660,997 B压缩包，与NAS5展开17个JSONL（165,123,099,723 B）一一对应；上游压缩SHA、gzip CRC/EOF、解压SHA/字节17/17全量通过，0拒绝。不新增论文来源或记录分母。 |
| NAS4核酸16来源 | [19,508行科学来源绝对路径](/data0/shared/wzc-nucleic-source-validation-20261024/attempt01/paths.jsonl)、[来源摘要](/data0/shared/wzc-nucleic-source-validation-20261024/attempt01/summary.json) | 全部当前可读、大小/mtime与既有全内容G0冻结清单一致；另1条README不是科学来源。聚合视图有hardlink。 |
| 旧化学与相互作用15个来源/视图 | [90,586行统一绝对路径账本](/data0/shared/wzc-chem-bridge-20261024/legacy-chemical-15-absolute-paths.jsonl)、[逐视图摘要与已知边界](/data0/shared/wzc-chem-bridge-20261024/legacy-chemical-15-absolute-paths-summary.json) | 账本内路径当前缺失0；以原冻结manifest和stat汇编，未为填表重复重哈TB原件。 |
| PubChemQC JCIM2017 接收原包补证 | [NAS6单一tar.xz绝对路径与完整SHA回执](/data0/shared/wzc-pubchemqc-archive-audit-20261024/g0-receipt.json)、[1,432个原包成员→NAS5逐文件对账](/data0/shared/wzc-pubchemqc-archive-audit-20261024/member-full-a2/summary.json) | 原包24,986,729,272 B，当前完整SHA与历史传输SHA及[项目官方发布SHA](https://nakatamaho.riken.jp/pubchemqc.riken.jp/b3lyp_2017.html)一致；NAS5解包视图1,432/1,432文件和75,116,671,922字节逐块一致，XZ读至EOF。PostgreSQL表记录级解析仍待验收。 |
| W1原11个非蛋白来源ID | [5,101行W1总清单，按原11组筛出2,156行](/data0/shared/wzc-nonprotein-audit-20261024/w1/absolute-source-paths.jsonl)、[逐源状态](/data0/shared/wzc-nonprotein-audit-20261024/w1/summary.json)、[现存文件独立哈希](/data0/shared/wzc-nonprotein-audit-20261024/w1/content-audit-a1/summary.json) | 总清单链接包含所有W1组；原11组owner目录有2,155个现存原件全内容校验PASS；SPICE单个HDF5已在独立恢复目录取得完整原件并与Zenodo MD5匹配，G1全量原生读取/独立审计通过但122组review，owner落点仍未落成。详见[来源卡片](../raw-20261115/datasets/w1-nonprotein.md)。 |
| W1新增 GO 本体、BioGRID、IntAct、Reactome 4视图 | [10行精确绝对路径及下载回执](/data0/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/included-absolute-paths.jsonl)、[分组路径/字节/哈希摘要](/data0/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/summary.json) | GO只取3个本体表示，不含3个GOA蛋白注释；Reactome 3包为同一97版的GraphDB、BioPAX、SBML表示；BioGRID 1包、IntAct 3包是相互作用观测视图。10/10路径可读，独立SHA及ZIP/TGZ CRC/EOF已通过，回执见[G0终审](/data0/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/g0-independent/finalizer.json)；本行为 2026-10-24 G0 获取快照；后续 GO OWL、BioGRID、IntAct、Reactome 限定 G1 的当前状态以第 03 层表为准；多表示和 IntAct 聚类视图不可加总成新科学记录。 |
| bioRxiv官方API旧部分采集 | [308页绝对路径](/data0/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/biorxiv-abstracts/absolute-source-paths.jsonl)、[SHA/状态回执](/data0/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/biorxiv-abstracts/summary.json) | 307页通过旧采集状态验证；第308页重复DOI/version被隔离。该历史采集已暂停，不能算完整bioRxiv。 |
| PMC OA XML/TXT旧部分采集 | [153,468个已落地对象绝对路径](/data0/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/pmc-oa/absolute-source-paths.jsonl)、[SHA/队列状态](/data0/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/pmc-oa/summary.json) | 51,156个done版本对应对象已全量SHA复核；原旧队列仍有约926万pending版本，采集已暂停，不能算完整PMC OA。 |
| Europe PMC bioRxiv 有界 API 基准探针 | [23个文件的绝对路径与SHA](/data0/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/europepmc-biorxiv-benchmark-probe/absolute-source-paths.jsonl)、[逐响应回读](/data0/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/europepmc-biorxiv-benchmark-probe/summary.json) | 21个响应、2个控制文件；10,040条出现次数、10,030个不同ID+DOI配对均有正式Europe PMC精确键候选。旧summary明示仅有界性能探针，不能算独立完整文献来源或证明文本相同。 |

## 逐数据集状态表

以下逐行列出 71 条分类索引的全部对象，包含 READY、限定范围 READY、HOLD 和不独立计源的视图。表中的“缺口或边界”说明当前仍不能外推的部分；HOLD 项须按[上方解除条件](#hold-项及解除条件)修复后才能改状态。来源名称链接到逐项登记与证据。

<!-- source-status-table:start -->
| 来源 | 类别 | 第 01 层状态 | 实际范围 | 缺口或边界 |
|---|---|---|---|---|
| [FineWeb-Edu sample-10BT](../raw-20261115/datasets/fineweb-edu-sample-10bt.md) | B | READY · 发布方 | 仅已登记的 sample-10BT 14 文件，不代表 FineWeb 全库。 | 14/14 sample-10BT 文件与固定发布 revision 的 SHA-256 全量匹配；FineWeb 全库、质量、去重、划分及 SFT 准入未验。 |
| [FineFineWeb](../raw-20261115/datasets/finefineweb.md) | B | READY · 发布方 | 仅 Biology、Chemistry、Health、Medical 四域 5,220 件已登记 JSONL；2,383,968,495,019 B，不代表其他领域或全库。 | 5,220/5,220 发布 revision LFS SHA-256/大小与冻结清单及独立全源 G1 审计一致；Health/Medical 记录级重叠、质量、划分及 SFT 准入另验。 |
| [PMC / Common Pile](../raw-20261115/datasets/pmc-common-pile.md) | B | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 17包本地压缩SHA与冻结清单的upstream_sha一致，gzip/展开G1闭合；原始发布仓库metadata响应尚未保存，暂不将本地清单中的upstream_sha视作独立发布方哈希。 |
| [peS2o v3](../raw-20261115/datasets/pes2o-v3.md) | B | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 196 ZST本地全量SHA/EOF/G1已核，v3版本明确；补发布者逐文件哈希或固定版本独立重取。跨S2AG/S2ORC身份不可合并。 |
| [PubMed](../raw-20261115/datasets/pubmed.md) | A | READY · 发布方 | 当前 1,616 包 70,859,131,199 B 官方 MD5 匹配；历史 41,088,825 是最新事件后存活的 PMID 数。 | 1,616 件官方 MD5 全部匹配；旧/当前同范围 41,095,689 个 article PMID，排除最终删除的 6,864 个后为历史 41,088,825。未来 NLM 更新、内容质量和 SFT 准入另验。 |
| [bioRxiv / Europe PMC](../raw-20261115/datasets/biorxiv-europe-pmc.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 350页官方API响应+回执互证；动态分页无发布方不可变哈希，需固定查询/采集时间/响应头。 |
| [PubChem 描述文本](../raw-20261115/datasets/pubchem-description-text.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 431页是官方live API响应，本地SHA与接收回执一致；动态API无固定发布包/上游哈希，需保留采集时间与请求/响应头。 |
| [MolTextNet](../raw-20261115/datasets/moltextnet.md) | B | READY · 发布方 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | JSONL SHA与固定commit的LFS SHA一致，G1全量通过；描述事实质量与训练许可待核。 |
| [USPTO RXN Interleaved](../raw-20261115/datasets/uspto-rxn-interleaved.md) | B | READY · 发布方 | 仅固定发布版本的 4 Arrow + 2 元数据文件，合计 1,551,511,748 B；不包括原始专利 XML。 | 固定版本 4 个 LFS SHA-256、2 个 Git blob 身份及 6 件大小均匹配当前本地文件；发布 API 直连 TLS EOF，由镜像固定版本响应和冻结下载清单交叉核对。反应角色与专利事实仍需后续验。 |
| [UniRef50](../raw-20261115/datasets/uniref50.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [UniProt Swiss-Prot](../raw-20261115/datasets/uniprot-swiss-prot.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [UniProt TrEMBL](../raw-20261115/datasets/uniprot-trembl.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [wwPDB mmCIF](../raw-20261115/datasets/wwpdb-mmcif.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [AlphaFold Swiss-Prot CIF v4](../raw-20261115/datasets/alphafold-swiss-prot-cif-v4.md) | A | READY · 本地 | 仅已下载 542,378 CIF，非 AFDB 全库。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [AlphaFold 47 蛋白组](../raw-20261115/datasets/alphafold-47-proteomes.md) | 已退出 | 已撤销 · 补充清理中 | 用户已要求删除；当前 L1 目录已撤下，历史来源范围仅供审计，不计入可用数据集。 | [补充清理回执](/nas/nas8/users/wzc/audits/l1-alphafold-retirement-20261103/catalog-withdrawal.json)；物理目录正按精确数据集路径清理，FoldComp 未动。 |
| [Proteina 官方训练索引](../raw-20261115/datasets/proteina-training-index.md) | B | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | v1.0 ZIP本地SHA、5成员CRC/记录闭合；补发布方原包哈希或固定版重取。d_FS有484225 ID不在主索引，定义与结构对象范围待核。 |
| [AlphaFold 原始归档分片](../raw-20261115/datasets/alphafold-original-archives.md) | 已退出 | 已撤销 · 补充清理中 | 用户已要求删除；当前 L1 目录已撤下，历史来源范围仅供审计，不计入可用数据集。 | [补充清理回执](/nas/nas8/users/wzc/audits/l1-alphafold-retirement-20261103/catalog-withdrawal.json)；物理目录正按精确数据集路径清理，FoldComp 未动。 |
| [AlphaFold 恢复原包](../raw-20261115/datasets/alphafold-restored-archives.md) | V | 不独立计源 | 同一 AFDB 来源的恢复视图，105,816 现存对象与历史计划 178,933 项仍需对账；不另计源。 | not an independent public source |
| [FoldComp AFDB-v4 D21M](../raw-20261115/datasets/foldcomp-afdb-v4-d21m.md) | B | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 已安装 340 个 Parquet/17,016,219 个 FCMP 载荷完成 G1、原生解码与源内 index/lookup 联查；发布方约 1.101 TB 数据库主体未全量验字节，完整来源清单及跨源 accession 身份另验。 |
| [AFDB50 作者 v3 聚类映射](../raw-20261115/datasets/afdb50-v3-cluster-mapping.md) | B | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 三gzip本地SHA与历史下载回执一致且G1全表EOF通过；发布方没有可核哈希。可从固定官网同名文件独立重取或比较Range，随后核v3键与本地v4结构。 |
| [PubChem 全量 2D SDF](../raw-20261115/datasets/pubchem-2d-sdf.md) | A | READY · 本地 | 2026-09-11 已下载 359 件 gzip 原件 116,564,471,565 B；NAS5 359 件 SDF 955,007,325,198 B 已完成第 02 层原件映射。 | 359 件原包本地 SHA-256 与下载回执一致；官网 CURRENT-Full 后续更新且当日 MD5 未留存，发布方字节身份及原子版本未证。展开 SDF 内容映射见第 02 层独立验收。 |
| [PubChem 3D 单构象](../raw-20261115/datasets/pubchem-3d.md) | A | READY · 本地 | 仅已交付 7,127 包及其安装视图，不代表 PubChem 官方 3D 全库。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [PubChem 月度 SDF](../raw-20261115/datasets/pubchem-monthly-sdf.md) | A | READY · 发布方 | 2026-09-01 月度 SDF 242 个已登记文件；压缩包 191,948,446 B，展开文件 1,426,639,536 B；不代表 PubChem 全库。 | 242/242 官方 .sdf.gz MD5 与本地 SDF 确定性重压缩完全匹配；119 条 G1 解析异常单列，跨月及全量 CID 身份另验。 |
| [PubChem CID 辅助表](../raw-20261115/datasets/pubchem-cid.md) | A | READY · 本地 | 已登记五件 2026 current gzip 加一件保留 2025 CID-PMID gzip，合计 6,854,006,170 B；不是共同发布快照。 | 六件原件当前 SHA/MD5 与本地交付及采集时保存的 MD5 一致；未独立同版官网重取。Synonym 只覆盖过滤捕获，CID-PMID 第三字段和跨快照 CID 身份另验。 |
| [PCQM4Mv2](../raw-20261115/datasets/pcqm4mv2.md) | B | READY · 发布方 | 仅 OGB 官方 3D train tar.gz 原包 1,559,712,928 B；唯一 SDF 成员 9,746,078,962 B、3,378,606 条。 | 当前原包 MD5 与 OGB 官网一致，唯一成员与当前 NAS5 SDF 全字节一致；验证/测试坐标、目标属性及 SFT 准入不在本次范围。 |
| [PubChemQC JCIM2017 B3LYP](../raw-20261115/datasets/pubchemqc-jcim2017-b3lyp.md) | B | READY · 发布方 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 原tar.xz全文件SHA与项目发布值一致、1432成员与解包视图一致；PostgreSQL表记录级G1及科学语义未全量验收。 |
| [ZINC20 2D](../raw-20261115/datasets/zinc20-2d.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [ZINC20 3D](../raw-20261115/datasets/zinc20-3d.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [BindingDB](../raw-20261115/datasets/bindingdb.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [STITCH](../raw-20261115/datasets/stitch.md) | A | READY · 本地 | STITCH v5 四件 gzip 原包共 36,017,049,909 B；四件展开 TSV 共 287,864,706,853 B。 | 四件已交付原包和展开表全量一致；官网未提供独立内容校验值，发布方字节身份仍仅有记录的 URL/HTTP 元数据与本地哈希。科学关联语义另验。 |
| [jglaser/binding_affinity](../raw-20261115/datasets/jglaser-binding-affinity.md) | B | READY · 发布方 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 新固定commit Parquet SHA与LFS摘要一致、G1行读完；历史D0副本同一性、蛋白靶标/结合测量及分割待验。 |
| [Open-AlphaSeq](../raw-20261115/datasets/open-alphaseq.md) | B | READY · 发布方 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 9个固定commit Parquet SHA与LFS摘要一致、G1行读完；历史D0副本同一性及蛋白身份/实验语义待验。 |
| [CrossDocked2020 v1.3](../raw-20261115/datasets/crossdocked2020-v1-3.md) | B | HOLD · PUBLISHER_IDENTITY | 本地两件 v1.3 压缩包与 52,126,979+42 个展开成员已对账；发布方字节校验和缺失。 | 本地传输回执、双读 SHA、解包映射闭合；发布方未提供可比对内容哈希，坐标包完整副本来自外部上传，发布方字节身份仍 HOLD。 |
| [BioLiP3](../raw-20261115/datasets/biolip3.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 本地包、注释和部分内容G1有审计；需BioLiP发布端独立清单/哈希或重取比对。 |
| [PPIRef](../raw-20261115/datasets/ppiref.md) | B | READY · 发布方 | 仅 Zenodo 14845086 的 6A/10A/PDB-REDO 三件结构 ZIP，共 29,481,780,048 B；2,359,337 个展开 regular member 为工作视图。 | 三件 ZIP 当前全文件 MD5/SHA 与官网固定记录大小/MD5、历史交付回执吻合；原包成员→NAS5 工作文件内容全量映射仍属第 02 层 HOLD。 |
| [Ensembl 116 human GRCh38](../../experiments/records/20261024-nucleic-source-validation.md) | A | READY · 限定范围 | 官方 BSD 校验仅覆盖 4 个核心 FASTA/GTF；其余已登记文件不得沿用发布方通过状态。 | 四个核心FASTA/GTF的数据文件均按官网下载的release-116 CHECKSUMS执行BSD sum -r比对通过；四份CHECKSUMS文本与官网逐字节一致。其余README/元数据sidecar仅本地SHA，不作为科学记录；语义及跨源关系另审。 |
| [Rfam 15.1](../../experiments/records/20261024-nucleic-source-validation.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | NAS4冻结全文件本地SHA及当前路径复核通过；本轮证据没有逐文件发布方哈希或官方同版本重取比对。不能把冻结SHA称为发布方哈希。 |
| [JASPAR 2026 CORE](../../experiments/records/20261024-nucleic-source-validation.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | NAS4冻结全文件本地SHA及当前路径复核通过；本轮证据没有逐文件发布方哈希或官方同版本重取比对。不能把冻结SHA称为发布方哈希。 |
| [RNAcentral 27.0 active](../../experiments/records/20261024-nucleic-source-validation.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | NAS4冻结全文件本地SHA及当前路径复核通过；本轮证据没有逐文件发布方哈希或官方同版本重取比对。不能把冻结SHA称为发布方哈希。 |
| [SILVA 138.1](../../experiments/records/20261024-nucleic-source-validation.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | NAS4冻结全文件本地SHA及当前路径复核通过；本轮证据没有逐文件发布方哈希或官方同版本重取比对。不能把冻结SHA称为发布方哈希。 |
| [ENCODE SCREEN V4 GRCh38](../../experiments/records/20261024-nucleic-source-validation.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | NAS4冻结全文件本地SHA及当前路径复核通过；本轮证据没有逐文件发布方哈希或官方同版本重取比对。不能把冻结SHA称为发布方哈希。 |
| [FANTOM5 human hg19](../../experiments/records/20261024-nucleic-source-validation.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | NAS4冻结全文件本地SHA及当前路径复核通过；本轮证据没有逐文件发布方哈希或官方同版本重取比对。不能把冻结SHA称为发布方哈希。 |
| [EPDnew human release 006](../../experiments/records/20261024-nucleic-source-validation.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | NAS4冻结全文件本地SHA及当前路径复核通过；本轮证据没有逐文件发布方哈希或官方同版本重取比对。不能把冻结SHA称为发布方哈希。 |
| [DeepSTARR Zenodo 5502060](../../experiments/records/20261024-nucleic-source-validation.md) | B | READY · 限定范围 | 8/8 Zenodo 发布文件 MD5/大小匹配；落地目录另有 4 个辅助文件，须标明其来源或从发布原件分母显式排除。 | Zenodo发布清单8/8文件MD5/大小匹配、FASTA/activity G1配对484052行；12个落地文件中其余4个需区别来源辅助文件与发布清单；活性语义待验。 |
| [Azimuth git 84eb013](../../experiments/records/20261024-nucleic-source-validation.md) | B | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 69文件固定git commit、本地G0及Excel/CSV G1可读；补git对象校验/官方同commit重取逐文件比对。959小鼠行待同物种桥，guide靶向语义未证实。 |
| [Change-seq PRJNA625995](../../experiments/records/20261024-nucleic-source-validation.md) | A | READY · 发布方 | 仅当前登记的 996 件 ENA FASTQ 与 1 件 GEO GSE149295 tar，合计 742,887,111,132 B；490 paired runs 为 G1 子范围。 | 996/996 ENA 官方 MD5 的历史全文件核验与 1/1 GEO 官方同 URL 当前 6,241,996,800 B 全字节重取均通过；脱靶位点语义及其他未登记交付另验。 |
| [ENA DeepSTARR PRJNA762359 human](../../experiments/records/20261024-nucleic-source-validation.md) | A | READY · 发布方 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 4/4 ENA FASTQ 上游MD5与全文件本地MD5匹配；发布快照和G1读段已核。 |
| [Expression Atlas human](../../experiments/records/20261024-nucleic-source-validation.md) | A | HOLD · DELIVERY_OR_DAMAGE | 18,354 文件 G0 本地清单闭合，但 4 个 H5AD 内部截断；完好子范围可另验，整体不 READY。 | 4个H5AD HDF5内部EOF超过当前本地及官方同URL物理长度，G1隔离；官方无这4文件的哈希，需修复版。 |
| [RNAGenesis UTR GSM3130435](../../experiments/records/20261024-nucleic-source-validation.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | NAS4冻结全文件本地SHA及当前路径复核通过；本轮证据没有逐文件发布方哈希或官方同版本重取比对。不能把冻结SHA称为发布方哈希。 |
| [RNAGenesis UTR GSM3130443](../../experiments/records/20261024-nucleic-source-validation.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | NAS4冻结全文件本地SHA及当前路径复核通过；本轮证据没有逐文件发布方哈希或官方同版本重取比对。不能把冻结SHA称为发布方哈希。 |
| [RNAGenesis UTR GSM4084997](../../experiments/records/20261024-nucleic-source-validation.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | NAS4冻结全文件本地SHA及当前路径复核通过；本轮证据没有逐文件发布方哈希或官方同版本重取比对。不能把冻结SHA称为发布方哈希。 |
| [caiqingran lig_labels project predictions](../../experiments/records/20261023-all-source-g0-g1.md) | C | 不独立计源 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | not an independent public source |
| [caiqingran complex project structures](../../experiments/records/20261023-all-source-g0-g1.md) | C | 不独立计源 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | not an independent public source |
| [ChEBI 2026-10](../raw-20261115/datasets/w1-nonprotein.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 版本/官方发布对象及本地下载回执可定位；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [COCONUT 2026-10](../raw-20261115/datasets/w1-nonprotein.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 版本/官方发布对象及本地下载回执可定位；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [SPICE 2.0.1](../raw-20261115/datasets/w1-nonprotein.md) | B | READY · 发布方 | 当前登记原件为恢复路径中的唯一 SPICE-2.0.1.hdf5，1/1、37,479,271,148 B；旧 owner 预定路径仍缺失，不代表其他版本。 | 当前登记原件与 Zenodo 2.0.1 同名文件 MD5/大小一致；113,986 组 G1 中 122 组 review，科学质量与训练准入另验。 |
| [MassBank 2026.03](../raw-20261115/datasets/w1-nonprotein.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 版本/官方发布对象及本地下载回执可定位；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [GNPS libraries](../raw-20261115/datasets/w1-nonprotein.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 版本/官方发布对象及本地下载回执可定位；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [AqSolDB official](../raw-20261115/datasets/w1-nonprotein.md) | B | READY · 发布方 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | Harvard Dataverse V1官方原始格式独立重取与本地CSV逐字节相同，9982行G1通过；测量单位/条件及化学同一性待验。 |
| [MoleculeNet DeepChem](../raw-20261115/datasets/w1-nonprotein.md) | B | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | deepchem-2020-07标签和15 CSV本地接收回执SHA/G1闭合；补发布仓库对应commit及逐文件原件比对。54结构键review，任务标签和单位待验。 |
| [ChEMBL 37](../raw-20261115/datasets/w1-nonprotein.md) | A | READY · 发布方 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 官方checksums.txt于2026-10-24读取，chembl_37_sqlite.tar.gz SHA256=33c203740555f96067710cdfc1c3c55d890660e5908ec5cbf5817492c290d281，与本地独立全文件审计值完全相同；发布原件G0通过。G1科学/许可另审。 |
| [PubChem BioAssay CSV](../raw-20261115/datasets/w1-nonprotein.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 版本/官方发布对象及本地下载回执可定位；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [ORD](../raw-20261115/datasets/w1-nonprotein.md) | B | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | ord-data-46980f8c版本标识、105文件本地接收回执哈希闭合、93 Parquet源G1通过；补官方git commit/object或独立重取逐文件比对，余12文件类型及反应语义待核。 |
| [Rhea 142](../raw-20261115/datasets/w1-nonprotein.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 版本/官方发布对象及本地下载回执可定位；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [GO ontology](../../experiments/records/20261024-go-reactome-graph-plan.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 版本/官方发布对象及本地下载回执可定位；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 G0为本地回执与独立全内容哈希/压缩EOF核验，不能升格为发布身份匹配。 |
| [BioGRID MITAB](../../experiments/records/20261024-w1-remaining-source-discovery.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 版本/官方发布对象及本地下载回执可定位；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 G0为本地回执与独立全内容哈希/压缩EOF核验，不能升格为发布身份匹配。 |
| [IntAct MITAB](../../experiments/records/20261024-w1-remaining-source-discovery.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 版本/官方发布对象及本地下载回执可定位；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 G0为本地回执与独立全内容哈希/压缩EOF核验，不能升格为发布身份匹配。 |
| [Reactome pathways](../../experiments/records/20261024-w1-remaining-source-discovery.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 版本/官方发布对象及本地下载回执可定位；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 G0为本地回执与独立全内容哈希/压缩EOF核验，不能升格为发布身份匹配。 |
| [bioRxiv official API abstracts partial](../raw-20261115/datasets/biorxiv-abstracts-api-partial.md) | A | READY · 本地 | 155/155 个登记 API 月窗；16,095 原始 JSON 页/1,081,549,562 B，仅本次混合时间捕获快照。 | 本地逐页 SHA 与分页闭合；无发布方不可变包哈希，跨源身份/全文另验。 |
| [PMC OA XML TXT partial](../raw-20261115/datasets/pmc-oa-xml-txt-partial.md) | A | READY · 本地 | 仅已落地 51,156 个 done 版本/153,468 文件；pending 不计原件分母。 | 仅51156个done版本/153468文件本地SHA匹配队列；上游inventory 9317770版本绝大多数未下载，需发布源比对。 |
| [bioRxiv Europe PMC benchmark API probe partial](../raw-20261115/datasets/biorxiv-europepmc-benchmark-probe.md) | V | 不独立计源 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | not an independent public source |
<!-- source-status-table:end -->

## 维护与历史

本 README 是第 01 层**唯一当前结论**。每项详细原件范围由[raw 来源专页](../raw-20261115/datasets/README.md)维护；两份 CSV 保留机器可筛选的分类和状态行。更新证据时，先修正来源登记与回执，再更新本页状态、逐项表和日期回执。旧三份 Markdown 的时点原文存于[历史归档](README.md)，不与当前结论并列维护。第 02 层的独立验收见[本地副本状态](../d1-stage-status-20261025/02-local-copies/README.md#逐数据集状态表)。
