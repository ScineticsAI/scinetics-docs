# 训练条目

本页的包级配方与筛查字段描述其冻结构建行为；当前训练准入以选择表修订及[T9资产汇总](../archive/maps/T9-item-card/L3-asset-summary.md)为准，不能从配方中的旧HOLD/筛查规则推断当前可用量。

概念对应：L3 有三个对象：内容库（含条目表，条目由锚点、刻面、配方组成）、选择表（tier、标签、分数、准入状态；名片是条目表行与选择表列的视图）、发布（含覆盖核对，分母为 L1 单元 manifest 的记录数）；不变的在内容库，会变的在选择表；标签挂身份，分数挂正文哈希。L3 无池，阶段池只在 L4。

训练条目（item）是 L1 与训练之间的一层：一个锚点加一份刻面清单，按带版本的规则渲染成一段训练正文。条目是对 L1 的组织与压缩，不是链接：同一实体分散在多个来源的记录被收进一个条目，同一论文的多块正文共享一个来源身份。条目只存引用、哈希和渲染配方，正文可由 L1/L2 逐字节重放。训练池在 L4 按阶段划分，不再是 L3 的存储组织；L3 的内容库、分段和侧表见[内容库与选择表](content-store.md)。

## 条目类型

| 类型 | 含义 | 锚点 | 正文来源 |
|---|---|---|---|
| A 文本原生 | 一篇文献或网页文本的一块正文 | 文献 `pmid` 或 `doi`；两者都没有时为 L1 记录 ID | L1 文本的字符区间，原文照录，条目只存区间和哈希 |
| B 实体包 | 一个实体及其全部来源的刻面 | 蛋白 `uniprot`（登录号）；化合物 `pubchem_cid`，无 CID 时 `inchikey`；基因 `ensembl_gene`；结构 `pdb`（PDB 条目）；RNA 序列 `rnacentral`（URS 号）、`silva`（`SSU:` 或 `LSU:` 加 SILVA 登录号） | 规则渲染 |

关系聚合（相互作用、反应、配体结合、基因表达比较等）不单独成条目，作为刻面并入它所属实体的包（有时称 C 类）。关系的两端都是实体时，每一端的包各自带一个刻面，不复制对端正文。锚点只取 L1/L2 已有的标识符，没有锚点的记录不建 B 条目，在覆盖账里写 `no_anchor`。一条 L1 记录是矩阵格、表格行或测序读段的细胞级和读段级大表不按记录建条目，而以实验、基因或测序运行为锚点建聚合条目，见“聚合包模板”。

来源样本可以作为 B 包的锚点，但不能据此推定跨来源实体相同：`matbench_sample` 使用数据集与原 `source_index`，保留完整组成/结构及原性质字段；`genomic_sample` 使用数据集、来源 split、类别及原 id，保留来源坐标和参考组装。坐标记录不补造序列，不转换未核实的坐标制。来源性质是样本的基础刻面，不经 L2 推断。

## 标识

- `item_id`：A 类 `A:<数据集>:<L1 record_id>#<块号>`，块号从 0 起；B 类 `B:<锚点命名空间>:<锚点值>`。
- `logical_id` 等于 `item_id`，两者是同一个值：选择表、撤回事件和标签按它索引，它不随渲染配方版本或正文变化。
- `content_sha256` 是渲染正文 UTF-8 字节的 SHA-256；改配方版本或任一刻面内容，它变而 `logical_id` 不变，沿用内容库的“身份”约定。
- 锚点命名空间固定：`pmid`、`doi`、`l1`、`uniprot`、`pubchem_cid`、`inchikey`、`ensembl_gene`、`pdb`、`rnacentral`、`silva`、`ae_exp`、`ae_gene`、`sra_run`、`interpro`（`IPR` 号）、`pfam`（`PF` 号，无版本）、`go`（`GO:` 号）、`pubchem_annotation_source`（来源名的小写连字符形式）、`matbench_sample`（来源材料样本）、`genomic_sample`（来源基因组坐标样本）。SILVA 的小亚基和大亚基文件中有相同登录号，所以 `silva` 的锚点值带亚基前缀：`B:silva:SSU:<登录号>`、`B:silva:LSU:<登录号>`。

## 条目表

条目表只追加，一行一个条目，在一次构建内不可变。会变的列（准入状态、分数、标签）仍在选择表，以 `logical_id` 关联。

| 字段 | 类型 | 谁用 | 怎么填 | 缺失时 |
|---|---|---|---|---|
| `item_id` | string | 所有下游 | 见“标识” | 不允许缺失 |
| `logical_id` | string | 选择表、撤回（T8）、标签侧表 | 等于 `item_id` | 不允许缺失 |
| `item_type` | `A`/`B` | 分层、检查器 | 由配方决定 | 不允许缺失 |
| `anchor_ns`, `anchor_value` | string | 切分、去重、检索 | 锚点命名空间与值 | A 类无 PMID/DOI 时 `l1` 与 L1 record_id；B 类不允许缺失 |
| `chunk_idx`, `n_chunks` | int | 重放、检查器 | A 类的块序号和该文献的总块数 | B 类为空 |
| `provenance` | enum | 内容库、隔离 | `verbatim_ref`（A，区间引用）、`rendered`（B）、`generated`、`rewritten` | 不允许缺失 |
| `recipe_id`, `recipe_version` | string, int | 重放、段清单 | 见“渲染配方” | 不允许缺失 |
| `recipe_code_sha256` | string | 重放、可复现核对 | 渲染代码文件的哈希 | 不允许缺失 |
| `content_sha256` | string | 内容库、选择表、撤回、隔离底线检查 | 渲染正文字节的哈希 | 不允许缺失 |
| `n_chars`, `n_bytes` | int | 配比、读放大统计 | 渲染后计数（码点、UTF-8 字节） | 不允许缺失 |
| `n_tokens_text` | int | 训练配方计算长度和采样 | L4 绑定的分词器计数后写入选择表；条目表中此列恒为空（构建时不估计），可以不含此列 | 选择表中为空 |
| `facets_total_by_kind` | json | 覆盖报告 | 截断前各刻面类型的候选数 | 不允许缺失 |
| `facets_kept_by_kind` | json | 覆盖报告 | 截断后保留的刻面数 | 不允许缺失 |
| `facets_truncated` | bool | 检查器 | 任一类型有候选被截断则真 | `false` |
| `withheld_protected`, `withheld_license` | int | 隔离与许可检查 | 因受保护或许可被去掉的刻面数 | `0` |
| `evidence_best`, `evidence_worst` | int | L4 分档、质量分 | 渲染的刻面中最好和最差的证据级别 | 不允许缺失 |
| `license_id`, `license_ids` | string, list | 准入、许可检查 | 渲染刻面里最严的许可编号；全部编号去重排序 | 不允许缺失 |
| `split` | `train`/`dev`/`test` | L4、隔离检查 | 见“划分与隔离” | 不允许缺失 |
| `exposure_group` | string | L4 采样、隔离检查 | A：`doc:<数据集>:<L1 record_id>`；B：`ent:<命名空间>:<锚点值>` | 不允许缺失 |
| `parent_ids` | list | 隔离检查、T8 | A：`pmid:`/`doi:`；B：锚点及其来源记录的父对象（如 PDB 条目） | 空列表 |
| `build_id`, `build_seed` | string, int | 重放、同种子一致检查 | 构建标识与种子 | 不允许缺失 |
| `license_verdict`, `license_mode` | string | 许可检查、准入 | 渲染刻面中最严许可的旧用途类别（`ALLOW`/`HOLD`/`REJECT`，构建者标签）；`license_mode` 记录判定所依据的登记表与模式；标签类以重标表为准 | 不允许缺失 |
| `l1_unit_id`, `l1_unit_row` | string, int | 重放、覆盖账 | 条目自己的锚点记录所在的 L1 单元与单元内行号 | B 类不允许缺失；A 类为空 |
| `n_facets` | int | 检查器 | 保留（渲染）的刻面数，含基础刻面 | 不允许缺失 |
| `withheld_protected` | int | 隔离检查 | 因受保护而不渲染的刻面数；隔离补丁段里是实际数，主条目表可以不含此列或全为 0 | 补丁段以外视为 0 |

**锚点记录的定位列。** 来自 v2 单元（记录在 `records/part-*.parquet`、没有 v3 单元编号）的 B 类条目用 `l1_dataset`、`l1_key`、`l1_ordinal`、`reviewed` 代替 `l1_unit_id`、`l1_unit_row`：`l1_key` 是锚点记录 `record_id` 冒号前的 64 位十六进制键，`l1_ordinal` 是记录在该键下的序号（`record_id` 由键、可选的 `v2` 段和 12 位序号拼成），两者定位同一条记录，作用与 `l1_unit_id`、`l1_unit_row` 相同；`reviewed` 只对蛋白包有意义，其余为假。v3 单元的条目仍写 `l1_unit_id`、`l1_unit_row`。

**包专有列。** 基因包另有 `gtf_row_lo`、`gtf_row_hi`（基因在 GTF 单元中的连续行区间，不在 GTF 的基因为空）、`in_gtf`、`n_tokens`（基因包的分词计数，仅供统计，不参与 L4 配比）；RNA 序列包另有 `seq_len`（序列全长）、`seq_shown`（正文中显示的长度）；结构包的专有列见“结构包模板”。

**来源 fold 尚未展开的候选段。** 原始 `source_split` 必须保留；`benchmark_all_folds_labels` 和 `non_test_pool` 不自动映射到 train。此类候选可在条目表中暂留 `split=null`，但必须同时写 `admission=HOLD` 及原因，不能作为满足生产非空 split 契约的发布。来源 train/dev/test 沿用原划分；泄漏检查未闭合时不自动准入。构建数量和训练准入数量分别报告。

## 刻面表

刻面表一行一个被保留的刻面，与条目表通过 `item_id` 关联。被截断的刻面不逐条保存，只在条目表计数。

刻面表另可有 `facet_key`（刻面在来源里的稳定主键）和 `aux_record_id`（刻面内容还用到的第二条 L1 记录，例如基因的说明取自 cDNA 记录；没有则为空）。

基础刻面规则：刻面直接来自条目自己的锚点记录（化合物包的 `structure`、`names`、`identifiers`、`properties`）时，不写刻面行；它们由 `l1_unit_id`、`l1_unit_row` 指向的 L1 记录重放，并计入 `facets_kept_by_kind` 与 `n_facets`。刻面表只存来自其他来源的刻面，以及状态为 `withheld_*` 的行。撤回和标签按 `item_id` 作用于整条条目，刻面级撤回针对刻面表里的行，基础刻面的撤回等同于其锚点记录的撤回。刻面表另有 `facet_key` 列（刻面在来源里的稳定主键，截断排序用）。

| 字段 | 类型 | 谁用 | 怎么填 | 缺失时 |
|---|---|---|---|---|
| `item_id`, `facet_idx` | string, int | 渲染器 | `facet_idx` 在条目内从 0 起，按保留顺序 | 不允许缺失 |
| `facet_kind` | enum | 渲染器、截断 | 见下表的类型 | 不允许缺失 |
| `l1_dataset`, `l1_record_id` | string | 重放、覆盖账 | 刻面所依据的 L1 记录 | 仅依据 L2 桥时为空 |
| `l2_ref` | string | 重放 | `bridge:<桥目录下相对路径>#<键>`，或其他 L2 产物的路径与键 | L1 刻面为空 |
| `span_start`, `span_end` | int | A 类渲染 | 文本字符区间，半开；`span_end` 空表示到末尾 | B 类为空 |
| `render_key` | string | 渲染器 | 同类型内的渲染排序键（位置、标识符等），按字节序升序 | 空串 |
| `evidence_level` | int 1–5 | 截断、L4 分档 | 见“证据级别” | 不允许缺失 |
| `license_id` | string | 许可检查 | 从许可登记表按数据集取 | 不允许缺失 |
| `state` | enum | 检查器 | `rendered`，或 `withheld_protected`、`withheld_license`（只保留状态，不保留内容引用） | 不允许缺失 |
| `fragment_sha256` | string | 重放、隔离检查 | 该刻面渲染出的文本片段字节的哈希 | `withheld_*` 为空 |

### 刻面类型、渲染顺序与上限

渲染顺序即下表顺序。上限是配方参数，同一类型内候选超过上限即截断。

| 蛋白包 `prot-pack` | 上限 | 化合物包 `cpd-pack` | 上限 |
|---|---:|---|---:|
| `seq` 序列（必需） | 1 | `structure` 结构（必需） | 1 |
| `annot` 名称、物种、关键词 | 1 | `names` 名称 | 8 |
| `location` 亚细胞定位 | 8 | `identifiers` 标识符 | 4 |
| `feature` 序列特征 | 64 | `properties` 计算性质 | 1 |
| `go` GO 注释 | 64 | `activity` 活性测量 | 32 |
| `domain` 结构域与家族 | 32 | `reaction` 反应参与 | 16 |
| `interaction` 相互作用 | 32 | `protein_link` 蛋白关联候选 | 16 |
| `reaction` 催化反应 | 16 | `literature` 文献 | 20 |
| `structure` 结构条目 | 16 | `crossref` 交叉引用 | 32 |
| `ligand` 配体结合 | 32 | | |
| `literature` 文献 | 20 | | |
| `crossref` 交叉引用 | 48 | | |
| `cluster_member` 聚类成员 | 16 | | |

- `literature` 刻面只列 PMID 与标题，不把摘要拼进实体包；文献命中不等于主张被支持。
- 来源是 STITCH 的 `protein_link` 以证据级别 5 记录，渲染为“数据库综合关联候选”，不写成实验。
- 多对多和歧义的桥保留为证据级别 5 的候选刻面，不并入锚点；只有明确标识符匹配才并入。

### 证据级别

| 级别 | 含义 | 例子 |
|---|---|---|
| 1 | 直接测量 | BindingDB 亲和力、实验结构 |
| 2 | 人工整理 | Swiss-Prot 人工注释、来源给出的文献引用 |
| 3 | 自动或计算得到 | IEA 的 GO、PubChem 计算性质、序列特征预测 |
| 4 | 模型预测 | 预测结构、预测功能 |
| 5 | 候选或歧义 | 综合评分的关联、多对多的桥、文本挖掘 |

## 规模控制

B 类枢纽实体（高连接度的蛋白、常见化合物）按下列确定性规则截断：

1. 先去掉受保护和许可不允许的刻面，只记数量。
2. 同类型内按 `(evidence_level 升序, sha256("<build_seed>|<item_id>|<facet_kind>|<facet_key>") 升序)` 取前“上限”个；`facet_key` 是该刻面在来源里的稳定主键。不使用随机数和遍历顺序。
3. 除 `seq`、`structure` 外，保留刻面的渲染片段总和不得超过 24,576 个字符；按渲染顺序逐类加入，放不下的刻面记为被截断并继续检查后面更短的刻面。基因包只把行类刻面（`transcript`、`protein_link`、`go`、`domain`、`candidate`）计入这个总和，`annot` 和序列块（`tseq`、`gseq`）不计入。
4. 截断前后的数量写入条目表的 `facets_total_by_kind`、`facets_kept_by_kind`。

序列、结构表示不截断（蛋白序列取完整长度）；DNA 的基因包沿用内容库的 8000 bp 规则，基因包的转录本序列块同样最多取 8000 nt；RNA 序列包的序列块最多显示 16,384 nt，更长的序列显示前 16,384 nt，并在 `Length:` 行注明。

例外：结构包（`struct-pack`）的坐标刻面按字符数截断，规则见“结构包模板”；其中的序列刻面仍不截断。

## A 类切块

- 正文是 L1 文本按数据集登记的字段列表用空行 `\n\n` 连接后的字符串（`\r\n` 先换成 `\n`，其余原样）；PubMed 为标题加摘要。
- 一块不超过 16,384 个字符。长于此的文献在最后一个不超过上限的 `\n\n` 处切开（位置须在块长一半之后），否则在最后一个 `\n`，再否则最后一个空白，再否则硬切在上限处；块不重叠。
- 最后一块不足 2,048 个字符时并入前一块，因此块长不超过 18,432 个字符。
- 渲染后不足 64 个字符的整篇文献不建条目，覆盖账写 `lt_64_chars`。
- 切块长度是存储与读取粒度，不是训练窗口；L4 按自己的序列长度打包。同一文献的各块共享 `exposure_group` 和 `split`。

## 渲染配方

| 配方 | 类型 | 版本 | 渲染 |
|---|---|---|---|
| `A-doc` | A | 1 | 取区间内文本原样输出，不加换行 |
| `prot-pack` | B | 1 | 蛋白包模板 |
| `prot-pack` | B | 2 | 版本 1 的 `seq` 刻面可选：序列与受保护序列登记精确相同的条目（任何划分）不渲染序列块与 `Sequence (` 行，其余小节照常；只作为补丁段 `items/B/prot-pack-v2-nosec/` 建造 |
| `prot-pack` | B | 3 | 版本 1（序列被去掉的条目用版本 2）加外部来源小节（GOA、InterPro、Pfam、IntAct、BioGRID、Reactome、BioLiP3），见“蛋白包外部来源小节”；只作为补丁段 `items/B/prot-pack-v3/` 建造 |
| `cpd-pack` | B | 1 | 化合物包模板 |
| `cpd-pack` | B | 2 | 版本 1 加外部刻面小节（活性、相互作用蛋白、反应、文献、交叉引用）的行格式；定义见 [化合物包配方](../archive/experiments/maps/T9-item-card/tickets/05-build-compound-pack/recipe-cpd-pack-v2.md) |
| `cpd-pack` | B | 3 | 版本 2 加隔离规则：分子本身是受保护记录的条目（任何划分）不渲染分子自身表示，其余刻面照常渲染 |
| `cpd-pack` | B | 4 | 版本 2（分子本身受保护的条目按版本 3）加 STITCH 相互作用蛋白小节的选择规则：只取综合分数 ≥ 700 的链接；化学端须由 STITCH 化合物编号经显式 `source_cid` 与完整 InChIKey 一致（立体编号），或由平面编号经其所述 InChIKey 无立体层且指向唯一 CID 的行映射到 CID；蛋白端须由 STRING 编号经 UniProt 记录自带的交叉引用（DR STRING、Ensembl_PRO、RefSeq，且分类单元一致）映射到恰好一个 UniProt 登录号，或在多个候选中恰好一个为已审阅（Swiss-Prot）时取该登录号（刻面表列 `bridge_tier` 记为 `extended`，其余为 `strict`）；同一 (CID, 登录号) 取最高分；每个化合物按分数降序、已审阅优先、登录号升序取前 32 行；小节标题写明符合条件的蛋白数与显示行数；编号约定（编号数字即 CID）不作为映射依据。仍是数据库综合关联候选，证据级别 5，不当作实验 |
| `cpd-pack` | B | 5 | 版本 2（分子本身受保护的条目不加任何外部小节，保留版本 3 的行）加 PubChem 标题与同义名、ChEBI、ChEMBL、COCONUT、质谱、BioAssay 结果汇总小节，见“化合物包外部来源小节”；只作为补丁段 `items/B/cpd-pack-v5/` 建造 |
| `small-mol` | B | 1 | 小分子数据集包模板（锚点 `inchikey`；来源是只给 SMILES 的分子集和带标签的分子基准表），见“小分子数据集包模板” |
| `zinc-pack` | B | 1 | ZINC20 化合物模板，见“ZINC 化合物包模板” |
| `gene-pack` | B | 1 | 基因包模板（锚点 `ensembl_gene`），见“基因包模板” |
| `gene-pack` | B | 2 | 版本 1 去掉与受保护记录序列哈希精确相同的序列块（`tseq`、`gseq`，状态 `withheld_protected`）；只作为补丁段建造 |
| `rna-pack` | B | 1 | RNA 序列包模板（锚点 `rnacentral`、`silva`），见“RNA 序列包模板” |
| `rna-pack` | B | 2 | RNA 合并条目：一个代表序列加同类型的相同或近似相同序列的成员清单，加与 Ensembl 转录本的精确序列链接和 Rfam 家族；只作为补丁段建造，见“RNA 合并条目模板” |
| `rfam-family` | B | 1 | Rfam 家族条目（锚点 `rfam`），见“Rfam 家族模板” |
| `gene-pack` | B | 3 | 版本 1（序列被去掉的基因用版本 2 的规则）加三种刻面小节：HGNC 或 NCBI Gene 标识的 UniProt 链接、相同序列的 RNAcentral 条目、Rfam 家族，见“基因包新增小节”；只作为补丁段建造 |
| `struct-pack` | B | 1 | 结构包模板（锚点 `pdb`），见“结构包模板” |
| `struct-pack` | B | 2 | 版本 1 去掉 `seq` 与坐标刻面，并去掉受保护文本精确命中的单行（行的 SHA-256 记入 `drop_line_sha256_json`）；只作为补丁段建造 |
| `expr-pack` | B | 1 | 实验聚合模板（锚点 `ae_exp`；Expression Atlas 的矩阵、差异表达表、标记基因表、设计表的摘要），见“聚合包模板” |
| `expr-gene` | B | 1 | 基因聚合模板（锚点 `ae_gene`；跨实验的单细胞表达占比、标记行、差异表达），见“聚合包模板” |
| `run-qc` | B | 1 | 测序运行摘要模板（锚点 `sra_run`；FASTQ 读段的逐文件计数摘要），见“聚合包模板” |
| `defn-pack` | B | 1 | 定义文本条目（锚点 `interpro`、`pfam`、`go`、`pubchem_annotation_source`），见“定义文本包模板” |
| `cpd-pack` / `zinc-pack` | B | 追加小节 | 类型 `conformer3d`、`qc_b3lyp`：写成补丁段，接在已发布正文之后，见“追加小节补丁段（类 C 刻面）” |
| `cpd-pack` | B | 追加小节 | 类型 `pc_annotation`：同上 |
| `struct-pack` | B | 追加小节 | 类型 `ppi_interface`、`plinder_system`：同上 |
| `cpd-pack` | B | 追加小节 | 类型 `ligand_affinity`、`bdb_measure`：同上，见“追加小节补丁段（类 C 刻面）” |
| `rel-pack` | B | 1 | 关系测量条目（锚点 `aseq_seq`、`stab_domain`），见“关系测量条目模板” |
| `prot-pack` | B | 追加小节 | 类型 `afdb_train`：同上 |

参考实现 [render_items.py](../archive/experiments/maps/T9-item-card/tickets/02-item-spec/render_items.py) 和三个样例（[samples](../archive/experiments/maps/T9-item-card/tickets/02-item-spec/samples)）是配方 1 的定义；建造线的渲染器必须对样例逐字节一致。

通用规则：

- 输出 UTF-8，换行 `\n`，B 类正文以单个换行结尾，A 类不加。
- 刻面按“类型顺序，`render_key` 升序，`facet_idx`”排列；输入里的换行与连续空白折成单个空格，`{ECO:…}` 证据标签去掉，沿用 Swiss-Prot 渲染规则。
- 序列块边界字符串沿用内容库：蛋白 `<|prot_aa_start|>…<|prot_aa_end|>`，SMILES `<|mol_smi_start|>…<|mol_smi_end|>`。
- 同一输入、同一配方版本、同一种子，输出字节相同。配方改动一律新建版本，已建条目不就地改写。

### 蛋白包模板（`prot-pack` 版本 1）

```text
Protein: <名称>
UniProt: <登录号> (<条目名>); <Reviewed|Unreviewed>
Organism: <物种> (NCBI taxon <taxid>)
Gene: <基因名>                        （GN 行第一个 Name=；没有则省略）
Keywords: <关键词>
Sequence (<长度> aa):
<|prot_aa_start|><序列><|prot_aa_end|>
Subcellular location: <定位>; <定位>.   （有 location 刻面时）
Features:                               （有 feature 刻面时，每行一个）
- <类型> <起>..<止>: <说明>
Gene Ontology:
- <GO 编号> <术语> (<方面>; <证据码>)
Domains and families:
- <库> <编号> <名称>
Literature:
- PMID <编号>: <标题>
Cross-references: <库> <编号>; <库> <编号>.
```

没有对应刻面的小节整节省略。`reaction`、`structure`、`cluster_member` 类型以及版本 1 与 2 里的 `interaction`、`ligand` 类型在配方里没有行格式时不渲染；版本 3 为 `interaction`、`ligand` 定义了行格式，并增加 `go_goa`、`domain_match`、`pfam_region`、`pathway` 四个类型（见下节）。

### 蛋白包外部来源小节（`prot-pack` 版本 3）

版本 3 的正文是版本 1 的正文（序列与受保护序列登记精确相同的条目是版本 2 的正文）加上若干外部来源小节，小节追加在 `Cross-references:` 行之后；基础刻面及其截断、基础正文逐字节不变。只有至少一个外部刻面被保留的条目才有版本 3 的行，行在补丁段 `items/B/prot-pack-v3/`；最终集合是版本 1 与版本 2 的条目表去掉这些 `item_id`，再加上版本 3 的行。基础正文的哈希记在版本 3 行的 `base_content_sha256`，必须等于被替换行的 `content_sha256`。

**标识符匹配。** 外部记录里的标识符按下面的顺序对到锚点（UniProt 登录号），只有前两种并入：

1. 等于某个已建条目的主登录号（匹配方式 `PRIMARY`）；
2. 否则等于且仅等于一个条目的次要登录号（`DECLARED_SECONDARY`），并入该条目；
3. 次要登录号属于多个条目，或同一方的几个标识符指向多个锚点：歧义，保留为候选，不并入；
4. 带异构体或链后缀（`-2`、`-PRO_0000…`）：不并入；
5. 格式正确但没有对应条目、或不是 UniProt 登录号：不并入。

IntAct 取每一方 `uniprotkb:` 开头的第一个主标识符；BioGRID 取每一方 `Alt IDs` 里 `uniprot/swiss-prot:`、`uniprot/trembl:` 开头的全部标识符，其中能对到锚点的标识符必须都指向同一个锚点才并入（对不上的标识符忽略，指向多个锚点则歧义）；BioLiP3 取 `uniprot_id` 列（逗号分隔），能对到锚点的标识符同样必须指向同一个锚点；Reactome 取 SBML 注释里 `https://identifiers.org/uniprot:` 的标识符；GOA、InterPro、Pfam 取各自的登录号列。相互作用的两端都是锚点时，每一端的条目各得一行，对端写成伙伴。

**刻面类型。** 追加的小节按下表顺序渲染；上限是配方参数；每类内按 `(evidence_level 升序, sha256("<build_seed>|<item_id>|<facet_kind>|<facet_key>") 升序)` 取前“上限”个，再按全部外部小节共用 16,384 个字符的预算逐类加入（一行的长度加换行），放不下的记为被截断。

| 类型 | 来源（L1） | 一行对应 | 上限 | 证据级别 | 许可编号 |
|---|---|---|---:|---|---|
| `go_goa` | GOA 的 GAF 行（`source-545bc49813eb` 的 `.gaf`），术语名取自同数据集的 `go.obo` | 一个 GO 编号（同一编号的多行取证据最好的一行，其次按证据码、限定词） | 64 | 实验证据码（EXP、IDA、IPI、IMP、IGI、IEP、HTP、HDA、HMP、HGI、HEP）为 2，其余为 3 | `goa`、`go-ontology` |
| `domain_match` | InterPro 的 `protein2ipr` 行（`source-1b5a15586ce7`） | 一个（InterPro 编号、特征库登录号、起止位置） | 32 | 3 | `interpro` |
| `pfam_region` | Pfam 的 `Pfam-A.regions`（`source-0975d15c28a0`），家族名取自 `Pfam-A.clans` | 一个（Pfam 编号、起止位置；位置取 `seq_start`、`seq_end`，不取比对区间 `ali_start`、`ali_end`） | 16 | 3 | `pfam` |
| `interaction` | IntAct 的 `intact.txt`（`source-1fd0ec1af2eb`）和 BioGRID（`source-10e11a844d41`） | 一个（数据库、伙伴）；同一伙伴的多行聚合，记录数按不同的来源记录计（自相互作用的一条记录两端都并入，只计一次） | 32 | 2 | `intact`、`biogrid` |
| `pathway` | Reactome 的 SBML 通路模型（`source-d5915ab673d7`） | 一个 Reactome 通路稳定编号 | 16 | 2 | `reactome` |
| `ligand` | BioLiP3 的 `BioLiP.txt`（`biolip3`） | 一个（PDB 条目、受体链、配体、序号、位点） | 32 | 1 | `biolip3` |

```text
Gene Ontology annotations (GOA; terms not among the entry's own GO cross-references):
- GO:<编号> <术语> (<方面>; <证据码>; <限定词>)
Domain and family matches (InterPro protein-to-entry matches):
- IPR<编号> <名称>; <特征库登录号> <起>..<止>
Pfam domain regions:
- PF<编号> <简称>; <说明>; <起>..<止>
Protein interactions (IntAct, BioGRID; one line per partner and database):
- <伙伴>: <IntAct|BioGRID>; <n> record(s); methods: <方法>, <方法>; types: <类型>; PMID <编号>, <编号>; <MI score|score> <最大值>
Reactome pathways (protein is a participant):
- R-<物种>-<编号> <通路名>
Ligand binding sites (BioLiP3, from experimental complex structures):
- <配体> in PDB <条目> chain <链> (resolution <分辨率> A); binding site residues <残基>; catalytic site residues <残基>; EC <编号>; PMID <编号>; affinity <亲和力>
```

没有对应刻面的小节整节省略；行里没有的项省略。`go_goa` 一行与基础 `go` 小节的行格式相同，另加限定词；GO 编号已在条目自己记录的 GO 交叉引用候选里（截断之前）的不重复渲染，状态 `duplicate_of_base_facet`；带 `NOT` 限定词的注释、GO 本体里已废弃或不存在的编号不渲染。`interaction` 的伙伴写 `UniProt <登录号>`（伙伴一方同样并入时写其锚点登录号，自相互作用写 `this protein (self-interaction)`），其余按来源写：IntAct 的 `uniprotkb:` 标识符写 `UniProt <原登录号>`，其他写主标识符原文；BioGRID 的主标识符是 `entrez gene/locuslink:<编号>` 时写 `NCBI Gene <编号>`，否则写原文；方法、类型取括号里的名称，按出现次数再按字母序取前 3 个、前 2 个，PMID 取最小的 3 个，分数取该伙伴各行里的最大值。IntAct 的负相互作用文件（`intact_negative`、`intact-micluster_negative`）不渲染。`ligand` 的残基列表最多写前 30 个，其后写 ` ...`。

**刻面主键与行序。** 外部刻面的 `facet_key` 按类型定义（截断排序的哈希取它）：`go_goa` 为 `GO:<7 位编号>`；`domain_match` 为 `IPR<6 位编号>|<特征库登录号>|<起>-<止>`（来源没有位置时写 -1）；`pfam_region` 为 `PF<5 位编号>|<起>-<止>`；`interaction` 为 `<0 或 1>|<伙伴文本>`（0 是 IntAct，1 是 BioGRID；伙伴文本是行首的伙伴写法，例如 `UniProt P49418`，不含基因符号，自相互作用时仍是该蛋白自己的 `UniProt <登录号>`）；`pathway` 为 Reactome 通路稳定编号；`ligand` 为 `<大写 PDB 条目>|<链>|<配体>|<序号>|<位点代码>`。`render_key` 等于 `facet_key`。每个小节内的行按 `facet_key` 的字符串（按字符码点）升序排列，小节按上表顺序；同一输入、同一种子，行序与哪些行被保留都由此确定。

**隔离。** 追加的文本不含序列。每个条目的追加文本做文本 13-gram 精确筛查（`HIT_EXACT`），命中时逐行去掉使命中消失的行（该行状态 `withheld_protected`）；`ligand` 行的 PDB 条目是受保护 PDB 编号时（登记表 `pdb_ids`）整行不渲染；追加文本里不少于 32 个字符的行再与受保护序列行登记做哈希前缀比较。所有划分一并处理。版本 3 行的 `withheld_protected` 计基础的（序列被去掉记 1）加外部被去掉的行数。

**许可。** 每个外部来源在条目层登记表里一行，编号 `PERMITTED_INTERNAL_NONCOMMERCIAL:<来源>`，（构建者标签），严格度序号 2（基础 UniProt 刻面为 1）；该来源的标签类、许可字串和证据指针见重标表，刻面不因 NC、SA、ND 而不渲染。版本 3 行的 `license_id` 取外部刻面编号中字典序最小者，`license_ids` 含全部编号与基础的 `cc-by-4.0`。登记表的记录依据与 T1-19 登记行的引用写在登记文件里，不改 T1-19 登记。

**表。** 版本 3 的条目表在版本 1 的列之外另有：`seq_withheld`（基础是否为版本 2）、`base_recipe_version`、`base_content_sha256`、`base_n_bytes`、`ext_n_bytes`、`ext_total_by_kind`（截断前各外部类型的刻面数）、`ext_kept_by_kind`、`ext_dropped_by_reason`、`ext_raw_rows_by_kind`（并入的来源记录行数）、`ext_withheld_protected`、`n_tokens_base`、`base_matches_released`（基础正文哈希是否等于被替换行的 `content_sha256`）；`facets_total_by_kind` 与 `facets_kept_by_kind` 同时含基础与外部类型。刻面表只含外部刻面：Swiss-Prot 的全部条目和其余条目的 1/200 哈希抽样；被截断、重复、受保护、许可去掉的刻面在这些条目里写状态行（`facet_idx` 为 -1）；`src_refs` 列出该刻面用到的全部来源记录，写成 `<src_id>:<ordinal>`，`src_id` 是来源单元表 `src_units.parquet` 的行号，`ordinal` 是记录在单元内的序号，`n_src_rows` 是其个数。

**覆盖账。** 外部来源的每条 L1 记录有且只有一个去向：被保留的刻面引用，或下表的排除原因（`facet_truncated`、`duplicate_of_base_facet`、`isolation_hold`、`merged_into_other_row`，以及匹配规则的几种不并入原因）。没有配方的单元（GPI、GPA、本体 OWL、InterPro 条目定义、Pfam 的 HMM 与种子比对文件、IntAct 聚类文件与负相互作用文件、Reactome 的 BioPAX 与图数据库片段、BioLiP3 的结构文件）整单元写 `out_of_recipe`，明细写出原因；术语名称表（`go.obo`、`Pfam-A.clans`）的记录在其编号被至少一个候选刻面使用时算被引用。

### 化合物包模板（`cpd-pack` 版本 1）

```text
Compound: <首个名称；没有则 PubChem CID <cid>>
PubChem CID: <cid>
InChIKey: <键>
Molecular formula: <分子式> (molecular weight <分子量>)
SMILES:
<|mol_smi_start|><SMILES><|mol_smi_end|>
Computed properties (PubChem): XLogP3 …; TPSA …; heavy atoms …; H-bond donors …; H-bond acceptors …; rotatable bonds …; net charge ….
```

`activity`、`reaction`、`protein_link`、`literature`、`crossref` 类型同样：配方里没有行格式则不渲染。

### 化合物包外部来源小节（`cpd-pack` 版本 5）

版本 5 的正文 = 版本 2 的正文（字节不变）+ 下列小节，按顺序追加在末尾；外部小节另有自己的 16,384 字符预算，不占基础正文的 24,576 字符预算。获得至少一个外部小节的条目在补丁段写一行版本 5，最终集 = 已建行去掉这些 `item_id` 再加版本 5 的行；分子本身是受保护记录的条目（完整 InChIKey 在受保护分子登记里，任何划分）不加外部小节，保留原行。

| 刻面类型 | 小节与行格式 | 匹配规则 | 上限 | 证据 |
|---|---|---|---:|---:|
| `pc_title` | `PubChem title: <标题>` | PubChem CID 与来源行的 CID 相同 | 1 | 2 |
| `pc_synonym` | `Synonyms (PubChem): <名>; <名>.` 名按字节序排列，每个名 1–200 字符 | 同上；与标题相同或与条目已有名称（忽略大小写）相同的同义名记 `duplicate_of_base` | 32 | 3 |
| `pc_date` | `PubChem record created: <YYYY-MM-DD>.` | 同上 | 1 | 3 |
| `chebi` | `ChEBI: CHEBI:<id> <名称> (<n>-star)`，另有 `Definition`、`Classification`（is a、has role、has functional parent）、`Synonyms`、`Found in`、`Cross-references (ChEBI)`（CAS、ChEMBL、CompTox、BindingDB、SureChEMBL、PDB 配体）行 | 新桥 `chebi-pubchem-cid-full-inchikey` 中完整 InChIKey 两端唯一的行 | 2 | 2 |
| `chembl_drug` | `ChEMBL: <id> <名称> (<分子类型>; max clinical phase <n>; first approved <年>; <标志>)`，另有 `Mechanism of action`、`Indications`、`ATC`、`Synonyms` 行 | ChEMBL 完整 InChIKey 与恰好一个有条目的 CID 的完整 InChIKey 相同 | 4 | 2 |
| `chembl_activity` | `Bioactivity (ChEMBL, measured):` 下每行 `- UniProt <acc> <靶点名> (<物种>): <类型> <关系><值> nM[; pChEMBL <p>][; PMID <n>]` | 同上；活性行须有标准值、单位 nM、非重复且有效、检测关系为直接且置信度 ≥ 8、靶点为恰有一个带 UniProt 登录号成分的单蛋白；与 BindingDB 刻面的（CID、UniProt、类型、值）完全相同的行记 `duplicate_of_base` | 32 | 1 |
| `np` | `Natural product (COCONUT <id>): <名称>`，另有 `Classification`、`NP Classifier`、`Found in organisms`、`Collections`、数值行、`DOI` 行 | COCONUT 完整 InChIKey 与恰好一个有条目的 CID 的完整 InChIKey 相同 | 2 | 3 |
| `spectra` | `Reference mass spectra (<GNPS\|MassBank>): <n> spectra; ion modes; precursor types; instrument types; precursor m/z; peaks per spectrum.` 每个来源一行汇总 | 谱图记录的完整 InChIKey 同上 | 2 | 1 |
| `bioassay` | `PubChem BioAssay (deposited results): tested in <N> assays; active in <a>, inactive in <i>, inconclusive in <c>, unspecified in <u>.` 加最多 24 个活性 AID | 结果行的 PubChem CID 相同；同一 (CID, AID) 取 active > inconclusive > inactive > unspecified 中最强的结果 | 1 | 1 |

- 同类型内按 `(evidence_level 升序, sha256("<build_seed>|<item_id>|<facet_kind>|<facet_key>") 升序)` 取前“上限”个；放不下 16,384 字符预算的刻面记 `truncated`。刻面的 `facet_key` 分别是：标题 `title`、同义名其文本、日期 `date`、ChEBI 的 `chebi:<id>`、ChEMBL 分子 `CHEMBL<id>`、活性 `<acc>|<类型>|<关系>|<值>|<PMID>`、COCONUT 标识、质谱来源名、汇总 `pubchem-bioassay`。
- 歧义（完整 InChIKey 对应多个 CID、一个 ChEBI 实体对应多个 CID、多个键）不并入，保存在补丁段旁的候选表，不渲染。
- 隔离：追加文本整体做 text13 精确筛查，精确命中的刻面去掉并记 `withheld_protected`（逐个去掉直到不再命中）；分子受保护的条目整条不加外部小节。
- 汇总类刻面（`bioassay`、`spectra`）把许多 L1 记录压成一行：覆盖账记“被计入汇总”的记录数，并另写正文里逐条可见的记录数（活性 AID 清单、谱图数）。
- 与版本 4 的关系：版本 5 的基础部分是版本 2/3 的正文，版本 4 改的是基础部分里的 STITCH 小节。同一 `item_id` 同时出现在版本 4 和版本 5 的补丁段时，两行都不是完整正文，该条目需要版本 6 重渲染（版本 4 的基础部分加版本 5 的外部小节，只作为补丁段建造）；没有版本 6 的行时以版本 5 的行为准，不并入版本 4 的 STITCH 选择。
- 覆盖账：外部来源的每条 L1 记录有且只有一个去向：被引用，或原因之一（无匹配键、键对应多个 CID、CID 无条目、受保护分子、重复行、超过上限或预算、被隔离筛查去掉、不在配方内、同内容副本）。

### 小分子数据集包模板（`small-mol` 版本 1）

适用于以 SMILES 给出分子、本身不带 PubChem CID 的数据集记录（分子集、带性质标签的分子基准表）。锚点为 RDKit 由 SMILES 算出的完整 InChIKey（命名空间 `inchikey`）。一个锚点一个条目：完整 InChIKey 已是化合物包条目的锚点（经 PubChem 包的锚点索引），或已是 ZINC 条目的锚点时，记录别名到那个条目，不建新条目，覆盖账写 `alias_of_canonical`，明细 `alias_pubchem_item` 或 `alias_zinc_item`，别名对照存在 `crossref/`；别名记录自带的标签字段不并入目标条目（已建条目的正文不就地改写）。

```text
Compound: InChIKey <键>
InChIKey: <键>
SMILES:
<|mol_smi_start|><锚点记录的 SMILES><|mol_smi_end|>
Source dataset records:
- <来源文件名>, row <序号>[; <字段>: <值>; …]
```

- 刻面类型 `source_record`：一条来源记录一个刻面，一行；上限 64，证据级别 2（来源数据集如实给出的整理数据），同类型内排序和总字符数 24,576 的限制沿用“规模控制”；`facet_key` 为 `<来源文件名>#<序号>`。字段按来源表的列顺序，空值跳过，值中的空白折成单个空格，单行上限 4,000 个字符；来源文件名、字段名与值都取自记录，配方不写死任何标签。
- 来源记录行不含 SMILES 列（SMILES 已在条目的 SMILES 行）；行按 `facet_key` 的字节序升序排列，不是按选择顺序。
- 条目表之外可有候选表（`patch/<名称>/`，列 `item_id`、来源表、原因）：它只标出使用方可能要排除的条目，默认不应用，条目本身照常出现在默认视图里。
- 锚点记录是同一 InChIKey 下按（数据集顺序、来源文件名、序号）排在最前的记录，条目的 `l1_dataset`、`l1_key`、`l1_ordinal` 指向它。
- 分子是受保护分子（见“划分与隔离”）时，`source_record` 刻面与分子表示一起不渲染（状态 `withheld_protected`）：这类刻面的内容是对该分子的标签，去掉分子后没有可读的含义；条目没有正文，覆盖账写 `core_withheld`（明细 `isolation_hold`）。

### 基因包模板（`gene-pack` 版本 1）

输入：Ensembl 注释版本（GTF）、cDNA 与 ncRNA 序列、主装配 DNA 序列，以及基因到 UniProt 的桥（UniProt 记录自己的 `DR Ensembl` 行里的 ENSG，去掉版本号后相等才并入；一条 UniProt 记录只指向一个基因时为 `merged`，指向多个基因时为 `candidate_multi_gene`）。基因集合是 GTF 的基因与 cDNA/ncRNA 序列头里出现的基因之并集；不在 GTF 里的基因位置取其转录本的跨度，没有 DNA 块。

| 刻面类型 | 内容 | 上限 | 证据级别 |
|---|---|---:|---|
| `annot` | 基因标识、符号、生物型、位置、来源、跨度、说明（取自序列头 `description`） | 1 | 来源含 `havana` 为 2，否则 3 |
| `transcript` | 一条转录本一行：标识与版本、名称、生物型、外显子数、剪接后长度、CDS 长度、蛋白、5′/3′ UTR 长度、标签（只写 `CCDS`、`Ensembl_canonical`、`MANE_Select`） | 64 | 同 `annot` |
| `protein_link` | `merged` 的 UniProt 条目：登录号、条目名、审核状态、名称 | 16 | Swiss-Prot 为 2，TrEMBL 为 3 |
| `go` | 来自 `merged` 条目自己的 GO 交叉引用行，按编号去重取最好证据 | 64 | 实验证据码为 2，其余为 3 |
| `domain` | 来自 `merged` 条目自己的 InterPro、Pfam 交叉引用行，按库与编号去重 | 32 | Swiss-Prot 为 2，TrEMBL 为 3 |
| `candidate` | `candidate_multi_gene` 的 UniProt 条目，只作数据库交叉引用，不并入 GO 与结构域 | 16 | 5 |
| `tseq` | 规范转录本的序列（标签 `Ensembl_canonical`，其次 `MANE_Select`，其次最长者，再按转录本编号），最多 8000 nt | 1 | 2 |
| `gseq` | 基因的前 8000 bp（基因方向，负链取反向互补，坐标 1 起闭区间） | 1 | 2 |

渲染顺序即上表顺序，同类型内按 `render_key`、再按刻面主键升序，与随机种子无关；种子只通过截断规则第 2 条影响哪些刻面被保留。正文：

```text
Ensembl release <版本> (<装配>) gene annotation
Gene: <ENSG.版本> (<符号；没有则 no symbol>); biotype: <生物型>; <位置>; source: <来源>
Gene span: <N> bp; sequence shown: <M> bp[ (truncated to the first 8000 bp in gene orientation)]   （没有 DNA 块且不在主装配时写 "; genomic sequence not in the primary assembly"）
Description: <说明>                                    （有说明时）
Transcripts (<基因的转录本总数> in the gene, <列出数> listed):
- <转录本.版本 名称>; <生物型>; <n> exons; spliced length <n> nt; CDS <n> nt; protein <ENSP.版本>; 5' UTR <n> nt; 3' UTR <n> nt; tags: <标签>
UniProt entries linked by Ensembl gene ID:
- <登录号> (<条目名>; Reviewed|Unreviewed): <名称>
Gene Ontology (from the linked UniProt entries):
- <GO 编号> <术语> (<方面>; <证据码>)
Domains and families (from the linked UniProt entries):
- <库> <编号> <名称>
Candidate UniProt cross-references (the entry names more than one gene; database cross-reference, not merged):
- <同 protein_link 行>
Transcript sequence (<转录本.版本>[, canonical]; <n> nt[, first 8000 shown]):
<|rna_seq_start|><序列><|rna_seq_end|>
Genomic sequence (chromosome <染色体>, <起>..<止>, gene orientation):
<|dna_seq_start|><序列><|dna_seq_end|>
```

没有对应刻面的小节整节省略；`transcript` 行里没有的项省略。版本 2 与版本 1 的差别只有一条：序列块的哈希（空白去掉、大写、U 换成 T）在受保护序列登记里时，该刻面状态为 `withheld_protected`，不渲染，条目的 `withheld_protected` 写被去掉的块数。

许可：来源 `ensembl`（许可编号 `ensembl-data-terms`）和 `uniprot`（`cc-by-4.0`）取自许可登记；GO、InterPro、Pfam 刻面是 UniProt 记录自己的交叉引用行，用 UniProt 的许可，不读独立的 Pfam、InterPro 来源。

### RNA 序列包模板（`rna-pack` 版本 1）

一条 RNAcentral 或 SILVA 的 L1 记录一个条目（锚点见“标识”），刻面只有 `annot` 和 `seq`，都来自锚点记录，不写刻面行。序列块保留来源字母，最多显示前 16,384 nt。

```text
RNA: <URS 号>                                          （RNAcentral）
Source: RNAcentral 27.0 active sequences
Description: <序列头里编号之后的原文>
```

```text
rRNA reference sequence: <SILVA 登录号>                （SILVA）
Source: SILVA 138.1 <SSU|LSU> Ref NR99
Taxonomy: <序列头里登录号之后的原文>
```

两种都以下面三行收尾：`Length: <全长> nt[ (first 16384 nt shown)]`，然后 `<|rna_seq_start|><序列><|rna_seq_end|>`，最后一个换行。来源记录里没有序列的不建条目（覆盖账 `missing_core`）。证据级别 2。许可：RNAcentral（CC0）、SILVA（CC BY 4.0）、EPDnew（CC BY 4.0）的标签类为 `CLEAN_ALLOW`；条款为 NC、SA、ND 或未找到的来源为 `INTERNAL_RESEARCH_USER_APPROVED`，条目照常建正文；字串与证据见重标表。

### RNA 合并条目模板（`rna-pack` 版本 2）

同一个哈希桶内按“前 32 个规范化核苷酸相同、RNA 类型相同”分组（规范化：去空白、大写、U 换成 T；SILVA 的类型一律记为 rRNA，与 RNAcentral 的 rRNA 同类）。组内按长度降序、来源（RNAcentral 在前）、登记号排序，贪心地选代表：一条记录的规范化序列哈希与某个代表相同时是 `exact` 成员；否则与同组最早的至多 2048 个代表依次比较，长度不小于代表的 90%，且与代表的前缀（等长，无空位）错配数不超过其长度的 1%（向下取整）时是 `near` 成员；都不满足时自己成为新代表。隔离保留的记录不参与。类型不同的相同序列不合并。5′ 端截短、含插入或缺失的变体不在这条规则内，仍是各自的条目。

代表条目沿用版本 1 的头部，然后依次是：合并记录小节（成员数、其中相同与近似相同的数量；列出至多 64 个成员的登记号、来源、长度和关系，其余只在成员表里）、与 Ensembl 转录本的精确序列链接小节（至多 16 条；转录本所属基因多于一个时写为候选，不并入）、这些基因的说明里写明的 Rfam 家族小节、序列块（最多 16,384 nt）。没有成员也没有 Ensembl 链接的序列保持版本 1 条目。条目的划分取成员中最严的一个（test 高于 dev 高于 train）；`exposure_group` 是代表的锚点。

成员表（每个成员一行）保存代表、成员、关系、成员长度、错配位置与错配后的碱基、成员序列哈希，以及来源序列与规范化形式不同时的原序列，因此成员序列可以由代表和成员表完全还原。成员表不进入正文；正文只列出前 64 个成员，SILVA 成员的行末附该成员的分类学原文（`taxonomy:`），因为这是 SILVA 记录自己的内容；RNAcentral 成员的描述只含类型与物种数，不重复。

### Rfam 家族模板（`rfam-family` 版本 1）

一个 Rfam 家族（锚点 `rfam`，值为 RFxxxxx）一个条目，来源是 `Rfam.cm` 的 INFERNAL 块（HMMER3 块用来核对名称与说明）和 `Rfam.full_region` 的家族汇总。刻面：家族记录（名称、说明、模型长度、三种截断分数）、区域汇总（区域数、序列数、比特分数范围与均值、截断区域数；区域坐标不渲染）、说明里写明该家族的 Ensembl 基因（至多 64）、与这些基因的转录本序列完全相同的 RNAcentral 序列（至多 64）。Rfam 家族与 Ensembl 基因的联系只取 Ensembl 序列头说明里的 `[Source:RFAM;Acc:RFxxxxx]`；Rfam 家族与 RNAcentral 的联系只经精确序列哈希相同的 Ensembl 转录本传递，没有其他标识符桥。

### 基因包新增小节（`gene-pack` 版本 3）

在版本 1 的候选小节之后、序列块之前，按以下顺序加三个可选小节，没有对应刻面的整节省略；没有新增三类刻面、候选小节也没有新增行的基因，正文与版本 1（或版本 2）逐字节相同；候选小节会因 HGNC 或 GeneID 标识的歧义条目而增加行（这些基因的正文随之改变）。

| 刻面类型 | 内容 | 上限 | 证据级别 |
|---|---|---:|---|
| `protein_link_x` | UniProt 记录的 `DR HGNC` 或 `DR GeneID` 与 Ensembl 序列头说明里的 `Acc:HGNC:` 或 NCBI Gene 编号相同；记录只写一个这样的编号，该编号只属于一个 Ensembl 基因，且记录自己的 `DR Ensembl` 行（若有）指向同一基因时为 `merged`，其 GO 与结构域并入 `go`、`domain` 小节；否则作为 `candidate` | 16 | Swiss-Prot 为 2，TrEMBL 为 3 |
| `rna_link` | 与该基因某条转录本序列完全相同（规范化哈希）的 RNAcentral 序列；序列属于多个基因时是候选（证据 5） | 16 | 2 |
| `rfam` | 基因的 Ensembl 说明里写明的 Rfam 家族 | 4 | 2 |

小节标题：`UniProt entries linked by an explicit HGNC or NCBI Gene ID cross-reference ...`、`RNAcentral sequences identical to a transcript of this gene (exact sequence match):`、`Rfam family named by the Ensembl description of this gene:`。新增类型的行在字符预算里排在原有行类型之后，所以不会挤掉版本 1 已有的行。

### 结构包模板（`struct-pack` 版本 1）

锚点是 PDB 条目，`item_id = B:pdb:<大写 PDB 编号>`，每个 L1 `wwpdb-mmcif` 条目记录一个条目；分成多个片段存储的条目，正文与原子表在其首个片段上，后续片段归该条目，覆盖账记 `fragment`。L1 里实体表为空的记录不建条目，覆盖账写 `missing_core`。`exposure_group`、`parent_ids`、划分沿用上节规则（锚点 `pdb:<编号>`）。

```text
PDB entry <编号>: <标题>
Classification: <struct_keywords.pdbx_keywords>
Keywords: <struct_keywords.text>
Method: <方法>; resolution <分辨率> A; deposited <日期>; released <日期>
Polymer entities:
- Entity <id> (<聚合物类型>, <n> copies, chains <链>): <名称>; EC <编号>; source organism: <物种>
  Sequence (<长度> aa|nt): <|prot_aa_start|><序列><|prot_aa_end|>      （DNA、RNA 用 dna_seq、rna_seq 边界，其他类型无边界）
Ligands and ions:
- <CCD 编号> (<分子式>): <名称>; <n> copies
UniProt references:
- Entity <id>: UniProt <登录号> (<条目名>)
Literature:
- PMID <编号>: <标题> (<期刊> <年>; DOI <doi>)
Backbone coordinates (model 1, Angstrom; CA of protein residues, C4' of nucleotides; chain, residue, label_seq_id, x y z):
<链> <残基> <label_seq_id> <x> <y> <z>
Ligand coordinates (model 1, Angstrom; non-hydrogen atoms; chain, residue, atom, x y z):
<链> <残基> <原子名> <x> <y> <z>
```

没有对应刻面的小节整节省略。刻面类型、渲染顺序、上限和证据级别：

| 类型 | 来源 | 上限 | 证据级别 |
|---|---|---:|---:|
| 头部（不写刻面行） | 标题、关键词、方法、分辨率、日期 | 1 | 2 |
| `entity` | 聚合物实体 | 128 | 2 |
| `seq` | 该实体的规范序列，完整长度，跟随其实体 | 同实体 | 1 |
| `ligand` | 非聚合物实体（不含水） | 32 | 1 |
| `uniprot` | `struct_ref` 中 `db_name` 为 UNP 且有登录号的行 | 64 | 2 |
| `literature` | `citation`（PMID 或 DOI、标题、期刊、年；不含摘要） | 20 | 2 |
| `coord_polymer` | 模型 1（编号最小的模型）、构象标识空或 A：蛋白残基的 CA，核酸的 C4' | 24,576 字符 | 1 |
| `coord_ligand` | 模型 1、非水的 HETATM 中的非氢原子 | 8,192 字符 | 1 |

文本类型（`entity`、`ligand`、`uniprot`、`literature` 的行）合计不超过 24,576 个字符，规则同“规模控制”第 3 条；`seq` 与坐标不计入。

**坐标是“序列、结构表示不截断”的例外。** 两段坐标各按字符数截断：行按链在 L1 `chains` 列表中的顺序、原子按 L1 原子表顺序排列，累计 `len(行)+1` 不超过上限时保留，第一条放不下的行及其后所有行丢弃，正文末尾写 `(<N> more lines omitted)`。因此上限触发时，排在后面的链整条消失，只保留前面的链。上限是配方参数，不由内容决定。坐标写成 L1 整数除以 `10^coord_decimals` 的定点小数（整数为空时用 L1 的 `fmt_*_text`）。坐标刻面不引入特殊边界标记（三维表示不是规则渲染文本）。条目表的 `coord_lines_total`、`coord_lines_kept` 记截断前后的行数，`facets_truncated` 在任一上限、文本预算或坐标截断生效时为真。

隔离：受保护记录命中（序列精确哈希、文本 13-gram 精确命中、核酸精确命中）的条目用版本 2 重渲染，不含 `seq` 与坐标刻面；文本命中时再去掉使命中消失的单行。PDB 编号本身是受保护编号的条目（任何划分）没有正文，覆盖账写 `isolation_hold`，不计为被条目引用。

许可：来源 `wwpdb`（CC0），标签类 `CLEAN_ALLOW`，字串与证据见重标表。

结构包在条目表之外另有列：`l1_record_id`、`n_fragments`（后续片段数）、`drop_line_sha256_json`、`coord_lines_total`、`coord_lines_kept`、`n_atoms`、`method`、`bucket`；刻面表另有 `n_total`、`n_kept`（坐标刻面的总行数与保留行数）、`uniprot_acc`、`pmid`、`comp_id`。结构包的刻面表为所有保留刻面写行（含来自锚点自己记录的刻面），以便逐刻面看到截断与扣除。

### ZINC 化合物包模板（`zinc-pack` 版本 1）

锚点是完整 InChIKey（命名空间 `inchikey`，取 ZINC `.txt` 副本自带的键）；条目 ID 为 `B:inchikey:<键>`。ZINC 的 `.txt` 副本比 `.smi` 副本多 InChIKey、分子量、logP、反应性与可购买性编码，两份的 ZINC 编号与 SMILES 逐行相同，所以 `.txt` 为规范副本，`.smi` 整份在覆盖账里记 `alias_of_canonical`（逐 tranche 的逐行比对结果在构建的 `stats_a`）。

```text
Compound: ZINC<编号>
ZINC ID: <编号>
InChIKey: <键>
ZINC tranche: <tranche 名>                       （有时）
Library properties (ZINC20): molecular weight <值>; logP <值>; reactive code <码>; purchasable code <码>.   （各项有值才写）
Features: <特征>                                  （非空时）
SMILES:
<|mol_smi_start|><SMILES><|mol_smi_end|>
```

数值取解析后的值（`422.49`，不是原文的 `422.490`）。刻面只有 `structure` 与 `properties` 两个基础刻面，不写刻面行，也没有截断。规则：

- 同一 InChIKey 出现多行时取（tranche 序号，行号）最小的一行为规范行，其余行记 `alias_of_canonical`（同键的 ZINC 重复）。
- 完整 InChIKey 与化合物包（`cpd-pack`）的某个条目相同时，ZINC 行不另建条目，记 `alias_of_canonical`，目标条目是该键对应的最小 PubChem CID 的条目；ZINC 行自己的值（编号、tranche、logP、可购买性编码）只保存在构建的 `crossref/` 表（ZINC 编号、行号、目标 CID），不进入 PubChem 条目正文，也不是它的刻面。
- 完整 InChIKey 命中受保护分子登记表的条目（不分划分，且不在化合物包里）不建行，覆盖账记 `core_withheld`，明细 `isolation_hold`；落在化合物包里的命中由化合物包的隔离规则处理。
- 没有 InChIKey 的行记 `missing_core`。
- 许可：ZINC20 的 L1 与来源说明里没有记录的许可条款，标签类 `INTERNAL_RESEARCH_USER_APPROVED`，字串写 `unverified`，见重标表。

### 聚合包模板（`expr-pack`、`expr-gene`、`run-qc` 版本 1）

适用于一条 L1 记录是矩阵格、表格行或测序读段的细胞级和读段级大表（Expression Atlas 的表达矩阵与差异表达表，Change-seq 的 FASTQ）。这类数据不按“一条记录一个条目”建条目：条目是锚点上的聚合，刻面是由固定规则从所引 L1 单元算出的摘要，正文只含摘要，不含逐格或逐读段的值。摘要不是无损压缩；每个条目的 `n_records_summarised` 与 `n_units_cited` 写明它概括了多少条 L1 记录，覆盖账与检查报告同时给出被摘要覆盖的记录数、L1 存储字节与正文字节。

锚点命名空间：`ae_exp`（Expression Atlas 实验号，如 `E-MTAB-6379`）、`ae_gene`（Ensembl 基因号，取各实验表里的 `ENSG` 号；划分、`exposure_group` 与 `parent_ids` 按基因实体计算，即按 `ensembl_gene:<ENSG>` 的桶与 `ent:ensembl_gene:<ENSG>`，与基因包的同一基因同划分同曝光组）、`sra_run`（ENA 运行号，如 `SRR11667120`）。条目 ID 为 `B:<命名空间>:<锚点值>`。聚合条目没有单条锚点记录，条目表的 `l1_unit_id`、`l1_unit_row` 为空；条目表另有列 `n_records_summarised`（所引记录区间的记录数之和，整个单元计入，而不只是属于该锚点的记录，所以跨条目相加会重复计数，去重后的覆盖数以覆盖账为准）、`n_units_cited`，实验条目另有 `mode`（`bulk` 或 `single_cell`）。

聚合条目表不含 `l1_unit_id`、`l1_unit_row` 两列，由刻面表的引用代替；`parent_ids`、`license_ids`、`facets_total_by_kind`、`facets_kept_by_kind` 以 JSON 字符串存储。单元按文件名里的登记号归属实验（`(实验, 种类, 变体)` 为键）：文件名里的登记号与所在目录不同的文件不并入，键重复是错误，不取最后一个。

刻面表的 `refs_json` 是引用列表，每项 `unit`（L1 目录行的 `key`）、`read_key`（读取所用单元，别名行指向其规范拷贝，否则等于 `unit`；别名单元不经别名读取时两者相等）、`row_lo`、`row_hi`（被摘要的记录序号，半开区间）、`role`；`shown_ordinals_json` 列出正文里逐条点名的行（排名靠前的基因、标记基因或差异行）的记录序号。刻面类型 `expr-pack`：`title`、`description`、`factors`、`pubmed`（来自实验描述文件 `idf`，只取 Investigation Title、Experiment Description、Experimental Factor Name/Type、PubMed ID 这几行，其余行包括人员与联系方式不读）、`design`、`matrix`、`top_genes`、`markers`、`markergenes`、`de`、`bulk_expr`、`methods`。`expr-gene`：`sc_expression`、`marker`、`bulk_de`。`run-qc`：`read_qc`。

摘要规则（全部确定性，排序并列依次按基因号或名称升序、记录序号升序）：

- `matrix`：每个矩阵变体一行（`aggregated_filtered_normalised_counts`、`aggregated_filtered_counts`、`aggregated_counts`、`expression_tpm`，至多 4 个）：基因数、细胞数、非零记录数（等于该单元记录数）、密度、有记录的细胞数、每细胞记录数的中位数与 10/90 分位、值总和。基因与细胞数取矩阵头，行下标是基因、列下标是细胞。
- `top_genes`：优先变体（上列顺序里第一个存在者）中按值总和降序的前 20 个基因；基因号取同变体的 `mtx_rows` 单元，行数与矩阵头不等则不写；基因符号取符号字典（见下）；每个基因写总和、值大于 0 的细胞占比、每细胞均值。符号字典由已摘要的差异表达表的 `Gene ID` 与 `Gene Name` 两列算出：每个基因取出现次数最多的名称（并列取字典序小者），忽略空、`NA` 与等于基因号的名称；字典没有该基因时用同变体 `decorated.mtx_rows` 单元的符号（不等于基因号时），再没有则只写基因号。符号字典文件和哈希记入构建的清单，不逐条引用。
- `design`：单细胞实验取 `cell_metadata`，其余取 `condensed-sdrf`，没有则取 `sdrf`；属性按不同取值个数升序、名称升序取前 12 个，每个属性写前 8 个取值及计数（计数降序、取值升序）；不同取值数超过行数的一半且多于 20 的属性只写取值个数。
- `markers`、`markergenes`：至多 6 个（`marker_stats` 的分组键）与 3 个（`marker_genes_N` 文件，N 升序）；每个键或文件至多 16 个簇，每簇前 3 个基因（`marker_stats` 按 p 升序、均值降序；`marker_genes` 按 rank 升序）。
- `de`：差异表达表每个比较（contrast）一行，按 p < 0.05 的行数降序，至多 16 个；写检验行数、p < 0.05 行数，及其中 log2FC 最大的 5 个上调、最小的 5 个下调（有 log2FC 且 p < 0.05 的行）。同一实验同一阵列可有几个表（后缀 `unrounded`、无后缀、`undecorated.unrounded`、`undecorated`、`rounded`、`undecorated.rounded`、`backup`，它们的行数通常不同，不是同一张表的副本），只摘要这个顺序里第一个存在者，其余的表不进正文，覆盖账写 `facet_truncated`。
- `bulk_expr`：每张表一行（至多 4 张）：行数、样本数、文库大小的最小/中位/最大、每样本检出行数中位数、均值最高的 10 行。
- `methods`：非别名的分析方法文件前 4 行，去掉标记、邮箱，每行至多 600 字符。
- `expr-gene`：`sc_expression` 写基因在多少个单细胞实验的优先矩阵里有非零记录，以及在细胞数不少于 200 的实验中非零细胞占比最高的至多 24 个（并列时先比细胞数、细胞数大者在前，再比实验号升序）；`marker` 写该基因出现在簇前 3 名的行，至多 8 条（p 升序、均值降序）；`bulk_de` 写检验的（行，比较）对数、p < 0.05 的对数、涉及的实验数，及全局 |log2FC| 最大的 8 行（p < 0.05）。
- `run-qc`：每个 FASTQ 文件一行：读段数、碱基数、读长范围与众数、GC 占 A/C/G/T 的比例、N 占比、平均碱基质量（Phred+33）与 Q30 以上占比、首末读段 ID；逐碱基计数来自整列缓冲区的字节直方图，不抽样。

规模控制：非核心刻面（`title`、`description`、`factors`、`pubmed` 以外）渲染片段总和不超过 24,576 个字符，按上面的类型顺序加入，放不下的刻面记为被截断。聚合刻面的类型内上限由各自的排名规则给出，不使用随机数。规则 2 的种子哈希在聚合包里不起作用，`build_seed` 只是构建标签。

正文：

```text
Expression Atlas experiment <实验号> (single-cell|bulk RNA expression, Homo sapiens)
Title: <标题>
Description: <说明，至多 1500 字符>
Experimental factors: <因子名>, ...
PubMed: <号>, ...
Design (<行数> cells|rows; <列出数> of <属性数> attributes listed):
- <属性>: <取值> (<计数>), ...
Single-cell matrices:
- <变体>: <基因数> genes x <细胞数> cells; <非零记录数> non-zero entries (density <百分比>%); ...
Top 20 genes by summed value (<变体>):
- <符号 (ENSG)>: sum <总和>, non-zero in <百分比>% of cells, mean per cell <均值>
Cluster markers: / Ranked marker genes: / Differential expression (...): / Bulk expression tables: / Analysis methods:
```

基因条目与运行条目的正文起首行分别为 `Expression Atlas gene summary: <符号 (ENSG)>` 和 `Change-seq off-target sequencing run <运行号> (study PRJNA625995, ENA FASTQ, paired=yes|no)`，其后为各刻面小节；没有对应刻面的小节整节省略。

许可：Expression Atlas（CC BY 4.0）的标签类为 `CLEAN_ALLOW`；Change-seq 未找到研究级许可条款，标签类 `INTERNAL_RESEARCH_USER_APPROVED`（`unverified`）；字串与证据见重标表。T1-19 对 `nas4-supplemental` 的通用行按引用不改。

覆盖账有列 `tier`：`cited-unit-aggregated`（整个单元是某聚合的输入，正文印出该聚合的结果；例如优先矩阵变体整体被引用，但只有部分记录进入印出的基因聚合，其余只在维度与分位数行里）、`cited-dimension-only`（单元只贡献维度与分位数行，例如非优先矩阵变体）、`cited-statistics-only`（只贡献整文件统计，例如 FASTQ 读段）、`not-cited`。引用不等于正文携带内容：覆盖账的 `cited` 只表示该单元是某个聚合的输入，不表示其记录的内容出现在正文里；报告被引用比例时必须同时报告各 `tier` 的记录数。覆盖账另有原因：`identifier_list_not_summarised`（细胞标识符列表）、`not_selected`（同一实验的备选文件，按固定偏好规则未被摘要：备选差异表、备选设计文件、超出上限的标记基因文件或表达表、不用于基因列表的矩阵变体的标签文件；备选文件与所选文件的行数通常不同，不是副本，其内容不在任何正文里）、`foreign_accession_file`（文件名里的登记号与所在目录的登记号不同，不并入该目录对应的实验）；被引用的单元写 `cited`，明细为所起作用（`matrix`、`gene_labels` 等）。`facet_truncated` 只用于预算或上限截断，不用于备选文件。`out_of_recipe` 在这里还包括 HDF5 数组块（`project.h5ad`，未与 MatrixMarket 单元的值比较；在已核对的 10 个单元里两者的值不同，h5ad 是另一种变换后的视图）、流水线配置 XML、`clusters.tsv`、`software.tsv` 与 bigWig 轨道的 tar 段。

### 定义文本包模板（`defn-pack` 版本 1）

InterPro、Pfam、GO 的定义文本各自成一个实体条目，不并入引用它们的蛋白条目：一条定义被大量蛋白引用，并入会在每个蛋白条目里重复同一段文字，所以定义文本只在自己的条目里出现一次，蛋白条目只保留标识符（`domain_match`、`pfam_region`、`go_goa` 刻面）。条目表沿用全列变体并多一列 `def_chars`（正文里定义类自然语言的字符数）。除核心行（首行、类型、定义、注释）外，各清单行共用 24,576 字符预算，超出的整行去掉；清单上限按“规模控制”的取法（证据级别升序，再按 `sha256("<build_seed>|<item_id>|<类型>|<facet_key>")`），保留的项按 `facet_key` 字节序排列。

- **InterPro 条目**（`B:interpro:IPR…`）：来源 `interpro.xml` 的 `entry` 记录；`release` 与 `deleted_entries` 记录不渲染。行：`InterPro entry <IPR>: <名称>`，`Type:`（下划线换空格）、`Short name:`、`Proteins matched in UniProtKB:`，`Description:` 加摘要。摘要取自记录 `raw_record` 的 XML `<abstract>`：每个段落和列表项（列表项前加 `- `）占一行；`<cite>` 去掉，`<db_xref>` 换成它的 `dbkey`，`<sup>`、`<sub>` 紧贴前文（其后紧跟 `- , . ; : ) ]` 时也紧贴后文），去掉剩下的空方括号、括号内侧与标点前的空白，连续空白折成一个空格；XML 解析失败时改用记录的 `abstract_text` 字段按同样的清理规则。之后依次是（有则写）`Member database signatures:`（数据库名加标识符，至多 64）、`Enzyme classification (EC):`（16）、`Related InterPro entries:`（32，带名称）、`Cross-reference counts:`（PDB、Reactome、MetaCyc 等标识符只写条数）、`Literature:`（PMID，20）。证据级别 2。
- **Pfam 家族**（`B:pfam:PF…`，不带版本号）：来源 `pfamA.txt`（名称、说明、类型、注释；数据库导出的 `NULL` 视为空）、`Pfam-A.seed` 的头部 `#=GF` 行（带版本的登录号、参考文献、交叉引用、维基条目、旧标识符；比对行与作者名不渲染）、`Pfam-A.clans`（氏族登录号与名称，首行数据在 L1 里落在字段名中，按字段名读取）、`Pfam-A.hmm.dat`（模型长度）。`Pfam-A.hmm` 的谱矩阵是数值，不渲染，其头部字段与 `pfamA.txt` 逐项相同时在覆盖账记 `out_of_recipe`。行：`Pfam family <PF> (<名称>): <说明>`，`Type:`、`Accession with version:`、`Clan:`、`Model length:`、`Comment:`，`References:`（至多 8 条，`PMID <n>: <标题>`，以 ` | ` 连接；只写 PMID 与标题）、`Cross-references:`（32）、`Wikipedia:`（4）、`Previous identifiers:`（8）。证据级别 2。
- **GO 术语**（`B:go:GO:…`）：来源 `go.obo` 的 `Term` 节（`Typedef` 节不渲染）。行：`Gene Ontology term <id>: <名称>`，`Namespace:`，已废弃的加 `Status: obsolete`，`Definition:`（去掉引号与方括号里的引用）、`Definition references:`、`Comment:`，`Synonyms (exact|broad|narrow|related):`（合计至多 32）、`Parent terms:`（`is_a` 与 `relationship`，带名称，16）、`Alternative identifiers:`（16）、`Replaced by:`、`Consider instead:`、`Cross-references:`（32）。`go.owl` 与 `go.obo` 逐项核对（标签、定义、命名空间、四类同义词、交叉引用、注释、废弃标志、别名编号，以及公理里的定义引用、同义词引用和交叉引用标签）：全部一致的 OWL 记录记 `alias_of_canonical`，有差异的记 `out_of_recipe` 并写出差异项；OWL 的属性声明与本体头记 `out_of_recipe`。证据级别 2。
- **PubChem 注释来源说明**（`B:pubchem_annotation_source:<slug>`）：`pubchem-description-text` 里每个不同的（来源名、说明、许可说明、许可 URL）一条；行：`PubChem annotation source: <来源名>`，`Description:`，`Licence note given by the source:`，`Licence URL:`。逐化合物的注释文本不在这里，见追加小节 `pc_annotation`；该小节的标签取各行记录自己的许可说明：说明含非商用、相同方式共享、禁止演绎或商用限制词的，以及有说明但不含许可词的，为 `INTERNAL_RESEARCH_USER_APPROVED`；说明含 CC0、公共领域、无版权、CC BY 的为 `CLEAN_ALLOW`；记录没有说明时，ChEBI 取 T9-13 登记行 C07，其余写“unverified”并为 `INTERNAL_RESEARCH_USER_APPROVED`；一个小节取其各行中最严的标签，按来源的判定表存于补丁段旁的 `license_retag/pc_sources`。
- 许可：InterPro、Pfam、GO 条目取 T9-13 登记行 F03、F04、F01 的标签（`CLEAN_ALLOW`）；来源说明条目取 PubChem 的标签（`INTERNAL_RESEARCH_USER_APPROVED`）。
- 隔离：每个正文做 screen-v1 的文本 13-gram 精确命中检查（所有划分）；精确命中的条目不写入条目表，记入补丁表 `patch/isolation_hold/held_items`，覆盖账记 `isolation_hold`。

### 追加小节补丁段（类 C 刻面）

类 C 刻面不改包的条目表和基础配方，而是写成补丁段：每个获得刻面的条目一行，行内的 `append_text` 接在该条目已发布正文之后。补丁段行的列：`item_id`、`anchor_ns`、`anchor_value`、`kind`、`base_sha256`（被扩展正文在包的条目表里的 `content_sha256`，直接读取，不重算）、`base_recipe`、`base_recipe_version`、`append_text`、`append_sha256`（`append_text` UTF-8 字节的 SHA-256）、`n_bytes`、`split`（沿用条目）、`evidence_level`、`license_id`、`src_dataset`、`src_record_id`、`n_atoms`、`n_heavy`、`n_kept`、`truncated`、`build_id`、`seed`；`qc_b3lyp` 另有 `match_level`（`full`：来源记录的 InChIKey 与条目的键三段全同；`connectivity-only`：只有连接段相同，立体或同位素段不同）。补丁段的 `license_id` 是构建者标签，许可以补丁段目录里的重标表为准。

最终正文 = 基础正文 + 各补丁段的 `append_text`，按类型顺序 `afdb_train`、`ppi_interface`、`plinder_system`、`conformer3d`、`qc_b3lyp`、`pc_annotation`、`ligand_affinity`、`bdb_measure`、`ligand_affinity_rel`、`bdb_measure_rel` 依次接上；一个条目在同一类型里至多一行。追加小节由完整的行组成，每行以 `\n` 结尾，不计入包的 24,576 字符预算，也不受包内刻面上限约束。同一输入、同一配方、同一种子，输出字节相同；种子不进入任何渲染规则和子集规则，只写进表里作构建标识。

| 类型 | 目标包与锚点 | 来源 | 行格式 | 上限 | 证据级别 |
|---|---|---|---|---|---:|
| `conformer3d` | `cpd-pack`（`pubchem_cid`）；ZINC 3D 经 ZINC 编号 → 2D 副本的 InChIKey → 化合物包条目（该键的最小 CID）否则 `zinc-pack` 条目 | `pubchem-3d`、`zinc20-3d`；分子来源段另有 `pcqm4mv2`、`lbdd` 的 3D molblock 文件、`SPICE`（见下） | 首行 `3D conformer (<PubChem|ZINC20>; computed, not measured):`，第二行 `Atoms: <n> (<h> heavy); bonds: <b>` 加（PubChem）`; MMFF94 energy: <值>; shape volume: <值>; effective rotors: <值>; conformer ID: <值>`（来源记录里有才写，值取原字符串），第三行 `Heavy-atom coordinates (Angstrom; hydrogens omitted; element x y z):`，随后每个重原子一行 `<元素> <x> <y> <z>` | 64 个重原子 | 3 |
| `qc_b3lyp` | `cpd-pack`（`pubchem_cid`） | `pubchemqc-jcim2017-b3lyp` | `Quantum chemistry (PubChemQC B3LYP/6-31G*, geometry optimised; computed, not measured):`，`Atoms: …; charge …; multiplicity …; basis functions …; optimisation converged: …`，`Total energy: … eV; HOMO: … eV; HOMO-LUMO gap: … eV; total dipole moment: …`（四位小数），随后是重原子坐标行 `<元素> <x> <y> <z>`：坐标取来源 JSON 的浮点数，按 Python `%.3f` 写成 3 位小数（与 `conformer3d` 的整数舍入规则不同），`-0.000` 写 `0.000`，元素符号由原子序数查周期表 | 64 个重原子 | 3 |
| `ppi_interface` | `struct-pack`（`pdb`） | `ppiref`（只取目录树里带变体名的文件，同名重复只留记录号最小的一条；压缩包来源的副本不渲染） | 首行说明，随后每个 PPIRef 文件一行 `- <变体>: chains <A>+<B>: <n1> + <n2> interface residues, <n> atoms`（链名取记录的 `chains`），状态标记文件写 `- <变体>: no protein-protein interface`；不写坐标 | 64 行，按（变体，链对，记录号）排序，超出写 `(<k> more lines omitted)` | 3 |
| `plinder_system` | `struct-pack`（`pdb`） | PLINDER 的 `annotation_table`、`ligand_affinity`、`bindingdb_measurements` | 第一部分每个（体系，配体）一行，列出体系编号、类型、受体类型、蛋白与配体链数、相互作用数、配体 CCD、重原子数、分子量、QED、共价与否、亲和力（有则写，值与终点取自来源）、是否通过 PLINDER 验证；第二部分（有则写，首行前加标题行）每条 BindingDB 测量一行 `- ligand <配体>: <终点> <关系> <原始值> (<值> nM[; pChEMBL <值>])[; DOI <doi>]`，证据级别 1；不写坐标 | 每部分 32 行，按（体系编号，配体编号，记录号）与（配体，终点，记录号）排序；行数之外不设字节上限 | 3（测量部分 1） |
| `pc_annotation` | `cpd-pack`（`pubchem_cid`） | `pubchem-description-text`：记录的 `linked_cids` 恰有一个 CID，且该 CID 有化合物条目、分子本身不是受保护记录 | 首行 `Annotations from PubChem source records (text as given by the source; the source descriptions are in the items B:pubchem_annotation_source:*):`，随后每条记录一行 `- <来源名> <来源 ID>: <文本>`；记录名称不在文本里（忽略大小写）时写 `<名称>: <文本>`，同一记录的多段文本以空格连接，空白折成单个空格；行按（来源名，来源 ID，记录号）排序，同一 CID 内逐行相同的只留一条；没有 CID、有多个 CID（保留为候选，不并入）、CID 无条目的记录不渲染 | 8 行 | 2 |
| `afdb_train` | `prot-pack`（`uniprot`；AF 编号的登录号是条目主登录号，或其唯一的声明次要登录号） | `proteina-training-index` | AlphaFold DB 模型编号、是否在 21M 训练集与 Foldseek 聚类索引中、0.5 序列一致性聚类的代表与列出成员数；不写序列 | 3 行 | 4 |
| `ligand_affinity` | `cpd-pack`（`pubchem_cid`） | `jglaser-binding-affinity`（副本 B 与副本 A 逐行相同的记录不渲染，记 `alias_of_canonical`） | 首行 `Protein-ligand binding affinity (jglaser binding_affinity; values as reported by the dataset, source assays not stated):`，随后每行 `- <|prot_aa_start|><序列><|prot_aa_end|> (<n> aa): affinity <uM 值，%.6g> uM; -log10(affinity in M) <值，%.4f>`；序列不截断，来源的归一化 `affinity` 列和 SMILES 列不写 | 32 行与 16,384 字符 | 2 |
| `bdb_measure` | `cpd-pack`（`pubchem_cid`） | `bindingdb` 中未成为 T9-05 活性刻面的测量记录 | 首行 `More BindingDB measurements for this compound (not in the activity list above; BindingDB, measured):`，随后每行 `- <靶点名> (<物种>)[; UniProt <登录号>|; multichain target (<n> chains)]: <Ki/IC50/Kd/EC50 值 nM>; [kon …; koff …;] [pH …; temperature … C; PMID …; DOI …]`，值取记录原字符串 | 32 行与 16,384 字符 | 1 |

`conformer3d` 的坐标规则：氢（`H`、`D`、`T`）不写；重原子按 L1 原子顺序取前 64 个；L1 整数坐标（4 位小数）用整数运算四舍五入（远离零）到 3 位小数，结果为零时不带负号；重原子超过 64 个时末尾写 `(<k> more heavy atoms omitted)`。键不写，分子图已由 SMILES 表示。子集规则（坐标预算）：一个段只对满足 `int(sha256('conf3d|' + 标识)[:8], 16) mod M = R` 的记录渲染，标识对 `pubchem-3d` 是 CID（M = 4），对 `zinc20-3d` 是 ZINC 编号文本（M = 16）；基础段 R = 0。需要扩大覆盖时另写补丁段，用同一 M 的其他余数 R（余数类互不相交，嵌套成 `mod M/2` 的子集）；同一条目已有 `conformer3d` 行的，后写的段不再给它写第二行，覆盖账记 `duplicate_anchor`。不在本段余数类里的记录在该段覆盖账里记 `not_in_subset`，不进入正文；多个段的覆盖账合并时每条记录取唯一的非 `not_in_subset` 状态。

条带段：`conformer3d` 的非基础余数类各自是一个独立的补丁段（目录名 `conformer3d-<数据集>-band<k>`），有自己的覆盖账、清单条目、重标行和段标签 `band:<数据集>:mod<M>=<R>`；基础段（标签 `base`）不随条带段改动，使用方按段标签即可排除条带段。条带段的正文是由 L1 原子表按上述坐标规则生成的三维坐标文本（计算所得，不是测量），选择只由键的哈希余数决定。各段的条目互不相交，段的并集在覆盖账修订（`ledger_rev2-<数据集>`）里每条记录只有一个状态。同一条目有多条候选记录时取 `record_id` 最小的一条。

分子来源的构象段（目录名 `conformer3d-pcqm4mv2`、`conformer3d-lbdd`、`conformer3d-spice`，沿用 `conformer3d` 的行格式与坐标规则）：这些来源的记录没有 CID，身份由 RDKit 完整 InChIKey 定：`pcqm4mv2` 与 `lbdd` 的 3D molblock 文件取记录的 mol block，SPICE 取记录的 `smiles` 字段（多组分 SMILES 不渲染，状态 `multi_component`）。目标条目：该键在 `cpd-pack` 有条目则取最小 CID 的条目，否则取 `zinc-pack` 条目；只有完整 InChIKey 全等才挂接，仅连接段（前 14 位）相同的记录不渲染（状态 `conn_only_not_attached`），不在任一包的记录状态为 `no_item_full_key`。该键已有任何 `conformer3d` 行（含条带段）或 `qc_b3lyp` 行的不再写（状态 `has_geometry`，按键判断，不按 CID）；几个来源命中同一条目时按 `pcqm4mv2`、`spice`、`lbdd` 的顺序取一条，同来源取 `record_id` 最小的一条，其余记 `duplicate_anchor`。第二行：`pcqm4mv2`、`lbdd` 为 `Atoms: <n> (<h> heavy); bonds: <b>`；SPICE 为 `Atoms: <n> (<h> heavy); conformation 1 of <k>; DFT total energy: <值> hartree`，只写记录的第一个构象，坐标由 bohr 乘 0.529177210903 换算为埃，再按上述远离零规则取 3 位小数，能量取记录的第一个构象。`lbdd` 记录里的逐原子电荷不写（记录没有给出计算方法）。覆盖账状态：`rendered`、`no_item_full_key`、`conn_only_not_attached`、`held_item`、`has_geometry`、`duplicate_anchor`、`screen_text13`、`screen_secret`、`protected_key`（记录的完整 InChIKey 在受保护分子登记里）、`bad_record`、`multi_component`，每条记录恰有一个状态。

`qc_b3lyp` 的挂接规则：来源记录的 CID 必须是化合物包条目，且记录的 InChIKey 与条目的键连接段（前 14 位）相同；连接段不同的记录不渲染（覆盖账状态 `cid_inchikey_conflict`）。覆盖账的键：行级覆盖账以“记录文件的完整路径#文件内行号”（ppiref、PLINDER）或 `record_id`（其余）为键，键不得重复。

`ligand_affinity` 与 `bdb_measure` 的挂接与选择规则：化合物端由来源配体的完整 InChIKey 经化合物包锚点索引确定，该键恰对应一个有条目的 CID 才挂接（对应多个 CID 的记录状态 `inchikey_multi_cid`，不渲染；键不在化合物包的记录状态 `no_pack_item` 或 `zinc_only_no_section`）。`bdb_measure` 先用记录给出的 PubChem CID：CID 须有条目，记录的 InChIKey 与条目的键完整一致才挂接；连接段相同而立体层不同的记录状态 `stereo_layer_held`（不渲染，是否放开是一行改动），连接段也不同的状态 `cid_key_conflict`；没有 CID 的记录用唯一的完整键。已作为 T9-05 活性刻面出现的记录（`already_in_t9_05_activity`），以及其（登录号、类型、值、PMID）键已在该化合物活性刻面中的记录（`duplicate_of_t9_05_facet`），不再写。同一条目内文字完全相同的行只留记录号最小的一条（`duplicate_row`）；其余行按 `sha256(<种子>|<item_id>|<类型>|<记录号>)` 升序取前 32 行，再按 16,384 字符预算（含首行）依同一顺序截断，状态分别为 `truncated_cap`、`truncated_budget`；行按该顺序写出。jglaser 的蛋白序列行哈希（`<|prot_aa_start|>序列<|prot_aa_end|>` 的 SHA-256）完整命中受保护序列登记的记录状态 `protected_sequence`，配体或记录的完整 InChIKey 命中受保护分子登记的状态 `protected_molecule`，目标条目被隔离补丁扣除的状态 `isolation_hold_item`，均不渲染。

隔离：目标条目已被包的隔离补丁扣除（受保护分子、受保护 PDB 编号、受保护序列）的不写刻面；记录自身的完整 InChIKey 命中受保护分子登记的不写；每段追加文本做 screen-v1 的文本 13-gram 精确命中检查、受保护 PDB 编号检查（自身编号除外）和密钥口令模式检查，命中者丢弃该条目的这一刻面并在覆盖账里记状态。许可：标签类见各补丁段目录的重标表。

### 关系测量条目模板（`rel-pack` 版本 1）

适用于没有可挂接实体包条目的成对或逐变体测量表。条目按锚点分页：一个锚点的行按排序规则排好、去掉文字完全相同的行（`duplicate_row`）后，依次装入页，每页的行加首行不超过 16,384 个字符（单行更长则独占一页）；条目 ID 为 `B:<命名空间>:<锚点值>#<页号>`，`chunk_idx`、`n_chunks` 为页号与总页数（多于一页时首行末尾写 `(page <i> of <n>)`），同一锚点的各页共享 `exposure_group` 与 `split`。条目表另有列 `template`。正文不入库，由 `facets` 表（`item_id`、`line_idx`、`record_id`、`line_sha256`）与 L1 记录重放。

| 模板 | 锚点 | 来源 | 正文 | 行排序 |
|---|---|---|---|---|
| `aseq` | `aseq_seq`：值为 `seq:<MATa 序列行哈希的前 32 位十六进制>`，序列缺失时 `desc:<MATa 描述>` | `open-alphaseq`（副本 B 与副本 A 逐行相同的记录记 `alias_of_canonical`） | 首行 `Yeast-display binding measurements (AlphaSeq, open-alphaseq; measured)`，`MATa sequence: <|prot_aa_start|>…<|prot_aa_end|>`（或 `MATa strain: <描述>`），`MATalpha partners (affinity with lower and upper bound; normalized affinity):`，随后每个配对一行 `- [MATa <描述> x ]MATalpha <描述>: <|prot_aa_start|><序列><|prot_aa_end|>; affinity <%.4f> (lower <%.4f>, upper <%.4f>); normalized <%.4f>; above background yes/no; sufficient replicate observations yes/no`，缺失的字段不写 | MATalpha 序列哈希、描述、记录号 |
| `stab` | `stab_domain`：值取记录中第一个非空的 `WT_name`、`pdb_id`、`pdb_name`、`PDB_ID`、`name`、`dboule_mut_name`、`description`，截去 `.pdb` 及其后文字，4 位 PDB 编号转大写；都空则记 `no_domain_key` | `protein-epistasis` 中的表行 | 首行 `Protein stability and variant effect measurements (protein-epistasis tables), domain <值>:`，随后每个表行一行 `- <来源文件名无扩展名>: <列>: <值>; …`，列按来源顺序，空值、长于 120 个字符的字符串值（DNA、长序列）与 `column_1` 不写，值取记录原字符串 | 来源文件名、记录号 |

隔离：序列列（列名含 `seq` 且不含 `dna`）的任一序列行哈希完整命中受保护序列登记的记录不渲染（状态 `protected_sequence`，任何划分）；每页做 screen-v1 的文本 13-gram 精确命中与密钥口令检查，命中的行逐行去掉并记 `screen_text13`、`screen_secret`。同一锚点中含受保护行的其他行只统计，不扣除。来源标记记录（payload 的 `artifact_kind` 为 `source-marker`）状态 `not_a_table_row`；其余没有锚点的记录状态 `no_domain_key`，其中包括仓库文件、日志、说明的记录（它们的记录同样带 payload，未按文件类型区分）和列名不在锚点列表中的表行；来源单元读不到的记录状态 `source_unreadable_unit`。

释放补丁段：受保护登记表不作为渲染条件时，原先因登记表扣除的记录（状态 `protected_sequence`、`protected_molecule`、`isolation_hold_item`）写成附加的补丁段，放在带 `-released` 的输出目录，主段不改。刻面类型名为 `ligand_affinity_rel`、`bdb_measure_rel`，自有条目的页 ID 为 `B:stab_domain:<锚点值>#r<页号>`；行格式、行数上限与字符预算同对应的主段类型，选择只在释放的记录之间进行。一个条目在每个类型名下至多一行，所以同一化合物条目可以同时有 `ligand_affinity` 与 `ligand_affinity_rel` 两行，按上面的类型顺序接上。补丁段不做受保护登记的筛查；`stereo_layer_held` 的记录仍不渲染。覆盖账另存第二版（第一版保留）：释放后被渲染的记录状态 `rendered_released`，其余记录取释放运行里的排除状态。

## 划分与隔离

- **划分**：`bucket = int(sha256("item-split|<锚点命名空间>:<锚点值>")[:8], 16) mod 10000`；`bucket < 50` 为 `test`，`50 ≤ bucket < 100` 为 `dev`，其余 `train`。同一锚点的所有条目同一划分，A 类的同一文献的所有块同一划分。
- **曝光组**：回到 R6 的粒度：记录 ID 加父对象，不取锚点连通分量。模型改写或生成的新段与原文共享 `exposure_group`。
- **受保护记录**：受保护登记表（DeepSTARR val/test、ProteinGym 等，逐记录 ID）里的记录，其刻面状态为 `withheld_protected`，不渲染进任何条目。被去掉的刻面只从渲染中删除，条目保留其余刻面；只有没有任何刻面可渲染时条目没有正文，不建行，覆盖账写 `core_withheld`。
- **受保护分子**：化合物条目与受保护分子登记表按完整 InChIKey 比较（登记表的规范 SMILES 由 RDKit 转成 InChIKey；仅连通层相同的只计数报告）。命中的条目（不分划分）不渲染分子自身表示（`structure`、`names`、`identifiers`、`properties`，状态 `withheld_protected`），其余刻面照常渲染；没有其余刻面则无正文，覆盖账写 `core_withheld`（明细 `isolation_hold`）。不同软件对同一分子写出的 SMILES 不同，所以下面的行哈希底线不能代替这一比较。
- **底线检查**：对每条受保护记录用同一配方渲染其片段，取片段每一行（不少于 32 个字符）和整段的 SHA-256，建成集合；train 条目正文的每一行和整段哈希不得在集合里。间接同源泄漏只统计报告，不阻断。
- **许可**：条目层按内部非商业研究的用途读取许可。每个来源和每个条目带一个标签类：`CLEAN_ALLOW`（该来源找到了宽松条款，如 CC0、CC BY、ODC-By、MIT、Apache-2.0、公有领域）或 `INTERNAL_RESEARCH_USER_APPROVED`（已记录的条款含 NC、SA、ND，或逐记录条款混杂，或未找到条款）。每个来源的许可字串（找不到则写 `unverified`）和证据指针（URL 与获取时间，或本地文件）保存在各包旁的重标表里。刻面不因许可而去掉；条目的类取其渲染刻面里最严者，严格度 `INTERNAL_RESEARCH_USER_APPROVED` 高于 `CLEAN_ALLOW`。条目表里的 `license_id`、`license_ids`、`license_verdict` 是构建者标签，以重标表为准。对外发布或商业用途必须按标签类过滤，只取 `CLEAN_ALLOW`。

## 模型改写与生成

规则渲染做不到时才用模型，只用火山方舟接口，调用写成脚本；不用 Claude Code 或其子代理对条目逐条打标或改写。产物以 `generated` 或 `rewritten` 来历建新段，与原文共享 `exposure_group`；许可为 HOLD 或 REJECT 的数据不送出。

## 覆盖账

每条 L1 记录有且只有一个去向：被至少一个条目的刻面引用，或带下列排除原因之一。覆盖账按 L1 单元内的行区间游程编码保存（`l1_dataset`、`unit_id`、`row_lo`、`row_hi`、`disposition`、`item_count` 或 `reason`），分母是 L1 目录的记录总数。

| 原因 | 含义 |
|---|---|
| `no_anchor` | 记录没有 L1/L2 已有的锚点标识符 |
| `empty_text`, `lt_64_chars` | 文本为空或不足 64 个字符 |
| `core_withheld` | 条目的全部刻面都被受保护或许可规则去掉，没有可渲染的正文；受保护的情形在明细列写 `isolation_hold` |
| `protected_record` | 记录本身是受保护记录 |
| `facet_truncated` | 记录的刻面在枢纽截断中未保留 |
| `not_a_data_row` | 注释行、表头行等不含数据的记录 |
| `no_uniprot_identifier` | 记录里没有 UniProt 登录号格式的标识符（桥来源记录） |
| `isoform_identifier_hold` | 标识符带异构体或链后缀，不并入 |
| `accession_not_in_built_items` | 格式正确的登录号，没有对应的已建条目（不是任何条目的主登录号，也不是唯一的次要登录号） |
| `ambiguous_secondary_accession_candidate` | 次要登录号属于多个条目，或同一方的标识符指向多个锚点；保留为候选，不并入 |
| `negated_annotation` | 带 `NOT` 限定词的 GO 注释，不渲染 |
| `unknown_or_obsolete_term` | GO 编号不在 GO 本体或已废弃；Pfam 家族编号不在 Pfam 名称表 |
| `duplicate_of_base_facet` | 外部来源的 GO 编号已在条目自己记录的 GO 交叉引用里 |
| `merged_into_other_row` | 同一刻面的其他来源记录已并入一行，本行是被取代的重复行 |
| `cluster_member_unlisted` | 聚类成员无法列入代表条目（缺逐成员清单） |
| `alias_of_canonical` | L1 去重别名（同一锚点的重复行），计入其规范记录；与已有条目同完整 InChIKey 的小分子记录（明细 `alias_pubchem_item`、`alias_zinc_item`）；逐行相同的第二份 L1 拷贝（明细 `identical_copy_of_…`） |
| `missing_core` | 锚点存在，但必需的核心刻面（如 InChIKey）缺失 |
| `out_of_recipe` | 数据集没有配方；关系记录（蛋白-配体亲和、成对亲和、突变稳定性）的目标是实体包的刻面，目标包没有对应刻面类型与行格式时也写此原因，明细写出关系类型 |
| `identifier_list_not_summarised` | 单元只是细胞等个体标识符的列表，聚合条目只保留计数，不渲染标识符 |

被引用的比例（引用记录数 ÷ 记录总数）和各原因的记录数照实报告，不设被引用的最低百分比。

## 存储布局与检查

构建输出在新目录 `/nas/nas3/users/wzc/datasets/training-items-v1/<build_id>/`：`items/<类型>/<配方>-v<N>/part-*.parquet`（zstd，按 `item_id` 升序）、`facets/`、`coverage/`、`manifest.json`、`checks.json`。`manifest.json` 登记输入的 L1/L2 版本、配方代码哈希、种子、各文件的行数与哈希。写入先临时路径后改名，`manifest.json` 最后写。

覆盖账按 `coverage/<版本>.parquet` 存行区间游程，补丁（例如隔离保留）在 `patch/<名称>/` 下带自己的条目表、刻面表和结果表，并出一份覆盖账的新版本，最终条目集合 = 主条目表去掉补丁结果表中无正文的条目，并以补丁条目表中的重渲染条目替换同 `item_id` 的行。

### 紧凑条目表与目录布局的变体

条目的身份可由锚点推出时，条目表可以不存 `item_id`、`logical_id`、`exposure_group`、`parent_ids`，由 `anchor_ns`、`anchor_value` 按本页规则派生（`item_id` = `logical_id` = `B:<命名空间>:<锚点值>`，`exposure_group` = `ent:<命名空间>:<锚点值>`，`parent_ids` = `["<命名空间>:<锚点值>"]`）；`content_sha256` 存为 32 字节二进制（`fixed_size_binary(32)`，等价于十六进制字符串的原始字节）。`zinc-pack` 使用这一变体，并按 L1 单元（tranche）分文件：`items/t<tid>/p<k>.parquet`（每文件至多 100 万条，`tid` 为 tranche 在按路径排序的单元表里的序号），`coverage/t<tid>.parquet`、`crossref/t<tid>.parquet`、`patch/isolation_hold/t<tid>.parquet` 同样按 `tid`；不存 `facets/`。大于 NAS3 余量的构建放在 NAS6 的 `training-items-v1/` 下，路径写入构建的 `manifest.json`。

文本类（A）的 pmc-oa 条目沿用 `A-doc`，条目表另有 `pmcid`、`article_version`、`member` 三列；A 类许可来自来源记录的 `license_code`，续接片段（没有文章头）取同一来源成员其他条目的许可，逐条结果保存在构建的 `patch/license_label` 表；标签类在重标表：CC BY、CC0 为 `CLEAN_ALLOW`，其余（含 NC/SA/ND、`TDM`、空值）为 `INTERNAL_RESEARCH_USER_APPROVED`。

构建必须通过：

| 检查 | 内容 |
|---|---|
| 重放 | 抽样条目按配方重放两次，字节相同且哈希等于 `content_sha256` |
| 同种子 | 同种子两次构建，条目表与刻面表哈希一致 |
| 覆盖 | 覆盖账分母等于 L1 记录总数，每条记录有去向或原因，差额为 0 |
| 隔离 | 受保护记录底线检查 0 命中；train 条目不含 `withheld_protected` 的内容 |
| 许可 | 每个条目带标签类，等于其渲染刻面里最严者；重标表给出许可字串与证据 |
| 规模 | 条目数、token、字节对 L1 的比来自计数和计时，写明分母和速率 |
| 截断 | `facets_kept_by_kind` 不超过上限，截断可由规则复算 |

## 层级职责与边界

<a id="l3-的六个概念"></a>
## L3 的三个对象

不变的在内容库，会变的在选择表；标签挂身份，分数挂正文哈希。L3 无池，阶段池只在 L4。

| 对象 | 定义与组成 |
|---|---|
| 内容库 | 保存不可变的内容与引用。条目由锚点、刻面清单与版本化配方组成：锚点确定身份，刻面引用来源内容，配方将引用重放为正文。条目表是内容库的索引，一行一个条目，记录身份、引用、配方和正文哈希。 |
| 选择表 | 维护可变的质量分层 tier、标签、分数与准入状态；标签挂条目身份，分数挂正文哈希，发布时固定选择版本。名片是条目表行与选择表列组成的视图，不另存正文；L4 按名片条件挑选条目。 |
| 发布 | 以 manifest 冻结内容库与选择表的引用和哈希，供 L4 重放与消费；发布通过不等于训练完成。发布附带覆盖核对：逐条说明来源记录被引用或排除的去向，含覆盖率，分母为 L1 单元 manifest 的记录数；被引用不等于正文承载或训练准入。 |


## 层契约

| 输入 | 本层组织 | 输出与验收 |
|---|---|---|
| L1 内容与适用 L2 证据；原生内容可由 L1 直达 | 条目表保存身份和引用，刻面表连接来源，选择表维护可变准入与标签 | 冻结条目引用、配方和哈希；正文可重放，隔离与准入分别检查 |
| L1 单元 manifest 的记录总数 | 发布附带的覆盖核对逐条说明引用或排除 | 覆盖率分母来自 L1 单元 manifest；归 L3 因为它核对条目构建对来源的使用，而非来源保存完整性 |

引用覆盖不等于正文承载，更不等于入训比例；条目数、来源记录数和实际 token 分别报告。
