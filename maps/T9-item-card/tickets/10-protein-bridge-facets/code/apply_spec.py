#!/usr/bin/env python3
"""T9-10: apply the prot-pack recipe-3 additions to the spec page with anchored replacements (each anchor must occur exactly once) and save the unified diff
to scratch/desk/T9-10-spec-page-changes.diff.  Reads the CURRENT page (other workers edit it too), writes it back atomically.  usage: apply_spec.py [--dry]"""
import difflib, os, sys
PAGE = "/nas/nas8/users/wzc/docs/data/v1/03-tasks-samples/training-item.md"
DIFF = "/nas/nas8/users/wzc/docs/scratch/desk/T9-10-spec-page-changes.diff"
old = open(PAGE, encoding="utf-8").read()
if "### 蛋白包外部来源小节" in old:
    print("already applied"); sys.exit(0)

SECTION = r'''### 蛋白包外部来源小节（`prot-pack` 版本 3）

版本 3 的正文是版本 1 的正文（序列与受保护序列登记精确相同的条目是版本 2 的正文）加上若干外部来源小节，小节追加在 `Cross-references:` 行之后；基础刻面及其截断、基础正文逐字节不变。只有至少一个外部刻面被保留的条目才有版本 3 的行，行在补丁段 `items/B/prot-pack-v3/`；最终集合是版本 1 与版本 2 的条目表去掉这些 `item_id`，再加上版本 3 的行。基础正文的哈希记在版本 3 行的 `base_content_sha256`，必须等于被替换行的 `content_sha256`。

**标识符匹配。** 外部记录里的标识符按下面的顺序对到锚点（UniProt 登录号），只有前两种并入：

1. 等于某个已建条目的主登录号（匹配方式 `PRIMARY`）；
2. 否则等于且仅等于一个条目的次要登录号（`DECLARED_SECONDARY`），并入该条目；
3. 次要登录号属于多个条目，或同一方的几个标识符指向多个锚点：歧义，保留为候选，不并入；
4. 带异构体或链后缀（`-2`、`-PRO_0000…`）：不并入；
5. 格式正确但没有对应条目、或不是 UniProt 登录号：不并入。

IntAct 取每一方 `uniprotkb:` 开头的第一个主标识符；BioGRID 取每一方 `Alt IDs` 里 `uniprot/swiss-prot:`、`uniprot/trembl:` 开头的全部标识符（只能指向一个锚点）；BioLiP3 取 `uniprot_id` 列（逗号分隔，只能指向一个锚点）；Reactome 取 SBML 注释里 `https://identifiers.org/uniprot:` 的标识符；GOA、InterPro、Pfam 取各自的登录号列。相互作用的两端都是锚点时，每一端的条目各得一行，对端写成伙伴。

**刻面类型。** 追加的小节按下表顺序渲染；上限是配方参数；每类内按 `(evidence_level 升序, sha256("<build_seed>|<item_id>|<facet_kind>|<facet_key>") 升序)` 取前“上限”个，再按全部外部小节共用 16,384 个字符的预算逐类加入（一行的长度加换行），放不下的记为被截断。

| 类型 | 来源（L1） | 一行对应 | 上限 | 证据级别 | 许可编号 |
|---|---|---|---:|---|---|
| `go_goa` | GOA 的 GAF 行（`source-545bc49813eb` 的 `.gaf`），术语名取自同数据集的 `go.obo` | 一个 GO 编号（同一编号的多行取证据最好的一行，其次按证据码、限定词） | 64 | 实验证据码（EXP、IDA、IPI、IMP、IGI、IEP、HTP、HDA、HMP、HGI、HEP）为 2，其余为 3 | `goa`、`go-ontology` |
| `domain_match` | InterPro 的 `protein2ipr` 行（`source-1b5a15586ce7`） | 一个（InterPro 编号、特征库登录号、起止位置） | 32 | 3 | `interpro` |
| `pfam_region` | Pfam 的 `Pfam-A.regions`（`source-0975d15c28a0`），家族名取自 `Pfam-A.clans` | 一个（Pfam 编号、起止位置） | 16 | 3 | `pfam` |
| `interaction` | IntAct 的 `intact.txt`（`source-1fd0ec1af2eb`）和 BioGRID（`source-10e11a844d41`） | 一个（数据库、伙伴）；同一伙伴的多行聚合 | 32 | 2 | `intact`、`biogrid` |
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

没有对应刻面的小节整节省略；行里没有的项省略。`go_goa` 一行与基础 `go` 小节的行格式相同，另加限定词；GO 编号已在条目自己记录的 GO 交叉引用候选里（截断之前）的不重复渲染，状态 `duplicate_of_base_facet`；带 `NOT` 限定词的注释、GO 本体里已废弃或不存在的编号不渲染。`interaction` 的伙伴写 `UniProt <登录号>`（伙伴一方同样并入时写其锚点登录号，自相互作用写 `this protein (self-interaction)`），其余写来源里的原始标识符；方法、类型取括号里的名称，按出现次数再按字母序取前 3 个、前 2 个，PMID 取最小的 3 个，分数取该伙伴各行里的最大值。IntAct 的负相互作用文件（`intact_negative`、`intact-micluster_negative`）不渲染。`ligand` 的残基列表最多写前 30 个，其后写 ` ...`。

**隔离。** 追加的文本不含序列。每个条目的追加文本做文本 13-gram 精确筛查（`HIT_EXACT`），命中时逐行去掉使命中消失的行（该行状态 `withheld_protected`）；`ligand` 行的 PDB 条目是受保护 PDB 编号时（登记表 `pdb_ids`）整行不渲染；追加文本里不少于 32 个字符的行再与受保护序列行登记做哈希前缀比较。所有划分一并处理。版本 3 行的 `withheld_protected` 计基础的（序列被去掉记 1）加外部被去掉的行数。

**许可。** 每个外部来源在条目层登记表里一行，编号 `PERMITTED_INTERNAL_NONCOMMERCIAL:<来源>`，附标记“desk-approved, licence text not verified”，严格度序号 2（基础 UniProt 刻面为 1）；来源已记录的条款为 NC、SA 或 ND 时为 HOLD，该来源的刻面不渲染（`withheld_license`）。版本 3 行的 `license_id` 取外部刻面编号中字典序最小者，`license_ids` 含全部编号与基础的 `cc-by-4.0`。登记表的记录依据与 T1-19 登记行的引用写在登记文件里，不改 T1-19 登记。

**表。** 版本 3 的条目表在版本 1 的列之外另有：`seq_withheld`（基础是否为版本 2）、`base_recipe_version`、`base_content_sha256`、`base_n_bytes`、`ext_n_bytes`、`ext_total_by_kind`（截断前各外部类型的刻面数）、`ext_kept_by_kind`、`ext_dropped_by_reason`、`ext_raw_rows_by_kind`（并入的来源记录行数）、`ext_withheld_protected`、`n_tokens_base`、`base_matches_released`（基础正文哈希是否等于被替换行的 `content_sha256`）；`facets_total_by_kind` 与 `facets_kept_by_kind` 同时含基础与外部类型。刻面表只含外部刻面：Swiss-Prot 的全部条目和其余条目的 1/200 哈希抽样；被截断、重复、受保护、许可去掉的刻面在这些条目里写状态行（`facet_idx` 为 -1）；`src_refs` 列出该刻面用到的全部来源记录，写成 `<src_id>:<ordinal>`，`src_id` 是来源单元表 `src_units.parquet` 的行号，`ordinal` 是记录在单元内的序号，`n_src_rows` 是其个数。

**覆盖账。** 外部来源的每条 L1 记录有且只有一个去向：被保留的刻面引用，或下表的排除原因（`facet_truncated`、`duplicate_of_base_facet`、`isolation_hold`、`merged_into_other_row`，以及匹配规则的几种不并入原因）。没有配方的单元（GPI、GPA、本体 OWL、InterPro 条目定义、Pfam 的 HMM 与种子比对文件、IntAct 聚类文件与负相互作用文件、Reactome 的 BioPAX 与图数据库片段、BioLiP3 的结构文件）整单元写 `out_of_recipe`，明细写出原因；术语名称表（`go.obo`、`Pfam-A.clans`）的记录在其编号被至少一个候选刻面使用时算被引用。

'''

edits = [
    ("| `prot-pack` | B | 1 | 蛋白包模板 |\n",
     "| `prot-pack` | B | 1 | 蛋白包模板 |\n"
     "| `prot-pack` | B | 2 | 版本 1 的 `seq` 刻面可选：序列与受保护序列登记精确相同的条目（任何划分）不渲染序列块与 `Sequence (` 行，其余小节照常；只作为补丁段 `items/B/prot-pack-v2-nosec/` 建造 |\n"
     "| `prot-pack` | B | 3 | 版本 1（序列被去掉的条目用版本 2）加外部来源小节（GOA、InterPro、Pfam、IntAct、BioGRID、Reactome、BioLiP3），见“蛋白包外部来源小节”；只作为补丁段 `items/B/prot-pack-v3/` 建造 |\n"),
    ("没有对应刻面的小节整节省略。`interaction`、`reaction`、`structure`、`ligand`、`cluster_member` 类型在配方里没有行格式时不渲染。\n",
     "没有对应刻面的小节整节省略。`reaction`、`structure`、`cluster_member` 类型以及版本 1 与 2 里的 `interaction`、`ligand` 类型在配方里没有行格式时不渲染；版本 3 为 `interaction`、`ligand` 定义了行格式，并增加 `go_goa`、`domain_match`、`pfam_region`、`pathway` 四个类型（见下节）。\n\n" + SECTION.rstrip("\n") + "\n"),
    ("| `facet_truncated` | 记录的刻面在枢纽截断中未保留 |\n",
     "| `facet_truncated` | 记录的刻面在枢纽截断中未保留 |\n"
     "| `not_a_data_row` | 注释行、表头行等不含数据的记录 |\n"
     "| `no_uniprot_identifier` | 记录里没有 UniProt 登录号格式的标识符（桥来源记录） |\n"
     "| `isoform_identifier_hold` | 标识符带异构体或链后缀，不并入 |\n"
     "| `accession_not_in_built_items` | 格式正确的登录号，没有对应的已建条目（不是任何条目的主登录号，也不是唯一的次要登录号） |\n"
     "| `ambiguous_secondary_accession_candidate` | 次要登录号属于多个条目，或同一方的标识符指向多个锚点；保留为候选，不并入 |\n"
     "| `negated_annotation` | 带 `NOT` 限定词的 GO 注释，不渲染 |\n"
     "| `unknown_or_obsolete_term` | GO 编号不在 GO 本体或已废弃；Pfam 家族编号不在 Pfam 名称表 |\n"
     "| `duplicate_of_base_facet` | 外部来源的 GO 编号已在条目自己记录的 GO 交叉引用里 |\n"
     "| `merged_into_other_row` | 同一刻面的其他来源记录已并入一行，本行是被取代的重复行 |\n"),
]
new = old
for a, b in edits:
    assert new.count(a) == 1, ("anchor count", new.count(a), a[:60])
    new = new.replace(a, b)
diff = "".join(difflib.unified_diff(old.splitlines(True), new.splitlines(True), "training-item.md (before)", "training-item.md (after)", n=2))
if "--dry" in sys.argv:
    print(diff[:3000]); sys.exit(0)
os.makedirs(os.path.dirname(DIFF), exist_ok=True)
open(DIFF, "w", encoding="utf-8").write(diff)
tmp = PAGE + ".tmp-t910"
open(tmp, "w", encoding="utf-8").write(new); os.replace(tmp, PAGE)
print("applied; diff lines", diff.count("\n"))
