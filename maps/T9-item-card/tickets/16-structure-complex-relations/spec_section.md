### 追加小节补丁段（类 C 刻面）

类 C 刻面不改包的条目表和基础配方，而是写成补丁段：每个获得刻面的条目一行，行内的 `append_text` 接在该条目已发布正文之后。补丁段行的列：`item_id`、`anchor_ns`、`anchor_value`、`kind`、`base_sha256`（被扩展正文在包的条目表里的 `content_sha256`，直接读取，不重算）、`base_recipe`、`base_recipe_version`、`append_text`、`append_sha256`（`append_text` UTF-8 字节的 SHA-256）、`n_bytes`、`split`（沿用条目）、`evidence_level`、`license_id`、`src_dataset`、`src_record_id`、`n_atoms`、`n_heavy`、`n_kept`、`truncated`、`build_id`、`seed`；`qc_b3lyp` 另有 `match_level`（`full`：来源记录的 InChIKey 与条目的键三段全同；`connectivity-only`：只有连接段相同，立体或同位素段不同）。补丁段的 `license_id` 是构建者标签，许可以补丁段目录里的重标表为准。

最终正文 = 基础正文 + 各补丁段的 `append_text`，按类型顺序 `afdb_train`、`ppi_interface`、`plinder_system`、`conformer3d`、`qc_b3lyp` 依次接上；一个条目在同一类型里至多一行。追加小节由完整的行组成，每行以 `\n` 结尾，不计入包的 24,576 字符预算，也不受包内刻面上限约束。同一输入、同一配方、同一种子，输出字节相同；种子不进入任何渲染规则和子集规则，只写进表里作构建标识。

| 类型 | 目标包与锚点 | 来源 | 行格式 | 上限 | 证据级别 |
|---|---|---|---|---|---:|
| `conformer3d` | `cpd-pack`（`pubchem_cid`）；ZINC 3D 经 ZINC 编号 → 2D 副本的 InChIKey → 化合物包条目（该键的最小 CID）否则 `zinc-pack` 条目 | `pubchem-3d`、`zinc20-3d` | 首行 `3D conformer (<PubChem|ZINC20>; computed, not measured):`，第二行 `Atoms: <n> (<h> heavy); bonds: <b>` 加（PubChem）`; MMFF94 energy: <值>; shape volume: <值>; effective rotors: <值>; conformer ID: <值>`（来源记录里有才写，值取原字符串），第三行 `Heavy-atom coordinates (Angstrom; hydrogens omitted; element x y z):`，随后每个重原子一行 `<元素> <x> <y> <z>` | 64 个重原子 | 3 |
| `qc_b3lyp` | `cpd-pack`（`pubchem_cid`） | `pubchemqc-jcim2017-b3lyp` | `Quantum chemistry (PubChemQC B3LYP/6-31G*, geometry optimised; computed, not measured):`，`Atoms: …; charge …; multiplicity …; basis functions …; optimisation converged: …`，`Total energy: … eV; HOMO: … eV; HOMO-LUMO gap: … eV; total dipole moment: …`（四位小数），随后是重原子坐标行 `<元素> <x> <y> <z>`：坐标取来源 JSON 的浮点数，按 Python `%.3f` 写成 3 位小数（与 `conformer3d` 的整数舍入规则不同），`-0.000` 写 `0.000`，元素符号由原子序数查周期表 | 64 个重原子 | 3 |
| `ppi_interface` | `struct-pack`（`pdb`） | `ppiref`（只取目录树里带变体名的文件，同名重复只留记录号最小的一条；压缩包来源的副本不渲染） | 首行说明，随后每个 PPIRef 文件一行 `- <变体>: chains <A>+<B>: <n1> + <n2> interface residues, <n> atoms`（链名取记录的 `chains`），状态标记文件写 `- <变体>: no protein-protein interface`；不写坐标 | 64 行，按（变体，链对，记录号）排序，超出写 `(<k> more lines omitted)` | 3 |
| `plinder_system` | `struct-pack`（`pdb`） | PLINDER 的 `annotation_table`、`ligand_affinity`、`bindingdb_measurements` | 第一部分每个（体系，配体）一行，列出体系编号、类型、受体类型、蛋白与配体链数、相互作用数、配体 CCD、重原子数、分子量、QED、共价与否、亲和力（有则写，值与终点取自来源）、是否通过 PLINDER 验证；第二部分（有则写，首行前加标题行）每条 BindingDB 测量一行 `- ligand <配体>: <终点> <关系> <原始值> (<值> nM[; pChEMBL <值>])[; DOI <doi>]`，证据级别 1；不写坐标 | 每部分 32 行，按（体系编号，配体编号，记录号）与（配体，终点，记录号）排序；行数之外不设字节上限 | 3（测量部分 1） |
| `afdb_train` | `prot-pack`（`uniprot`；AF 编号的登录号是条目主登录号，或其唯一的声明次要登录号） | `proteina-training-index` | AlphaFold DB 模型编号、是否在 21M 训练集与 Foldseek 聚类索引中、0.5 序列一致性聚类的代表与列出成员数；不写序列 | 3 行 | 4 |

`conformer3d` 的坐标规则：氢（`H`、`D`、`T`）不写；重原子按 L1 原子顺序取前 64 个；L1 整数坐标（4 位小数）用整数运算四舍五入（远离零）到 3 位小数，结果为零时不带负号；重原子超过 64 个时末尾写 `(<k> more heavy atoms omitted)`。键不写，分子图已由 SMILES 表示。子集规则（坐标预算）：一个段只对满足 `int(sha256('conf3d|' + 标识)[:8], 16) mod M = R` 的记录渲染，标识对 `pubchem-3d` 是 CID（M = 4），对 `zinc20-3d` 是 ZINC 编号文本（M = 16）；基础段 R = 0。需要扩大覆盖时另写补丁段，用同一 M 的其他余数 R（余数类互不相交，嵌套成 `mod M/2` 的子集）；同一条目已有 `conformer3d` 行的，后写的段不再给它写第二行，覆盖账记 `duplicate_anchor`。不在本段余数类里的记录在该段覆盖账里记 `not_in_subset`，不进入正文；多个段的覆盖账合并时每条记录取唯一的非 `not_in_subset` 状态。

条带段：`conformer3d` 的非基础余数类各自是一个独立的补丁段（目录名 `conformer3d-<数据集>-band<k>`），有自己的覆盖账、清单条目、重标行和段标签 `band:<数据集>:mod<M>=<R>`；基础段（标签 `base`）不随条带段改动，使用方按段标签即可排除条带段。条带段的正文是由 L1 原子表按上述坐标规则生成的三维坐标文本（计算所得，不是测量），选择只由键的哈希余数决定。各段的条目互不相交，段的并集在覆盖账修订（`ledger_rev2-<数据集>`）里每条记录只有一个状态。同一条目有多条候选记录时取 `record_id` 最小的一条。

`qc_b3lyp` 的挂接规则：来源记录的 CID 必须是化合物包条目，且记录的 InChIKey 与条目的键连接段（前 14 位）相同；连接段不同的记录不渲染（覆盖账状态 `cid_inchikey_conflict`）。覆盖账的键：行级覆盖账以“记录文件的完整路径#文件内行号”（ppiref、PLINDER）或 `record_id`（其余）为键，键不得重复。

隔离：目标条目已被包的隔离补丁扣除（受保护分子、受保护 PDB 编号、受保护序列）的不写刻面；记录自身的完整 InChIKey 命中受保护分子登记的不写；每段追加文本做 screen-v1 的文本 13-gram 精确命中检查、受保护 PDB 编号检查（自身编号除外）和密钥口令模式检查，命中者丢弃该条目的这一刻面并在覆盖账里记状态。许可：标签类见各补丁段目录的重标表。
