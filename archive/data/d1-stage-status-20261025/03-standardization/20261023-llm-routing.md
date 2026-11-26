# 42 个原始来源的 LLM 分流

截至 2026-10-23，本页按[逐来源工作清单](../20261025-work-checklist.md)登记的 **42 个来源**分流：**9 个来源的主要内容需要文本 LLM 整理，另外 33 个来源可先用规则与专业工具完成结构化字段的原源清洗和实体关系整理**。这是当前工作阶段的路由，不表示后 33 个来源中没有需要 LLM 的文本字段。这里的“需要 LLM”指要从长文本或松散描述中提取、筛选或重写语义；两组都先做文件校验、原生 ID 提取、去模板、去重和来源定位。当前登记范围没有必须用 VLM 读取的图像原件。若以后纳入扫描 PDF、论文图表或图片形式的化学结构，应另登记输入范围并制定 VLM 方案。

这是一张**处理路线表**，不是完成率。原始来源是否可读、历史规模及局部处理状态见[raw 总表](../../raw-20261115/raw.md)和[工作清单](../20261025-work-checklist.md)。LLM 组等待逐来源定制语义目标、引用定位和质量门槛；程序仍可先做确定性的来源准备。规则支路直接按冻结输入、源记录分母、异常隔离、关系证据和可复查回执推进。规则解析完成不自动等于自由文本语义整理、科学实体合并或 D1 训练准入。

**实际分流单元是字段或源记录视图，不是整个数据集。**原生 accession、CID、SMILES、序列、坐标、实验数值和显式交叉引用走规则/领域工具；大段描述、论文正文、复杂专利实验句以及无法靠固定字段可靠解释的注释走 LLM。每个送模型的片段先有来源 ID、原始字节或行/段落位置、上下文窗口和去重键；模型返回候选事实及证据跨度，程序再核对跨度、类型和可解析的结构身份。若规则解析后发现新的非结构化字段，应将该字段补入 LLM 待办，不能因其所属来源列在下表就跳过。

33 个来源中也有**混合型例子**：UniProt DAT 的 accession、序列和结构化交叉引用可规则整理，长篇功能/疾病注释若要提取科学事实则另走 LLM；BindingDB 的配体、靶标、活性值、单位和原文引用可规则整理，松散的 assay 文字描述若要解释实验条件则另走 LLM；BioLiP 的结构成员和显式注释可规则整理，自由文本证据若要归纳功能关系则另走 LLM。这些文本语义支路尚未完成，也不纳入下表规则任务的完成宣称。

## 需要文本 LLM：9 个

| 来源 | 规则先做什么 | LLM 负责的候选任务 |
|---|---|---|
| [FineWeb-Edu sample-10BT](../../raw-20261115/datasets/fineweb-edu-sample-10bt.md) | Parquet、URL/文档 ID、模板与重复、原文位置 | 领域价值、教育性、实体提及与压缩候选 |
| [FineFineWeb](../../raw-20261115/datasets/finefineweb.md) | 四领域 JSONL 分开计数、去模板、跨域重复 | 专业相关性、语义质量及实体提及 |
| [PMC / Common Pile](../../raw-20261115/datasets/pmc-common-pile.md) | 论文 ID、正文段落、版本、原文引文位置 | 论文中的实体、事实与关系候选；现有标注队列因质量门槛暂停 |
| [peS2o v3](../../raw-20261115/datasets/pes2o-v3.md) | 全文/摘要视图、论文 ID、章节和引用位置 | 长文中的科学实体、关系及保真压缩候选 |
| [PubMed](../../raw-20261115/datasets/pubmed.md) | XML、PMID/DOI、更新与撤稿记录、摘要定位 | 摘要中的实体和科学关系候选 |
| [bioRxiv / Europe PMC](../../raw-20261115/datasets/biorxiv-europe-pmc.md) | 分页响应、DOI、预印本版本和摘要定位 | 摘要中的实体、关系与质量候选 |
| [PubChem 描述文本](../../raw-20261115/datasets/pubchem-description-text.md) | CID、annotation、引用、重复描述；原始精确路径待定位 | 区分事实、预测和其他陈述，抽取带证据的语义候选 |
| [MolTextNet](../../raw-20261115/datasets/moltextnet.md) | 分子—描述配对、SMILES/RDKit 校验、划分和重复；原始精确路径待定位 | 描述的语义质量、忠实度与改写候选 |
| [USPTO RXN Interleaved](../../raw-20261115/datasets/uspto-rxn-interleaved.md) | Arrow 原记录、文本中第 n 个分子标记与第 n 个 SMILES 的显式对应、RDKit 校验 | 专利实验长句中的反应物、试剂、溶剂、产物和条件候选；规则阶段不推断这些角色 |

LLM 输出只作为候选：每条提及或关系必须带原文定位、来源版本和不确定性；程序核对引用与结构/序列身份。模型结果未通过语义抽检时保持候选状态，不用失败重试填满算力。

## 不需要 LLM 完成当前原源整理：33 个

| 来源 | 优先使用的解析与核验 |
|---|---|
| [UniRef50](../../raw-20261115/datasets/uniref50.md) | FASTA、cluster/代表序列 ID、序列哈希和显式成员表 |
| [UniProt Swiss-Prot](../../raw-20261115/datasets/uniprot-swiss-prot.md) | DAT、accession、序列、结构化交叉引用及原注释定位 |
| [UniProt TrEMBL](../../raw-20261115/datasets/uniprot-trembl.md) | DAT、accession、序列、来源版本及未审校状态 |
| [wwPDB mmCIF](../../raw-20261115/datasets/wwpdb-mmcif.md) | mmCIF 解析、model/链/残基、实验元数据及序列映射 |
| [AlphaFold Swiss-Prot CIF v4](../../raw-20261115/datasets/alphafold-swiss-prot-cif-v4.md) | CIF、蛋白引用、坐标、预测版本和置信度 |
| [AlphaFold 47 蛋白组](../../raw-20261115/datasets/alphafold-47-proteomes.md) | 蛋白组/物种/序列、结构坐标和模型版本 |
| [Proteina 官方训练索引](../../raw-20261115/datasets/proteina-training-index.md) | 原始索引与被引用结构、选择/划分字段对账 |
| [AlphaFold 原始归档分片](../../raw-20261115/datasets/alphafold-original-archives.md) | 归档完整性、成员清单、ID/哈希与展开副本对应 |
| [AlphaFold 恢复原包](../../raw-20261115/datasets/alphafold-restored-archives.md) | 成功原包与缺失清单、成员哈希和恢复血缘对账 |
| [FoldComp AFDB-v4 D21M](../../raw-20261115/datasets/foldcomp-afdb-v4-d21m.md) | 权限核对、FoldComp 索引/解码和结构版本 |
| [AFDB50 作者 v3 聚类映射](../../raw-20261115/datasets/afdb50-v3-cluster-mapping.md) | 先定位原始三表，再解析 cluster 成员与版本 |
| [PubChem 全量 2D SDF](../../raw-20261115/datasets/pubchem-2d-sdf.md) | SDF/RDKit、CID、图/立体信息、断点与异常记录 |
| [PubChem 3D 单构象](../../raw-20261115/datasets/pubchem-3d.md) | SDF/RDKit、构象 ID、原子映射和几何校验 |
| [PubChem 月度 SDF](../../raw-20261115/datasets/pubchem-monthly-sdf.md) | 月份/版本、CID、增删改和跨快照对应 |
| [PubChem CID 辅助表](../../raw-20261115/datasets/pubchem-cid.md) | 各原表逐行读取、CID 字面关联及来源位置 |
| [PCQM4Mv2](../../raw-20261115/datasets/pcqm4mv2.md) | SDF/RDKit、原始 split、构象/性质及解析失败隔离 |
| [PubChemQC JCIM2017 B3LYP](../../raw-20261115/datasets/pubchemqc-jcim2017-b3lyp.md) | 数据库原记录、计算方法、结构和性质单位 |
| [ZINC20 2D](../../raw-20261115/datasets/zinc20-2d.md) | tranche、ZINC ID、SDF/SMILES、立体/盐状态 |
| [ZINC20 3D](../../raw-20261115/datasets/zinc20-3d.md) | 原包与解包数量、构象、质子化和 2D 对应 |
| [BindingDB](../../raw-20261115/datasets/bindingdb.md) | TSV 实验行、配体/靶标、终点、单位、条件和原生引用 |
| [STITCH](../../raw-20261115/datasets/stitch.md) | 关系表、化学物/蛋白 ID、证据渠道和分数 |
| [jglaser/binding_affinity](../../raw-20261115/datasets/jglaser-binding-affinity.md) | 定位原 Parquet，再保留配体/靶标/标签/原 split |
| [Open-AlphaSeq](../../raw-20261115/datasets/open-alphaseq.md) | 定位原始快照，再读蛋白对、测量、批次和实验角色 |
| [CrossDocked2020 v1.3](../../raw-20261115/datasets/crossdocked2020-v1-3.md) | 受体/配体/pose 坐标、原子映射和 docking 来源 |
| [BioLiP3](../../raw-20261115/datasets/biolip3.md) | 原注释、受体/配体、结构文件、链与来源证据 |
| [PPIRef](../../raw-20261115/datasets/ppiref.md) | 复合物两条链、界面定义、来源结构与序列映射 |
| [Ensembl 116 human GRCh38](../../raw-20261115/raw.md#dna--rna-原始来源2026-10-22-路径恢复核验) | FASTA/GTF、assembly/版本、gene–transcript 严格关系 |
| [Rfam 15.1](../../raw-20261115/raw.md#dna--rna-原始来源2026-10-22-路径恢复核验) | Stockholm/家族/seed 与序列引用 |
| [JASPAR 2026 CORE](../../raw-20261115/raw.md#dna--rna-原始来源2026-10-22-路径恢复核验) | motif/PFM、矩阵版本与蛋白引用 |
| [RNAcentral 27.0 active](../../raw-20261115/raw.md#dna--rna-原始来源2026-10-22-路径恢复核验) | RNA accession、序列、物种与来源版本 |
| [SILVA 138.1](../../raw-20261115/raw.md#dna--rna-原始来源2026-10-22-路径恢复核验) | LSU/SSU FASTA、分类与序列版本 |
| [ENCODE SCREEN V4 GRCh38](../../raw-20261115/raw.md#dna--rna-原始来源2026-10-22-路径恢复核验) | BED/区间、assembly、坐标与调控证据 |
| [FANTOM5 human hg19](../../raw-20261115/raw.md#dna--rna-原始来源2026-10-22-路径恢复核验) | CAGE/enhancer/表达矩阵、hg19 坐标和来源批次 |

非 LLM 任务先消费已冻结、可读的原始来源；路径未定位或权限受限的来源保留阻塞状态。CPU 规则解析靠近 H100 原始数据执行。GPU 只在真实基准显示专业工具可提高合格记录吞吐时投入；GPU 利用率不是验收指标。后台托管和状态以[实时管线](../20261025-pipeline.md)及各任务回执为准，不以 agent 存活推断生产进度。
