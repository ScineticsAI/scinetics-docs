# CPT 预处理：原始来源到训练 catalog

依据：2026-10-16 [DATA.md](/nas/nas8/users/yjx/scinetics-docs/DATA.md)第 5、5A 节。
蛋白 bundle 细节另参考 wzc 保存的 [技术参考](/nas/nas8/users/wzc/code/scinetics/legacy/biomatrix-reproduction/reference/data-preparation/CPT_CORPUS_PROCESSING_REFERENCE.md)。
本页为已有流程的整理，未重新执行生产验证。

## 1. 冻结来源并路由

登记数据集、revision、快照、来源 ID、使用条件、文件清单、已有校验值和解析版本。
明确记录是实验、计算、预测还是文本注释。
保留原文件，清洗结果写入独立派生版本。
下载过的来源不自动算进训练集。

| 路由 | 身份与输入 | 派生产物 |
|---|---|---|
| Text | 正文、DOI/PMCID/UID、规范化内容指纹 | 文档候选与来源索引 |
| Molecule | 严格 canonical isomeric SMILES 与来源记录 | 序列、结构、属性融合候选 |
| Protein | 实际完整存储序列、对齐结构、真实注释与簇标签 | 蛋白实体及可用视图 |
| DNA | 参考版本、坐标、方向、实体与 split | 背景、TSS、调控和实验窗口 |
| RNA | 来源序列、母序列/转录本、类型与 split | 序列片段与可靠注释 |
| Cross | 组成实体、pair、关系或文本链接 | 配对及交错文档 |

分子/蛋白 3D 是实体的表示，不算与其 1D 互斥的另一批原始实体。
蛋白完整存储序列不保证是完整天然蛋白。

## 2. 解析、标准化与质量过滤

| 模态 | 已有规则 | 限制 |
|---|---|---|
| 文本 | 正文回取、非空与有限控制字符/特殊标记检查 | 不是统一语义纠错、论文结构抽取或训练好的质量评分器 |
| 分子 | 保留立体、同位素、电荷和片段区别；SELFIES 严格图往返；核验 3D 身份/几何 | 不按名称猜身份；不宣称互变异构体合并或所有 3D 完整保留立体 |
| 蛋白 | 核对序列、结构码、有效残基映射与真实注释记录；PDB 检查链和骨架 | 不以 accession 或同簇替代序列匹配；reviewed 不等于全是实验证据 |
| 核酸 | 序列合法性、参考坐标和实体绑定；RNA 表示 T→U | 原序列保留；缺失注释不补造；共识结构不是每条 RNA 的实测结构 |
| 关系 | 组成实体与来源映射；实验来源优先；STITCH score≥700；计算构象按既定质量条件 | CrossDocked 不是实验结合阳性；独立实体结构码不保证相对对接坐标 |

记录拒绝、跳过和块不可用的原因。
整条拒绝与某个表示块不可用分别处理，以实际版本规则为准。
有证据的数值及单位才进入正文。

## 3. 融合、去重与曝光控制

- 文本：PMC 按可靠 DOI/PMCID/UID 选择主视图；候选池规范化内容精确去重。跨来源优先 PMC、其次 Edu，其余按固定规则。
- 分子：五来源按严格分子键融合。每键最多一个复合文档、一个构象。骨架加权控制分布，不等于删除所有相似分子。
- 蛋白：核对 hash、序列与长度；保留 AFDB50、UniRef50 和 PDB 各簇 namespace。只排除实际已选身份及规则覆盖的簇。
- RNA：跨源母序列精确去重；长序列分段后再次检查片段重复；排除落实到最终 catalog。
- 关系：严格分子—蛋白 pair、无方向蛋白 pair、DNA—RNA 完整 pair 去重；构象视图与 pair 分别计数。

这些规则不证明全库 MinHash、全局同源、结构或语义去重已完成。
Text 与 Interleaved、单实体与关系流之间的统一曝光控制仍有缺口。

来源记载的核酸收尾结果：12,075 个纯 RNA 片段重复组，排除 18,997 条、57,815,924 tokens；有效纯 RNA 精确片段重复组为 0。
该“0”只适用于对应验收范围。
20,297,083 行片段/候选 holdout 检查中，1,406 组跨划分相同片段导致 validation 701 个、test 693 个母体从候选索引排除。
候选索引不自动等于已物化 token 验证集。

DNA 背景每碱基≤1、功能视图≤2是组件规则。
来源另记载 DNA＋Cross 局部最高曝光 196 次，不能宣传全局≤2。

## 4. 划分与 benchmark 隔离

身份 split 传递到片段、注释和其他派生视图。
DeepSTARR 保留作者 split，仅 train 进入 CPT。
PMC 已知验证 DOI 隔离不代表所有问答 benchmark 原文已排除。
CrossDocked 扩展继承原受体 holdout；未知受体不直接加入。
核酸精确冲突排除不代表近同源隔离。

逐 benchmark 记录隔离单位、匹配方法、覆盖数、重叠与处置。
内部验证留出、外部去污染、家族/骨架/时间外推分别证明。
清理当前数据不能撤销父模型已发生的曝光。

## 5. 构造视图并计算真实成本

正文格式见 [cpt-preprocessing.md](cpt-preprocessing.md#正文模板与样例)。CPT 不加 chat 包装，文档末尾一个 EOS。
预算成本含边界、注释、分隔和 EOS，按实际 tokenizer 编码计算。

### 蛋白完整 bundle

| 组 | 条件 | 每实体实际实例 |
|---|---|---|
| A | 序列＋结构＋有效注释 | 4：序列、结构、联合、注释复合 |
| B | 序列＋结构 | 3：序列、结构、联合 |
| C | 序列＋有效注释 | 2：序列、注释复合 |
| D | 增量 UniRef 代表序列 | 1：序列 |
| E | 合格 PDB 链 | 本轮 3：序列、结构、联合 |

50%／25%／25%只用于 **A 组额外注释复合实例**中的序列/结构/联合选择。
C 组的注释实例仅含序列与注释。
不是每个蛋白随机生成三种基础视图之一。
E 的通用函数支持注释，不代表本轮 E 实际生成第四份。

分子 1D 按 SMILES/SELFIES/两者 40%/40%/20%选择，再抽可用结构和属性。
同一文档的 1D、3D、其他 token 分量不是三份独立来源。
长核酸片段保留母序列与区间身份。
CrossDocked 质量文字和 EOS 的实际位置以冻结序列化器为准，不照抄文档展示换行。

## 6. 分层预算与完整实例选择

| 组件 | 选择与预算 |
|---|---|
| Text | 固定预选、精确去重、稳定顺序、整篇选择；参考配额 Edu 2B、四网页领域各1B、PMC 9B |
| Molecule | 特定来源候选保留、其他固定 hash 预选；分层和有界骨架权重；参考15B |
| Protein | E→A→C→B→D，整 bundle 计费；参考15B；E 未用额度按冻结规则转 B |
| DNA | 背景/TSS/调控/实验分别选择；保留坐标、split 与组件曝光限制 |
| RNA | 来源、可靠类型和长度分层；固定随机排序与母序列曝光控制 |
| Cross | 按来源、pair 与视图预算；CrossDocked 最多45不同视图/pair；PPIRef 最多3次曝光 |

完整文档/实例组不可分割造成的预算尾差如实记录。
供给不足不复制样本补量。
选择未入选不等于质量不合格。
scaling law 配比、课程和高质量退火上采样仍属待验证设想。

## 7. 转换、汇总与计数守恒

以下数值来自 DATA.md 第5A.10节，源文称已核对 catalog；本轮没有重读全库。

| 口径 | tokens |
|---|---:|
| 原四类参考 tokenizer 交付 | 53,978,843,793 |
| Qwen3.5 转换后旧语料全部 split | 54,064,300,690 |
| 旧 validation | 56,177,885 |
| 转换后旧 train | 54,008,122,805 |
| 新 DNA/RNA/DNA–RNA 有效 train | 15,141,396,178 |
| 五模态有效 train | **69,149,518,983** |
| 新 DeepSTARR validation＋test | 15,205,362 |
| 全部已物化 split | 69,220,902,230 |

有效 train 共 190,770,112 文档、1,167 组物理引用。
引用组不是唯一来源数，也不是累计优化器曝光。
“有效行＝物理行－唯一排除行”只在同一计数单位和版本内使用。
重叠排除原因不能重复扣数。

## 8. 发布、读取与接入

产物包含 token 分片、offset、文档元数据、receipt、selection manifest/catalog。
核酸另绑定强制排除表及读取器。
检查文件大小/已有 SHA、offset、EOS、词表范围、身份、split、顺序和计数。

**必须落实到读取：**

1. 核酸按 catalog 绑定的 `mandatory_row_filter` 读取，不 glob 底层分片绕开过滤。
2. 旧四类按 segment 的 train/validation 边界读取。
3. 旧 Cross 三维目录仅保留规定的 PPIRef；不把被替代的旧 CrossDocked 再拼入。
4. 训练端另验 packing、分窗、EOS/PAD、attention/loss mask、shuffle 和边界。

五模态组装不额外重采样或加课程权重，每个有效文档每遍一次。
具体训练是否完整消费一遍，仍由该轮回执确认。

## 证据入口

- 五模态 catalog：`/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/control/dna-rna-v1/five-modality-catalog-v1/catalog.json`。
- 核酸最终 catalog：`/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/control/dna-rna-v1/catalog-final-v1/catalog.json`。
- 原四类转换 manifest：`/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/data/cpt-selected-v1/manifest.json`。
- wzc 历史参考：[CPT 代码索引](/nas/nas8/users/wzc/code/scinetics/legacy/biomatrix-reproduction/reference/data-preparation/CPT_PIPELINE_CODE_INDEX.md)。
- 各分组与分片：[已有拓扑快照](../../../archive/data/v0/topology-20261014/README.md)。

DATA.md 第5节的 F/R/M/P/T/C/D/N 简写在该 CPT 段未完整定义，SFT 中的 N 另有所指。
本页使用已给出的完整 catalog 路径，不按名称猜映射。
部分原始核酸路径的可见性与 DeepSTARR 原件位置仍需另查。

## 正文模板与样例

来源：用户提供的 2026-10-14 数据说明。
样例均为用户提供，不是本轮重新解码的结果。
2026-10-16 来源更新见 [流程说明](cpt-preprocessing.md)。
原引用 `handoff-v2/EXAMPLES.md` 在当前 docs 和本次 DATA.md 相对引用位置均未找到。
完整解码与逐例来源仍需该附录支持。

每个样本末尾一个 `<|endoftext|>`（EOS）。
不加 chat 角色包装。
`{…}` 是模板占位符。
样例中的 `…` 仅为展示省略，不属于实际训练正文。

### Text

```text
{原始text字段全文}<|endoftext|>
```

FineWeb-Edu 节选：

```text
How to sanitize and disinfect surfaces in childcare environments
…
Publication Type: Care guideline<|endoftext|>
```

### Protein

序列与结构为主属性。
基础视图按分组构成完整 bundle：A/B/E 包含序列、结构和联合视图，C/D 包含序列视图。
A 组额外注释复合实例按序列 / 结构 / 两者 50% / 25% / 25% 选择。
C 组的注释复合实例仅使用序列。详见 [预处理流程](cpt-preprocessing.md)。
可选字段必须来自真实匹配注释。
块顺序随机化。

纯序列和纯结构是两个独立模板示例：

```text
<|prot_aa_start|>{AA符号}<|prot_aa_end|><|endoftext|>
```

```text
<|prot_3d_start|>{结构码}<|prot_3d_end|><|endoftext|>
```

复合模板中的字段可选，不要求全部出现：

```text
{序列块、结构块或两者}
Protein name: {名称}
Function: {功能}
Catalytic activity: {催化活性}
EC number: {EC编号}
GO molecular function: {GO功能}
Subcellular location: {定位}
Organism: {物种}
Keywords: {关键词}<|endoftext|>
```

用户提供的复合样例节选：

```text
Organism: Clostridium butyricum.
Protein name: Putative sensor histidine kinase (Fragment)
<|prot_aa_start|><A I><A N><A I><A I><A S><A S><A L><A M>…<|prot_aa_end|><|endoftext|>
```

### Molecule

1D 按 SMILES / SELFIES / 两者 40% / 40% / 20% 选择。
再抽取可用 3D、名称、属性与描述，并打乱块顺序。

```text
<|mol_smi_start|>{严格isomeric SMILES}<|mol_smi_end|>
<|mol_sfi_start|>{SELFIES}<|mol_sfi_end|>
<|mol_3d_start|>{joint SELFIES/VQ结构码}<|mol_3d_end|>
IUPAC name: {名称}
{属性名}: {有效数值与单位}
Description: {描述}<|endoftext|>
```

用户将以下样例标为仅抽中名称与 SMILES、65 tokens。
本轮未重算 token 数。
粘贴原文末尾写成 `<|endoftext|`，缺少 `>`。
下方仅按统一模板补齐展示边界，不宣称原始训练数据有此错误。

```text
IUPAC name: 1-phenyl-3-[(4S)-4,5,6,7-tetrahydrobenzofuran-4-yl]urea
<|mol_smi_start|>O=C(Nc1ccccc1)N[C@H]1CCCc2occc21<|mol_smi_end|><|endoftext|>
```

### DNA

覆盖基因组背景窗口、TSS 窗口、调控区域及带实验活性的序列。
使用专用碱基与边界 token。
染色体、坐标、方向和来源保存在 metadata，不要求全部进入正文。

```text
<|dna_seq_start|>{DNA碱基专用token序列}<|dna_seq_end|><|endoftext|>
```

基础样例节选：

```text
<|dna_seq_start|><|dna_C|><|dna_T|><|dna_A|><|dna_A|><|dna_C|><|dna_C|>…<|dna_seq_end|><|endoftext|>
```

实验活性模板：

```text
<|dna_seq_start|>{DNA碱基专用token序列}<|dna_seq_end|>
DNA activity: {实验活性、标签版本、来源、物种及数值变换说明的JSON对象}<|endoftext|>
```

DeepSTARR 样例节选：

```text
<|dna_seq_start|><|dna_G|><|dna_C|><|dna_T|><|dna_T|><|dna_A|><|dna_A|>…<|dna_seq_end|>
DNA activity: {"activity": {"Dev_log2_enrichment": "1.6638694375944", "Hk_log2_enrichment": "2.30500930140155"}, "label_variant": "raw", "source": "Zenodo5502060", "species": "Drosophila melanogaster", "transformation": "identity: retain published log2-enrichment numeric strings, no additional scaling/log/quantile transform"}<|endoftext|>
```

两个值分别对应 developmental 与 housekeeping 活性。
保留来源发布的 log2-enrichment 字符串。
不额外缩放、取对数或分位数变换。
这些标签只描述对应实验条件下的活性。

### RNA

包含纯序列和可靠注释的复合样本。
来源 FASTA 中以 T 保存的 RNA 在模型表示中转换为 U。
原序列和来源信息保留用于追溯。

```text
<|rna_seq_start|>{RNA碱基专用token序列}<|rna_seq_end|><|endoftext|>
```

基础节选：

```text
<|rna_seq_start|><|rna_C|><|rna_C|><|rna_U|><|rna_G|><|rna_G|><|rna_U|>…<|rna_seq_end|><|endoftext|>
```

复合模板：

```text
<|rna_seq_start|>{RNA碱基专用token序列}<|rna_seq_end|>
RNA annotation: {证据、基因、物种、转录本类型及转录本ID等字段的JSON对象}<|endoftext|>
```

复合样例节选：

```text
<|rna_seq_start|><|rna_A|><|rna_G|><|rna_A|><|rna_G|><|rna_G|><|rna_G|>…<|rna_seq_end|>
RNA annotation: {"evidence": "Ensembl116 exact genomic splice match", "gene_id": "ENSG00000304685", "gene_name": null, "organism": "Homo sapiens", "taxon_id": 9606, "transcript_biotype": "lncRNA", "transcript_id": "ENST00000805433"}<|endoftext|>
```

注释必须对应实际序列。
缺失字段不补造，gene_name 保留 null。
本版以序列和注释为主。
不将 RNA 家族共识二级结构直接当成每条 RNA 的真实结构。

### Cross-entity

#### 1D 分子—蛋白及蛋白—蛋白

```text
<|mol_smi_start|>{SMILES}<|mol_smi_end|><|mol_sfi_start|>{SELFIES}<|mol_sfi_end|><|prot_aa_start|>{AA符号}<|prot_aa_end|><|endoftext|>
```

BindingDB、STITCH、jglaser 为蛋白—分子配对。
AlphaSeq 为两个蛋白 AA 块。
两实体顺序可交换。
这类 CPT 配对不额外加入亲和力、关系标签或功能注释。

```text
<|prot_aa_start|><A M><A R><A L><A P><A G><A A><A M><A P>…<|prot_aa_end|><|mol_smi_start|>O=C1Nc2ncnc(Nc3ccc(F)c(Cl)c3)c2/C1=C/c1ccc[nH]1<|mol_smi_end|><|mol_sfi_start|>[O][=C][N][C][=N][C][=N][C]…<|mol_sfi_end|><|endoftext|>
```

#### 3D 分子—蛋白及蛋白—蛋白

每个实体携带 1D 与 3D，两个实体组成一条样本。
CrossDocked 有计算构象质量说明。
PPIRef 为两套蛋白 AA 与结构块，没有该质量前缀。

用户粘贴的结构块节选：

```text
<|mol_smi_start|>O=c1[nH]ccc2oc(-c3cccc(C(F)(F)F)c3)cc12<|mol_smi_end|>
<|mol_sfi_start|>[O][=C][NH1][C][=C][C][O][C]…<|mol_sfi_end|>
<|mol_3d_start|>[H 3][N 26][C 91][=C 201][C 59][=C 105][Branch2 -1][Ring1 -1]…<|mol_3d_end|>
<|prot_aa_start|><A A><A E><A A><A G><A I><A T><A G><A T>…<|prot_aa_end|>
<|prot_3d_start|><S 2941><S 3460><S 3759><S 1609><S 1250><S 2165><S 3935><S 562>…<|prot_3d_end|><|endoftext|>
```

对应质量说明内容：

```text
Docking pose (computational).
Source pose label: 0.
Pose RMSD range: 2-4 angstrom.
```

原文称其为“前缀”，但粘贴排版把说明放在 EOS 之后。
这里分开保存两段，不将粘贴顺序当作真实训练拼接顺序。
实际位置需用完整解码或编码代码核验。
原粘贴中的“排版一致”视为编辑说明，不作为训练正文。

质量说明描述计算对接，不是实验结合阳性。
实体各自独立的结构编码不保证保留实体间相对对接姿态。
长蛋白可出现 `Protein segment N:` 块。

#### Interleaved Text

在原文实体提及后插入可靠链接的 1D 表示。
保留提及文字，不插入 3D，也不凭名称猜序列。
来源为 PubMed、bioRxiv、peS2o 全文/摘要与 USPTO。

```text
{原文}{实体提及}{分子SMILES＋SELFIES块或蛋白AA块}{后续原文}<|endoftext|>
```

```text
Concentrations of 20 mug of sulfadiazine<|mol_smi_start|>Nc1ccc(S(=O)(=O)Nc2ncccn2)cc1<|mol_smi_end|><|mol_sfi_start|>[N][C][=C][C]…<|mol_sfi_end|>…<|endoftext|>
```
