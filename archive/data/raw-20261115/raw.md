# 原始数据总表：来源、规模与路径

**2026-11-02 清理更新**：[AlphaFold 47 蛋白组](datasets/alphafold-47-proteomes.md)与[AlphaFold 原始归档分片](datasets/alphafold-original-archives.md)已按用户要求退出保留范围，登记原件、归档副本和对应 L1 产物已清理。Swiss-Prot 与 FoldComp 保留。下方历史大小不代表当前库存。

本页按数据源统一维护用途、历史规模、当前登记路径、范围和状态，是 raw 数据盘点的唯一正本。实际数据保持原位。

[数据集专页](datasets/README.md)覆盖总表中的每条已登记来源；本表统一维护跨来源的数量与路径。

规模基线来自 2026-10-15 登记（上游 registry 最近更新于 2026-09-16）；路径与补充状态来自 2026-10-19 同事 data-wrangle 台账及本机核对。不同时间、单位和范围的数字分别保留，不视为本次全量验收。来源编号 # 对应同事台账，阅读版本、哈希与筛选过程见 [整合记录](../README.md#2026-10-19-同事数据索引整合)。

**当前路径异常（2026-10-30 06:13 UTC）**：[AlphaFold恢复原包](datasets/alphafold-restored-archives.md)三处登记根当前返回ENOENT，原因待核实；该来源的历史大小与路径记录不代表当前仍可访问。依赖方声明的保留约束继续有效。

## 口径

- 仅收原始下载、解包内容、源站响应和原始辅助表。原始公开数据的 Arrow/Parquet 格式及上游 train/valid split 不等于本地训练编码。预测结构属于原始来源，但不是实验测量。
- 2026-10-19 基线保留 **35 个已登记路径条目**，不是 35 个独立数据集；当时 34 个目标 stat 成功，1 个 PermissionError。下表另增 2026-10-21 BioLiP3 专项 1 条，其验收依据单列，不并入基线核对数量。表中的基线“来源可读”沿用台账，没有重新验证全量、内容哈希或子目录权限覆盖。
- 路径仅覆盖表中注明的数据对象；对应 manifest/receipt 用于验收，缓存、控制文件、部署、模型、临时文件及未完成下载不计为原始数据。PARTIAL / BLOCKED 不视为全量可用。
- 历史有来源登记但尚未定位的条目明确写“待定位”；DNA/RNA 的 44 个历史登记文件已于 2026-10-22 在 NAS4 新根完成路径和内容核验，范围见下文专项记录。
- 压缩包、解压副本、同源视图、科学实体和计划恢复范围不可混加。NAS3 ZINC20、NAS2 CrossDocked 的旧落地不再作为首选入口，使用下表中的 NAS5 路径。
- 未下载候选仍单列在 [来源调查](reports/raw_sources_survey_20261015.md)，不混入已落盘库存。

## 磁盘大小统计（2026-10-30）

> 以下为整理前的历史快照，不是当前剩余占用或当前原件路径清单；后续归档、删除与跨池复制不会回写修改这份历史数字。

本轮按已登记来源路径实测大小，覆盖 **41 个来源专页组**（其中 W1 含11个来源，NAS4是聚合目录），不是41个互不重叠的数据集。扫描时间 **2026-10-30T02:52:03Z 至 2026-10-30T03:01:53Z UTC**；H100 本机挂载与 Pro5000 BioLiP3 分开标识。[逐路径字节数 CSV](storage-20261030.csv)保留路径、资源池、文件数、扫描时间、逻辑/分配字节和异常分母。

- **逻辑大小**是常规文件 `st_size` 之和；**分配空间**是 `st_blocks × 512`，按同资源池设备号和 inode 在每个来源组内去重。单位 GiB = 2³⁰ B，1 TiB = 1,024 GiB；小于0.005 GiB可能显示0.00，精确值见CSV。
- 这是**目录占用**：包含目录内回执、索引、未完成文件等辅助内容，不替代后文验收过的原件字节数；原包与展开副本均占磁盘，但不因此成为两份科学数据。未完成文件只按后缀识别，不能据此认定可删。
- 不跟随软链；硬链接在删除最后一个链接前不释放对应数据块。分配空间还不能识别底层共享块、快照、其他目录的硬链接或打开的已删文件，**不等于保证可释放量**。扫描不是原子快照，也没有重新全量哈希。CrossDocked展开目录约5,213万文件，本轮停止了其全目录扫描；历史逻辑大小来自2026-10-25验收清单，未冒充本轮分配空间。
- NAS4总目录与JASPAR等子项有包含关系，其他来源也可能共享文件，因此不把各行相加为全库独立占用；0表示该列未登记对象或读不到，不能解释为来源无数据。路径缺失及权限错误会在备注中标出。

| 来源（点击看范围） | 原件等登记目录 GiB | 展开/工作视图 GiB | 分配空间 GiB | 目录内文件数 | 备注 |
|---|---:|---:|---:|---:|---|
| [AFDB50 作者 v3 聚类映射](datasets/afdb50-v3-cluster-mapping.md) | 2.78 | 0.00 | 2.78 | 3 | 登记路径范围 |
| [AlphaFold 47 蛋白组](datasets/alphafold-47-proteomes.md) | 114.35 | 349.92 | 470.60 | 1,107,272 | 展开仅47个UP目录；原包目录还含Swiss-Prot等 |
| [AlphaFold 原始归档分片](datasets/alphafold-original-archives.md) | 72.97 | 0.00 | 72.99 | 3,056 | 含未完成文件 3.83 GiB |
| [AlphaFold 恢复原包](datasets/alphafold-restored-archives.md) | 2,970.57 | 0.00 | 2,971.95 | 211,685 | 含未完成文件 5.12 GiB |
| [AlphaFold Swiss-Prot CIF v4](datasets/alphafold-swiss-prot-cif-v4.md) | 0.00 | 165.36 | 168.47 | 542,378 | 登记路径范围 |
| [BindingDB](datasets/bindingdb.md) | 0.55 | 8.37 | 8.92 | 2 | 登记路径范围 |
| [BioLiP3](datasets/biolip3.md) | 17.86 | 0.00 | 17.89 | 3,882 | Pro5000；含1,902个下载元数据旁文件 |
| [bioRxiv 官方 API 摘要采集快照](datasets/biorxiv-abstracts-api-partial.md) | 1.01 | 0.00 | 1.04 | 16,095 | 登记路径范围 |
| [bioRxiv / Europe PMC](datasets/biorxiv-europe-pmc.md) | 1.28 | 0.00 | 1.28 | 700 | 登记路径范围 |
| [Europe PMC bioRxiv 有界 API 基准探针](datasets/biorxiv-europepmc-benchmark-probe.md) | 0.04 | 0.00 | 0.04 | 23 | 登记路径范围 |
| [CrossDocked2020 v1.3](datasets/crossdocked2020-v1-3.md) | 53.80 | 未重扫 | 53.80 | 2 | 仅原包本轮实测；展开历史逻辑212.74 GiB、52,127,021文件，分配空间未重扫 |
| [FineFineWeb](datasets/finefineweb.md) | 2,220.24 | 0.00 | 2,220.29 | 5,220 | 登记路径范围 |
| [FineWeb-Edu sample-10BT](datasets/fineweb-edu-sample-10bt.md) | 26.56 | 0.00 | 26.56 | 14 | 登记路径范围 |
| [FoldComp AFDB-v4 D21M](datasets/foldcomp-afdb-v4-d21m.md) | 59.08 | 0.00 | 59.08 | 351 | 登记路径范围 |
| [JASPAR 2026 CORE](datasets/jaspar-2026-core.md) | 0.00 | 0.00 | 0.00 | 3 | 已含在NAS4总目录 |
| [jglaser/binding_affinity](datasets/jglaser-binding-affinity.md) | 0.21 | 0.00 | 0.21 | 1 | 登记路径范围 |
| [MolTextNet](datasets/moltextnet.md) | 5.04 | 0.00 | 5.04 | 2 | 登记路径范围 |
| [NAS4 核酸目录中新增识别的原始来源](datasets/nas4-supplemental.md) | 1,142.80 | 0.00 | 1,140.76 | 19,509 | NAS4 raw全目录；包含JASPAR等子来源，勿与子项相加 |
| [Open-AlphaSeq](datasets/open-alphaseq.md) | 0.04 | 0.00 | 0.04 | 9 | 登记路径范围 |
| [PCQM4Mv2](datasets/pcqm4mv2.md) | 1.45 | 9.08 | 10.53 | 2 | 登记路径范围 |
| [peS2o v3](datasets/pes2o-v3.md) | 111.64 | 0.00 | 111.65 | 196 | 登记路径范围 |
| [PMC / Common Pile](datasets/pmc-common-pile.md) | 42.20 | 153.78 | 195.98 | 34 | 登记路径范围 |
| [PMC OA 官方 XML/TXT（部分采集）](datasets/pmc-oa-xml-txt-partial.md) | 6.75 | 0.00 | 7.69 | 157,518 | 含未完成文件 0.00 GiB |
| [PPIRef](datasets/ppiref.md) | 27.46 | 107.34 | 147.78 | 2,359,340 | 登记路径范围 |
| [Proteina 官方训练索引](datasets/proteina-training-index.md) | 1.44 | 0.00 | 1.44 | 1 | 登记路径范围 |
| [PubChem 全量 2D SDF](datasets/pubchem-2d-sdf.md) | 108.56 | 889.42 | 997.99 | 1,086 | 登记路径范围 |
| [PubChem 3D 单构象](datasets/pubchem-3d.md) | 174.05 | 713.30 | 887.49 | 22,049 | 含未完成文件 0.10 GiB；含September原包、380文件另一下载目录、旧安装与修复视图；非选用样本量 |
| [PubChem CID 辅助表](datasets/pubchem-cid.md) | 6.08 | 39.23 | 45.31 | 11 | 登记路径范围 |
| [PubChem 描述文本](datasets/pubchem-description-text.md) | 0.78 | 0.00 | 0.78 | 431 | 登记路径范围 |
| [PubChem 月度 SDF](datasets/pubchem-monthly-sdf.md) | 0.00 | 1.33 | 1.33 | 242 | 登记路径范围 |
| [PubChemQC JCIM2017 B3LYP](datasets/pubchemqc-jcim2017-b3lyp.md) | 23.27 | 69.96 | 93.23 | 1,433 | 登记路径范围 |
| [PubMed](datasets/pubmed.md) | 65.99 | 468.41 | 534.42 | 3,232 | 登记路径范围 |
| [STITCH](datasets/stitch.md) | 33.54 | 268.09 | 301.64 | 8 | 登记路径范围 |
| [UniProt Swiss-Prot](datasets/uniprot-swiss-prot.md) | 0.65 | 3.92 | 4.57 | 2 | 登记路径范围 |
| [UniProt TrEMBL](datasets/uniprot-trembl.md) | 112.93 | 572.89 | 685.81 | 22 | 登记路径范围 |
| [UniRef50](datasets/uniref50.md) | 8.18 | 15.79 | 23.97 | 2 | 登记路径范围 |
| [USPTO RXN Interleaved](datasets/uspto-rxn-interleaved.md) | 1.44 | 0.00 | 1.45 | 6 | 登记路径范围 |
| [W1 新落地的非蛋白原始来源](datasets/w1-nonprotein.md) | 94.18 | 0.00 | 94.19 | 2,156 | 11个非蛋白来源；含目录内辅助文件 |
| [wwPDB mmCIF](datasets/wwpdb-mmcif.md) | 85.28 | 361.75 | 450.00 | 518,702 | 登记路径范围 |
| [ZINC20 2D](datasets/zinc20-2d.md) | 309.02 | 0.00 | 309.07 | 8,550 | 登记路径范围 |
| [ZINC20 3D](datasets/zinc20-3d.md) | 504.21 | 3,363.44 | 3,868.25 | 99,601 | 含NAS6恢复视图715.24 GiB（逻辑）；NAS5的1,575软链不重复计块；软链未跟随；含未完成文件 0.68 GiB |

删除判断应先看同源原包→展开物的验收记录，再核消费者和重建成本。最大的展开目录优先调查；跨源实体重叠、同名文件和旧版本差异都不能直接判为无用。以上仅统计与调查，本轮未删除数据。

### W1 非蛋白来源明细

以下是上表W1行的组成，不再次累加。精确路径见CSV。

| 来源 | 逻辑 GiB | 分配 GiB | 文件数 |
|---|---:|---:|---:|
| COCONUT | 36.579 | 36.579 | 4 |
| SPICE | 34.905 | 34.905 | 1 |
| PubChem BioAssay | 10.693 | 10.697 | 2,015 |
| ChEMBL | 5.368 | 5.368 | 1 |
| GNPS | 4.050 | 4.050 | 2 |
| ORD | 1.171 | 1.171 | 105 |
| MassBank | 0.782 | 0.782 | 3 |
| ChEBI | 0.514 | 0.514 | 5 |
| Rhea | 0.062 | 0.062 | 4 |
| MoleculeNet | 0.055 | 0.055 | 15 |
| AqSolDB | 0.003 | 0.003 | 1 |

## 文本与文献

| 数据源 / 用途 | 登记规模与范围 | 原始数据路径 | 状态与说明 |
|---|---|---|---|
| #39 · [FineWeb-Edu sample-10BT](datasets/fineweb-edu-sample-10bt.md)<br>通用/教育文本 | 14 个 Parquet；9,672,101 条；物理文件 28,518,193,415 B（2026-10-23 stat） | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/fineweb-edu-10bt` | 固定样本子集，不代表全库；14/14 文件源 SHA、原生索引和独立全源审计已通过，见[来源专页](datasets/fineweb-edu-sample-10bt.md)。 |
| #40 · [FineFineWeb](datasets/finefineweb.md)<br>生物文本；化学文本；医学文本；健康文本 | Biology：86,359,301 条；433.88 GB<br>Chemistry：34,015,312 条；142.96 GB<br>Medical：160,389,012 条；737.93 GB<br>Health：241,014,322 条；1,069.20 GB；5,220 个物理文件合计 2,383,968,495,019 B（2026-10-23 stat） | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/finefineweb` | G1原生索引及独立全源审计通过：5,220/5,220文件、521,777,947条、0失败/隔离；保留源SHA、ID/元数据/原始行字节定位和文本哈希，不复制全文。Health 与 Medical 有重叠风险，仍分别保留，未合并。 |
| #41 · [PMC / Common Pile](datasets/pmc-common-pile.md)<br>生物医学全文 | 17 个 JSONL；165,123,099,723 B（2026-10-23 stat）；4,068,867 条，其中 4,052,175 条有正文 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pmc-commonpile` | 固定快照；17/17 展开源 SHA 与 G1 独立审计通过，同源压缩包17/17的SHA、gzip EOF/CRC和解压内容也已核对，见[来源专页](datasets/pmc-common-pile.md)。 |
| #42 · [peS2o v3](datasets/pes2o-v3.md)<br>S2ORC 全文与 S2AG 标题/摘要 | 同一批196个ZST；119,877,529,563 B；45,200,821条由 `source` 精确分为S2ORC 11,063,281与S2AG 34,137,540；train/valid原split保留 | `/nas/nas3/jiaxianyan/RSI-BioMatrix-data/pes2o-v3` | 两个旧登记分母合计恰与全量G1一致；196文件分组及12个原始ZST首/中/尾抽核通过。旧“S2AG缺路径”由目录名搜索误判，关联仍需分视图验收。 |
| #42 · [PubMed](datasets/pubmed.md)<br>文献摘要/索引 | 1,334 baseline + 282 update XML；41,088,825 条历史登记记录；当前展开 XML 物理视图 502,949,121,207 B（2026-10-23 stat） | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubmed` | 1,616/1,616 同源压缩包已通过gzip EOF/CRC及与展开XML逐包SHA对账；G1独立审计计45,381,416条，和历史记录基线的差异仍需解释。旧469G台账口径不明，不与当前字节直接比较，见[来源专页](datasets/pubmed.md)。 |
| #42 · [bioRxiv / Europe PMC](datasets/biorxiv-europe-pmc.md)<br>预印本摘要 | 349,072 条历史查询记录；当前 `pages/` 有 700 个 JSON（响应和回执），共 1,371,938,313 B（2026-10-23 stat） | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/europepmc-biorxiv-v1/pages` | 只登记上游分页响应，不是全文；700/700响应/回执文件的SHA与G1原生摘要解析均已独立审计，见[来源专页](datasets/biorxiv-europe-pmc.md)。 |
| 新发现 · [bioRxiv API 摘要采集快照](datasets/biorxiv-abstracts-api-partial.md) | 155/155 个计划月窗；旧 308 页加新 15,787 页，共 16,095 原始 JSON 页、1,081,549,562 B；480,700 次记录出现、480,603 个 DOI+version 字面键 | 旧页 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/biorxiv-abstracts-v1/raw`；新页 `/nas/nas8/users/wzc/audits/d1-biorxiv-api-increment-20261025/increment-pages` | 本次捕获范围逐页 SHA、分页分母和原生记录多重集独立 PASS；92 个重复键组保留 189 次出现及字段差异。动态 API 无发布方不可变包哈希，跨源身份和全文未通过。[来源专页](datasets/biorxiv-abstracts-api-partial.md)。 |
| 新发现 · [Europe PMC bioRxiv 基准探针](datasets/biorxiv-europepmc-benchmark-probe.md) | 23个已落地文件/21个API响应、10,040条记录出现次数；原状态明确 `complete_dataset=false` | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/benchmarks/europepmc-biorxiv-20260911-v1` | 有界诊断视图，G0文件SHA和G1显式ID/DOI已独立复读；标识符覆盖正式Europe PMC视图，字段/摘要等价未验收，不能另计完整论文来源。 |
| 新发现 · [PMC OA XML/TXT 部分采集](datasets/pmc-oa-xml-txt-partial.md) | 已落地51,156个done版本、153,468个JSON/XML/TXT、7,241,861,711 B；队列仍有9,262,561 pending | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pmc-oa-v1/articles` | 仅对done原件全量核路径和SHA；与 Common Pile 有33,677个PMCID重叠、16,075个本视图PMCID未命中，非完整PMC OA来源。当前采集暂停，不把pending算作原件。 |

## 蛋白质与结构

| 数据源 / 用途 | 登记规模与范围 | 原始数据路径 | 状态与说明 |
|---|---|---|---|
| #36 · [UniRef50](datasets/uniref50.md)<br>蛋白代表序列 | 38,840,027 条；12.1828B 残基 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/uniref50` | 来源可读 / 路径存在。<br>UniProt 2026_03 FASTA；字节数未在该登记条目给出。 |
| #37 · [UniProt Swiss-Prot](datasets/uniprot-swiss-prot.md)<br>reviewed 序列及注释 | 冻结 DAT 来源；575,748 条；历史登记 487,476 条不同序列 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/swissprot` | 2026-10-22：原 DAT 4,209,346,516 B / 575,748 条完整解析及独立 Biopython 对照通过，见[原源验收](/nas/nas7/AI4AI/experiments/data/20261022_raw_entity_foundation/uniprot-dat-streaming-v3/RESULT.md)。<br>序列表示和原生编号不自动等于生物实体；次级 accession 可指向多个记录。压缩字节数未登记。 |
| #37 · [UniProt TrEMBL](datasets/uniprot-trembl.md)<br>unreviewed 序列及注释 | 2026_03，11 个分类包；121.25 GB 压缩 / 615.13 GB DAT；149,430,635 条 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/trembl` | 11 件 NAS6 原始 gzip（121,252,815,163 B）到 NAS5 11 件 DAT（615,133,536,651 B）全流字节一致，独立终审通过；第 02 层限定 READY_VIEW。压缩与解压值同源，不相加。 |
| #38 · [wwPDB mmCIF](datasets/wwpdb-mmcif.md)<br>实验结构 | 冻结 mmCIF 清单 259,351 个文件；91.57 GB 压缩 | NAS6 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/pdb-mmcif` → NAS5 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/wwpdb` | 来源原包 259,351 件 gzip 与工作 mmCIF 逐字节映射及独立终审通过；259,351条mmCIF来源原生解析和显式`_struct_ref*`投影的全量闭合及独立审计通过；128处accession冲突、45处区间异常待复核。该证据不建立跨来源身份，不包含AlphaFold预测结构。 |
| #19 · [AlphaFold Swiss-Prot CIF v4](datasets/alphafold-swiss-prot-cif-v4.md)<br>预测蛋白结构 | 2026-10-19 来源登记：542,378 CIF / 167G，部分集合。 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/afdb-common/swissprot_cif_v4` | PARTIAL / 路径存在。预测结构、部分集合；不是实验结构或 AFDB 全库。 |
| #20 · [AlphaFold 47 蛋白组](datasets/alphafold-47-proteomes.md)<br>预测蛋白结构 | 2026-10-19 来源登记：553,612 对 CIF+PDB；47 个 UP* 子目录。父目录 515 GiB 包含其他集合，不作为本条独立体量。 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/afdb-common` | 47 件 NAS6 原始 tar（83,311,220,224 B）至 NAS5 1,107,224 件 CIF/PDB（375,722,683,058 B）全量成员内容映射通过，终审复核清单并独立抽读 141 件；第 02 层限定 READY_VIEW。结构质量与全局身份仍未验收。 |
| #17 · [Proteina 官方训练索引](datasets/proteina-training-index.md)<br>上游采样索引/元数据 | 2026-10-19 来源登记：20,874,485 ID、2,094,880 reps、588,318 d_FS；ZIP 1,545,066,921 B。 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/proteina-training-data-indices-v1.0/proteina_training_data_indices.zip` | 来源可读 / 路径存在。上游发布的索引压缩包，非结构坐标库；receipt/inspection 是证据，不计数据。 |
| #21 · [AlphaFold 原始归档分片](datasets/alphafold-original-archives.md)<br>预测结构 | 三机对象树1,520项 / 74,236,965,376 B；全量source.tar内容SHA与download.json声明相符。旧 48 包 / 122,782,310,912 B 是另一套 EBI v4 交付，不属于这批 GCS 文件分母。 | `/nas/nas2/jiaxianyan/RSI-BioMatrix-afdb-raw-v1/objects`<br>`/nas/nas3/jiaxianyan/RSI-BioMatrix-afdb-raw-v1/objects`<br>`/nas/nas4/jiaxianyan/RSI-BioMatrix-afdb-raw-v1/objects` | 当前 GCS 原件第 01 层 READY_LOCAL：1,520/1,520 全 SHA；成员和已安装 CIF/confidence/PAE 已完成全量来源内审计。GCS 发布方字节身份、全 AFDB 覆盖、accession 与预测质量另验。恢复视图单列，不作为新增来源。 |
| #22 · [AlphaFold 恢复原包](datasets/alphafold-restored-archives.md)<br>恢复已编码对象的原始归档 | 历史计划范围 178,933 包 / 4.561 TB，按固定对象/generation；不是完成量 | `/nas/nas2/jiaxianyan/RSI-BioMatrix-afdb-restore-encoded-v1/objects`<br>`/nas/nas3/jiaxianyan/RSI-BioMatrix-afdb-restore-encoded-v1/objects`<br>`/nas/nas4/jiaxianyan/RSI-BioMatrix-afdb-restore-encoded-v1/objects` | PARTIAL / 路径存在。仅 manifest/receipt 成功确认的原始归档；排除 .part、临时文件。 三机存放同一来源的不同分片；来源报告零重合，不按三份副本计数。三机105,816项恢复对象已核验，合计3,184,087,244,288 B；pending计划身份与旧heartbeat字节差仍待控制面清单核对。恢复视图不与原始归档相加。 |
| #23 · [FoldComp AFDB-v4 D21M](datasets/foldcomp-afdb-v4-d21m.md)<br>压缩蛋白预测结构 | 340 个 Parquet shard 合计 17,016,219 行 / 48,146,919,489 B；blob压缩载荷逐行读取闭合，累计47,925,494,371 B。索引行是不同分母。 | `/nas/nas7/lsz/external/foldcomp-afdb-v4-d21m-missing` | 已安装 340 个 Parquet/17,016,219 个 FCMP 载荷的 G1、全量原生解码和独立复读通过；214,683,829 行 index/lookup 全审并与已安装载荷直接联查。发布方约 1.101 TB 原生主体未全量验字节，跨源 AFDB 身份和训练准入仍 HOLD。见[限定终审](/nas/nas8/users/wzc/audits/d1-foldcomp-l3-scope-20261025/scope-recommendation-v2.json)。 |
| [AFDB50 作者 v3 聚类映射](datasets/afdb50-v3-cluster-mapping.md)<br>辅助聚类元数据 | 3 张表；2,987,295,680 B（约 2.99 GB） | `/nas/nas3/jiaxianyan/RSI-BioMatrix-dedup-v1/afdb-cluster-reuse-v1/raw/` 三份 `.tsv.gz` 原件 | 已定位作者v3三表；当前全SHA与历史下载回执一致，独立G1三表逐行列宽、行数及gzip EOF/CRC通过。发布方无可比对哈希；v3聚类标签与本地v4结构关联未验。同根Parquet是本地加工。 |

## 分子与化学

| 数据源 / 用途 | 登记规模与范围 | 原始数据路径 | 状态与说明 |
|---|---|---|---|
| #34 · [PubChem 全量 2D SDF](datasets/pubchem-2d-sdf.md)<br>化合物结构/属性 | 本地冻结原件 359 件 gzip，116,564,471,565 B；展开 359 件 SDF，955,007,325,198 B | NAS6 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/pubchem/compound-full-2026-09-11` → NAS5 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-2d` | 第 01 层仅 `READY_LOCAL`；359/359 件原件→展开 SDF 全流字节等值、gzip CRC/EOF 与 G1 SHA 独立验收通过，第 02 层限定 `READY_VIEW`。官网当日 MD5、42,525 条结构 review 和化学身份另验。 |
| #35 · [PubChem 3D 单构象](datasets/pubchem-3d.md)<br>3D 分子构象 | September 冻结原包 7,127 件、178,380,513,687 B；选用 SDF 7,127 件、738,654,151,798 B，101,868,033 原生记录。 | `/nas/nas4/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-3d-installed`（6,843 件等值视图）<br>`/nas/nas4/users/wzc/d1-pubchem3d-sep2026-frozen-correction-20261025`（284 件修复视图） | 第 02–04 层的 September 选用范围已独立验收；旧 October 尾段 284 件及其 101,868,439 行历史索引保留但不进入统一 September 入口。2,836 条 review 与跨源化学身份、训练准入另验；不代表 PubChem 3D 官方全库。 |
| #48 · [PubChem 月度 SDF](datasets/pubchem-monthly-sdf.md)<br>月度增量/关联 | 2026-09 冻结增量；242 包；0.192 GB | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-monthly` | 来源可读 / 路径存在。<br>与全量 2D SDF 是不同时间/用途视图，不能无条件累加成独立化合物量。 |
| #48 · [PubChem CID 辅助表](datasets/pubchem-cid.md)<br>SMILES、IUPAC、Title、Date、Synonym、PMID 辅助表 | 5 张新快照表 + 1 张保留的 CID-PMID 表 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-cid-current`<br>`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pubchem-cid-pmid-retained` | 六件 NAS6 原始 gzip（6,854,006,170 B）与六张 NAS5 表（42,122,853,656 B）已逐字节对上；六表共 667,549,382 原生行的已安装范围有独立审计。第 01 层仅 READY_LOCAL、第 02 层 READY_VIEW；五张 2026 current 与保留 2025 CID-PMID 不是共同发布快照，第三字段及跨快照身份仍 HOLD。[来源范围与审计](datasets/pubchem-cid.md)。 |
| [PubChem 描述文本](datasets/pubchem-description-text.md)<br>化合物自然语言描述 | 431 页；833,034,315 B；430,202 annotations；430,588 描述字符串；335,951 unique linked CID | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/pubchem-descriptions-v1/raw` | 官方 PUG View endpoint 的2026-09-11原始响应快照；逐页SHA与接收回执一致。G1规则解析及独立逐条审计通过，0隔离；未做语义清洗。 |
| [MolTextNet](datasets/moltextnet.md)<br>分子—描述配对 | 2,474,584 条；5,415,147,110 B JSONL；HF revision `7034d3bdeb2566b9219cf718de55b0ef1e721572` | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/raw/moltextnet` | 原始JSONL与固定revision的LFS SHA一致；G1规则解析与独立逐行回读审计均通过，2,474,584行、0隔离。 |
| #47 · [PCQM4Mv2](datasets/pcqm4mv2.md)<br>DFT 训练构象 | 3,378,606 条；1.56 GB 压缩包 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/pcqm4mv2/pcqm4m-v2-train.sdf` | 官方 train SDF EOF实测3,378,606条，源SHA与输出行数独立审计通过；3,378,550通过、56条严格解析隔离，旧3,378,006台账差异已解释，见[来源专页](datasets/pcqm4mv2.md)。不补造测试/验证集坐标。 |
| #47 · [PubChemQC JCIM2017 B3LYP](datasets/pubchemqc-jcim2017-b3lyp.md)<br>量化化学数据库 | 24.99 GB 接收原包；历史数据库解析范围 3,982,415 行 | NAS6 `RSI-BioMatrix-data/pubchemqc/b3lyp-jcim2017/` 下的 `.tar.xz` 原包；NAS5 `RSI-BioMatrix-unpacked/data/pubchemqc` 为解包视图 | 接收原包完整SHA-256与历史传输回执及项目官方发布值一致，发布原件G0通过；原生数据库记录全量G1仍待验。完整绝对路径见来源卡片。 |
| #33 · [ZINC20 2D](datasets/zinc20-2d.md)<br>可采购/筛选化合物 | 冻结 121 个 tranche；8,550 个文件；331.81 GB | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/2D`（压缩原件） | 来源可读 / 路径存在。冻结 121 tranche 的压缩来源；与 3D 的实体有重叠。<br>2D SDF/SMILES 来源。 |
| #32 · [ZINC20 3D](datasets/zinc20-3d.md)<br>docking-ready 3D 分子 | 同一 tranche 范围；49,799 个包；541.39 GB；另记录 7 个空 tranche | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/3D`（压缩原件）<br>`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/zinc20-3d`（解包数据） | 冻结压缩原件 49,799/49,799 已完成来源及规则解析审计；当前 49,799 个完整 SDF 均与原包解压内容逐字节一致，历史冻结时的 2,806 个 archive-only 已作为后补视图另验；三个 partial sidecar 排除，见[来源专页](datasets/zinc20-3d.md)和[独立终审](/nas/nas8/users/wzc/audits/d1-l2-zinc20-3d-20261025/independent-acceptance.json)。压缩与展开不重复计量；与 2D 的科学实体身份另验。 |

## 跨实体、结合与反应数据

| 数据源 / 用途 | 登记规模与范围 | 原始数据路径 | 状态与说明 |
|---|---|---|---|
| #46 · [BindingDB](datasets/bindingdb.md)<br>配体—靶标亲和力 | `BindingDB_All_202609_tsv.zip` 约 0.594 GB；TSV 解压约 8.985 GB | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/bindingdb` | 来源可读 / 路径存在。<br>压缩与展开为同一快照。 |
| #45 · [STITCH](datasets/stitch.md)<br>化学物—蛋白相互作用及映射 | 冻结清单 4 个文件；实测 287,864,706,853 B；历史登记 36.02 GB | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/stitch` | 四表源字节及G1输出独立审计通过；历史登记规模少251,844,706,853 B，版本/口径差异未解释，见[来源专页](datasets/stitch.md)。 |
| [jglaser/binding_affinity](datasets/jglaser-binding-affinity.md)<br>结合亲和力 | 固定官方 commit 的 `data/all.parquet`；1,836,729条 | H100-NAS1 固定版本新快照，精确路径见专页 | 227,593,647 B，发布者 LFS SHA 与本地全文件 SHA 一致；独立 Parquet EOF/行数审计通过。新快照不证明旧 D0 内容同一；配体/实验身份尚未验收。 |
| [Open-AlphaSeq](datasets/open-alphaseq.md)<br>蛋白结合实验 | 固定官方 commit 的9个配置；1,705,908条 | H100-NAS1 固定版本新快照，九个精确路径见专页 | 44,292,448 B，九文件 LFS SHA 与本地全文件 SHA 一致；独立 Parquet EOF/行数审计通过。新快照不证明旧 D0 内容同一；蛋白/PPI 关系暂缓。 |
| #43 · [CrossDocked2020 v1.3](datasets/crossdocked2020-v1-3.md)<br>蛋白—配体 docking poses | 原始坐标包 + types 包；57.77 GB | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked` | NAS5/NAS2 坐标目录为互补解包视图，不重复计源。`.types` 的 42 个输入文件和 656,885,046 个受体/配体路径已完成全源解析与路径存在性审计；坐标/生物学质量仍待验收。 |
| BioLiP3 · 蛋白—配体实验结构（2026-10-21 专项） | 1976 份原始压缩包 + 4 份注释/说明；19,179,762,193 压缩 bytes | Pro5000：`/nas/nas5/yjx/scinetics-unified-tokenizer/data/biolip3/raw-20261021/files/` | 原始下载清单、1,976包member manifest、989,058条原注释member-key join，以及全量1,223,117个PDB/ENT候选的坐标语法/链事实解析均已独立审计通过。chain注释语义、重编码与科学身份仍待关系核验。此路径在独立 Pro5000 存储，不是当前集群同名 NAS5。495,015对蛋白—小分子候选和读取缓存见 [BioLiP3 note](datasets/biolip3.md)，不作为原始下载重复计量。 |
| #44 · [PPIRef](datasets/ppiref.md)<br>蛋白—蛋白复合物 | Zenodo 14845086 三件 ZIP，29,481,780,048 B；展开 2,359,337 成员，115,252,683,636 B | NAS6 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/ppiref` → NAS5 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref` | 三件官方 MD5/大小与当前原件相符；原包到展开成员全量逐字节/CRC、G1 SHA 和独立终审通过。三个结构版本不当作独立蛋白相互作用真值。 |
| #50 · [USPTO RXN Interleaved](datasets/uspto-rxn-interleaved.md)<br>专利反应/交错语料 | 4 个 Arrow + 2 个元数据文件；1,588,709 条；全部物理文件 1,551,511,748 B（2026-10-23 stat） | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/uspto/USPTO_RXN_Interleaved/Interleaved` | 上游交付 Arrow，不是本地 CPT token 产物，也不是原始专利 XML。G1 原生行定位已全量解析并独立逐行核验；详见 D1 私有覆盖清单。 |

## DNA / RNA 原始来源（2026-10-22 路径恢复核验）

用户提供的新根目录 `/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1` 已定位。历史根目录 `/nas/nas3/dongchuxie/xdc-cpt-v1` 下登记的 **44 个文件全部在新根下按相同相对路径找到**；逐文件大小、完整 SHA256 均与历史审计一致，读取前后 stat 未变，共 **13,665,991,879 bytes**。这证明这 44 个文件内容一致，不证明整个目录搬迁历史或全库完整性。

普通 wzc 账号读取受限，本次使用现有 sudo 只读权限核验，未调整权限、移动数据或改动运行中的管线。普通 worker 尚不能据此视为可直接读取。历史快照原路径保持不变；后续读取可使用 [逐文件路径映射](xdc-source-path-map-20261022.csv)，证据见 [完整核验回执](xdc-relocation-audit-20261022.json)。

| 来源 | 本轮核验文件数（含说明及校验文件） | 后续实体关联入口 |
|---|---:|---|
| Ensembl 116 human GRCh38 | 14 | FASTA 序列标识与 GTF 的 gene/transcript、坐标、链方向 |
| RNAcentral 27.0 active | 4 | RNA 序列与来源标识；不能默认全部为人源 |
| Rfam 15.1 | 8 | RNA 家族、比对成员与区域；家族不等同单条 RNA 实体 |
| SILVA 138.1 | 6 | rRNA 序列及分类来源；保留跨物种属性 |
| ENCODE SCREEN Registry V4 GRCh38 | 2 | 调控区间、assembly、染色体、坐标；与基因的关系须有证据 |
| FANTOM5 human hg19 | 7 | CAGE/enhancer 区间与表达矩阵；hg19 不与 GRCh38 直接合并 |
| [JASPAR 2026 CORE](datasets/jaspar-2026-core.md) | 3 | PFM及SQL原生来源表；motif—蛋白accession只作为待外部核验的候选关系 |

以上是已验证来源文件及拟采用的解析入口，尚未表示本轮完成记录级解析、实体关联或训练数据转换。

**Ensembl 116发布身份补证（2026-10-24）：**四个核心FASTA/GTF原件分别按[官方release-116 CHECKSUMS](https://ftp.ensembl.org/pub/release-116/)的BSD `sum -r`值及KiB块数匹配；四份官方CHECKSUMS文本与本地副本逐字节一致。[逐文件审计回执](/nas/nas8/users/wzc/audits/ensembl-116-official-checksums-20261024.json)仅覆盖这四个核心数据文件，未覆盖同目录其他README/metadata；BSD校验不是SHA-256，不将其强度说成密码学哈希。

该目录还包含 `raw/human-dna`、`raw/human-rna`、`staging`、`processed` 等对象。原交接文档 `XDC_HUMAN_DNA_RNA_GUIDE.md`（2026-09-25）声明人源 DNA 1,023 文件 / 751,632,909,084 bytes、人源 RNA 18,359 文件 / 461,543,627,385 bytes，采用硬链接交付，历史状态为 delivered_fast（当时未全量 SHA256）。它们是聚合交付视图，**不能与独立来源相加**；本轮NAS4全目录内容哈希的范围已包含这两份视图。

**2026-10-23补充G0登记：**对新根 `raw/` 只读遍历得到19,509个常规文件、1,227,075,372,073个逻辑路径字节，读取目录错误0。`human-dna`和`human-rna`的文件数、逐路径字节与各自交付manifest全部一致，缺失/额外/大小不符均0；先前44文件的路径及大小也一致。发现24组跨路径硬链接，说明交付视图和独立源目录有重复入口。随后19,509个文件的本地SHA256全部计算完成，1,000项上游MD5全部匹配；独立清单对账差异0，13项跨来源样本重算SHA匹配。此结论仅覆盖当前落盘的`raw/`路径；18,509项没有可核对的上游MD5，也未因此完成各源G1解析。[固定inventory摘要](nas4-inventory-20261023.json)记录目录分母，[补充来源登记](datasets/nas4-supplemental.md)列出新增来源。

原始目录还包含此前42项文档未单列的Azimuth附带数据、DeepSTARR Zenodo和EPDnew human；交付manifest另指向Change-seq、ENA DeepSTARR、Expression Atlas及三个RNAGenesis UTR GSM来源。Expression Atlas子集18,354文件、461,222,218,544 B已在NAS4冻结G0 SHA清单闭合，76文件大小/格式分层pilot完成。串行前缀及node-3/node-16的8-worker分片已聚合到18,354条唯一文件回执：5个旧h5ad解析错误被修复记录替换；另有4个原始h5ad对象内部截断，保留为ERROR；529个MatrixMarket文件均完整读到EOF且逐文件entries与声明nnz相符。独立审计的coverage/账本一致性通过：18,354/18,354文件和461,222,218,544 B闭合，native-ID独立gzip计数442,376,123行一致，55个固定样本通过；4个原始h5ad文件的stored_eof超过物理EOF，保留ERROR，clean_parse=false。不能标记全部文件成功解析或生物身份验收。详见[补充来源登记](datasets/nas4-supplemental.md)及[G1计划与回执](../../../experiments/20261023-expression-atlas-g1/PLAN.md)；未据同实验或相同shape宣称生物身份或数值等价。`staging/`与`processed/`先核对性质，不直接算新增raw。

## NAS1 W1 新落地原始来源

2026-10-24 发现 [W1 非蛋白原始来源](datasets/w1-nonprotein.md) 尚未进入旧53项工作队列：ChEBI、COCONUT、SPICE、MassBank、GNPS、AqSolDB、MoleculeNet、ChEMBL、PubChem BioAssay、ORD、Rhea 共11个来源ID。冻结下载清单中的2,156个非蛋白文件，owner目录现存2,155个均通过独立内容哈希复核。2026-10-25 将 SPICE 完整恢复文件正式登记为其唯一 HDF5 的当前原件路径；[再次全读及 Zenodo 2.0.1 文件 MD5/大小/版本对账](/nas/nas8/users/wzc/audits/d1-layer1-hold-closure-20261025/spice-path-remap.json)通过，旧 owner 落点仍缺失但不再是当前交付路径。SPICE 全量 G1 和独立审计覆盖113,986组/2,008,126构象，其中122组review。每个文件的绝对路径、大小、回执、分母和阶段范围在专页及其逐文件账本中，不把旧登记数视作全库分母。W1同批 ProteinGym/PLINDER 属评测holdout，不能作为训练原件；蛋白相关来源本轮暂缓。

## 数量与位置边界

压缩包、解压副本、同源不同视图以及计划恢复范围不能直接加总。本页新增按登记目录实测的逻辑大小与分配空间，见[磁盘大小统计](#磁盘大小统计2026-10-30)；不将混合口径行相加为独立来源总量。

MolTextNet 与 PubChem 描述已有独立、精确的原始文件路径和 G0 清单；peS2o 的 S2ORC/S2AG 视图现已在同一批原包内按 `source` 核清。jglaser/binding_affinity 与 Open-AlphaSeq 已在 NAS1 按官方固定 commit 建新快照，不能据此证明历史 D0 的原件身份；AFDB50 作者v3三张原始映射表已在NAS3定位并与历史接收回执核对。PCQM4Mv2 的旧数量 3,378,606 与新位置台账 3,378,006 的差异已由来源卡片与EOF实测解释。

## 后续查找入口

- 下载来源和版本选择：[`data-preparation/DOWNLOAD_METHODS.md`](/nas/nas6/jiaxianyan/RSI-BioMatrix/data-preparation/DOWNLOAD_METHODS.md)
- 数据集规模、类别和证据索引：[`data-preparation/dataset-analysis-standard-v1/registry.json`](/nas/nas6/jiaxianyan/RSI-BioMatrix/data-preparation/dataset-analysis-standard-v1/registry.json)
- 蛋白来源说明：[`data-preparation/PROTEIN_DATA_USAGE.md`](/nas/nas6/jiaxianyan/RSI-BioMatrix/data-preparation/PROTEIN_DATA_USAGE.md)
- 分子来源与处理范围：[`data-preparation/CPT_PAPER_PROCESSING_SPEC_20260913.md`](/nas/nas6/jiaxianyan/RSI-BioMatrix/data-preparation/CPT_PAPER_PROCESSING_SPEC_20260913.md)
- 跨实体来源说明：[`data-preparation/CROSS_ENTITY_DATA_USAGE.md`](/nas/nas6/jiaxianyan/RSI-BioMatrix/data-preparation/CROSS_ENTITY_DATA_USAGE.md)
