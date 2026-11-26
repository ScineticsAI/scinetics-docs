## 怎样阅读这条管线
上方是**任务回执**，只报告脚本读了多少、写了多少、是否结束；本节是**处理方法和覆盖清单**。`已运行`表示有该步骤的产物或回执，`计划`表示拟采用的操作、尚未在 D1 对该来源执行。两者都不等于 `D1 READY`。原始来源总表见[raw](../raw-20261115/raw.md)，质量优先顺序见[来源加工优先级](processing-priority.md)。

**PubChem口径补充，2026-10-23 08:25 UTC：** 上方把旧生产快照与v10候选登记分开显示。旧快照的352/359和7个BUILDING是遗留文件状态；v10只读登记经`registration-receipt.json`和`sources.json`摘要/分母检查，为359/359个完整来源候选、124,664,206条候选记录、42,525条待复核、剩余0条。旧生产未改，继承的旧来源没有在本轮逐个重审。CPU监督器仍读取v9候选354/359；本页v10行直接读取[新版登记](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261023_pubchem_remaining_v1/registration-v10/registration-receipt.json)。证据及只读查询边界见[五源接续与v10登记](../../experiments/records/20261023-pubchem-remaining.md)。候选解析不是化学身份或D1准入验收。

### 每个阶段具体做什么

| 阶段 | 输入 → 操作 → 输出 | 必须检查什么 | 当前边界 |
|---|---|---|---|
| 0. 来源登记 | 数据集发布版本、原始路径/归档成员 → 记录来源命名空间、文件大小/哈希、原生 ID 和读取权限 → 来源清单 | 压缩包与解包文件是同一来源；迁移路径要按存储域核实；不可读、未定位单列 | 已登记不等于逐记录读取；现有原始来源仍有访问和定位缺口 |
| 1. 原生解析 | FASTA、DAT、SDF、TSV、JSONL、mmCIF 等 → 按格式流式读取，保留原行/记录、偏移和哈希，隔离格式错误 → `source_record` 与可查询列 | 输入总数＝通过＋待复核＋失败；原文件 SHA、分片行数和断点可重验 | 只有下表标明“已运行”的来源做过相应解析，不能把一个格式的完成推广到全库 |
| 2. 表示与身份 | 原生 ID、序列、图、结构、文本 → 提取精确表示和版本化键，保留原始字段 → 序列/分子图/结构/文献候选 | 同序列不自动是同生物实体；CID/名称不自动是同一立体分子；结构预测与实验测量区分 | 多数跨来源合并尚未核验；模型提及只是一条候选 |
| 3. 事实与关系 | 原始实验表、结构注释、文献证据 → 连接参与方、角色、测量类型、单位、条件和引用 → 可回查的关系/观测 | 共现不提升为相互作用；不同终点、不同条件和重复实验不强并；证据指回原文或原记录 | BioLiP 有原始注释双参与方关系；全来源关系图未完成 |
| 4. 质量与划分 | 来源记录与关系 → 审查证据、去重候选、污染/泄漏、来源分层和训练/验证划分 → 保留、隔离、拒绝账本 | 保留原文及拒绝原因；按序列、结构、文献或任务适用的簇隔离，不只按文件名随机切 | 尚无完整 D1 质量验收或冻结划分 |
| 5. 未编码 SFT 构造 | 通过限定范围的拓扑与划分 → 按任务规则构造输入、答案与来源证据 → 未编码 SFT 记录、任务规则和拒绝账本 | 每个答案能回查原字段/跨度；保留父对象、条件、单位、比较符及 split；统计来源/模态/任务记录数 | 这是当前限域交付终点；D1-SFT 目标样本尚未落盘，旧 CPT 父版不算本轮交付 |
| 6. SFT 配比方案 | 已验收的未编码候选池 → 按来源、模态、任务和质量层设目标权重、曝光上限与抽样规则 → 配方及候选选择清单 | 库存、入选与计划曝光分开；验证/测试不参与抽样；编码前配比只能按记录及估计长度规划 | D1-SFT 本轮配方尚未冻结 |
| 7. 编码与混合 | 未编码样本和配方 → 模型专属模板、tokenizer、loss mask、长度/截断和 packing → 编码视图；按真实 token 和监督 token 校准配比 | 逐样本可回到未编码 ID；截断不得丢失答案或科学条件；核实际曝光和 token 分母 | 独立于原件校验、拓扑及 SFT 构造；不属于当前限域交付 |
| 8. 发布与读取 | 编码视图 → 冻结 manifest、代码/参数、文件 SHA、验证与读取回执 → 训练 `READY` | 从 manifest 随机读取样本、核对计数与血缘，并用固定验证集做训练前审查 | 两个新变种均无训练 `READY` 回执 |

**一条记录如何流转（示意，不是已发布样本）：** PubChem SDF 中带原生 CID 的一个结构块，先保留文件、字节位置和原始块 SHA；RDKit 解出带立体信息的图表示，解析失败则进入 `needs_review`；再以 CID 辅助表补来源名称。只有 BindingDB 配体、靶标、测量端点及条件逐边核验后，才可构造相应实验关系的 SFT 问答；未验时可只做 PubChem 来源内字段任务。样本先保存原生输入、答案、证据与 split，下一环节才编码。当前 PubChem 2D 图解析与 CID 索引已运行，BindingDB 跨源确认和 D1 监督数据构造仍属后续工作。

### 当前正在做的事：逐任务输入、动作和输出

| 任务 | 具体输入与动作 | 产物/示例 | 还没有做的事 |
|---|---|---|---|
| UniRef50 | 逐条读原始 FASTA；保存 `UniRef50_...` cluster ID、`RepID`、`TaxID`、原头、代表序列 SHA、长度、原记录字节区间；异常氨基酸符号标为待复核 | 一条 FASTA → 一条带 `cluster_id` 与 `representative_id` 的 Parquet 来源记录；[实现](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_resource_expansion/uniref_parse.py) | 不把 cluster 全成员当成这条代表序列，也未完成跨来源实体合并 |
| TrEMBL | 逐条流式解析 11 个 DAT 原源，沿用冻结的 UniProt 字段解析逻辑；保存原文、原生 accession、序列和来源位置 | 149,430,635 条是原源解析记录数；[执行方案](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_resource_expansion/PLAN.md) | `unreviewed` 不变成 Swiss-Prot 的 `reviewed`；未据此准入训练 |
| 核酸 10 文件 | FASTA 保留大小写及 T/U、原序列哈希；GTF 保留 1-based 闭区间与 gene/transcript 引用；BED 保留 0-based 半开区间，SCREEN 第 6 列按 class 而非 strand 解释。每文件独立核验源 SHA、大小与 gzip CRC | 例如 GTF 的 `gene_id` 成为来源引用，BED 的 `[start,end)` 成为区域表示；[实现](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_parallel_production/nucleic_parse.py) | 61,350,737 条是这 10 文件的解析量；Stockholm/PFM/表达矩阵等尚未覆盖；字面相同序列不生成 `same_as` |
| 核酸查询投影 | 把上一步已核验 JSONL 转为 Parquet，按分片核对输入 SHA/行数，建立可查询视图 | 一条原始序列行 → 保留原来源定位的查询行；[执行方案](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_resource_expansion/PLAN.md) | 查询便利性不等于科学实体确认 |
| PubChem 2D | 对 359 个 SDF 文件逐记录使用 RDKit 解析；保留 CID、原始位置/哈希、显式氢和立体信息的图表示；解析失败进入 `needs_review` | 一个 SDF 结构块 → `CID + 图表示 + 来源定位 + 状态`；上方文件进度和待复核数来自[运行回执](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_resource_expansion/live-status.json) | 未解析完的文件不得算完成；CID 不代替严格结构身份，也未完成跨库合并 |
| PubChem CID synonym | 原始单文件的 117,915,648 行逐行保留字面 CID、别名和位置；在 1,180 个已验收分片上建 CID 范围索引，查询后再做精确字面匹配 | 查询 CID 只返回该原源的别名行及定位；[实现](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_parallel_production/pubchem_index.py) | 索引完成不代表 PubChem 所有辅助表均处理完，也不证明别名对应唯一规范分子 |
| PMC Common Pile 豆包 | 渐进遍历原始 17 个 JSONL 文件；单篇按段落/句子边界切成最多 24,000 字符视图，保留行 SHA、字节位置、原生 ID、全文/视图坐标。模型给原文短引文，程序在输入内唯一定位；不能定位的提及单独隔离 | 一条提及 → `原文引文 + 位置 + 候选类型/名称`；`partial` 表示仅部分提及通过；[协议](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_ark_priority_pmc/PLAN.md) | 模型只给候选，未完成语义准确率、实体消歧、撤稿和科学事实核验；队列数不等于全文库覆盖 |
| FineWeb 限定文本 | 对限定的原始 Parquet 文本块，用豆包或现有本地 Qwen 服务抽取带原文位置的候选提及；结构不符或引文不在原文则失败隔离 | 一段网页文字 → 可回查的候选 span；上方 Ark 和 Qwen 是不同范围/服务的队列，不应相加当唯一文档数；[并行方案](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_parallel_production/PLAN.md) | 网页噪声与地名误标等尚需科学审查；现有队列收尾后不自动扩大网页生产 |
| Swiss-Prot + BioLiP 注释 | 已分别解析 575,748 条 reviewed DAT 与 989,058 条 BioLiP 原始注释；按序列和原生引用构建候选桥，保留配体/受体及观测字段 | 一条 BioLiP 注释可查其配体、受体与原字段；匹配结果保留“序列同、引用异”等不一致；[原源结果](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_raw_entity_foundation/protein-cross-source-bridge-v1/RESULT.md) | 这条桥不是生物身份最终合并；BioLiP 坐标、结构质检与 split 仍未完成 |

### 全部已登记数据集：具体要执行什么

以下操作按来源分别实施。`计划`表示明确的 D1 接入动作，**不是已经运行**；上表已有步骤的来源在这里也只登记其后续缺口。例子均为**字段/处理示意**，不冒充真实来源行。点击名称可看原始位置、规模与来源状态。

| 来源 | 具体操作方式与一个例子 | D1 接入状态 |
|---|---|---|
| [FineWeb-Edu sample-10BT](../raw-20261115/datasets/fineweb-edu-sample-10bt.md) | 读原始 Parquet 行，保留文档 ID、URL/文本与行定位；筛除网页模板和重复载荷，再计量普通文本 token。例：重复导航段标为噪声候选。 | 有界文本候选抽取已运行；全量质量/划分未做 |
| [FineFineWeb](../raw-20261115/datasets/finefineweb.md) | 分生物、化学、医学、健康来源保留原领域标签，按文档去重并核查内容质量。例：同一网页跨类别出现时保留来源记录、另记重复组。 | 计划 |
| [PMC / Common Pile](../raw-20261115/datasets/pmc-common-pile.md) | 以原始论文 JSONL 行为单位保存原生 ID、metadata、正文 SHA；切段抽带引文的候选，再核对论文身份和事实。例：一句药物—靶标叙述只保留证据 span 候选。 | 豆包提及候选在运行；事实/全库验收未做 |
| [peS2o v3](../raw-20261115/datasets/pes2o-v3.md) | 按论文/摘要原生 ID 读取文本，保留章节和引用位置；与 PMC/PubMed 比较同文献重复，不把不同版本静默合并。例：相同 DOI 的两个来源保留两条 provenance。 | 计划 |
| [PubMed](../raw-20261115/datasets/pubmed.md) | 解析 PMID、标题、摘要、期刊/日期及外部链接；按 PMID 连接全文候选、记录撤稿/勘误。例：PMID 连接 PMC ID 是文献关系，不是两份正文相同证明。 | 计划 |
| [bioRxiv / Europe PMC](../raw-20261115/datasets/biorxiv-europe-pmc.md) | 解析 DOI、版本、发布日期与摘要，保留预印本身份；与正式论文只建立版本/候选关系。例：v2 摘要不覆盖 v1 原文。 | 计划 |
| [UniRef50](../raw-20261115/datasets/uniref50.md) | 解析 FASTA cluster、代表序列和来源坐标；通过显式成员表再判断成员关系。例：`RepID` 是代表引用，不是所有成员的主键。 | 原源解析完成；成员/实体关系未验 |
| [UniProt Swiss-Prot](../raw-20261115/datasets/uniprot-swiss-prot.md) | 解析 reviewed DAT 的 accession、序列、注释及来源证据，保留次级 accession；按精确序列和原生引用提出跨源候选。例：两个 accession 引向同一条 DAT 时仍保留两种引用角色。 | 原源解析及 BioLiP 桥已运行；全源关系未完成 |
| [UniProt TrEMBL](../raw-20261115/datasets/uniprot-trembl.md) | 按 DAT 原始记录保留 accession、序列及 `unreviewed` 标签，检查格式与来源 SHA。例：与 Swiss 序列相同只产生候选，不继承 reviewed 证据。 | 原源解析完成；质量/合并未验 |
| [wwPDB mmCIF](../raw-20261115/datasets/wwpdb-mmcif.md) | 按 PDB 条目、model、链和残基读坐标及实验元数据；核验链—序列映射和解析质量。例：链 A 的缺失残基要显式保留。 | 计划 |
| [AlphaFold Swiss-Prot CIF v4](../raw-20261115/datasets/alphafold-swiss-prot-cif-v4.md) | 按预测结构 ID、蛋白引用和残基坐标读取 CIF，保留置信度与预测来源；与实验结构分开。例：相同序列的预测 CIF 不覆盖 PDB 实验构象。 | 计划 |
| [AlphaFold 47 蛋白组](../raw-20261115/datasets/alphafold-47-proteomes.md) | 逐蛋白组保留物种、原生蛋白 ID、版本及预测结构；按序列和物种提出链接。例：跨物种同序列仍保留两个来源记录。 | 计划 |
| [Proteina 官方训练索引](../raw-20261115/datasets/proteina-training-index.md) | 将索引行当作上游选择/划分元数据，反查其指向的结构和过滤条件。例：训练索引包含某 PDB ID 不等于新增一份结构源。 | 计划 |
| [AlphaFold 原始归档分片](../raw-20261115/datasets/alphafold-original-archives.md) | 核对归档成员清单、压缩完整性、成员 ID/哈希；同展开文件建立副本关系。例：`archive/member.cif` 与展开 CIF 计一次科学记录。 | 计划 |
| [AlphaFold 恢复原包](../raw-20261115/datasets/alphafold-restored-archives.md) | 验证恢复包与原始分片的来源/内容对应，保留恢复过程回执。例：恢复后的文件名变了，仍用成员哈希确认对应。 | 计划 |
| [FoldComp AFDB-v4 D21M](../raw-20261115/datasets/foldcomp-afdb-v4-d21m.md) | 读取 FoldComp 索引并按需解码结构，保存来源成员、序列/坐标检查与解码版本。例：解码缓存不算另一个独立结构数据集。 | 计划 |
| [AFDB50 作者 v3 聚类映射](../raw-20261115/datasets/afdb50-v3-cluster-mapping.md) | 解析成员—cluster 映射和映射版本，关联结构索引但不改原结构身份。例：cluster 代表只用于采样分组。 | 计划 |
| [PubChem 全量 2D SDF](../raw-20261115/datasets/pubchem-2d-sdf.md) | RDKit 解析每个 SDF 块的 CID、原始位置、立体/电荷图表示；错误记录保留。例：同 CID 的不同立体记录不能凭 CID 强并。 | 旧池已退出；候选登记354/359、五源待续；规范实体/训练准入未验 |
| [PubChem 3D 单构象](../raw-20261115/datasets/pubchem-3d.md) | 读 CID、构象 ID、原子映射与 3D 坐标，检查几何及与 2D 图的原子对应。例：同 CID 的两个构象分别保留。 | 历史元数据索引可复用；D1 原源核验计划 |
| [PubChem 月度 SDF](../raw-20261115/datasets/pubchem-monthly-sdf.md) | 保留月份/发布批次和变更类型，按 CID+来源版本追踪增删改。例：9 月属性更新不直接覆盖旧快照。 | 计划 |
| [PubChem CID 辅助表](../raw-20261115/datasets/pubchem-cid.md) | 分表读 Title、SMILES、IUPAC、Synonym、CID-PMID，保留原文字面值与来源行；按 CID 建查询索引。例：一个 CID 的两个别名都留原行。 | Synonym 单文件及索引完成；其余表未全量完成 |
| [PubChem 描述文本](../raw-20261115/datasets/pubchem-description-text.md) | 保存 CID、描述段落、来源/引用；区分事实、预测和营销表述，匹配图/实验记录。例：描述提到“抑制”先作为文本陈述。 | 计划 |
| [MolTextNet](../raw-20261115/datasets/moltextnet.md) | 读分子—描述成对行，保留原生配对 ID、结构字面值及文本；检查分子解析和配对泄漏。例：同一结构跨训练/验证配对需隔离。 | 历史分子索引可复用；D1 配对验收计划 |
| [PCQM4Mv2](../raw-20261115/datasets/pcqm4mv2.md) | 读原生行、图/构象和目标性质，保留上游 split 与计算条件；失败结构隔离。例：同图的两个计算构象不按 SMILES 直接合并目标。 | 历史分子索引可复用；D1 原源验收计划 |
| [PubChemQC JCIM2017 B3LYP](../raw-20261115/datasets/pubchemqc-jcim2017-b3lyp.md) | 读 QC 原生记录、分子结构、计算方法和目标量单位；保留解析错误。例：B3LYP 计算值不写成实验测量。 | 历史分子索引可复用；原包定位/验收仍有缺口 |
| [ZINC20 2D](../raw-20261115/datasets/zinc20-2d.md) | 解析 ZINC 原生 ID 与 2D 图，保留供应/版本信息；按严格立体图比较其它分子源。例：可采购标签不表示实测活性。 | 计划；不在现有五类分子 source-files 索引中 |
| [ZINC20 3D](../raw-20261115/datasets/zinc20-3d.md) | 解析构象文件、ZINC ID、质子化/立体状态与坐标，核对对应 2D 图。例：质子化差异保留不同表示。 | 计划 |
| [BindingDB](../raw-20261115/datasets/bindingdb.md) | 逐 TSV 实验行保留配体、靶标、测量类型、原数值/不等号、单位、条件与 PMID/DOI。例：`IC50 < 10 nM` 不转成精确 `Kd=10 nM`。 | 计划 |
| [STITCH](../raw-20261115/datasets/stitch.md) | 读化学物—蛋白关联及来源证据类型/得分；区分数据库推断与实验测量。例：关联得分不作为亲和力数值。 | 计划 |
| [jglaser/binding_affinity](../raw-20261115/datasets/jglaser-binding-affinity.md) | 保留上游目标、配体、亲和力标签、单位与原始 split，核查与 BindingDB/PDB 重合。例：同一复合物重复出现在训练和验证需隔离。 | 计划 |
| [Open-AlphaSeq](../raw-20261115/datasets/open-alphaseq.md) | 保留蛋白对、实验设计、测量读数与批次；建立双参与方关系。例：未测量组合不能当负例。 | 计划 |
| [CrossDocked2020 v1.3](../raw-20261115/datasets/crossdocked2020-v1-3.md) | 读靶标—配体 pose、原始文件/成员、坐标及 docking 来源；逐 pose 保留能量/标签定义。例：docking pose 不是实验结合构象。 | 历史 selected 样本验证可复用；原源全量覆盖未验 |
| [BioLiP3](../raw-20261115/datasets/biolip3.md) | 从原始注释建立受体、配体、结构文件和观测字段的双参与方关系；核对 FASTA 序列，按需再读坐标。例：`dna`/`rna` 类别标签不当作具体 CCD。 | 989,058 注释关系已解析；54 待复核；坐标/划分未完成 |
| [PPIRef](../raw-20261115/datasets/ppiref.md) | 读蛋白—蛋白复合物的两条链、序列与界面定义，核对来源结构和链映射。例：链 A/B 是同一复合物中的两个角色。 | 计划 |
| [USPTO RXN Interleaved](../raw-20261115/datasets/uspto-rxn-interleaved.md) | 解析反应式中的反应物、试剂、产物与原文顺序，检查原子映射和不完整/失败反应。例：试剂不作为产物原子来源。 | 计划 |

**接下来的可核验交付：** 优先完成[高质量来源](processing-priority.md)的原源解析与关系核验；每新增一条来源支路，在该数据集专页写实际输入范围、适配器、示例原记录/输出记录、通过与失败计数和回执链接，再在上表把 `计划` 改为具体已完成阶段。原始来源已登记的 35 类不等于 35 类都已进入处理队列；不能靠本页的处理器存活状态推断完成度。
