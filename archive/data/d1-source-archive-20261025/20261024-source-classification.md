# 已登记数据集的来源分类与公开数据校验

阅读位置：本页是 2026-10-24 的分类与发布身份**历史快照**。其中 CPT/SFT 视图只是当时对项目派生物的举例；2026-10-25 已决定 v1 只构建 `D1-SFT`，不再构建 CPT＋SFT 变种。第 01 层的目的、阅读顺序见[入口](../../../data_lake/01-source-records/README.md)；当前 READY/HOLD 结论见[2026-10-25 状态页](20261025-source-status.md)。

状态：2026-10-24。**原件完成率的分母**是[data_lake/raw 登记的具体交付范围](../raw-20261115/raw.md)及各专页，不是[71行动态调度队列](../d1-stage-status-20261025/g0-g1-source-queue.csv)。本页为了区分公开来源、项目派生候选和同源视图，覆盖这71行：[逐行分类与发布身份校验 CSV](20261024-source-classification.csv)记录 A 46 行、B 21 行、C 2 行、V 2 行，逐项附现有证据和缺口。来源行、文件、记录和科学实体不能互换计数；同源恢复视图、诊断探针也不能相加为新的科学数据集。

## 分类口径

| 类别 | 定义 | 注意 |
|---|---|---|
| A 发布方数据库/档案原件 | 数据库维护者或官方档案站直接交付的发布文件/API原始响应。 | “原件”指该数据库发布版本的交付，不声称是未经整理的实验原始读数。 |
| B 第三方公开加工品 | 外部作者或项目公开发布的选取、聚类、基准、建模、压缩或任务表，包括作者在Zenodo/Dataverse发布的原文件。 | 对我们仍是公开来源原件，但已经经过上游加工。 |
| C 本项目二次处理 | 我们的G1索引/Parquet、G2候选关系、项目预测、去重筛选、缓存及CPT/SFT视图。 | 必须回指A/B原件和处理规则；不能算官网原件。 |
| V 同源物理视图 | 压缩/解包、恢复副本、硬链接聚合、有界诊断探针。 | 与来源逐项对账，不重复计源。 |

**公开来源67项的严格G0发布身份状态**（截至本轮逐项查证）：发布方校验值匹配9项（其中Ensembl四个核心文件使用官方BSD校验），官网独立重取逐字节一致1项，固定发布版本且仅有本地接收回执19项，仅本地内容哈希30项，发布版本/范围仍不清楚5项，部分交付或原件问题3项。这是**来源项**统计，不是文件通过率或G1通过率。[A类逐项审计](/nas/nas8/users/wzc/audits/publisher-matrix-a-20261024.json)与[B类逐项审计](/nas/nas8/users/wzc/audits/public-derivative-publisher-identity-20261024.json)提供原始判定；总CSV对PMC/Common Pile做保守降级：冻结本地清单写有上游SHA，但原始发布仓库metadata响应未保存，暂不算独立发布方哈希匹配。G1状态另看CSV的`current_queue_state`和来源专页。

CSV中的`publisher_checksum_match`同时包含SHA/MD5与官方BSD校验，需打开逐项证据区分强度；`official_refetch_match`表示从发布站重新下载并逐字节一致；其他状态均不能称发布原件字节身份已独立认证。

## A：发布方原件或官方 API 响应

| 领域 | 已登记来源 | 当前证据与边界 |
|---|---|---|
| 文献 | PubMed；bioRxiv / Europe PMC 官方分页响应；PubChem描述文本 PUG View；bioRxiv官方API摘要部分采集；PMC OA XML/TXT部分采集 | PubMed 1,616压缩包/展开视图及G1已核，45,381,416实测记录与历史登记41,088,825待解释；bioRxiv API 308页G0文件已核，第308页3个重复键待G1复核且原采集状态未验收；PMC OA只覆盖已落地51,156版本。 |
| 蛋白与结构 | UniRef50；UniProt Swiss-Prot；UniProt TrEMBL；wwPDB mmCIF；AlphaFold Swiss-Prot CIF v4；AlphaFold 47蛋白组；AlphaFold原始归档分片 | Swiss-Prot DAT 575,748条和wwPDB 259,351份有独立原生审计；AlphaFold 1,520份原始tar的source SHA与下载声明相符，成员/结构仍待全验。 |
| 化合物与相互作用 | PubChem全量2D SDF；PubChem 3D已交付单构象子集；PubChem月度SDF；PubChem CID辅助表；ZINC20 2D/3D；BindingDB；STITCH；BioLiP3 | ZINC20冻结范围、BindingDB原生行、STITCH四表和BioLiP3原包有专项独立审计；PubChem 3D只验收已交付7,127项；STITCH实测287.865 GB与历史登记36.02 GB口径待解释。 |
| DNA/RNA及实验档案 | Ensembl 116；Rfam 15.1；JASPAR 2026 CORE；RNAcentral 27.0；SILVA 138.1；ENCODE SCREEN V4；FANTOM5；EPDnew human；Change-seq PRJNA625995；ENA DeepSTARR PRJNA762359 human；Expression Atlas human；RNAGenesis UTR GSM3130435、GSM3130443、GSM4084997 | NAS4 `raw/` 19,509路径本地SHA已冻结，1,000项另有上游MD5匹配；Ensembl四个核心FASTA/GTF另与官网release-116 BSD CHECKSUMS匹配。其余本地SHA不能代替发布方校验。Expression Atlas四个H5AD原件内部截断，G1不能标全通过。 |
| 化学/知识库 W1 | ChEBI 2026-10；COCONUT 2026-10；MassBank 2026.03；GNPS libraries；ChEMBL 37；PubChem BioAssay CSV；Rhea 142；GO ontology；BioGRID MITAB；IntAct MITAB；Reactome pathways | W1非蛋白owner目录2,155个现存文件已与下载回执逐文件复核；[ChEMBL 37官方checksum](https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/releases/chembl_37/checksums.txt)与本地全文件SHA相符；部分来源完成独立G1或显式关系审计。其他接收回执相同不等于发布方独立哈希已匹配，也不证明实验含义。 |

## B：第三方公开发布的加工品、任务集或作者原件

| 领域 | 已登记来源 | 原因与当前校验 |
|---|---|---|
| 文本 | FineWeb-Edu sample-10BT；FineFineWeb；PMC / Common Pile；peS2o v3；MolTextNet；USPTO RXN Interleaved | 外部筛选、汇编或任务化产物。FineWeb 14/14、FineFineWeb 5,220/5,220、PMC/Common Pile 17/17、MolTextNet固定HF revision有原件/G1独立审计；peS2o的S2ORC/S2AG为同一196包的视图。 |
| 蛋白/结构 | Proteina官方训练索引；FoldComp AFDB-v4 D21M；AFDB50作者v3聚类映射；PPIRef | 索引、压缩、聚类或重处理结构。FoldComp 340 Parquet源/G1已核但结构解码未核；AFDB50三张作者原始表已在NAS3定位，当前SHA与下载回执相同、独立原生G1全表行数/列宽/EOF通过，发布方无独立哈希；同根Parquet是本地加工。 |
| 化学与任务 | PCQM4Mv2；PubChemQC JCIM2017 B3LYP；jglaser/binding_affinity；Open-AlphaSeq；CrossDocked2020 v1.3；DeepSTARR Zenodo 5502060；Azimuth git 84eb013；SPICE 2.0.1；AqSolDB；MoleculeNet DeepChem；ORD | 作者/项目发布的训练集、汇编库或反应记录。PCQM4Mv2训练SDF 3,378,606条EOF通过；jglaser/Open-AlphaSeq固定commit与LFS哈希一致；PubChemQC本地全文件SHA与[项目官方发布值](https://nakatamaho.riken.jp/pubchemqc.riken.jp/b3lyp_2017.html)一致，数据库记录G1待做；CrossDocked `.types`路径已核，坐标未全验；SPICE恢复副本与[Zenodo 2.0.1发布MD5](https://zenodo.org/records/10975225)一致，G1独立审计113,986组中122组review；AqSolDB登记CSV与[Harvard Dataverse V1原始格式](https://doi.org/10.7910/DVN/OVHAW8)重新下载文件逐字节相同，9,982行G1已审计，测量语义待验。 |

SPICE、AqSolDB等作者发布原件归B，是区分其已生成/整理的科学内容；它们仍是**公开来源**，优先按发布原件校验。ChEMBL、STITCH等数据库也经过维护方整理，A类只说明它们来自维护方正式交付。

## C 与 V：不作为新的公开数据集

| 类别 | 已登记或已有视图 | 处理方式 |
|---|---|---|
| C 项目派生 | `caiqingran lig_labels project predictions`、`caiqingran complex project structures`；各源G1索引/Parquet、G2显式ID和跨源候选边、BioLiP配对/读取缓存、后续D1筛选/划分/CPT/SFT视图 | 前两项虽在调度队列中，身份仍为项目派生。其他加工产物也不加入raw来源分母。 |
| V 同源副本/诊断 | AlphaFold恢复原包；各来源gzip/tar展开副本；NAS4 `human-dna`/`human-rna`硬链接聚合；Europe PMC bioRxiv有界基准API探针 | AlphaFold历史计划178,933包与现存105,816对象待对账；API探针21响应/10,040条出现次数，`complete_dataset=false`。 |

## 公开来源先验收的门槛

1. **G0 发布身份与完整性**：固定发布URL/版本/commit、许可证与允许用途；有发布方MD5/SHA时与本地全文件哈希比对；没有发布方值时只标本地接收完整性。压缩包读至EOF并核CRC/成员清单，复制/展开视图与原件对账。
2. **G1 原生记录**：冻结已登记文件分母，逐文件读完；原始记录数＝接受＋隔离＋失败，保留源行/成员位置、原字段和输出哈希，再由独立程序重读原件核对。有界schema预检不代表全量G1。
3. **G2 语义与身份**：实验条件、标签/单位、测量端点、结构有效性、跨源同一性分别验收。G0/G1通过不等于科学实体或训练准入通过。

| 优先核验项 | 当前证据 | 下一项缺口 |
|---|---|---|
| AFDB50作者三表 | NAS3作者v3原始三表已定位，2,987,295,680 B；当前SHA与历史接收回执相同，独立G1三表行数/列宽/gzip EOF/CRC通过；发布方未给SHA/MD5 | 核聚类键冲突和v3标签与本地v4结构关系；保留“无发布方哈希”边界。 |
| SPICE 2.0.1 | Zenodo发布MD5与恢复副本全文件MD5一致；全量G1和独立审计113,986组/2,008,126构象，113,864接受＋122 review＋0失败，固定样本字段数值复读0差异 | 复核121组缺MBIS四字段及`54X VAL`零构象组；owner落点另对账。 |
| PubChemQC | 24.99 GB接收包全文件SHA与[项目官方发布值](https://nakatamaho.riken.jp/pubchemqc.riken.jp/b3lyp_2017.html)一致；1,432归档成员与展开视图对账 | 原生数据库全表G1，不能用历史3,982,415行直接认定完成。 |
| bioRxiv API部分采集 | 308页现存/G0文件冻结；第308页30条可读，3个重复 DOI/version，原采集状态未验收 | 保留三处不同字段逐条复核；只验收已落地范围。 |
| Expression Atlas | 18,354路径G0闭合，4 H5AD内部截断 | 重新获取发布原件或隔离损坏文件；G1保持失败分母。 |
| STITCH / PubMed | 当前文件和原生记录审计通过 | 解释历史登记字节/记录数与现存版本差异。 |
| AlphaFold恢复视图 | 105,816对象及现存字节有回执 | 对账178,933计划项和当前视图，确认真缺失。 |

验收证据以各[来源专页](../raw-20261115/datasets/README.md)、[工作清单](../d1-stage-status-20261025/20261025-work-checklist.md)和实验回执为准。本页是分类与验收入口，不能把“G0/G1某一范围通过”简写成“整个数据集已验证好”。
