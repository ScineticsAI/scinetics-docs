# D1 实体查询鲁棒性试用

## 当前结论

截至 2026-10-26 12:01 UTC，规则查询已由两个固定样本扩成任意本地已安装的 PubChem CID 或 Swiss-Prot accession。[16 个真实查询、5 个非法输入和 8 个名称解析的自测回执](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/selfcheck.json)通过，最慢单次真实查询为 4.619 秒。[两小时监控终结回执](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/monitor-final.json)为 17 轮、失败观测 0；[统一查询验收快照](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/topology-query-acceptance.json)为 `SCOPED_QUERY_PILOT_PASS`。这些 PASS 只证明所选样本的字段回源、规则对账、状态隔离和监控期间的可用性；全覆盖、科学身份与 SFT 训练准入仍为 HOLD。

## 问题与判定

问题：面对用户临时给出的一个 CID 或蛋白 accession，第 04 层能否给出尽可能多的可回源信息，同时避免把跨库候选关系误写成确认事实？

判定以实际查询为单位：应返回来源内字段及原记录定位；原生分子属性与结构计算值相符；跨源字段有来源实体和禁止转写状态；无命中、编号匹配但序列不等、非法编号应明确表现为 HOLD 或拒绝。速度只记录观察值，不作为语义通过的替代指标。

验收时可给出一个 PubChem CID、Swiss-Prot accession，或“名称 + 物种”让名称解析先找候选编号。回复按来源内事实、跨来源候选、异常与缺失分层；每个具体值应能指出原记录或来源表。`--limit` 只控制卡片展示行数，任何截断都保留总数，不能把返回的前几条当成全量结论。

## 本次协议与实际执行

输入包含 CID 2244、3672、1983、962，跨区间 CID，结构键冲突 CID 535705、结构解析 review CID 24258、无命中 CID 999999999，以及 Swiss-Prot O26147、P69905、P23219 和本地 AlphaFold 模型有安装的 P0DJ31；另用 4 个格式错误的编号检查拒绝行为。蛋白覆盖 BioLiP 编号与序列双匹配、仅编号匹配、没有 BioLiP 引用等情形。每次调用[通用查询程序](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/lookup.py)，保存完整 JSON 和 SHA；自测代码在[这里](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/selfcheck.py)。固定样本旧版另由[原有验收回执](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/acceptance.json)检查。

执行中发现：最初只从 PubChem 结构侧表计算阿司匹林的分子式、分子量和 InChIKey；原始 SDF 记录其实已有这些属性及 IUPAC 名称。修订版按字节范围回读原 SDF、验 SHA、解析属性标签，并与规则计算值核对。另发现最初把 ChEMBL 字段放在 CID 卡里，虽然关系标候选，下游仍可能忽视来源边界；修订版为每个字段加入 `source_entity` 与 `transfer_to_query_entity`。

## 观察、限制和下一步检查

阿司匹林卡显示 ChEMBL37 共有 4,087 条来源 activity 记录，默认仅按 ID 返回 5 条，另给出单蛋白靶点的来源观测计数。计数不表示有效靶点或临床效力。P69905 的 BioLiP 来源共 890 条 accession 引用，默认返回前 5 条，首批记录的完整序列与 Swiss-Prot 不同；查询将它们标为仅编号引用候选。P23219 没有当前 BioLiP 引用，保持 0，同时核到 ChEMBL 组件相同 accession 和完整序列及三个来源内靶点条目。此前先接入两套 AlphaFold 安装视图：AFDB 47 的 P23219 CIF/PDB 配对回读原 CIF SHA 后与 Swiss-Prot 599 aa 完整相同；原始 tar 视图中的 P0DJ31 模型压缩及解压 SHA 均正确，但与 Swiss-Prot 的 36 aa 在第 32 位不同（模型 K，来源 E），因此不生成蛋白到模型连边。模型质量与实验结构结论均未验。名称查询另经[候选解析器](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/resolve.py)试用：阿司匹林找到 CID 2244，COX-1 必须区分物种后才能选 accession。

随后补入第三套 **Swiss-Prot CIF v4 已下载部分集合**：[原桥索引](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/af-swiss-bridge-index-receipt.json)复读已独立审计的 542,378 个模型行和 542,277 条 accession/序列候选边，桥文件整 SHA 一致；查询时再读 CIF 原件核 SHA 与完整序列，只有来源标 exact、现场 exact 且 accession 唯一才加候选边。[57 条定序实查](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/af-swiss-query-audit.json)覆盖 12 条 exact、12 条 mismatch、两类各 8 条片段匹配与全部 17 个歧义模型，均按预期连边或隔离。P23219 在这套视图可关联模型，P0DJ31 仍是序列不符。查询按已验 CIF SHA 标出跨视图重复表示：P23219 的 Swiss-Prot CIF 与 AFDB 47 CIF 字节相同；P0DJ31 的 Swiss-Prot CIF 与原 tar 解压 CIF 字节相同。因此同一实体卡中出现两条模型视图记录时，不能计为两套独立结构，也不能将数量相加。CIF 原件还给出全局 pLDDT 来源值，P23219 为 94.12、P0DJ31 为 83.12；这是预测模型自带置信度字段，后者的序列冲突不会因分数而解除。

对 359 个 PubChem SDF 区间所有图解析 review 行建立[原件 CID 索引](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/pubchem-review-index-receipt.json)：41,676 条逐行原件 SHA 一致、CID 可读、无重复。CID 24258 能取回原生属性，但结构状态仍 HOLD。跨 8 个 CID 区间的[1,024 条 SDF/图属性定距抽样](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/structure-spotcheck.json)中，1,014 条按原生数值精度及分子式元素计数规则一致，10 条 InChIKey 的非连接性区块有差异；原件 SHA 全通过。最初另报 6 条分子量差约 0.01 g/mol、2 条分子式元素书写顺序不同，经规则区分后未作为身份冲突。[10 条冲突查询复核](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/conflict-audit.json)均停止跨库边；它们的 CID-SMILES 计算键与原生 SDF 键一致，差异集中在图结构计算表示。这个分层抽样不能推算全库冲突比例。

另复用已有通过独立审计的 [181,221 条 ChEBI/PubChem 来源候选桥](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/chebi-candidate-index-receipt.json)：来源原桥有 172,816 条完整键相符、7,235 条键冲突，其余为缺字段或 review；当前查询还要求本地 SDF 原生键与图计算键一致、可得的分子式相容，才返回候选连边。ChEBI 的[原生 compounds、chemical_data、CAS 数据库 accession 索引](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/chebi-native-index-receipt.json)从审计通过的表逐行构建。阿司匹林候选 `CHEBI:15365` 的来源表明确列出 `CAS=50-78-2`，其 `status_id=1` 在同一原生 `status` 表中标为 `CHECKED`；这一字段对 ChEBI 记录是已标型原值，但跨到 CID 2244 仍需候选身份验收。PubChem 同义词自身还有三个通过 CAS 格式校验的字符串，不能仅凭外形选定正式注册号。

[40 个蛋白扩展样本](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/protein-spotcheck.json)全部通过来源记录 SHA、序列与候选状态检查，分为 20 个有 BioLiP 引用和 20 个无引用的 accession；这是按来源/编号顺序选择，不能代表所有蛋白。

随后针对结构行重复、缺失、未解析、原 SDF 不可读、非有限分子量和明显冲突分子量进行[6 项故障注入](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/fault-injection.json)：全部返回明确 HOLD，跨源边为 0。明显冲突的分子量此前只记录异常，仍可能继续连候选边，现已修正为阻断连边。原始 AlphaFold tar 安装视图的[完整 Swiss-Prot 交集](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/af-overlap-audit.json)仅有 15 个 accession，在 699,158 个 CIF 模型中不能以文件名数量推断已审蛋白覆盖；15 个逐件验压缩与解压 SHA、CIF 序列后，14 个完整相同、P0DJ31 不同。独立的 AFDB 47 视图有 553,612 对本地文件，其中 116,491 对的 accession 落在本地 Swiss-Prot；[32 个定序样本](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/afdb47-sample-audit.json)为 24 个主模型 F1 序列完全一致、8 个其他 isoform 与主序列不同，查询只给前者候选连边。这是按哈希顺序抽样，不代表全交集准确率。

[2 项辅助源断连注入](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/auxiliary-fault-injection.json)分别临时移去 CID 同义词库和 ChEMBL 本地库：CID 2244 的原 SDF 字段仍可回读并验 SHA，整卡状态改为 `HOLD_AUXILIARY_SOURCE_UNAVAILABLE`。剩余来源上的候选边保留自身候选状态，缺失来源不被伪装成“没有同义词/没有 ChEMBL 记录”。

蛋白名称原本只经 ChEMBL 同义词找候选 accession，现增加[Swiss-Prot 原件精确名称索引](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/swiss-name-index-receipt.json)：505 个分片的 575,748 条已审记录均核原记录 SHA，抽出 1,644,273 条 `DE Full` 或 `GN Name` 原值；名称命中时再回读并验证该字段。`PTGS1 + Homo sapiens` 同时获得 Swiss-Prot 与 ChEMBL 来源线索；`DNA-directed RNA polymerase subunit Rpo10 + Methanothermobacter thermautotrophicus` 则由 Swiss-Prot 原件找到 O26147。名称匹配仍可能跨物种或同名蛋白歧义，必须选 accession 再查实体卡。

查询卡新增 Swiss-Prot `FT` 实际出现的全部特征类型：每类给出总数、按 `--limit` 返回的原文与原记录行号，并显式标记截断。P23219 的 `SITE 529` 注释原文为 `Aspirin-acetylated serine`，位于源记录第 670–671 行；这只是该蛋白来源注释。CID 2244 卡中的 ChEMBL 来源可按 29 条实验记录找到人源 `CHEMBL221` 单蛋白靶点及 ChEMBL 组件的 `P23219` accession 来源声明；同时其 `drug_mechanism` 的 `Cyclooxygenase inhibitor` 指向 `CHEMBL2094253` **蛋白家族**靶点。机制行不能直接改写成针对 P23219 的已验证作用，实验记录计数也不能当效力。由分子、ChEMBL 化合物、实验靶点到 Swiss-Prot 的链路在现阶段仅用于带证据的候选探索。

阿司匹林的 ChEMBL 单蛋白实验靶点默认前 5 行按观测数排序，COX-1/COX-2 各出现人源和羊源记录（人源 `CHEMBL221` COX-1 为 29 行、`CHEMBL230` COX-2 为 39 行）。靶点名称相近不代表同一蛋白，查询保留物种和靶点 ID。

[阿司匹林到人源 COX-1/COX-2 的端到端候选路径检查](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/aspirin-path-audit.json)已按当前代码通过：CID 2244 的公式、分子量、InChIKey 回到 PubChem 原 SDF；ChEBI 的 `50-78-2` 是 `CHECKED` 的来源内 CAS；ChEMBL 的 `CHEMBL221` 有 29 条实验记录，组件 162 的 accession 与 Swiss-Prot P23219 完整序列相符，P23219 原注释保留第 529 位信息；另一路人源 COX-2 `CHEMBL230` 有 39 条实验记录，其组件 148 与 P35354 完整序列相符，P35354 原注释标出第 516 位。回执逐段标出候选身份和禁止转写边界，不把这一条链解释为独立证实的疗效。

人胰岛素 P01308 的试查还暴露了截断后的总体判断风险：BioLiP 侧表有 497 条 accession 引用，按整份已审分类表汇总，**同一来源记录同时满足 accession 与完整序列的为 0 条**；默认返回的前 5 条也逐件核对为仅编号引用、序列不同。查询现同时给出全侧表的分类计数和逐件回读的返回项，明确两种证据层级。

P69905 的 BioLiP 侧表有 890 条编号引用，其中 3 条同记录 accession 与全序列相符；原按来源顺序取前 5 条可能漏掉它们。现在先取分类为相符的 3 条并逐条回读原件，随后才返回其他编号引用。P01308 则没有全序列相符的 BioLiP 行，不会因为数量多而自动补出“相符”关系。

Swiss-Prot `DR` 交叉引用也已扩为原记录实际出现的全部数据库类型，每类给出来源原文、行号、总数和截断状态。P23219 有 91 类，其中 DrugBank 145 行；这只证明 Swiss-Prot 原件列出了这些引用，不自动验证被引用数据库的记录或作用关系。

[长蛋白与模型截断边界检查](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/large-protein-boundary-audit.json)发现并修正模型顺序问题：Titin（Q8WZ42）全长 34,350 aa，有 166 个 AFDB47 本地片段模型，原 `--limit 1` 会先取字典序中的 `F100`；现按片段号排序先取 `F1`。`F1` 仅 1,400 aa，因此不与全长蛋白建立序列完全相同的候选边。其 285 条来源 `DOMAIN` 特征仅返回 1 条时有明确截断标记。另对 Q01958 的 3 条 Swiss-Prot CIF 候选先取来源标为 exact 的一条，再现场验 CIF SHA 和全序列，避免第一个 mismatch 占满输出限额。两项检查均通过。

BioLiP 的候选边现在还保留来源原文中的结合位点残基、催化残基、PubMed 编号、分辨率和亲和力字段，均与 `coordinate_validation` 和禁止跨源转写状态同列。O26147 的 `1ef4/BS01/ZN` 候选来源位点写作 `C6 C9`，可回到 BioLiP 原记录，但尚未独立验坐标几何或相互作用。

[跨 8 个 CID 区间的 24 次实际查询](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/molecule-range-audit.json)均通过原 SDF 逐条 SHA、原生/计算 InChIKey 对账和候选边状态检查；选择方法为每区间从先前 MATCH 样本中按哈希排序取 3 个，因此不覆盖 review/冲突集合，也不能作为全库通过率。此前 40 个蛋白样本在 `FT` 投影后重跑仍为 40/40。

对细粒度 PubChem 图侧表逐区间检查又发现：359 个已审原始 SDF 文件对应的图侧表只有 352 个区间带完成回执；7 个仍是 `BUILDING`，当前只写出 1,660,000 条部分图行。这不推翻原始 SDF 359/359 来源审计，但原版按 CID 查询会漏掉 7 个区间的文件尾部。现对这 7 个已审 SDF 全部 3,133,582 条记录重新逐条建立[精确 CID/字节范围索引](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/pubchem-partial-native-cid-receipt.json)，CID 标题与字段全部一致，7 个整文件 SHA 均与已审值一致。[区间审计](/nas/nas8/users/wzc/audits/d1-entity-card-pilot-20261026/graph-interval-audit.json)在每个区间各查一条已解析行和一条原先缺失的尾部 CID：尾部 7 条均逐条回读并核 SHA，能取原生属性，仍标 `HOLD_GRAPH_INTERVAL_INCOMPLETE` 且零跨库边。来源记录可定位与衍生结构图可连边在状态上分开。

当前可用的是按字段返回的来源事实、计算值与候选关系；不能把 ChEMBL 机制/适应症、BioLiP 作用或 AlphaFold 模型文件名匹配直接合并进所查实体的确定描述。下一轮继续检查来源不可读、歧义名称、长记录和数值冲突时的表现，随后更新本页与回执。完整第 04 层状态仍以[科学拓扑正本](../archive/data/d1-stage-status-20261025/04-scientific-topology/README.md)为准。
