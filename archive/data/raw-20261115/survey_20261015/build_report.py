from pathlib import Path
import csv,json,hashlib,collections
root=Path(__file__).resolve().parent.parent
# 每行是一个调查工作项，不是一个互不重叠的科学数据集。
raw='''新增|文本|OpenAlex|P1|2026-09 快照；约 6.26 亿跨实体记录，works 约 4.76 亿（含 XPAC）|JSONL 约 745 GB；Parquet 约 770 GB，二选一|公开快照|https://help.openalex.org/access/snapshot/|文献元数据、引用图；不是论文全文。不同实体不能都当论文。
新增|文本|arXiv bulk|P2|论文 PDF 与 TeX/source；以当前 manifest 为准|官方 2025-04 历史约 9.2 TB；不是 2026 现值|AWS Requester Pays，需账户并付传输费|https://info.arxiv.org/help/bulk_data_s3.html|与 peS2o 文本重叠；新增版式、源文件与版本。分别保存 PDF/source manifest。
新增|文本|FinePDFs|P2|475,019,140 文档；约 2.919 万亿 token|数据卡约 3.65 TB|公开 Hugging Face|https://huggingface.co/datasets/HuggingFaceFW/finepdfs|多语种通用 PDF，不全是科研资料；与网页、论文语料去重。
新增|蛋白|MGnify proteins|P2|2026_07 门户计数 1,661,142,385；对象口径须随 release 核对|待 FTP manifest 汇总|公开下载/API|https://www.ebi.ac.uk/metagenomics/proteins/|宏基因组序列；全序列与聚类代表分开登记，不能跨版本直接比较门户计数。
新增|蛋白|ESM Metagenomic Atlas|P2|v0 约 6.17 亿预测结构；v2023_02 元数据 773,846,840 行|v0 约 15 TB；高置信聚类子集约 1 TB|公开批量归档|https://github.com/facebookresearch/esm/blob/main/scripts/atlas/README.md|元数据行不等于存在结构的条目；检查空 pLDDT 和长度限制。预测结构非实验结构。
新增|蛋白|InterPro / Pfam|P0|结构域、家族、HMM、蛋白功能映射|待版本 manifest 汇总|公开 FTP|https://interpro-documentation.readthedocs.io/en/latest/download.html|一个来源家族；与 UniProt 序列重叠，补功能标注。InterProScan 软件不计数据。
新增|蛋白|GO / GOA|P0|本体及 GAF/GPAD/GPI 注释|待版本 manifest 汇总|公开版本下载|https://www.geneontology.org/docs/download-go-annotations/|保留证据代码，区分实验与自动推断；本体和注释是不同对象。
新增|蛋白|ProteinGym|P0|约 270 万 missense 变体/217 DMS assays；约 30 万 indel/74 assays|待所选 release 文件汇总|公开归档|https://github.com/OATML-Markslab/ProteinGym|实验变异效应和评测划分；变体数不能当蛋白数，临床子集另列。
新增|蛋白|AlphaMissense|P1|约 7100 万人类 missense 变体预测|待下载对象汇总|公开预测表|https://github.com/google-deepmind/alphamissense|模型预测标签，不是新增实测数据；按基因、蛋白及变体去重。
新增|蛋白|BMRB|P1|生物大分子 NMR 化学位移、约束及代谢组数据|待 rsync 清单汇总|公开 rsync|https://bmrb.io/data_library/rsync.shtml|补充 PDB 结构之外的实验观测；蛋白与小分子档案分别登记。
新增|分子|PubChem Substance|P1|SID 原始提交记录及来源关系|待 FTP manifest 汇总|公开 FTP|https://pubchem.ncbi.nlm.nih.gov/assay/assaydownload.cgi|Compound 的 CID 标准化结果不能代替 depositor/SID 原始信息。
新增|分子|ChEBI|P0|化学实体、本体、结构及交叉引用|待版本文件汇总|公开 SQL/SDF/OBO/OWL|https://www.ebi.ac.uk/chebi/downloads|结构与 PubChem 重叠；本体层次和实体关系是主要补充。
新增|分子|SureChEMBL|P1|专利化合物及化合物—专利关联|待 Parquet 清单汇总|公开批量发布|https://www.ebi.ac.uk/about/news/updates-from-data-resources/surechembl-2-0-is-here/|按官方新批量接口冻结快照；不同法域统计可能重叠。
新增|分子|COCONUT|P0|2026-10 天然产物数据库|完整 SQL 31.91 GB；2D SDF zip 691.7 MB；3D zip 305.3 MB；CSV 207.9 MB|公开，CC0|https://coconut.naturalproducts.net/download|SQL 包含 active/inactive 等信息；其他格式不是独立分子库。3D 为 RDKit 生成且未能量最小化。
新增|分子|ZINC22|P2|门户标称约 549 亿 2D、59 亿 3D 分子|全库字节数待分片清单核算|公开批量脚本；大规模再分发需按条款|https://cartblanche.docking.org/|目录规模不等于已验证可下载对象数；与 ZINC20 重叠。wget/rsync/Globus 路径按官方说明。
新增|分子|PubChemQC PM6|P2|v2.0.0；约 2.21 亿级计算条目|作者说明原始输入/输出超过 20 TB|作者公开归档，CC BY 4.0|https://nakatamaho.riken.jp/pubchemqc.riken.jp/pm6_datasets.html|电子状态与子集有重叠，不全是独立分子；与现有 JCIM2017 不同计算版本。
新增|分子|PubChemQC B3LYP//PM6|P2|约 8600 万分子；与 JCIM2017 不同版本|原始 GAMESS 两部分各约 25 TB，共约 50 TB|作者公开归档|https://nakatamaho.riken.jp/pubchemqc.riken.jp/b3lyp_pm6_datasets.html|完整原始输出、JSON、数据库为不同保存层次；五个子集不能再加到全量。
新增|分子|QMugs|P1|超过 66.5 万分子、约 200 万构象|含波函数的解压体积超过 7 TB；压缩量待核对|作者公开数据归档|https://arxiv.org/abs/2107.00367|只取结构/标量与完整波函数的预算差别很大；数据 DOI 10.6084/m9.figshare.13235381。
新增|分子|GEOM|P1|约 3700 万构象、超过 45 万分子|待 Harvard Dataverse 文件清单汇总|公开归档|https://github.com/learningmatter-mit/geom|QM9/Drugs 子集；构象数不能当分子数，与 QM9/ChEMBL 化合物有重叠。
新增|分子|SPICE|P0|2.0.1；约 200 万构象级量化计算|HDF5 37.5 GB|公开 Zenodo|https://zenodo.org/records/10975225|数据文件与软件归档不同；包含能量/梯度等，保留原始单位与构象身份。
新增|分子|QCML|P2|TFDS 1.0.0；1720 万分子图、3350 万 DFT、147 亿半经验计算|TB 级配置标称小计约 517 TB，另有 GB 项；单独 dft_force_field 约 18 GB|公开 GCS / TFDS|https://zenodo.org/records/14859804|入口 gs://qcml-datasets/tfds/；Zenodo 本身只有小型说明附件。各属性配置重复对应同批计算，不能按样本相加。
新增|分子|MassBank|P0|2026.03 质谱库|JSON 534,488,171 B；两种 MSP 为其他格式|公开 GitHub release|https://github.com/MassBank/MassBank-data/releases/tag/2026.03|谱图不是独立化合物；与 MoNA/GNPS 收录存在交集。
新增|分子|MoNA|P0|门户浏览计数 3,601,153 spectra|待当前导出清单汇总|公开谱库下载|https://mona.fiehnlab.ucdavis.edu/spectra/browse|下载页 /downloads；保留实测/计算、离子化模式和碰撞能量，避免跨库重复。
新增|分子|GNPS spectral libraries|P0|公开参考谱库及注释|待所选 library 清单汇总|公开谱库下载|https://ccms-ucsd.github.io/GNPSDocumentation/gnpslibraries/|参考谱库全量不等于 MassIVE 所有原始实验数据；先冻结 library 范围。
新增|分子|AqSolDB|P0|9,982 化合物；整合 9 个水溶解度来源|小型表格，字节数待归档核对|公开 Dataverse|https://research.tue.nl/en/datasets/aqsoldb-a-curated-reference-set-of-aqueous-solubility-and-2d-desc|DOI 10.7910/DVN/OVHAW8；先核查 RSI 是否已另存。与 ESOL 等测试集做结构级隔离。
新增|分子|EPA CompTox 数据家族|P0|含 DSSTox、ToxCast/invitrodb、ToxValDB、ToxRefDB；ToxValDB 9.7.0 为 249,071 记录/41,855 化学物|各发布分别核算|官方可下载数据，逐项保留使用条件|https://www.epa.gov/comptox-tools/downloadable-computational-toxicology-data|一个来源家族不是一张表；数据库条目、测定、研究、化合物不能混加。
新增|分子|MoleculeNet 基准家族|P0|原始论文 17 数据集、超过 800 endpoints|小到中型，逐子集核对|公开基准及官方加载入口|https://arxiv.org/abs/1703.00564|包括 ESOL/QM9 等；可能已用于本地项目而未入 raw.md，先查重。17 个子集不算 17 个全新独立源。
新增|交叉|ChEMBL|P0|37；2,921,148 化合物、24,527,044 活性、1,970,438 assays、18,552 targets|SQLite tar.gz 5,764,252,857 B|公开 FTP|https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/latest/chembl_37_release_notes.txt|SDF 不能代替完整活性数据库；与 BindingDB/PubChem 来源重叠，按测定和文献追溯。
新增|交叉|PubChem BioAssay|P0|完整实验测定、活性结果与 assay 描述|待 Bioassay FTP 清单汇总|公开 FTP|https://pubchem.ncbi.nlm.nih.gov/assay/assaydownload.cgi|已有 Compound SDF 不代表已有 BioAssay；保留 AID/SID/CID 与实验条件。
新增|交叉|Open Reaction Database|P0|开放反应、条件、产率、组分与来源|待固定 revision 文件清单汇总|公开 Git LFS / 官方 HF 镜像|https://github.com/open-reaction-database/ord-data|镜像 open-reaction-database/ord-data；与 USPTO 有交集，但不等同于 USPTO RXN 文本。保留结构化 schema。
新增|交叉|PLINDER|P0|蛋白—配体复合物、相似性、标注与 splits|待版本清单汇总|公开 GCS|https://github.com/plinder-org/plinder|官方示例 gs://plinder/2024-06/v2/；按 release 冻结全量，非仅教程样本。主要派生自 PDB。
新增|交叉|PINDER|P0|蛋白—蛋白 docking 配对及评测集合|2024-02 压缩约 176.3 GB；解压约 1.04 TB|公开官方镜像|https://github.com/pinder-org/pinder|https://pinderdata.org/2024-02/；保留压缩包需额外空间，与 PDB/PPIRef 重叠。
新增|交叉|STRING|P0|12.5 功能关联、物理互作、调控及证据|关系数据库 items/network/evidence 压缩合计约 319.3 GB|公开下载；少量证据有单独许可限制|https://string-db.org/cgi/download|319.3 GB 不含受限证据；简版/详细版/full links 是替代表达，不应全部计作独立网络。
新增|交叉|BioGRID|P0|5.0.262 实验互作|All MITAB zip 约 177.21 MB|公开版本下载|https://downloads.thebiogrid.org/BioGRID/Latest-Release/|MITAB/其他格式择一主格式；与 IntAct/STRING 按文献、实验、参与者去重。
新增|交叉|IntAct|P0|实验分子互作与证据|待 current FTP 清单汇总|公开 PSI-MI 批量下载|https://www.ebi.ac.uk/training/online/courses/intact-quick-tour/getting-data-from-intact/|ftp.ebi.ac.uk/pub/databases/intact/current/；保留阴性、方法与文献字段。
新增|交叉|Reactome|P0|反应、通路及组分关系|待 release 文件汇总|公开 SQL/Neo4j/BioPAX/SBML|https://reactome.org/download-data|各格式是同一知识库的不同表达；与 GO/UniProt 关联不是新增序列。
新增|交叉|Rhea|P0|生化反应、平衡式、酶和化学实体关联|待 release 文件汇总|公开 RDF/RXN/TSV|https://www.rhea-db.org/help/download|酶促生化反应，与 USPTO 合成反应互补；ChEBI 标识对齐。
新增|交叉|Open Targets|P1|26.09 targets/diseases/drugs/evidence/associations|待 FTP Parquet 清单汇总|公开完整 release|https://platform.opentargets.org/downloads/target_prioritisation/access|FTP /pub/databases/opentargets/platform/26.09/output/；汇聚多源，不能当全新独立证据相加。
新增|交叉|BRENDA|P0|2026.1 酶、底物、动力学、pH/温度等|JSON tar 79.35 MB；文本 tar 71.59 MB，二选一|CC BY 4.0，下载需主动接受许可|https://www.brenda-enzymes.org/download.php|公开发布但存在许可确认步骤；保留实验条件、物种及文献。
新增|交叉|SABIO-RK|P0|反应动力学参数、实验条件与 kinetic law|无固定全库字节数；API 枚举后核算|公开 REST 批量检索/导出|https://sabiork.h-its.org/layouts/content/docuRESTfulWeb/manual.gsp|先枚举条目 ID，再分批 TSV/SBML 导出并记录时间；不能把单次查询当全库。
补全|文本|FineWeb-Edu 全量|P2|当前登记仅 sample-10BT；全量是万亿 token 级|待固定 revision 清单汇总|公开 Hugging Face|https://huggingface.co/datasets/HuggingFaceFW/fineweb-edu|先确定 full release；不能跨版本用 token 比值宣称准确覆盖率。
补全|文本|PMC OA 原始全文及附件|P1|已有 Common Pile 文本不代表 XML/PDF/图表/补充附件全量|待 OA 清单按许可组汇总|公开 OA 子集，按文章许可|https://pmc.ncbi.nlm.nih.gov/tools/openftlist/|OA 可批量获取范围不等于整个 PMC；保存 file list、版本与 license。
补全|文本|bioRxiv 全文|P1|已有索引/摘要约 34.9 万，不等于原始全文与附件|待 TDM 清单核算|官方 TDM 接口；逐项检查访问与费用|https://www.biorxiv.org/tdm|冻结文章版本，保存 XML/PDF/supplement 与文章许可。
补全|蛋白|UniRef90 / UniRef100|P1|当前登记 UniRef50；补更细聚类视图|待同一 release 下载清单汇总|公开 UniProt 下载|https://www.uniprot.org/api-documentation/uniref|50/90/100 是不同聚类分辨率，不是三份独立原始蛋白全集。
补全|蛋白|AFDB 全量对账|P1|48 个物种包、编码存量、恢复范围需分别匹配官方对象|不能由当前登记推算缺失字节|公开 bulk manifest/下载|https://alphafold.ebi.ac.uk/faq|按 accession、model version、文件类型及哈希核对；恢复包数差不是自动确认的缺失数。
补全|蛋白|PDB 附属原始数据|P1|已有 mmCIF；补 assemblies、structure factors、CCD/BIRD、validation|待各目录清单汇总|公开归档|https://www2.rcsb.org/docs/programmatic-access/file-download-services|结构本身和结构因子/验证数据分开；实验测量文件的可用范围随条目而异。
补全|分子|PubChem 3D 全量对账|P1|登记交付 7,127 包并非官方全库完成证明|待固定日期官方 manifest 差集|公开 Compound_3D FTP|https://pubchem.ncbi.nlm.nih.gov/assay/assaydownload.cgi|分别核对 gzip、解压 SDF、文件完整性及 CID；交付数不能当全库总数。
补全|分子|ZINC20 tranche 全量对账|P2|当前冻结 121 tranches；2D/3D 各自核对范围|待 tranche/object 清单差集|官方 tranche 下载|https://zinc20.docking.org/tranches/home/|先固定电荷、pH、reactivity、供应目录等筛选；121 个 tranche 不代表全球全库。
扩域|RNA|RNAcentral|P1|非编码 RNA 序列、来源与注释|待 release 清单汇总|公开 FTP|https://www.rnacentral.org/help/ftp|当前四领域之外的扩展；区分 active/inactive、序列和映射。
扩域|RNA|Rfam|P1|RNA 家族、比对、协方差模型与结构注释|待 release 清单汇总|公开 FTP|https://docs.rfam.org/en/latest/ftp-help.html|与 RNAcentral 序列重叠，增加家族与二级结构信息。
扩域|基因组|RefSeq|P2|基因组、转录本、蛋白及注释|待物种/文件类型全量清单|公开 NCBI FTP|https://www.ncbi.nlm.nih.gov/refseq/|与 UniProt 序列有交集；按 release、assembly、文件类型界定全量。
扩域|单细胞|CELLxGENE / Census|P2|公开单细胞 h5ad 及 Census 表达矩阵|待固定 Census release 核算|公开数据下载|https://cellxgene.cziscience.com/datasets|新的数据模态；h5ad 与 Census 不应计成两批独立实验，保留 donor/dataset 划分。
受限|分子|OMol25|条件项|超过 1 亿 DFT 计算级数据|待访问资格和资产清单确认|HF gated 表单及地域/使用条款|https://huggingface.co/facebook/OMol25|公开说明不等于无条件可下载；当前页面列出部分地域访问限制，需按实际部署与资格核验，不绕过限制。
受限|交叉|PDBbind+|条件项|2025 版本及相关结构/亲和力|待授权范围确认|账户与使用许可|https://www.pdbbind-plus.org.cn/termofuse|不能当成无条件可镜像、可再分发的公开全库；与 PDB/BindingDB 有交集。
受限|分子|DrugBank|条件项|5.1.22 页面；学术下载暂时暂停|暂不计入可立即下载容量|需许可；下载可用性待恢复/授权|https://go.drugbank.com/releases/latest.md|公开浏览页面不等于全量数据授权。'''
fields=['status','domain','source','priority','scale','size','access','source_url','notes']
rows=[dict(zip(fields,line.split('|'))) for line in raw.splitlines()]
assert len(rows)==55 and all(len(line.split('|'))==9 for line in raw.splitlines())
for i,r in enumerate(rows,1): r['id']=f'S{i:02d}'
with (root/'raw_sources_survey_20261015.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=['id']+fields);w.writeheader();w.writerows(rows)
counts=dict(collections.Counter(r['status'] for r in rows))
assert counts=={'新增':40,'补全':8,'扩域':4,'受限':3},counts
capacity={'OpenAlex JSONL':745,'STRING relational dumps':319.3,'PINDER 2024-02 archives':176.3,'SPICE 2.0.1':37.5,'COCONUT SQL':31.91,'ChEMBL 37 SQLite archive':5.764252857,'MassBank JSON':.534488171,'BioGRID All MITAB zip':.17721,'BRENDA JSON tar':.07935}
sha=hashlib.sha256((root/'raw.md').read_bytes()).hexdigest()
summary={'survey_date_utc':'2026-10-15','baseline_path':str(root/'raw.md'),'baseline_sha256':sha,'baseline_rows':36,'baseline_data_rows':35,'baseline_tool_rows':1,'candidate_groups':counts,'candidate_total':len(rows),'selected_9_download_size_approx_GB':sum(capacity.values()),'selected_capacity_GB':capacity,'qcml_TB_sized_configs_subtotal_TB':517,'full_NAS_audit':False,'bulk_download_started':False}
(root/'survey_20261015/summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
intro='''# BioMatrix 可补充数据源与全量下载范围调查

调查日期：2026-10-15（UTC）。基线：[raw.md](raw.md)。本报告与[可筛选 CSV](raw_sources_survey_20261015.csv)相互对应；编号 S01–S55 稳定对应同一调查项。

## 结论与统计口径

现有清单有 **36 行登记：35 行数据相关登记、1 行工具资产**。数据行包括同源视图、恢复归档与派生数据，不能解释为 35 个互不重叠的数据库。

本次在现有文本、蛋白、分子、交叉模态四个领域内，识别 **40 组未单独登记、具有公开获取入口的数据源家族**，另有 **8 项已有来源的范围补全/完整性核对**；单列 **4 组相邻领域扩展**和 **3 组访问受限候选**，共 **55 个调查工作项**。新增来源中，文本 3、蛋白 7、分子 17、交叉 13。

“未登记”仅指未在 raw.md 中单独列出，不证明其他 NAS、项目缓存或下载队列没有该数据。特别是 AqSolDB、ESOL/QM9 等基准，应先查本地已有版本。此处也没有宣称穷尽互联网；GEO/SRA、影像、临床队列等大领域不在本轮完整调查范围，因此不提供所谓全球覆盖率。

| 工作项类型 | 数量 | 含义 |
|---|---:|---|
| 当前领域新增来源家族 | 40 | 有公开批量/API 获取路径；部分仍有账户、费用或许可确认要求 |
| 现有来源补全与对账 | 8 | 已有样本、文本视图或局部下载不等于所有上游文件类型 |
| 相邻领域扩展 | 4 | RNA、基因组、单细胞，独立决定范围 |
| 访问受限候选 | 3 | 不纳入无条件可立即下载的清单 |
| 合计 | 55 | 工作项数，不是新增独立分子/论文/实验数 |

调查核对了原登记表、下载说明及官方发布页、作者仓库、档案与数据卡。大多数规模来自发布者说明；ChEMBL 状态/发行说明/文件 HEAD 和 MassBank release API 额外保存了原始响应。只验证公开入口的来源不等于已完成大文件传输测试。本次未进行全 NAS 扫描、未下载大体积数据，也未修改 raw.md。

## 对“尽可能完整”的实际影响

最明显的缺口是实验测定和关系数据：ChEMBL、PubChem BioAssay、EPA 毒理数据、反应条件、谱图、蛋白功能与变异效应。现有大量结构和文本无法代替这些标签。优先收集它们，通常比继续复制同一种结构的另一种格式更有价值。

“一个来源全量”需要写清 **release、子集、对象类型、属性范围、保存格式与许可范围**。例如 PubChem Compound 不包含 Substance/BioAssay 全部信息；Common Pile 文本不等于 PMC 原始 XML、图像和附件；UniRef50/90/100 是分辨率不同的聚类；PDB mmCIF 不等于结构因子与全部附属文件。

QCML 是容量最大的警示实例：官方 1.0.0 数据说明列出的 19 个 TB 级配置标称体积合计约 **517 TB**，尚未加其余 GB 级字段；这些配置含电子密度网格、矩阵等，很多属于同批计算的不同属性。仅 `dft_force_field` 配置约 **18 GB**。因此“下载 QCML”必须区分能量/力训练子集和所有发布属性。517 TB 是发布者各配置大小的加总，不是去重后的实测占用，也不是 517 TB 的独立分子。[官方数据说明](https://zenodo.org/records/14859804)

其他重型选项还有 PubChemQC B3LYP//PM6 原始输出约 50 TB、PM6 原始输出超过 20 TB，以及 ESM Atlas v0 约 15 TB。仅 QCML 全配置范围就超过 0.5 PB；ZINC22 全目录的实际文件量仍待清单核算。不能用当前清单中约 4.10 TB 的混合登记数推导新增下载总预算。

## 容量样例：明确选定格式的九项组合

以下仅演示一个可核算组合，**不是 55 项总量预测**。每个来源选一种保存形式，沿用发布者体积口径（近似十进制 GB）；不含解压、副本、索引、训练缓存和下载过程临时文件。BRENDA 仍需先接受其许可。

| 选定资产 | 约 GB |
|---|---:|
'''
parts=[intro]
for name,size in capacity.items():parts.append(f'| {name} | {size:,.3f} |\n')
parts.append(f'| 合计 | **{sum(capacity.values()):,.3f} GB，约 {sum(capacity.values())/1000:.3f} TB** |\n')
parts.append('''
PINDER 压缩包约 176.3 GB，但解压后约 1.04 TB；如保留原包与解压副本，其单项空间就约 1.2 TB。QMugs 的超过 7 TB 是含波函数的解压量，不能混入上表当压缩下载量。各来源的条目数不做总和：分子、构象、谱图、测定、论文和预测标签不是同一种单位。

## 来源清单与下载判断

优先级：**P0** 为建议先补的测定、功能、关系和中小型资料；**P1** 为下一批来源或完整性核对；**P2** 为需要先确定属性/子集及容量的大规模资料。优先级是本调查建议，不是发布者评级。每条的“官方依据”同时提供获取入口或指向下载说明。

''')
for status,title in [('新增','当前领域新增来源（40 组）'),('补全','已有来源补全（8 项）'),('扩域','相邻领域扩展（4 组）'),('受限','访问受限候选（3 组）')]:
 parts.append(f'### {title}\n\n')
 for r in rows:
  if r['status']!=status:continue
  parts.append(f"**{r['id']} · {r['source']}**（{r['domain']}；{r['priority']}）\n\n- 范围/规模：{r['scale']}。\n- 体积：{r['size']}。\n- 获取：{r['access']}。[官方依据与入口]({r['source_url']})\n- 对账注意：{r['notes']}\n\n")
parts.append('''## 建议执行顺序与验收方式

1. **先整理已有下载账本。** 为原有 35 行数据登记建立 source/release/文件类型映射，读取现有 manifest/receipt；先核查 AqSolDB、MoleculeNet 等是否在其他项目已存在。对 8 个补全项取上游清单差集，不能凭包数推断完整。
2. **先收集 P0 资料。** 优先 ChEMBL、BioAssay、EPA、ORD、谱库、功能/变异效应、互作与酶动力学；SPICE 适合作为相对有限体积的量化补充。保留原始测量条件、单位、来源文献及阴性/失败结果（上游提供时）。
3. **为每个 P1/P2 来源生成下载清单。** 至少记录 source、release/revision、URL/object key、对象类型、预计大小、许可、上游校验和、下载状态和本地路径。API 来源记录查询、分页/游标、ID 全集与导出时间。
4. **重型数据分保存层次。** 对 QCML/QMugs/PubChemQC 分别规划结构与标量、能量与力、波函数/网格/矩阵、完整计算输入输出。若目标确实是所有原始字段，则以超过 0.5 PB 的量级开始规划，继续用 manifest 细化；不能把 18 GB 子集标成 QCML 全量。
5. **完成的判据是对象对账。** 固定 release 的全部已授权目标对象均下载成功，大小/校验和匹配，压缩完整性通过；另外统计解析失败、缺失上游文件和许可排除项。源站自己未发布的部分不伪造“补齐”。
6. **训练与评测分开管理。** 以结构/序列、文献、实验来源、时间和官方 split 检查交叉重叠；尤其避免把 ESOL、ProteinGym、PLINDER/PINDER 等测试信息混入训练。去重后实体覆盖量应另做审计，不能由下载字节估算。

## 核验记录与限制

本地辅助证据见 [survey_20261015](survey_20261015/)：ChEMBL API 状态、发行说明、FTP 目录及 SQLite HEAD；MassBank release API；[统计 JSON](survey_20261015/summary.json)；[生成脚本](survey_20261015/build_report.py)。部分直连请求遇到 TLS 失败并留下空响应文件，**这些空文件不是成功下载证据**；相应项目仅依据浏览工具读取的官方页/作者说明。其他来源尚需在正式下载节点验证连接、限流、校验和及当前文件清单。

动态页面上的最新版本、门户计数和文件大小可能在下载前变化。应把此报告当作 2026-10-15 的来源调查与立项清单，而不是全库完成证明、NAS 实际存量审计或最终采购容量。
''')
parts.append(f'\n基线 raw.md 的 SHA-256：`{sha}`。\n')
(root/'raw_sources_survey_20261015.md').write_text(''.join(parts))
print(json.dumps(summary,ensure_ascii=False,indent=2))
print('report_bytes', (root/'raw_sources_survey_20261015.md').stat().st_size)
