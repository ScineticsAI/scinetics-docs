# D1 第 01 层来源与原件状态

本页给 D1 六层管线的第 01 层一个统一验收入口：指出哪些**已登记的实际交付范围**可以交给后续处理，哪些仍有来源、原包或文件完整性缺口。项目中同时存在公开原件、部分下载、副本和二次加工数据；先区分它们并固定证据，才能让后续解析和科学关联有可信的来源与分母。[第 01 层说明与阅读顺序](../../../data_lake/01-source-records/README.md)解释整体目的；本页记录当前判定。

状态时间：2026-10-25 UTC。逐项状态见[71 条分类索引 CSV](20261025-source-status.csv)，机器核对见[状态生成回执](/nas/nas8/users/wzc/audits/d1-layer1-status-20261025/status-receipt.json)。本页依据 2026-10-24 分类快照、[raw 总登记](../raw-20261115/raw.md)及来源专页和已有回执复核；**本轮没有重新逐字节扫描全部原包，也没有重新审查训练许可**。2026-10-24 的[分类快照](20261024-source-classification.md)保留为历史证据，其 G1 队列文字不作为本页第 01 层判定。

## 判断单位和 READY 含义

第 01 层回答：来源发布版本和**实际登记的交付范围**是什么，原件在哪里，冻结范围内的文件和字节是否有可复核的 G0 证据。分母以 raw 总登记及来源专页的交付范围为准；71 条是跨来源/视图的**状态索引**，其中有同源视图和项目加工品，不是原件文件分母。文件数、字节数及原生记录数必须分别计算，不能用 49/71 当作数据完成率。

`READY_PUBLISHER` 表示整个本次登记交付范围已有本地完整性及同版本发布方校验值或官网重取证据。`READY_LOCAL` 表示已登记范围的本地字节/接收回执足以固定 G1 输入，但发布方逐字节身份尚未独立证明。`READY_SCOPED_PUBLISHER` 只对明列的发布文件子范围成立，整项目录仍有未归属文件。所有 READY 都只覆盖已交付的冻结范围；例如 AlphaFold 已下载的一部分可以作为本地输入，不能称 AFDB 全库已完成。READY 仅是 **G1 可读取的原件门槛**，不意味着 G1 解析、科学拓扑、训练样本或许可准入已通过。

`HOLD` 的意思是**当前登记范围还不能通过第 01 层验收**，不是断言整份数据都坏了。它可能是发布版本没绑到本地文件、原包和展开文件没有对账、历史登记分母冲突、部分文件损坏，或正本路径未登记。每项都在下面给出具体原因和解除条件；完好子范围可以单独冻结验收，不能悄悄删掉失败项后把整项改成 READY。

| 状态 | 条目数 | 含义与下一动作 |
|---|---:|---|
| `READY_PUBLISHER` | 7 | 登记交付范围的发布身份有独立证据；保留发布方校验/重取回执。 |
| `READY_LOCAL` | 42 | 登记交付范围已有本地 G0 证据；补同版本官网哈希、元数据或独立重取后才可升级。 |
| `READY_SCOPED_PUBLISHER` | 2 | 官网证据只覆盖明确子范围；补齐其余登记文件的归属和证据。 |
| `HOLD_VERSION_BINDING` | 3 | 本地文件可读，但发布 revision/版本与文件未固定绑定。 |
| `HOLD_ORIGINAL_ARCHIVE` | 3 | 展开/索引视图已核，发布压缩原包与解包关系仍未闭合。 |
| `HOLD_CAPTURE_RECEIPT` | 1 | 分页 API 部分采集的原始采集状态和末页待复核。 |
| `HOLD_RELEASE_RECONCILIATION` | 5 | 历史登记、现存版本、文件或字节口径冲突，须先解释分母。 |
| `HOLD_DELIVERY_OR_DAMAGE` | 3 | 登记交付未齐或原件内部损坏；失败对象留在分母。 |
| `HOLD_REGISTERED_PATH` | 1 | 官网校验通过的恢复原件存在，登记 owner 路径仍缺失；须正式重映射。 |
| `NOT_INDEPENDENT_SOURCE` | 4 | C 类项目派生或 V 类同源视图；核血缘/等价，不另计公开来源。 |

因此 67 个 A/B 公开来源条目中，**49 个在整个当前登记交付范围达到第 01 层 READY，2 个只在官网核验子范围 READY，16 个 HOLD**。49 个之中有 42 个仅有本地证据，不能称为已核实的官网原件。此口径是来源项状态盘点，逐文件完成率仍须各来源自己的 manifest 和回执。

## 已有发布方证据的范围

整个登记交付范围 `READY_PUBLISHER`：MolTextNet、PubChemQC JCIM2017 B3LYP、jglaser/binding_affinity、Open-AlphaSeq、ENA DeepSTARR PRJNA762359 human、AqSolDB official、ChEMBL 37。jglaser 和 Open-AlphaSeq 对应新固定 commit，不推断与历史 D0 输入相同。ENA 的 4/4 官方 MD5 匹配见[发布方矩阵](/nas/nas8/users/wzc/audits/publisher-matrix-a-20261024.json)，逐文件直接回执仍需在来源卡显式挂接。

两个限定范围：Ensembl 116 human GRCh38 的官网 BSD 校验只覆盖 4 个核心 FASTA/GTF，不能扩展到已登记的全部 14 文件；DeepSTARR Zenodo 的 8/8 官方发布文件 MD5/大小匹配，但落地目录还有 4 个辅助文件，须明确分类或从发布原件分母排除。SPICE 2.0.1 的完整恢复副本已经与 Zenodo MD5 匹配，登记 owner 路径仍是 0/1；先更新来源登记的正本路径并绑定恢复回执，再解除路径 HOLD。[十项逐一范围审计](/nas/nas8/users/wzc/audits/d1-layer1-status-20261025/strict-ready-audit.json)保留文件口径和证据。

## HOLD 项及解除条件

| 问题 | 条目 | 解除条件 |
|---|---|---|
| 版本绑定 | FineWeb-Edu sample-10BT、FineFineWeb、USPTO RXN Interleaved | 固定发布 revision/commit、逐文件对应关系和原始发布元数据；本地哈希继续保留。 |
| 原包映射 | PCQM4Mv2、CrossDocked2020 v1.3、PPIRef | 定位发布原包，核完整哈希/EOF、成员与当前展开视图映射；无法取得时明确重定义交付范围。 |
| API 采集 | bioRxiv official API abstracts partial | 固定 308 页的原始响应与抓取回执，解释第 308 页重复 DOI/version；只验已采页。 |
| 版本/历史分母冲突 | PubMed、AlphaFold 原始归档分片、PubChem 全量 2D SDF、PubChem 月度 SDF、STITCH | 对齐 raw 历史登记与当前版本、包/成员/字节及已交付范围；差额保留。PubMed 的 41,088,825 历史记录与 45,381,416 当前记录、STITCH 的 36.02 GB 与 287.865 GB 是具体冲突。 |
| 交付或损坏 | PubChem CID 辅助表、Change-seq PRJNA625995、Expression Atlas human | CID 表按新旧快照拆分；Change-seq 对账全部登记对象；Expression Atlas 重取或隔离 4 个内部截断 H5AD，再定义完好子范围。 |
| 登记路径 | SPICE 2.0.1 | 将 verified 恢复原件正式纳入 raw 来源路径登记，保留 Zenodo MD5 和恢复回执。 |

`NOT_INDEPENDENT_SOURCE` 四项是 AlphaFold 恢复原包、两个 caiqingran 项目预测/结构视图、bioRxiv Europe PMC benchmark API probe partial。它们分别回指父来源或项目处理规则；不能因副本可读而增加公开来源完成数。

## 与其他层的交接

第 02 层继续检查副本位置、压缩包到解包文件的对应；第 03 层检查全量原生记录；第 04 层检查科学实体和关联。第 01 层的 `READY_LOCAL` 和限定范围 READY 都可作为**带身份风险和明确范围标签**的后续工作输入，不能被后续报告简写为“全部官网数据已验证”或“D1 可训练”。每次改变登记范围、修复 HOLD 或升级发布身份时，更新[逐项状态 CSV](20261025-source-status.csv)并留下新日期回执，不覆盖本次快照。

## 逐数据集状态表

以下逐行列出 71 条分类索引的全部对象，包含 READY、限定范围 READY、HOLD 和不独立计源的视图。表中的“缺口或边界”说明当前仍不能外推的部分；HOLD 项须按[上方解除条件](#hold-项及解除条件)修复后才能改状态。来源名称链接到逐项登记与证据。

<!-- source-status-table:start -->
| 来源 | 类别 | 第 01 层状态 | 实际范围 | 缺口或边界 |
|---|---|---|---|---|
| [FineWeb-Edu sample-10BT](../raw-20261115/datasets/fineweb-edu-sample-10bt.md) | B | HOLD · VERSION_BINDING | 仅已登记的 sample-10BT 14 文件，不代表 FineWeb 全库。 | 14 Parquet 的本地SHA/G1已核；补固定上游revision与逐文件发布者LFS/ETag或独立重取。G1是样本10BT，不代表全库；质量/划分待验。 |
| [FineFineWeb](../raw-20261115/datasets/finefineweb.md) | B | HOLD · VERSION_BINDING | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 5220文件本地SHA/G1已核；补四域发布revision及逐文件发布哈希。Health/Medical重叠与重复ID尚待量化。 |
| [PMC / Common Pile](../raw-20261115/datasets/pmc-common-pile.md) | B | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 17包本地压缩SHA与冻结清单的upstream_sha一致，gzip/展开G1闭合；原始发布仓库metadata响应尚未保存，暂不将本地清单中的upstream_sha视作独立发布方哈希。 |
| [peS2o v3](../raw-20261115/datasets/pes2o-v3.md) | B | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 196 ZST本地全量SHA/EOF/G1已核，v3版本明确；补发布者逐文件哈希或固定版本独立重取。跨S2AG/S2ORC身份不可合并。 |
| [PubMed](../raw-20261115/datasets/pubmed.md) | A | HOLD · RELEASE_RECONCILIATION | 1,616 压缩包/展开 XML 已对账；历史 41,088,825 与当前 45,381,416 记录口径待解释。 | 1616 gz与展开XML互证且CRC/EOF/G1通过；历史登记记录数相差4292591，发布版本/口径未确认，也无NLM发布MD5比对。 |
| [bioRxiv / Europe PMC](../raw-20261115/datasets/biorxiv-europe-pmc.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 350页官方API响应+回执互证；动态分页无发布方不可变哈希，需固定查询/采集时间/响应头。 |
| [PubChem 描述文本](../raw-20261115/datasets/pubchem-description-text.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 431页是官方live API响应，本地SHA与接收回执一致；动态API无固定发布包/上游哈希，需保留采集时间与请求/响应头。 |
| [MolTextNet](../raw-20261115/datasets/moltextnet.md) | B | READY · 发布方 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | JSONL SHA与固定commit的LFS SHA一致，G1全量通过；描述事实质量与训练许可待核。 |
| [USPTO RXN Interleaved](../raw-20261115/datasets/uspto-rxn-interleaved.md) | B | HOLD · VERSION_BINDING | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 4 Arrow原生G1已核；补发布仓库/版本/4文件发布哈希或独立重取；反应角色与专利事实待验。 |
| [UniRef50](../raw-20261115/datasets/uniref50.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [UniProt Swiss-Prot](../raw-20261115/datasets/uniprot-swiss-prot.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [UniProt TrEMBL](../raw-20261115/datasets/uniprot-trembl.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [wwPDB mmCIF](../raw-20261115/datasets/wwpdb-mmcif.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [AlphaFold Swiss-Prot CIF v4](../raw-20261115/datasets/alphafold-swiss-prot-cif-v4.md) | A | READY · 本地 | 仅已下载 542,378 CIF，非 AFDB 全库。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [AlphaFold 47 蛋白组](../raw-20261115/datasets/alphafold-47-proteomes.md) | A | READY · 本地 | 仅已登记 47 个蛋白组的 CIF/PDB 对，不与其他 AFDB 视图相加。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [Proteina 官方训练索引](../raw-20261115/datasets/proteina-training-index.md) | B | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | v1.0 ZIP本地SHA、5成员CRC/记录闭合；补发布方原包哈希或固定版重取。d_FS有484225 ID不在主索引，定义与结构对象范围待核。 |
| [AlphaFold 原始归档分片](../raw-20261115/datasets/alphafold-original-archives.md) | A | HOLD · RELEASE_RECONCILIATION | 仅 1,520 个已登记 source.tar 对象的字节完整性，不代表所有归档成员或 AFDB 全库。 | 1520 tar与各自download.json SHA一致；download.json是本地接收回执，不是AlphaFold发布方哈希；历史48包/122.78GB口径未解。 |
| [AlphaFold 恢复原包](../raw-20261115/datasets/alphafold-restored-archives.md) | V | 不独立计源 | 同一 AFDB 来源的恢复视图，105,816 现存对象与历史计划 178,933 项仍需对账；不另计源。 | not an independent public source |
| [FoldComp AFDB-v4 D21M](../raw-20261115/datasets/foldcomp-afdb-v4-d21m.md) | B | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 340 Parquet的压缩载荷G1本地核验；补发布方完整包/文件哈希与来源清单，解码FoldComp结构及index/lookup和accession映射。 |
| [AFDB50 作者 v3 聚类映射](../raw-20261115/datasets/afdb50-v3-cluster-mapping.md) | B | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 三gzip本地SHA与历史下载回执一致且G1全表EOF通过；发布方没有可核哈希。可从固定官网同名文件独立重取或比较Range，随后核v3键与本地v4结构。 |
| [PubChem 全量 2D SDF](../raw-20261115/datasets/pubchem-2d-sdf.md) | A | HOLD · RELEASE_RECONCILIATION | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 359包当前来源/G1分母有审计，但旧354包发布来源身份与当前快照仍待独立确认；官网包清单/哈希未比对。 |
| [PubChem 3D 单构象](../raw-20261115/datasets/pubchem-3d.md) | A | READY · 本地 | 仅已交付 7,127 包及其安装视图，不代表 PubChem 官方 3D 全库。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [PubChem 月度 SDF](../raw-20261115/datasets/pubchem-monthly-sdf.md) | A | HOLD · RELEASE_RECONCILIATION | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 242本地文件/G1通过；历史登记0.192GB与实测1426639536 B不符，需确认官方版本/统计口径。 |
| [PubChem CID 辅助表](../raw-20261115/datasets/pubchem-cid.md) | A | HOLD · DELIVERY_OR_DAMAGE | 已验收的保留 CID-PMID 子表与新快照其他表分开；整体交付仍未闭合。 | CID-Date/IUPAC/Title本地完整审计；CID-SMILES仍在生产，官方快照逐表校验值/重新获取未比对。 |
| [PCQM4Mv2](../raw-20261115/datasets/pcqm4mv2.md) | B | HOLD · ORIGINAL_ARCHIVE | 目前仅已核展开 train SDF；发布压缩原包仍待定位与对账。 | 当前仅NAS5展开train SDF与冻结本地SHA/G1闭合；需核发布原压缩包及发布者哈希/固定重取。56条结构解析review，测试/验证不在此范围。 |
| [PubChemQC JCIM2017 B3LYP](../raw-20261115/datasets/pubchemqc-jcim2017-b3lyp.md) | B | READY · 发布方 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 原tar.xz全文件SHA与项目发布值一致、1432成员与解包视图一致；PostgreSQL表记录级G1及科学语义未全量验收。 |
| [ZINC20 2D](../raw-20261115/datasets/zinc20-2d.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [ZINC20 3D](../raw-20261115/datasets/zinc20-3d.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [BindingDB](../raw-20261115/datasets/bindingdb.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 当前有本地来源哈希/解析或下载回执；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [STITCH](../raw-20261115/datasets/stitch.md) | A | HOLD · RELEASE_RECONCILIATION | 四表当前实测 287,864,706,853 B；历史 36.02 GB 登记差异待解释。 | 4表本地/G1通过；现存287864706853 B与历史36.02GB相差251844706853 B，需核官方版本/表集合。 |
| [jglaser/binding_affinity](../raw-20261115/datasets/jglaser-binding-affinity.md) | B | READY · 发布方 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 新固定commit Parquet SHA与LFS摘要一致、G1行读完；历史D0副本同一性、蛋白靶标/结合测量及分割待验。 |
| [Open-AlphaSeq](../raw-20261115/datasets/open-alphaseq.md) | B | READY · 发布方 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 9个固定commit Parquet SHA与LFS摘要一致、G1行读完；历史D0副本同一性及蛋白身份/实验语义待验。 |
| [CrossDocked2020 v1.3](../raw-20261115/datasets/crossdocked2020-v1-3.md) | B | HOLD · ORIGINAL_ARCHIVE | 已核 42 个 types 清单，发布原包与解包对应仍待对账；受体/配体坐标另有内容缺口。 | 42 types文件与路径本地G1已核；补官方v1.3发布原包哈希/解包对账；受体/配体坐标内容、质量和关系未验。 |
| [BioLiP3](../raw-20261115/datasets/biolip3.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 本地包、注释和部分内容G1有审计；需BioLiP发布端独立清单/哈希或重取比对。 |
| [PPIRef](../raw-20261115/datasets/ppiref.md) | B | HOLD · ORIGINAL_ARCHIVE | 解包文件清单与解析已有回执；6A/10A/PDB-REDO 发布原包与解包对应仍待对账。 | 2359337个解包文件本地清单和解析闭合；补6A/10A/PDB-REDO发布版本与原包哈希/解包对账；26644链名坐标差异review。 |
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
| [Change-seq PRJNA625995](../../experiments/records/20261024-nucleic-source-validation.md) | A | HOLD · DELIVERY_OR_DAMAGE | 已核 490 paired runs 不自动覆盖登记的其他对象，原包范围需对账。 | 996/996 ENA FASTQ 上游MD5匹配；另1个GEO tar仅本地指纹，需GEO发布身份比对。 |
| [ENA DeepSTARR PRJNA762359 human](../../experiments/records/20261024-nucleic-source-validation.md) | A | READY · 发布方 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 4/4 ENA FASTQ 上游MD5与全文件本地MD5匹配；发布快照和G1读段已核。 |
| [Expression Atlas human](../../experiments/records/20261024-nucleic-source-validation.md) | A | HOLD · DELIVERY_OR_DAMAGE | 18,354 文件 G0 本地清单闭合，但 4 个 H5AD 内部截断；完好子范围可另验，整体不 READY。 | 4个H5AD HDF5内部EOF超过当前本地及官方同URL物理长度，G1隔离；官方无这4文件的哈希，需修复版。 |
| [RNAGenesis UTR GSM3130435](../../experiments/records/20261024-nucleic-source-validation.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | NAS4冻结全文件本地SHA及当前路径复核通过；本轮证据没有逐文件发布方哈希或官方同版本重取比对。不能把冻结SHA称为发布方哈希。 |
| [RNAGenesis UTR GSM3130443](../../experiments/records/20261024-nucleic-source-validation.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | NAS4冻结全文件本地SHA及当前路径复核通过；本轮证据没有逐文件发布方哈希或官方同版本重取比对。不能把冻结SHA称为发布方哈希。 |
| [RNAGenesis UTR GSM4084997](../../experiments/records/20261024-nucleic-source-validation.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | NAS4冻结全文件本地SHA及当前路径复核通过；本轮证据没有逐文件发布方哈希或官方同版本重取比对。不能把冻结SHA称为发布方哈希。 |
| [caiqingran lig_labels project predictions](../../experiments/records/20261023-all-source-g0-g1.md) | C | 不独立计源 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | not an independent public source |
| [caiqingran complex project structures](../../experiments/records/20261023-all-source-g0-g1.md) | C | 不独立计源 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | not an independent public source |
| [ChEBI 2026-10](../raw-20261115/datasets/w1-nonprotein.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 版本/官方发布对象及本地下载回执可定位；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [COCONUT 2026-10](../raw-20261115/datasets/w1-nonprotein.md) | A | READY · 本地 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | 版本/官方发布对象及本地下载回执可定位；未见发布方独立哈希匹配或同版本独立重取逐字节比对。 |
| [SPICE 2.0.1](../raw-20261115/datasets/w1-nonprotein.md) | B | HOLD · REGISTERED_PATH | Zenodo 原件 MD5 已与完整恢复副本匹配；登记 owner 路径仍缺 1 文件，恢复路径可供 G1 使用，须先正式重映射。 | 独立恢复HDF5全文件MD5与Zenodo发布值一致，113986组G1覆盖、122组review；owner预定路径仍无完整原件，review字段及科学质量待验。 |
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
| [bioRxiv official API abstracts partial](../raw-20261115/datasets/biorxiv-abstracts-api-partial.md) | A | HOLD · CAPTURE_RECEIPT | 仅已落地 308 页；第 308 页原采集状态/重复键待复核。 | 308页仅本地SHA；307页G1验收，第308页3个重复DOI/version差异review；总采集仅部分。 |
| [PMC OA XML TXT partial](../raw-20261115/datasets/pmc-oa-xml-txt-partial.md) | A | READY · 本地 | 仅已落地 51,156 个 done 版本/153,468 文件；pending 不计原件分母。 | 仅51156个done版本/153468文件本地SHA匹配队列；上游inventory 9317770版本绝大多数未下载，需发布源比对。 |
| [bioRxiv Europe PMC benchmark API probe partial](../raw-20261115/datasets/biorxiv-europepmc-benchmark-probe.md) | V | 不独立计源 | 以 raw 来源专页登记的实际交付范围为准；不得外推到上游全库。 | not an independent public source |
<!-- source-status-table:end -->
