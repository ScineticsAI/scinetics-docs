# 训练条目

训练条目（item）是 L1 与训练之间的一层：一个锚点加一份刻面清单，按带版本的规则渲染成一段训练正文。条目是对 L1 的组织与压缩，不是链接：同一实体分散在多个来源的记录被收进一个条目，同一论文的多块正文共享一个来源身份。条目只存引用、哈希和渲染配方，正文可由 L1/L2 逐字节重放。训练池在 L4 按阶段划分，不再是 L3 的存储组织；L3 的内容库、分段和侧表见[内容库与选择表](content-store.md)。

## 条目类型

| 类型 | 含义 | 锚点 | 正文来源 |
|---|---|---|---|
| A 文本原生 | 一篇文献或网页文本的一块正文 | 文献 `pmid` 或 `doi`；两者都没有时为 L1 记录 ID | L1 文本的字符区间，原文照录，条目只存区间和哈希 |
| B 实体包 | 一个实体及其全部来源的刻面 | 蛋白 `uniprot`（登录号）；化合物 `pubchem_cid`，无 CID 时 `inchikey`；基因 `ensembl_gene`；结构 `pdb`（PDB 条目）；RNA 序列 `rnacentral`（URS 号）、`silva`（`SSU:` 或 `LSU:` 加 SILVA 登录号） | 规则渲染 |

关系聚合（相互作用、反应、配体结合、基因表达比较等）不单独成条目，作为刻面并入它所属实体的包（有时称 C 类）。关系的两端都是实体时，每一端的包各自带一个刻面，不复制对端正文。锚点只取 L1/L2 已有的标识符，没有锚点的记录不建 B 条目，在覆盖账里写 `no_anchor`。

## 标识

- `item_id`：A 类 `A:<数据集>:<L1 record_id>#<块号>`，块号从 0 起；B 类 `B:<锚点命名空间>:<锚点值>`。
- `logical_id` 等于 `item_id`，两者是同一个值：选择表、撤回事件和标签按它索引，它不随渲染配方版本或正文变化。
- `content_sha256` 是渲染正文 UTF-8 字节的 SHA-256；改配方版本或任一刻面内容，它变而 `logical_id` 不变，沿用内容库的“身份”约定。
- 锚点命名空间固定：`pmid`、`doi`、`l1`、`uniprot`、`pubchem_cid`、`inchikey`、`ensembl_gene`、`pdb`、`rnacentral`、`silva`。SILVA 的小亚基和大亚基文件中有相同登录号，所以 `silva` 的锚点值带亚基前缀：`B:silva:SSU:<登录号>`、`B:silva:LSU:<登录号>`。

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
| `n_tokens_text` | int | L4 配比 | L4 绑定的分词器计数后写入选择表；条目表中此列恒为空（构建时不估计），可以不含此列 | 选择表中为空 |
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
| `license_verdict`, `license_mode` | string | 许可检查、准入 | 渲染刻面中最严许可的用途类别（`ALLOW`/`HOLD`/`REJECT`）；`license_mode` 记录判定所依据的登记表与模式 | 不允许缺失 |
| `l1_unit_id`, `l1_unit_row` | string, int | 重放、覆盖账 | 条目自己的锚点记录所在的 L1 单元与单元内行号 | B 类不允许缺失；A 类为空 |
| `n_facets` | int | 检查器 | 保留（渲染）的刻面数，含基础刻面 | 不允许缺失 |
| `withheld_protected` | int | 隔离检查 | 因受保护而不渲染的刻面数；隔离补丁段里是实际数，主条目表可以不含此列或全为 0 | 补丁段以外视为 0 |

**锚点记录的定位列。** 来自 v2 单元（记录在 `records/part-*.parquet`、没有 v3 单元编号）的 B 类条目用 `l1_dataset`、`l1_key`、`l1_ordinal`、`reviewed` 代替 `l1_unit_id`、`l1_unit_row`：`l1_key` 是锚点记录 `record_id` 冒号前的 64 位十六进制键，`l1_ordinal` 是记录在该键下的序号（`record_id` 由键、可选的 `v2` 段和 12 位序号拼成），两者定位同一条记录，作用与 `l1_unit_id`、`l1_unit_row` 相同；`reviewed` 只对蛋白包有意义，其余为假。v3 单元的条目仍写 `l1_unit_id`、`l1_unit_row`。

**包专有列。** 基因包另有 `gtf_row_lo`、`gtf_row_hi`（基因在 GTF 单元中的连续行区间，不在 GTF 的基因为空）、`in_gtf`、`n_tokens`（基因包的分词计数，仅供统计，不参与 L4 配比）；RNA 序列包另有 `seq_len`（序列全长）、`seq_shown`（正文中显示的长度）；结构包的专有列见“结构包模板”。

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
| `cpd-pack` | B | 1 | 化合物包模板 |
| `cpd-pack` | B | 2 | 版本 1 加外部刻面小节（活性、相互作用蛋白、反应、文献、交叉引用）的行格式；定义见 [化合物包配方](../../../maps/T9-item-card/tickets/05-build-compound-pack/recipe-cpd-pack-v2.md) |
| `cpd-pack` | B | 3 | 版本 2 加隔离规则：分子本身是受保护记录的条目（任何划分）不渲染分子自身表示，其余刻面照常渲染 |
| `small-mol` | B | 1 | 小分子数据集包模板（锚点 `inchikey`；来源是只给 SMILES 的分子集和带标签的分子基准表），见“小分子数据集包模板” |
| `zinc-pack` | B | 1 | ZINC20 化合物模板，见“ZINC 化合物包模板” |
| `gene-pack` | B | 1 | 基因包模板（锚点 `ensembl_gene`），见“基因包模板” |
| `gene-pack` | B | 2 | 版本 1 去掉与受保护记录序列哈希精确相同的序列块（`tseq`、`gseq`，状态 `withheld_protected`）；只作为补丁段建造 |
| `rna-pack` | B | 1 | RNA 序列包模板（锚点 `rnacentral`、`silva`），见“RNA 序列包模板” |
| `struct-pack` | B | 1 | 结构包模板（锚点 `pdb`），见“结构包模板” |
| `struct-pack` | B | 2 | 版本 1 去掉 `seq` 与坐标刻面，并去掉受保护文本精确命中的单行（行的 SHA-256 记入 `drop_line_sha256_json`）；只作为补丁段建造 |

参考实现 [render_items.py](../../../maps/T9-item-card/tickets/02-item-spec/render_items.py) 和三个样例（[samples](../../../maps/T9-item-card/tickets/02-item-spec/samples/)）是配方 1 的定义；建造线的渲染器必须对样例逐字节一致。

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

没有对应刻面的小节整节省略。`interaction`、`reaction`、`structure`、`ligand`、`cluster_member` 类型在配方里没有行格式时不渲染。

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

两种都以下面三行收尾：`Length: <全长> nt[ (first 16384 nt shown)]`，然后 `<|rna_seq_start|><序列><|rna_seq_end|>`，最后一个换行。来源记录里没有序列的不建条目（覆盖账 `missing_core`）。证据级别 2。许可：RNAcentral 和 SILVA 在来源登记里没有记录条款时，按条目层自己的登记标为 `PERMITTED_INTERNAL_NONCOMMERCIAL:rnacentral`、`PERMITTED_INTERNAL_NONCOMMERCIAL:silva`，附标记“desk-approved, licence text not verified”；已记录的条款为 NC、SA 或 ND（含 non commercial、non-commercial、noncommercial、share alike、share-alike、no derivatives、no derivs 等写法）时为 HOLD，条目不建正文（覆盖账 `core_withheld`，明细 `license_hold`）。EPDnew 的登记值为 `license_review`，按 HOLD 处理。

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

许可：来源 `wwpdb`，标签 `PERMITTED_INTERNAL_NONCOMMERCIAL:wwpdb`，附标记“desk-approved, licence text not verified”，登记在条目层自己的登记表里；来源已记录的条款为 NC、SA 或 ND 时为 HOLD。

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
- 许可标记 `PERMITTED_INTERNAL_NONCOMMERCIAL:zinc20`，附“desk-approved, licence text not verified”；该来源的 L1 与来源说明里没有记录的许可条款。

## 划分与隔离

- **划分**：`bucket = int(sha256("item-split|<锚点命名空间>:<锚点值>")[:8], 16) mod 10000`；`bucket < 50` 为 `test`，`50 ≤ bucket < 100` 为 `dev`，其余 `train`。同一锚点的所有条目同一划分，A 类的同一文献的所有块同一划分。
- **曝光组**：回到 R6 的粒度：记录 ID 加父对象，不取锚点连通分量。模型改写或生成的新段与原文共享 `exposure_group`。
- **受保护记录**：受保护登记表（DeepSTARR val/test、ProteinGym 等，逐记录 ID）里的记录，其刻面状态为 `withheld_protected`，不渲染进任何条目。被去掉的刻面只从渲染中删除，条目保留其余刻面；只有没有任何刻面可渲染时条目没有正文，不建行，覆盖账写 `core_withheld`。
- **受保护分子**：化合物条目与受保护分子登记表按完整 InChIKey 比较（登记表的规范 SMILES 由 RDKit 转成 InChIKey；仅连通层相同的只计数报告）。命中的条目（不分划分）不渲染分子自身表示（`structure`、`names`、`identifiers`、`properties`，状态 `withheld_protected`），其余刻面照常渲染；没有其余刻面则无正文，覆盖账写 `core_withheld`（明细 `isolation_hold`）。不同软件对同一分子写出的 SMILES 不同，所以下面的行哈希底线不能代替这一比较。
- **受保护评测的参考分布**：评测任务的参考集不是逐条记录、因此不在受保护登记表里的（例如要求“符合 QM9 分布”的生成任务，参考集即 QM9 全表），该数据集的记录本身及其分子（按完整 InChIKey）在所有来源里都不渲染进条目（`protected_record`）。
- **底线检查**：对每条受保护记录用同一配方渲染其片段，取片段每一行（不少于 32 个字符）和整段的 SHA-256，建成集合；train 条目正文的每一行和整段哈希不得在集合里。间接同源泄漏只统计报告，不阻断。
- **许可**：每个刻面的许可从许可登记表按数据集取，登记表给出 `license_id`、用途类别（`ALLOW`/`HOLD`/`REJECT`）和严格度序号。非 `ALLOW` 的刻面去掉，状态 `withheld_license`，条目保留，不整条丢弃。条目的 `license_id` 取渲染刻面里严格度序号最大者。内部非商业研究之外的用途不在本设计内。

## 模型改写与生成

规则渲染做不到时才用模型，只用火山方舟接口，调用写成脚本；不用 Claude Code 或其子代理对条目逐条打标或改写。产物以 `generated` 或 `rewritten` 来历建新段，与原文共享 `exposure_group`；许可为 HOLD 或 REJECT 的数据不送出。

## 覆盖账

每条 L1 记录有且只有一个去向：被至少一个条目的刻面引用，或带下列排除原因之一。覆盖账按 L1 单元内的行区间游程编码保存（`l1_dataset`、`unit_id`、`row_lo`、`row_hi`、`disposition`、`item_count` 或 `reason`），分母是 L1 目录的记录总数。

| 原因 | 含义 |
|---|---|
| `no_anchor` | 记录没有 L1/L2 已有的锚点标识符 |
| `empty_text`, `lt_64_chars` | 文本为空或不足 64 个字符 |
| `core_withheld` | 条目的全部刻面都被受保护或许可规则去掉，没有可渲染的正文；受保护的情形在明细列写 `isolation_hold` |
| `protected_record` | 记录本身是受保护记录，或属于受保护评测任务的参考分布（明细写出任务，例如 `reference_distribution_of_protected_qm9_tasks`） |
| `facet_truncated` | 记录的刻面在枢纽截断中未保留 |
| `cluster_member_unlisted` | 聚类成员无法列入代表条目（缺逐成员清单） |
| `alias_of_canonical` | L1 去重别名（同一锚点的重复行），计入其规范记录；与已有条目同完整 InChIKey 的小分子记录（明细 `alias_pubchem_item`、`alias_zinc_item`）；逐行相同的第二份 L1 拷贝（明细 `identical_copy_of_…`） |
| `missing_core` | 锚点存在，但必需的核心刻面（如 InChIKey）缺失 |
| `out_of_recipe` | 数据集没有配方；关系记录（蛋白-配体亲和、成对亲和、突变稳定性）的目标是实体包的刻面，目标包没有对应刻面类型与行格式时也写此原因，明细写出关系类型 |

被引用的比例（引用记录数 ÷ 记录总数）和各原因的记录数照实报告，不设被引用的最低百分比。

## 存储布局与检查

构建输出在新目录 `/nas/nas3/users/wzc/datasets/training-items-v1/<build_id>/`：`items/<类型>/<配方>-v<N>/part-*.parquet`（zstd，按 `item_id` 升序）、`facets/`、`coverage/`、`manifest.json`、`checks.json`。`manifest.json` 登记输入的 L1/L2 版本、配方代码哈希、种子、各文件的行数与哈希。写入先临时路径后改名，`manifest.json` 最后写。

覆盖账按 `coverage/<版本>.parquet` 存行区间游程，补丁（例如隔离保留）在 `patch/<名称>/` 下带自己的条目表、刻面表和结果表，并出一份覆盖账的新版本，最终条目集合 = 主条目表去掉补丁结果表中无正文的条目，并以补丁条目表中的重渲染条目替换同 `item_id` 的行。

### 紧凑条目表与目录布局的变体

条目的身份可由锚点推出时，条目表可以不存 `item_id`、`logical_id`、`exposure_group`、`parent_ids`，由 `anchor_ns`、`anchor_value` 按本页规则派生（`item_id` = `logical_id` = `B:<命名空间>:<锚点值>`，`exposure_group` = `ent:<命名空间>:<锚点值>`，`parent_ids` = `["<命名空间>:<锚点值>"]`）；`content_sha256` 存为 32 字节二进制（`fixed_size_binary(32)`，等价于十六进制字符串的原始字节）。`zinc-pack` 使用这一变体，并按 L1 单元（tranche）分文件：`items/t<tid>/p<k>.parquet`（每文件至多 100 万条，`tid` 为 tranche 在按路径排序的单元表里的序号），`coverage/t<tid>.parquet`、`crossref/t<tid>.parquet`、`patch/isolation_hold/t<tid>.parquet` 同样按 `tid`；不存 `facets/`。大于 NAS3 余量的构建放在 NAS6 的 `training-items-v1/` 下，路径写入构建的 `manifest.json`。

文本类（A）的 pmc-oa 条目沿用 `A-doc`，条目表另有 `pmcid`、`article_version`、`member` 三列；A 类许可来自来源记录的 `license_code`，续接片段（没有文章头）取同一来源成员其他条目的许可，逐条结果保存在构建的 `patch/license_label` 表，记录的条款含 NC、SA、ND 者进入 `patch/license_hold`；条款未记录或不是 NC/SA/ND 的（含 `TDM`）保持来源标记，不扣除。

构建必须通过：

| 检查 | 内容 |
|---|---|
| 重放 | 抽样条目按配方重放两次，字节相同且哈希等于 `content_sha256` |
| 同种子 | 同种子两次构建，条目表与刻面表哈希一致 |
| 覆盖 | 覆盖账分母等于 L1 记录总数，每条记录有去向或原因，差额为 0 |
| 隔离 | 受保护记录底线检查 0 命中；train 条目不含 `withheld_protected` 的内容 |
| 许可 | 渲染刻面全部为 `ALLOW`；条目 `license_id` 等于其最严者 |
| 规模 | 条目数、token、字节对 L1 的比来自计数和计时，写明分母和速率 |
| 截断 | `facets_kept_by_kind` 不超过上限，截断可由规则复算 |
