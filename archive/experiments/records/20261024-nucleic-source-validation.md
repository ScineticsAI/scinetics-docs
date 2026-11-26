# 非蛋白核酸来源路径、校验与候选关联

状态：16来源路径校验完成，既有 G1 按来源复用并抽审，候选关联持续迭代。范围是 NAS4 的 16 个核酸/调控来源；`human-dna` 和 `human-rna` 只作交付视图，不增加独立科学来源。当前已有全 `raw/` 19,509 个路径的 G0 指纹与交付清单核对；部分来源已有 G1，但跨来源实体身份未验收。[现有全源记录](20261023-all-source-g0-g1.md)。

## Change-seq 来源与当前输入追加验收（2026-10-25）

冻结范围为 996 件 ENA FASTQ 与 1 件 GEO `GSE149295_RAW.tar`，共 997 件。FASTQ 已有 996/996 ENA 官方 MD5 比对；GEO tar 以 187 个连续 HTTP 206 区间从[官方地址](/nas/nas8/users/wzc/audits/d1-layer1-hold-closure-20261025/change-geo-full-v1.json)重新逐字节读取，6,241,996,800 B 与当前原件完全相等，0 差异。[第 01 层完整回执](/nas/nas8/users/wzc/audits/d1-layer1-hold-closure-20261025/change-geo-full-v1.json)仅覆盖当前登记交付范围，不外推其他 GEO/ENA 对象。

当前 G1 消费者读取 `raw/human-dna/change-seq-prjna625995/` 下的 997 件交付文件。[第 02 层直读回执](/nas/nas8/users/wzc/audits/d1-layer1-hold-closure-20261025/change-l2-scoped-direct-input-v1.json)核对交付 manifest、冻结 G1 输入与逐文件回执，997/997 路径和 742,887,111,132 B 的交付/暂存硬链接均为同设备同 inode，0 缺失或额外。`DIRECT_INPUT` 只对这次 G1 输入成立；硬链接不是独立备份，其他别名及未来消费者需另验。脱靶位点语义仍未通过。

## 问题与验收协议（执行前冻结）

要回答每个来源是否有完整、可读、可追溯的原始路径，原生记录与来源文件能否闭合，并能否产生不会误并实体的证据关系。按登记的 16 个来源逐个验收，记录原始存储域、发布版本、逐文件绝对路径、字节、G0 SHA-256、当前 stat/权限，以及独立/交付视图。来源级 G0 通过须文件集合与冻结范围双向差集为零且字节/指纹有回执；权限无法读写明，不能以 sudo 的成功代表普通 worker 可读。G1 通过须源记录、接受、隔离和错误分母闭合，输出位置回指原件并经独立复读。关联只输出带来源证据的 candidate 边，assembly、taxon、测量定义和重复视图不清时禁止身份合并。

本轮优先核对既有 NAS4 G0 和 G1 回执，不重读 1.2 TB 已通过指纹审计的原件。针对空缺来源安排有边界的原生解析/抽核；结果与计划分开追加。脚本和台账放在 `experiments/20261024-nucleic-source-validation/`，大产物优先 NAS1，NAS7 仅放小回执。CPU 工作使用实时资源探测后按有效记录吞吐配置；空间低于保护线停止，失败保留。不得用 Codex 逐条清洗；无需 LLM 的格式和 ID 关系用规则。

已知限制：Expression Atlas 4 个 H5AD 原始截断，保持 ERROR；FANTOM5 hg19 与 Ensembl/ENCODE GRCh38 不直接按坐标合并。训练许可与科学质量也不由格式校验自动通过。

## Attempt 01：路径和当前可达性

冻结清单为 NAS7 `nas4-content-hash-v2/file-hashes.sqlite`（19,509条 `raw/` 路径，均有既有本地 SHA-256）。node-3 上以[只读路径脚本](../../../experiments/20261024-nucleic-source-validation/build_path_catalog.py)对16来源的19,508条科学来源路径逐条 `stat` 并以普通 `wzc` 身份打开读1字节，写 NAS1 的[逐文件绝对路径清单](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/attempt01/paths.jsonl)与[来源摘要](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/attempt01/summary.json)。2026-10-24 05:39 UTC 完成，19,508/19,508路径当前可读、大小与mtime均匹配冻结G0；逻辑路径字节和为1,227,075,370,656 B（聚合视图含24组hardlink，非独立物理字节）。唯一未分类 `raw/HUMAN_DNA_RNA_README.md` 是交付说明。

[独立对账](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/attempt01/independent-audit.json) PASS：冻结19,509=来源19,508+README 1，16/16来源，来源路径双向差集0，当前stat差异0、普通账号读失败0；24组重复inode共48条路径已识别，不双计为独立来源。此轮当前探针并未重新全读1.227 TB算SHA；内容指纹依据先前已闭合的G0回执。顺序探针约43分钟，CPU占用约2%、主要等待 NAS4 NFS 小文件元数据/打开延迟；加CPU不会使这一串行探针等比例加速。后续大规模重读应先分片测IO吞吐，避免同盘随机扫描争用。

冻结NAS4 G0台账的逐来源路径分配如下；每行的 `raw/` 相对路径均以 `/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/` 为根，完整绝对路径将由逐文件目录给出。文件数是**逻辑路径**，包含独立目录和聚合交付视图；Ensembl、ENCODE、FANTOM5、EPDnew 的重复视图不可双计。16来源共19,508路径；另1条 `raw/HUMAN_DNA_RNA_README.md` 是交付说明，19,508+1=NAS4全raw的19,509条冻结G0路径。

| 来源 | 原始路径前缀 | 冻结G0逻辑路径 | G1与候选关联状态（本轮起点） |
|---|---|---:|---|
| Ensembl 116 human GRCh38 | `raw/ensembl-116-human-grch38/`；`raw/human-dna/ensembl-116-homo-sapiens-grch38-dna/`；`raw/human-rna/ensembl-116-homo-sapiens-grch38-rna/` | 28（14独立+14交付） | 四个核心FASTA/GTF原件全量G1；候选关系有1,057项GTF无FASTA链接，生物身份待验 |
| Rfam 15.1 | `raw/rfam-15.1/` | 8 | seed/CM/clan/full-region G1；full-region独立行数与偏移抽核通过，家族关系待验 |
| JASPAR 2026 CORE | `raw/jaspar-2026-core/` | 3 | PFM/SQL原生解析与独立审计通过；2,564条 motif—accession候选 |
| RNAcentral 27.0 active | `raw/rnacentral-27.0/` | 4 | 46,210,324条FASTA原生记录；326条needs_review隔离；跨源精确序列候选本轮审计 |
| SILVA 138.1 | `raw/silva-138.1/` | 6 | LSU/SSU FASTA 605,794条全量原生记录；分类身份待验 |
| ENCODE SCREEN V4 GRCh38 | `raw/encode-screen-registry-v4-grch38/`；`raw/human-dna/encode-screen-registry-v4-grch38/` | 4（2+2） | BED 2,348,854条原生记录；区间到基因仍无直接证据边 |
| FANTOM5 human hg19 | `raw/fantom5-2019-12-20-human-hg19/`；`raw/human-dna/fantom5-2019-12-20-human-hg19/` | 14（7+7） | 两BED 267,225条G1；两表达矩阵本轮补做G1和同源ID链接 |
| EPDnew human release 006 | `raw/epdnew-human/`；`raw/human-dna/epdnew-human-rel-006/` | 2（1+1） | DAT 29,598条G1；本轮显式Ensembl ID候选，许可待审 |
| DeepSTARR Zenodo 5502060 | `raw/deepstarr-zenodo-5502060/` | 12 | 三组FASTA+activity 484,052行原生配对；上游8/8文件MD5及大小已核验 |
| Azimuth git 84eb013 | `raw/azimuth/` | 69 | Excel/CSV数据视图G1；另有源码、模型和测试夹具不能当科学记录 |
| Change-seq PRJNA625995 | `raw/human-dna/change-seq-prjna625995/` | 997 | 996 FASTQ及1 GEO tar G1；490个双端run逐读段ID复核 |
| ENA DeepSTARR PRJNA762359 human | `raw/human-dna/deepstarr-ena-human-hct116/` | 4 | 四FASTQ G1及两run逐读段ID复核 |
| Expression Atlas human | `raw/human-rna/expression-atlas-human/` | 18,354 | G0/G1覆盖和账本审计通过；4个原始H5AD物理截断，clean_parse=false |
| RNAGenesis UTR GSM3130435 | `raw/human-rna/rnagenesis-utr-human/rnagenesis-utr-gsm3130435/` | 1 | 326,033条G1；跨表科学测量仍待核 |
| RNAGenesis UTR GSM3130443 | `raw/human-rna/rnagenesis-utr-human/rnagenesis-utr-gsm3130443/` | 1 | 100,017条G1；原索引重复46,988次，不作唯一实体键 |
| RNAGenesis UTR GSM4084997 | `raw/human-rna/rnagenesis-utr-human/rnagenesis-utr-gsm4084997/` | 1 | 106,530条G1；不同GSM测量不直接合并 |

上述G1起点状态依赖既有回执，并非本轮全新重算，也不表示这16个来源完成跨实体关联验收；本轮 G0 当前可达性已如上独立通过。

按16个来源的当前验收边界逐项列示。下表中的 G0 均是本轮“冻结SHA回执存在+当前普通账号stat/读1字节通过”；G1“已用”指相关原生数据视图有既有解析与回执，不等于该来源全部文件已变成科学实体。`候选`是关系证据，绝不自动合并生物实体。

| 来源 | 当前G0 | 已核原生视图与G1边界 | 本轮候选关系及待补事项 |
|---|---|---|---|
| Ensembl 116 | 28/28 | DNA/cDNA/ncRNA/GTF四核心文件，独立复读G1通过 | EPD显式ID、RNAcentral精确序列、ENCODE同组装区间；其余来源文件仍按原件保存 |
| Rfam 15.1 | 8/8 | full-region及seed/CM/clan既有解析 | 2,085条与SILVA原生accession.version相同候选，低覆盖；家族/区域语义待验 |
| JASPAR 2026 CORE | 3/3 | PFM/SQL既有原生解析审计 | 2,564条motif—accession候选；未与Ensembl基因自动按符号合并 |
| RNAcentral 27.0 | 4/4 | active FASTA 46,210,324条，326条隔离，G1独立复读通过 | 对Ensembl原样精确序列221,369条候选；税种/位点身份待验 |
| SILVA 138.1 | 6/6 | SSU/LSU FASTA共605,794条，G1独立复读通过 | 对Rfam accession候选2,085；对RNAcentral原样全序列精确SHA 0 |
| ENCODE SCREEN V4 | 4/4 | cCRE BED 2,348,854条，G1独立复读通过 | 对Ensembl gene同GRCh38空间交集2,276,491条候选，调控靶向未证明 |
| FANTOM5 hg19 | 14/14 | 两BED共267,225条、两矩阵267,225行，均有本轮复核 | 原生矩阵行到同ID BED双向闭合；不能不经liftOver对GRCh38坐标关联 |
| EPDnew release 006 | 2/2 | DAT 29,598条既有G1，显式ID独立复核 | Ensembl ID候选43,802边、1个染色体冲突保留；许可仍待审 |
| DeepSTARR Zenodo 5502060 | 12/12 | Train/Val/Test FASTA与activity既有行序配对；上游8/8 MD5和大小通过 | 行序配对不等于活性语义已验；不推断基因靶向 |
| Azimuth git 84eb013 | 69/69 | Excel/CSV科学数据视图既有解析；其余源码/模型/测试夹具只保留来源类型 | 18,064条Excel来源行显式ENST对Ensembl116 GTF候选已独立复核；959条小鼠行隔离，靶向关系未证明 |
| Change-seq PRJNA625995 | 997/997 | 996 FASTQ与1 GEO tar既有G1，490个双端run读段ID复核 | read/run来源关系有证据，脱靶位点需原生分析表或序列比对支持 |
| ENA DeepSTARR PRJNA762359 | 4/4 | 四FASTQ、两run双端ID既有复核 | read/run来源关系，不能直接与Zenodo设计序列认作同一观测 |
| Expression Atlas human | 18,354/18,354 | 全文件G1账本覆盖；4个H5AD截断隔离，`clean_parse=false` | 其余矩阵/标签可独立用；四H5AD官方源同样截断，待上游新版本 |
| RNAGenesis GSM3130435 | 1/1 | 326,033条CSV G1 | 跨GSM精确UTR组见下；测量不合并 |
| RNAGenesis GSM3130443 | 1/1 | 100,017条CSV G1；原索引46,988次重复 | 序列SHA+来源偏移作键，不能用原索引唯一化 |
| RNAGenesis GSM4084997 | 1/1 | 106,530条CSV G1 | 三GSM共6,050组原样精确UTR序列候选，量纲待核 |

## Attempt 02：既有全量 G1 的独立输出审计

2026-10-24 约 05:06 UTC，先查到 RNAcentral、SILVA SSU/LSU、ENCODE、FANTOM5 CAGE/enhancer、Ensembl DNA/cDNA/ncRNA/GTF 的既有生产解析回执，避免重跑原件。以 node-16 的 `nucleic-g1-audit-node16-20261024-a1` 运行[独立复读脚本](../../../experiments/20261024-nucleic-source-validation/audit_existing_g1.py)，逐分片重算压缩输出 SHA-256、读 gzip 至 EOF、数 JSONL 行，并将 10 个原件的生产 SHA 对照 NAS4 已闭合的 G0 哈希台账。[摘要](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/g1-independent-audit-a1/summary.json)为 **PASS：10/10 原始数据文件，1,233/1,233 输出分片、全部来源 G0 摘要和记录分母一致**。此项是产物完整性审计，未重新鉴定原生字段科学语义，也未验证跨来源实体同一。

## Attempt 03：RNAcentral 与 SILVA/Ensembl 的精确序列候选边

规则只比较既有 G1 的 `sequence_sha256` 和序列长度，边保存两端 `source_record_id`、RNAcentral 原生 ID、原始分片和来源版本；不进行 T/U 归一化或物种推断。SILVA/Ensembl 与 RNAcentral 的精确序列相同只支持字符串层面的候选关系，不表示同一 locus、转录本或生物实体。先在 RNAcentral 冻结前四个分片做 pilot，确认格式、产出和错误，再对全部 925 个互斥分片用可续跑逐分片 SHA 回执执行。产物放 NAS1，失败或源 SHA 变化时停止并保留回执。

05:00 UTC 的[固定四分片 pilot](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/exact-sequence-pilot4-a1/summary.json)覆盖 RNAcentral 200,000 条，产生 945 条精确序列候选边，均指向 Ensembl cDNA/ncRNA；SILVA 在这四片中无精确命中。目标侧四份 G1 共 1,275,341 条序列记录、1,184,721 个不同的原始序列 SHA。该pilot只证明前四片规则可运行，不能推断全库命中率。RNAcentral 全库回执有 **326 条 `needs_review`**；正式程序必须隔离这些行，且全量排除数与326一致后才能报告通过。目标侧也只收 `status=source_parsed` 的序列行。

05:02 UTC 的 node-16 正式运行 `nucleic-seq-bridge-node16-20261024-a1` 已正常退出。全量[回执](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/exact-sequence-full-a1/summary.json)覆盖 925/925 RNAcentral 输出分片、46,210,324/46,210,324 行，326 条 `needs_review` 全部隔离，产生 **221,369 条候选边**：Ensembl ncRNA 194,122、cDNA 27,247，SILVA SSU/LSU 在所用精确原样 SHA 规则下均为0。首次规则运行的输出完整性另作独立审计；这组数据尚未作为实体同一关系验收。

[独立候选边审计](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/exact-sequence-full-a1/independent-audit.json)已通过：925份输出 gzip/压缩SHA/行数重核，221,369条边的目标 `source_record_id+sequence_sha256` 均在四份目标G1原文中可回查，候选二元组重复0。该审计仍不证明不同来源的物种、位点和实体同一。

## Attempt 04：EPDnew 原生 Ensembl 引用对 GTF

EPDnew DAT 中的 `DR Ensembl`/`DR EnsemblT` 是上游直接给出的候选键。按当前原生29,598条与 Ensembl 116 GRCh38 GTF 的 `gene`/`transcript` feature 做精确稳定ID join；保留两侧版本、源文件SHA/定位和GTF坐标，输出命中、多命中、未命中与 EPD hg38 坐标/链冲突账本。ID命中代表来源交叉引用，不自动证明启动子位置或转录起始位点生物正确。EPDnew许可状态仍为 `license_review`，关联与训练准入分开。

05:03 UTC node-3 正式任务 `epd-ensembl-node3-20261024-a1` 正常退出。[来源内交叉引用回执](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/epd-ensembl-candidate-a1/summary.json)：EPD 29,598/29,598条、GTF gene/transcript feature 725,518条；43,802条候选边（gene 27,008、transcript 16,794）。EPD中248条无显式Ensembl ID，55条有ID但未在该版GTF命中；14,504条各有多条候选边（通常 gene 与 transcript 同时声明）。有1条原件坐标与ID目标染色体不一致：EPD `CD24_1` 注释 hg38 `chrY`，而所指 GTF gene `ENSG00000272398` 位于 chr6；保留冲突，不自动修正。输出需独立复核后再考虑准入。

[独立复核](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/epd-ensembl-candidate-a1/independent-audit.json)已通过：43,802边对应的32,287条GTF原始行重读SHA、位置和字段均一致，29,598个EPD来源定位及303条未命中/无ID账本闭合，唯一染色体冲突原样保留。此验证只确认原件字段与规则投影一致。

## Attempt 05：FANTOM5 表达矩阵到源区间

FANTOM5 已解析的两个 BED 有201,802条 CAGE peak 和65,423条 enhancer，但两个表达矩阵尚无 G1：`CAGE_peaks/*tpm.osc.txt.gz` 和 `Enhancers/*expression_tpm_matrix.txt.gz`。先逐文件小范围读取验证表头/列宽及ID，随后独立全量顺序读 gzip 至EOF，检查矩阵每行的数值列、非负有限值、重复ID与源BED第四列的精确双向覆盖。每个矩阵行输出原文件SHA/未压缩字节偏移/整行SHA、BED源记录ID及样本数/非零数；不复制完整矩阵数值，不把两个处理视图加成新观测。只在 hg19 来源内链接，跨 assembly 的基因邻近关系另验。

两矩阵各100行固定pilot均无列宽、无效值、ID问题。随后node-16 `fantom-enhancer-node16-20261024-a1` 全量[回执](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/fantom-enhancer-full-a1/summary.json)为65,423/65,423行、1,827数值列，与 BED ID 双向差集0，重复ID、非法值与行宽问题均0。

node-3 `fantom-cage-node3-20261024-a1` 随后正常退出，[CAGE回执](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/fantom-cage-full-a1/summary.json)为201,802/201,802行、1,829数值列，与 BED ID 双向差集0，重复ID、非法值与行宽问题均0。两矩阵合计267,225行的同源区间ID关联是候选视图关系，不是新的独立测量。enhancer 的[独立复读](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/fantom-enhancer-full-a1/independent-audit.json)已覆盖65,423行原文偏移/行SHA/ID并到gzip EOF，状态PASS。

CAGE 的[独立复读](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/fantom-cage-full-a1/independent-audit.json)也已覆盖201,802行原文偏移/行SHA/ID到gzip EOF并通过。两份独立检查复算原文定位与输出完整性；矩阵数值列的有限非负及宽度由正式解析器全量检查，尚未做独立数值复算或样本元数据语义验收。

## Attempt 06：Rfam 区域对 SILVA 原生 accession

Rfam full-region 的第二列是序列 accession，SILVA FASTA 第一header token呈 `accession.version.length`。将末尾长度剥离后，仅用完整 `accession.version` 精确比对，输出 Rfam family/区域原始行偏移到 SILVA 来源记录的 candidate 边。Rfam 10,070,931条区域与SILVA 605,794条序列都有既有G1审计，但相同 accession 不能证明区域坐标与SILVA序列视图相同；不按家族ID把不同RNA合并。先固定前100,000条pilot，再全量扫Rfam到EOF并给命中、未命中、多候选、来源/输出SHA和独立检查。

[前100,000行pilot](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/rfam-silva-pilot100k-a1/summary.json)的精确 accession.version 命中为0；SILVA 605,794条记录中有605,788个不同accession。这是按Rfam文件前缀截取的诊断样本，不能据此推断全量为0。继续全量扫描验证是否是来源键空间确实不相交；若全量仍低命中，不做模糊accession猜测，另需上游交叉映射或来源内序列证据。

node-16 `rfam-silva-node16-20261024-a1` 的[全量回执](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/rfam-silva-full-a1/summary.json)已覆盖Rfam 10,070,931/10,070,931区域，精确 accession.version 命中 **2,085条候选边**，均为单目标，10,068,846条无该规则下的SILVA目标。前缀pilot的0命中不能代表全库；正式结果仍是低覆盖关联。即使命中也仅说明 accession字符串一致，不证明同一RNA实体或区域坐标等价。

[独立回读](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/rfam-silva-full-a1/independent-audit.json)已覆盖Rfam全10,070,931行，2,085条边的Rfam原行偏移/家族/序列accession与SILVA目标原生ID逐项可回查，输出SHA一致、问题0，状态PASS；低覆盖结论成立于这一精确键规则。

## Attempt 07：DeepSTARR Zenodo 原包清单与下载退出码

此前文档把 `.download-exit-code` 的 **2字节文件大小**当成退出码2，实际打开文件内容是 `0`。本轮以落盘 `zenodo-record-5502060.json` 为冻结上游8文件清单，逐文件比对 key、大小和声明MD5；下载日志/退出码只作辅助证据。只有8/8文件MD5通过，才撤销“下载异常”标记。Train/Val/Test原生行序配对的G1边界保持不变，不用下载成功证明活动标签语义。

[全文件核验](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/deepstarr-zenodo-upstream-audit-a1.json)已 PASS：记录ID 5502060 的8/8个文件名称、大小与声明MD5均匹配，缺失/多余0；`.download-exit-code` 内容是`0`。此前“下载退出码2”的异常应撤销。这只确认Zenodo记录所列文件的字节，不验证FASTA与activity行序对应的科学解释。

## Attempt 08：三份 RNAGenesis UTR 的相同序列候选组

三份GSM的原生CSV列不同，第一列索引在GSM3130443大量重复。以已审计G1中的 `utr_sha256+utr_length` 构造跨GSM精确序列组，保留每条来源行号、字节偏移和原始行SHA。只有同一原样UTR字符串才给出 `exact_utr_sequence_candidate`，不以重复源索引或相同目标基因推断同一样本，也不把三个GSM的测量值合并。结果给出各GSM独立行数、重复序列、跨GSM交集和逐行可回读的来源位置；每份G1输出SHA须先与旧回执一致。

[全量候选组回执](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/rnagenesis-exact-utr-a1/summary.json)已覆盖三份GSM共532,580/532,580行，得到526,530个不同原样UTR序列；6,050个序列组同时见于两份GSM，涉及12,100条来源记录，其中GSM3130435↔GSM3130443有4,906组、GSM3130443↔GSM4084997有1,144组；三个GSM同一序列组和单GSM内重复UTR组均为0。GSM3130443的原始索引重复仍存在，故关联只用序列SHA和来源行偏移，输出正在独立复核。

[独立复核](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/rnagenesis-exact-utr-a1/independent-audit.json)已重读三份G1全532,580行；6,050组的12,100成员逐项匹配来源行号、偏移、原始行SHA和UTR哈希，问题0，状态PASS。它不验证三份GSM的测量值可以放在同一尺度。

## Attempt 09：Expression Atlas 四份截断 H5AD 的上游修复预检

**修复方案先行。** 保留 NAS4 原件及 G0 SHA 不动。逐个固定 EBI Single Cell Expression Atlas 的 accession、官方 FTP URL、HTTP `Content-Length`、`ETag`、`Last-Modified` 和末尾 range 响应；仅当上游文件长度至少覆盖 HDF5 内部声明 EOF、版本可追溯，且 NAS1 空间超过下载量与保留线时，才在 NAS1 新 attempt 下载。下载后计算整文件 SHA-256，复核上游公布的 MD5/SHA（若存在），用 h5py 打开并检查根对象、`X`/`obs`/`var` 轴及内部 EOF，最后独立复算哈希。若无上游校验值，只能标记本地传输完整、不能称上游哈希验证。任何失败均隔离 attempt，不覆盖 NAS4，也不混入原 G1。

[官方 Single Cell Expression Atlas 下载说明](https://www.ebi.ac.uk/gxa/sc/download)指向其 FTP 目录。本轮[可重取预检回执](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/atlas-h5ad-upstream-preflight-a1.json)由[只读脚本](../../../experiments/20261024-nucleic-source-validation/audit_atlas_upstream.py)于 2026-10-24 执行：`E-CURD-120`、`E-CURD-126`、`E-CURD-98`、`E-MTAB-9841` 四个官方 URL 均返回 HTTP 200、`Content-Length=1,090,293,440`，恰与各 NAS4 原件物理长度相同；各自末尾 64 字节 range 与本地原件一致。四份 HDF5 的内部声明 EOF 分别为 1,284,582,774、2,261,358,018、2,774,876,540、2,028,333,513 字节，均超过目前官方文件长度。官方目录未列这四份文件的 MD5/SHA sidecar。因上游当前版本也明显不满足完整 HDF5 的必要长度条件，**同 URL 重下不会修复，下载门槛未通过，暂不写 NAS1 文件 attempt**。保留四份 `clean_parse=false` 隔离；下一步需取得 EBI 修复后的版本或可核验的替代快照，重新跑本预检，再按上述方案下载和验收。末尾64字节一致并不宣称整文件相同。

这四个实验并非所有视图不可用：[既有 Atlas G1 文件账本](/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/expression-atlas-human-g1-final-v1/files.jsonl.gz)逐实验各有3份 MatrixMarket 矩阵及6—9份标签文件无解析错误，伴随 metadata/marker 表也有来源指纹；只有各自的 `.project.h5ad` 报截断错误。可对矩阵/标签视图单独推进原生关系，但尚未证明它们与缺失 H5AD 内容等价，不能以矩阵“修复”H5AD。

随后只读排查 H100 可达的 NAS1共享区、NAS7 AI4AI、NAS8本人目录及 NAS3/5/6 的相关项目目录，未找到四个同名的完整替代副本；这些是有边界的可达目录扫描，不能宣称全集群绝无副本。针对原下载工作区 `/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/staging/expression-atlas-2026-09-16/objects/single_cell/` 又按四个accession精确 `stat`，[独立硬链接身份回执](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/atlas-h5ad-staging-identity-a1.json)显示每份均为1,090,293,440 B，且与对应 `raw/human-rna/...` 原件 **device+inode 相同、link count=2**：它们是硬链接，不是可修复的第二份物理内容。staging 的下载日志也记载每份约1,039 MiB的传输目标；官方当前HEAD长度与之相同。没有找到带可验证上游SHA/MD5的完整版本，维持四份隔离并等待上游修复或另有确切副本路径。

## Attempt 10：ENCODE cCRE 与 Ensembl gene 的同组装区间候选（计划）

ENCODE SCREEN V4 `GRCh38-cCREs.bed` 与 Ensembl 116 GRCh38 GTF `gene` feature 可在明确相同组装下比对区间。只按正长度交集建立 `spatial_overlap_candidate`，将 BED 的 0-based 半开 `[start,end)` 与 GTF 的 1-based 闭区间 `[start-1,end)` 换算；仅匹配标准染色体别名 `chrN`↔`N`、`chrX/Y/MT`↔`X/Y/MT`，不猜测 patch/alt contig。边须携带两端源记录ID/原始行SHA/来源快照SHA、交集长度、坐标版本；同时记录 cCRE 无基因相交、单/多基因相交和未规范化染色体分母。先以冻结前10,000条 cCRE 做 pilot，对随机和边界样本从 G1 原行复核，再跑全2,348,854条。空间相交不等于靶基因、调控作用或同一实体；这类候选不能自动进入训练标签。

[前10,000条 pilot](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/encode-ensembl-overlap-pilot10k-a1/summary.json)已完成：全量读取 GTF G1 的11,248,799行，在标准染色体索引78,733条gene；对前10,000条cCRE产出9,244条区间交集候选，7,097条单gene相交、1,042条多gene、1,861条无gene相交，格式/坐标错误0。输出仍需独立检查边界样本；前缀样本不代表全来源命中率。

[pilot 独立回读](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/encode-ensembl-overlap-pilot10k-a1/independent-audit.json)已逐条核对9,244条边的交集长度、两端原G1行的坐标及行SHA、二元组唯一性：0问题，PASS；其中307个gene目标均可回查，10,000条cCRE来源行均已回读。基于此通过质量门槛，05:27 UTC 在node-16按[冻结任务](../../../experiments/20261024-nucleic-source-validation/encode-ensembl-overlap-task.json)启动全量作业 `encode-ensembl-node16-20261024-a1`，输入是两份已审计G1回执SHA，输出为NAS1新attempt `encode-ensembl-overlap-full-a1`，预留3,000 GiB；完成前不报告全量边数。

node-16 正式任务已正常退出，[全量产出回执](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/encode-ensembl-overlap-full-a1/summary.json)计 cCRE 2,348,854/2,348,854条、gene索引78,733条，生成2,276,491条空间相交候选边；1,464,742条cCRE恰与1个gene相交，382,759条与多个gene相交，501,353条不与标准染色体gene相交，非标准染色体/坐标错误0。耗时169秒，输出约154 MB gzip。这些边的基因调控语义没有成立。

[全量独立审计](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/encode-ensembl-overlap-full-a1/independent-audit.json)已 PASS：2,276,491条边重读至gzip EOF，未压缩输出SHA与回执一致；每条的交集长度、来源快照SHA及同一cCRE下候选二元组唯一性均核对，问题0。由边键哈希确定性抽取2,180条，回读两端G1原行，对应2,179个cCRE与1,996个gene的原始行SHA/坐标均一致。此审计证明规则投影可追溯，不验证任何gene是这些cCRE的实际调控靶标。

## Attempt 11：Azimuth 显式 transcript_id 对 Ensembl 116（执行前冻结）

JASPAR、EPDnew 和 Azimuth 的原生G1已有独立验收回执，不能为了占用资源重复解析。JASPAR的蛋白 accession 在现有 Ensembl GTF 中没有同一命名空间的直连键，EPDnew 的 `DR Ensembl`/`DR EnsemblT` 已在 Attempt04 完成；下一项有用的明确键是 Azimuth Excel 行里的 `Transcript=ENST...`。来源为 `V1_data.xlsx` 两工作表及 `V2_data.xlsx` 六工作表的既有G1，不把V2 sheet1汇总、sheet6药物基因清单及CSV中的 gene symbol 猜成 Ensembl 身份。对每行只接受恰好一个形式正确的 ENST 稳定ID，严格比对 Ensembl116 GTF `transcript_id`；保留 Excel 文件SHA、sheet member、原生行号、A/B/E等原字段的哈希及 GTF 来源记录ID/原始行SHA。先固定 V1 全量和 V2 前500个真实ENST行试跑，查列位置、重复视图与旧版transcript未命中；再对全部两个Excel做正式候选投影。输出覆盖所有工作表行分母、无ENST/多ENST/非法值、匹配/未匹配、多目标及 Target gene 字符串与 GTF gene_name 的差异账本。符号差异仅供人工审查，同义名与版本变化均可能导致差异，不作为基因真伪判定；相同guide在不同sheet出现不等于重复观测。若GTF没有对应ENST，不做symbol回退联接。

产物写 NAS1 新attempt，规则/输入回执SHA冻结；先复核既有 Azimuth G1输出与原件回执，再跑规则。独立审计重读所有候选边与隔离账本、重算输出SHA，抽取确定性行号从Excel ZIP成员原始XML及GTF G1行回查；仅命中显式键且无来源/坐标冲突的边可作为 `declared_transcript_reference_candidate`，仍不是已验证的CRISPR靶向关系。

首个列位探针揭示 V1 `sheet2` 明列的是小鼠 `ENSMUST...`，不能与本轮人 GRCh38 GTF 合并；V1 `sheet1` 有882条 `ENST...`，V1 `sheet2` 有959条 `ENSMUST...`。V2 `sheet2–5` 各有4,195/4,329/4,329/4,329条 `ENST...`，合计人ENST行18,064；另56条是标题/汇总/说明行。正式任务将小鼠行记录为 `species_reference_deferred`，不会尝试人类 transcript 同名/近似匹配。这一物种边界是后续验收的硬门槛。

[冻结 V1 全部+V2 前500个人ENST行的 pilot](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/azimuth-ensembl-pilot-a1/summary.json)已读完两份Excel G1全部19,079行及 Ensembl GTF G1全11,248,799行；选中的1,382行（V1 882、V2 500）全部匹配当前 GTF，仅涉及8个不同ENST键，0未命中/多目标。877条边的来源 `Target` 标签与GTF `gene_name` 字面不同，其中可包含同义名；只作差异提示，不拒绝明确ENST关联。V2其余16,682个ENST行按 pilot 限额保留未执行，不能由本样本推断全表匹配率。小鼠959行与标题/汇总56行没有进入人类匹配。

[pilot 独立审计](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/azimuth-ensembl-pilot-a1/independent-audit.json) PASS：1,382条候选边重新对照原始Excel ZIP/XML的 transcript/target/30mer 字段及GTF的8条原生transcript行，来源行、坐标与SHA均一致，0问题。05:49 UTC 按[冻结任务](../../../experiments/20261024-nucleic-source-validation/azimuth-ensembl-task.json)在node-16启动全量 `azimuth-ensembl-node16-20261024-a1`；生产代码另把959小鼠行和56个标题/汇总行写入逐行 `deferred.jsonl.gz`，不与人类ENST相连。完成前不外推 pilot 的100%命中率。

node-16全量任务正常退出，[产出回执](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/azimuth-ensembl-full-a1/summary.json)覆盖 V1/V2 Excel 原生19,079/19,079行，18,064个人ENST行全部在 Ensembl116 GTF 找到精确 stable transcript ID，0无目标/多目标，形成18,064条来源行候选边，只有18个不同ENST ID。959条小鼠ENSMUST和56条标题/汇总行写入逐行待处理账本，不进入人类边。18,064个来源行只对应5,211个不同 `(30mer, transcript_id)` 字面组合，4,329组跨多个Excel行，涉及17,182行；这些是工作表视图重复线索，不把不同表格的测量值合并。1,357边的来源Target与GTF gene_name字面不同，按同义名/版本差异提示保存，不以symbol拒绝ENST匹配。

[全量独立原文审计](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/azimuth-ensembl-full-a1/independent-audit.json) PASS：18,064条边及0条未命中、1,015条待处理账本均重读到gzip EOF并核输出SHA，19,079行原始Excel ZIP/XML的Transcript、Target、30mer字段与G1行定位一致；18条GTF目标的 transcript ID、原始行SHA和坐标可回查，候选二元组重复0，问题0。[物种/标题隔离复核](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/azimuth-ensembl-full-a1/deferred-isolation-audit.json)另确认959 `ENSMUST`、56其他行与18,064个人ENST行的来源定位集合互斥，类别计数与回执一致。这仍仅是来源声明的transcript引用，不证明guide序列实际命中该转录本或gene。

## Attempt 12：FANTOM5 显式 library ID 到矩阵样本列（执行前冻结）

输入固定在 NAS4 `raw/fantom5-2019-12-20-human-hg19/` 的 `Enhancers/Human.sample_name2library_id.txt`、enhancer TPM 矩阵与 CAGE TPM OSC 矩阵，采用 Attempt01 已冻结的三个原件 SHA-256。原件路径在 `raw/human-dna/` 下还有同 inode 的投递视图，不能重复计作来源。仅对同一 FANTOM5 human hg19 快照内的原生 `CNhs\d+` 稳定 library ID 作精确联接：映射表第二列必须完整匹配 ID；enhancer 矩阵列标题必须完整匹配 ID；CAGE 列标题必须含唯一的 `.CNhs数字.` 字段，拒绝零个或多个 ID。保留原始样本名及矩阵标题，不以样本名、字符串相似度或 URL decode 后文本作身份联接。CAGE peak 与 enhancer 的区间仍属各自已验收的同源 hg19 矩阵视图，不能由共享 library ID 推断相同基因组区间或独立生物测量。

先固定映射表前100行与两矩阵各前100个样本列做 pilot，检查表结构、ID语法和重复；再全量读映射表及两矩阵原始头部，输出每个 `library ID × matrix column` 的 `declared_library_column_candidate`，保存映射表行号/字节偏移/原行 SHA、矩阵来源 SHA/标题所在行/列序号/原始标题、来源 assembly 和版本。未出现在某矩阵的 library ID 单独列账，重复样本名只作歧义提示，不能合并不同 library ID。完整性门槛：映射 ID 唯一、矩阵内 ID 唯一、矩阵 ID 全部在映射表中，且 pilot 通过；全量结果再由独立脚本重读原始映射表与 gzip 头部、核输出 SHA 与所有关系字段。矩阵数值区和区间 ID 的既有全量 G1/独立复核沿用 Attempt05，不为本项重新扫描 824 MB gzip 全部数值区。

执行前的只读结构探针已见映射表1,829行、1,829个唯一 library ID、1,827个不同原始样本名；CAGE 矩阵第1,832行标题有1,829个唯一 `CNhs` 列，enhancer 矩阵第1行标题有1,827个唯一 `CNhs` 列，全部包含于映射表。两个缺席 enhancer 的 ID 尚需在正式回执中逐名列出；样本名重名也需列出供审阅。两矩阵文件名/同源 BED 均标明 hg19，列映射不进行跨组装坐标联接。

[前100行/列pilot](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/fantom-library-pilot100-a1/summary.json)通过：映射表字段宽度、CNhs语法以及两个矩阵列标题的固定抽取规则均有效；此pilot只检查结构，不用前100个映射行推断前100个矩阵列的覆盖率。随后[全量回执](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/fantom-library-full-a1/summary.json)记录1,829/1,829个唯一映射ID、1,829个CAGE列、1,827个enhancer列，产生3,656条同源显式ID候选边，矩阵中未知ID和重复ID均0。`CNhs13150`、`CNhs13151`在映射表及CAGE列中存在而不在enhancer列中；不能补造enhancer测量。原始样本名称有两组重名：H9EB-1 d12 对应`CNhs12948`/`CNhs12994`，H9EB-3 d12 对应`CNhs12949`/`CNhs12995`，均保持为不同library ID与列。

[独立原文审计](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/fantom-library-full-a1/independent-audit.json) PASS：重新计算三份NAS4原件全文件SHA-256与冻结G0一致；逐行重读1,829条映射及两矩阵原始头部，对3,656条边的原始样本名、行号、字节偏移、行SHA、矩阵列序/标题及来源SHA逐项回查，输出SHA和缺席/重名账本一致，问题0。它证明同快照的原生library键和列位置相符，不验证样本名重复项是否真属相同生物样本，也不证明CAGE与enhancer测量可直接合并。

## Attempt 13：16 来源状态队列对账（更新前冻结）

逐项把本文件已列的 G0 路径分母、既有 G1 独立回执和 Attempt03–12 的候选关系与 `data_lake/g0-g1-source-queue.csv` 比对。只修改这16行的状态字段；G0 以 Attempt01 的逐路径普通账号可读检查和此前冻结SHA回执为据，不将其表述为本轮1.227 TB全量重哈希；G1必须按**已解析的数据视图**说明分母，不能从科学数据文件推广到源码或未解析附件；显式G2必须有源文件直接给出的稳定键，序列相同、坐标相交和行序配对单独列为推断/视图候选。Atlas四份H5AD维持 `ERROR`、`clean_parse=false`，其余文件通过也不能抹掉这四份失败。队列和实验记录更新后重读CSV核16行计数与状态、核非本组行未改变，并执行文档/脚本基本检查。

对账后16行均已更新至[来源队列](../../data/d1-stage-status-20261025/g0-g1-source-queue.csv)。下表的“显式G2”仅指原件直接声明的键或表内列关系；不把所有候选边升格为已证实的实体同一。

| 来源 | G0当前可读/冻结SHA | G1已验收边界 | 显式G2与真实剩余缺口 |
|---|---:|---|---|
| Ensembl 116 | 28/28 | DNA/cDNA/ncRNA/GTF核心4文件独立PASS | 原生gene/transcript ID及EPD/Azimuth显式引用有候选；GTF到FASTA仍有1,057项未链接，其他附件不冒称全G1 |
| Rfam 15.1 | 8/8 | full-region及seed/CM/clan等选定原生视图G1 | family/accession原生键；对SILVA的2,085条相同accession候选已核，但区域/物种身份未证实 |
| JASPAR 2026 | 3/3 | PFM/SQL独立PASS | 2,564条原生motif—蛋白accession候选；尚无可靠的外部基因身份直连 |
| RNAcentral 27.0 | 4/4 | active FASTA 46,210,324条、326条needs_review隔离，独立PASS | 原生RNA ID；对Ensembl的221,369条相同序列是推断候选，缺跨源显式实体键及物种/位点复核 |
| SILVA 138.1 | 6/6 | SSU/LSU共605,794条独立PASS | 原生accession；对Rfam的2,085条相同accession候选已核，分类与位点身份仍待验 |
| ENCODE SCREEN V4 | 4/4 | cCRE BED 2,348,854条独立PASS | 无原件直接给出的target gene；2,276,491条Ensembl区间相交仅为空间候选 |
| FANTOM5 hg19 | 14/14 | 两BED及两矩阵267,225行独立PASS | 3,656条原生CNhs→列候选独立PASS；enhancer缺CNhs13150/13151，两个样本名重名不合并；跨assembly身份未做 |
| EPDnew release 006 | 2/2 | DAT 29,598条独立PASS | 43,802条原生DR Ensembl/EnsemblT引用候选；1条染色体冲突与许可审查保留 |
| DeepSTARR Zenodo | 12/12 | FASTA/activity 484,052行原生行序配对；上游8/8 MD5通过 | 无跨来源显式实体键；行序配对不证明活性标签科学语义 |
| Azimuth | 69/69 | Excel/CSV数据视图G1；源码/模型不是科学记录 | 18,064条显式人ENST引用独立PASS；959条小鼠记录隔离，guide靶向未证实 |
| Change-seq | 997/997 | FASTQ/GEO与490个双端run读段ID已核 | run来源关系可用；尚无可验的脱靶位点关系 |
| ENA DeepSTARR | 4/4 | 四FASTQ、两双端run读段ID已核 | run来源关系可用；不与Zenodo设计序列强配 |
| Expression Atlas | 18,354/18,354 | 文件账本覆盖；4份H5AD **ERROR、clean_parse=false**，其余矩阵/标签分视图 | 截断H5AD未修复；未证明不同视图与H5AD内容等价，跨视图实体关系待验 |
| RNAGenesis GSM3130435 | 1/1 | CSV 326,033行G1 | 跨GSM原样UTR序列候选已核；无显式跨GSM实体键，测量不合并 |
| RNAGenesis GSM3130443 | 1/1 | CSV 100,017行G1，源索引重复46,988次 | 同上，源索引不可作唯一实体键 |
| RNAGenesis GSM4084997 | 1/1 | CSV 106,530行G1 | 同上，测量量纲待核 |

这16行在G0均无当前路径/权限缺口。真正未闭合的是特定G1视图（Atlas四份截断H5AD、Ensembl非核心附件的科学解析范围）及跨来源生物身份/语义；不能将这些缺口误写成“尚未开始原始路径校验”。

## Attempt 14：Expression Atlas 四份 H5AD 同版本原件恢复复核

沿用 Attempt09 已冻结的“不覆盖NAS4、先找同版完整原件与独立校验依据”门槛。只读扫描 NAS4 `xdc-cpt-v1` 的 `raw`、`staging`、`processed`、`processing-v1/v3`、`p_a1/a2` 中四个精确文件名；实际只有8条路径，每个 accession 的 raw/staging 两条路径为**同 device+inode**，没有独立镜像。NAS1 shared 与 NAS7 AI4AI实验数据的有界精确文件名搜索无命中；先前 NAS1/3/5/6/7/8 相关所有者目录也未发现完整命名副本。这些搜索范围有边界，不宣称整个集群绝无私人副本。

2026-10-24 的[新缺口账本](/nas/nas1/shared/wzc-nucleic-source-validation-20261024/atlas-h5ad-same-version-gap-a2.json)由[只读脚本](../../../experiments/20261024-nucleic-source-validation/audit_atlas_same_version_gap.py)复核本地 stat/同inode、旧全文件SHA与HDF5解析错误，并重新 HEAD [EMBL-EBI 官方单细胞实验下载目录](https://www.ebi.ac.uk/gxa/sc/download)对应四个具体实验FTP目录。每个目录当前只列一份同名`.project.h5ad`，无`.md5`/`.sha256`/`.sha512` sidecar；四个官方文件HTTP长度仍均为1,090,293,440 B，ETag/Last-Modified与 Attempt09一致。上游当前同名文件自身也不足HDF5存储EOF，故不能通过同URL重下恢复。

| 实验 | 现存/官方字节 | HDF5声明EOF | 至少缺失字节 | 同版本恢复状态 |
|---|---:|---:|---:|---|
| E-CURD-120 | 1,090,293,440 | 1,284,582,774 | 194,289,334 | ERROR |
| E-CURD-126 | 1,090,293,440 | 2,261,358,018 | 1,171,064,578 | ERROR |
| E-CURD-98 | 1,090,293,440 | 2,774,876,540 | 1,684,583,100 | ERROR |
| E-MTAB-9841 | 1,090,293,440 | 2,028,333,513 | 938,040,073 | ERROR |

下一次恢复需要 EBI 修复后的同实验版本或数据所有者提供**独立于现有hardlink**的完整副本及来源/哈希依据，在NAS1新attempt下载/复制并过G0→HDF5 G1；当前四份维持 `clean_parse=false`。其他MatrixMarket与标签视图可单独使用，但不与缺失H5AD的内容或版本强行等价。

## Attempt 15：Ensembl 116 的1,057条 GTF→FASTA 缺口原因（执行前冻结）

输入采用2026-10-23已冻结的[1,057项缺口账本](/nas/nas8/users/wzc/.local/state/d1-codex-supervision/runs/08/ensembl-gtf-without-fasta.jsonl)，其 SHA-256 `c967946b2cf9e9d3416cc3c0c698f65ddc2287f9cc5b0c1a10b2ae267032b385`，以及 NAS4 同版 Ensembl116 `GTF`、`cdna.all.fa.gz`、`ncrna.fa.gz`、`dna.primary_assembly.fa.gz` 四原件及各自冻结G0 SHA。旧账本已证明反连接1,057、同 stable ID 在两份冻结转录本FASTA中0命中，biotype为TEC 1,038/artifact 19；本次不能把这些现象直接说成发布方排除原因，也不能以去版本、相似名称或剪接猜测补链。

先固定GTF最前20个缺口（均位于原件解压后前3.6 MB）做原文 pilot：按账本保存的**未压缩字节偏移**、原始行SHA、`feature=transcript`、ID/版本、物种/assembly、坐标/链逐项复核，确认偏移语义与字段解析。全量再顺序读GTF到gzip EOF，对所有1,057个 transcript ID 统计其 transcript/exon/CDS等原生feature、原件坐标和版本；分别读同版cDNA/ncRNA的全部原生FASTA header到gzip EOF，作精确 `stable ID+version`、同stable不同version与任何同ID多头的互斥分桶；读primary-assembly DNA原生header以确认23个染色体名称及长度是否覆盖GTF坐标。对每项输出源行定位、原生feature/biotype、版本状态、FASTA实际范围、染色体/坐标状态、是否需要危险规范化及**证据强度**。发布README仅解释文件的声明范围，不据此推断TEC/artifact排除的具体原因。无法从四文件直接证明的发布过滤原因保留为未解释缺口。

只有FASTA实际原生header提供**同stable ID+version**的明确键且物种/assembly一致时，才允许新增 `declared_transcript_sequence_candidate`；若全量仍0命中，则候选0，不能用DNA剪接“重建”当成同版FASTA原件。正式输出放NAS1新attempt并保留所有1,057行，独立脚本核输入/输出SHA、行数、类型分桶、原文定位及固定抽样的GTF/FASTA/DNA头部；GTF及FASTA压缩流必须到EOF。NAS4读盘若持续异常，保留pilot/失败回执而非降格使用G1投影冒充原文。Atlas四H5AD仍维持ERROR隔离。
