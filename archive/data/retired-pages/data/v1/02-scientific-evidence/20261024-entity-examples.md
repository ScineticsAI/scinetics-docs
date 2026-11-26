# 实体与关系产物：真实案例

核对日期：2026-10-22 UTC；Rhea案例追加于2026-10-24 UTC。本文展示已有查询产物，帮助验收[整理工作清单](../../../../d1-stage-status-20261025/20261025-work-checklist.md)。这些是局部来源快照的实例，不是全库实体图完成声明。当前目标先到可追溯的实体与关系底座；不做 D0 回连，压缩、重写和训练发布属于后续阶段。

## 怎样阅读产物

| 对象 | 保存什么 | 不应混淆的概念 |
|---|---|---|
| 来源记录 | 数据集及版本、原生 ID、文件/归档成员、行或字节位置、哈希 | 同一条记录的压缩与解压副本不是两份独立知识。 |
| 实体与表示 | 带命名空间的编号、名称、序列/结构表示和对应证据 | 相同名称或序列不能单独证明同一生物实体。 |
| 关系或观测 | 多个参与实体及角色、实验/结构/文献上下文 | 文本共现、来源注释、实验测量与独立核验分别标注。 |
| 证据与状态 | 原记录或原文位置、规则/模型版本、核验结果、歧义与拒绝原因 | 候选不等于事实；部分通过不等于完整通过。 |

最终实体页应能分别展开来源、不同表示、关联观测、证据和未解决事项。现阶段这些信息分布在 Parquet/SQLite 和回执中，尚未统一发布成全局实体服务。

## 案例 A：分子 CID 2244 的名称

2026-10-22 使用已发布 PubChem CID 查询索引执行 `query('2244', limit=3)`，得到本快照 **698 条名称记录**，返回前三条如下。698 是来源名称记录数，不是去重名称数或文献数。

| 命名空间 / ID | 名称原文 | 原始记录序号 | 字节位置 |
|---|---|---:|---:|
| pubchem.cid / 2244 | aspirin | 107794 | 3010459 |
| pubchem.cid / 2244 | ACETYLSALICYLIC ACID | 107795 | 3010472 |
| pubchem.cid / 2244 | 50-78-2 | 107796 | 3010498 |

来源字段为 `CID-Synonym-filtered`，每条记录另存原始行 SHA256。这里的关系是“来源把该名称登记在 CID 2244 下”，状态为 `native_source_reference_only`。

**已具备：** 按 CID 查询名称和回查原始证据。**尚未具备：** 这份案例中没有查询并核验结构、论文或 BindingDB 关系；不能将模型识别出的同名文本直接作为确认的 CID 身份。

复查实现：[pubchem_index.py](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_parallel_production/pubchem_index.py)，调用 `query('2244', limit=3)`；[索引回执](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_parallel_production/pubchem-index/receipt.json)。查询会核对索引和来源分片哈希。

## 案例 B：蛋白 O26147 的跨来源关联

[冻结查询结果](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_raw_entity_foundation/protein-cross-source-bridge-v1/query-cases-v1/same_target_both.json)中，Swiss-Prot 条目 `RPO10_METTH` 的主 accession 为 `O26147`，与 BioLiP 来源记录序号 `10008` 相连。

| 字段 | 实际值与含义 |
|---|---|
| Swiss-Prot 来源条目 | RPO10_METTH；O26147；原记录序号 409910 |
| BioLiP 受体 | PDB 1ef4，链 A |
| 跨来源证据 | 完整 accession 引用一致，且声明的序列逐字符一致；两种证据落在同一条 Swiss-Prot 记录上 |
| 共同参与的记录 | BioLiP 1ef4 / BS01 |
| 配体实例 | 1ef4_ZN_A_1.pdb，CCD 引用 ZN |
| 来源中的文献引用 | PMID 10841539；仅表示来源登记该引用 |

```text
Swiss-Prot O26147
    │ accession引用一致 + 字面序列一致
    ▼
BioLiP 受体 1ef4 / A ──受体角色──► 位点记录 1ef4 / BS01
                                      ▲             │
配体实例 1ef4_ZN_A_1.pdb ──配体角色───┘             └─来源引用─► PMID 10841539
```

**已具备：** 保留两个来源记录，能解释为何相连，也能查到共同参与的配体和文献引用。**尚未具备：** `coordinate_validation=false`、`training_admission=false`；没有独立验证坐标几何、论文结论或把两条记录强行合成全局生物身份。文件名目前是来源预期成员定位，不能视作该查询已读取并验证结构文件。

验收时还应查[不同目标案例](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_raw_entity_foundation/protein-cross-source-bridge-v1/query-cases-v1/different_target_both.json)：编号和序列可能指向不同来源记录，必须保留冲突，不能只展示成功案例。[跨来源验收说明](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_raw_entity_foundation/protein-cross-source-bridge-v1/RESULT.md)列出完整分母与限制。

## 案例 C：同一条记录关联蛋白和 RNA

[BioLiP 查询案例集](/nas/nas8/users/wzc/../../../nas7/AI4AI/experiments/data/20261022_raw_entity_foundation/biolip-native-v1/query-projection-v2/query-cases.json)的 `polymer_category` 案例中，一条来源记录为 `1a1t / BS01`：

| 参与方 | 来源信息 |
|---|---|
| 蛋白受体 | 链 A；原生键 1a1tA；UniProt 引用 Q75677 |
| RNA 配体实例 | 链 B；来源类别 rna；原始范围字段 `201 ~ 220`；定位名 1a1t_rna_B_0.pdb |
| 关系依据 | BioLiP 原始注释，`source_annotation_not_independent_interaction_validation` |

```text
蛋白受体 1a1t / A ──受体角色──► 来源关系记录 1a1t / BS01 ◄──配体角色── RNA实例 / B
```

这条记录可以从蛋白和 RNA 两侧查询，不需要复制成两条独立实验。`rna` 在这里是来源类别，不是分子 CCD 编号。**尚未核验**该 RNA 的具体序列身份、结构坐标以及跨来源等价关系，因此保留实例定位和类别，不编造统一 RNA ID。

## 案例 D：Rhea 反应的显式分子参与链

原始Rhea 142 RDF中的 `RHEA:10000` 有一条可回源的链：反应 `http://rdf.rhea-db.org/10000` 经原生 `rh:side` 指向 `10000_L`，再经 `rh:contains` 指向 `Participant_10000_compound_4808`，经 `rh:compound` 指向 `Compound_4808`，最后由该节点的 `rh:chebi` 指向 `CHEBI:16459`。四段直接谓词分别在RDF一级元素序号55、60、57、58，且各有子元素位置。EB-eye XML同ID也显式引用该ChEBI原生ID，本轮ChEBI SDF中存在该ID。上述是来源声明加严格谓词链，不表示侧标识`_L`已经核验为通用“底物”角色，也不表示SDF结构与反应参与化学态完全相同。

同一份[全量候选路径](/nas/nas8/users/wzc/../../../../data0/shared/wzc-nonprotein-audit-20261024/w1/rhea-participants-v1/full/paths.jsonl.gz)同时保留失败/歧义：`RHEA:10008` 的`10008_L`能到`Compound_10594`，该节点却无原生`rh:chebi`，故只留`review_incomplete_chain`；`RHEA:10972`显式指向`CHEBI:4194`，但本轮ChEBI SDF原生ID未命中，仍留候选并标记视图差异。全量37,222条side边、90,303条路径经[独立回源重建](/nas/nas8/users/wzc/../../../../data0/shared/wzc-nonprotein-audit-20261024/w1/rhea-participants-v1/full/independent-audit.json)PASS：82,655条路径到达ChEBI URI，7,648条止于没有`rh:chebi`的Compound；到达ChEBI的路径中17条没有本轮SDF ID命中。可以据此检查一个成功、一类缺边和一类跨视图未命中，而不把候选强行合并成统一分子。

## 案例 E：GNPS 谱记录与 ChEBI 的结构键候选

GNPS ALL 原件中的第4条谱，来源名为 `Scytonemin`，原文范围为字节15,331–16,705，原生完整 InChIKey 是 `CGZKSPLDUIRCIO-RPCRKUJJSA-N`。ChEBI SDF 原件第49,694条的原生ID是 `CHEBI:90127`、名称 `scytonemin`，声明了相同完整键。关联产物记录两份来源的文件、序号和原文SHA，关系类别为`native_inchikey_exact_candidate`。这是两个来源的**结构标识符一致候选**，尚未独立验证谱峰对应的化合物结构或测量条件；名称大小写一致并非连接依据。

[GNPS→ChEBI全量边表](/nas/nas8/users/wzc/../../../../data0/shared/wzc-nonprotein-audit-20261024/w1/gnps-chebi-key-v1/full/edges.jsonl.gz)的503,849条候选边已经[逐边独立复核](/nas/nas8/users/wzc/../../../../data0/shared/wzc-nonprotein-audit-20261024/w1/gnps-chebi-key-v1/full/independent-audit.json)。另外，[GNPS两视图原文同字节分组](/nas/nas8/users/wzc/../../../../data0/shared/wzc-nonprotein-audit-20261024/w1/gnps-original-overlap-v1/independent-audit.json)显示LIBRARY的16,100条谱中15,809条能在ALL找到相同原文SHA，291条没有；后者仍可独立查询，不能因同名或同序号自动折叠。

## 验收一个实体时应看到什么

1. 入口编号带来源命名空间，展示完整匹配数和分页数。
2. 每份名称、序列、结构或文本能回到原记录；所有截断范围明确。
3. 每条关系保留全部参与方与角色，测量值同时保留类型、单位、条件和不等号。
4. 每条边说明是来源声明、规则核验还是模型候选；冲突、缺失和歧义可见。
5. 能查询一个成功案例、一个冲突/歧义案例、一个缺失/拒绝案例；案例通过不能替代全量验收。
