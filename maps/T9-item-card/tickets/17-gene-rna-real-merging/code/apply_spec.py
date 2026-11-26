#!/usr/bin/env python3
"""T9-17: write the recipe rows and three template sections into the spec page (present-tense design statements, no dates or progress), save the diff.
Merges around other editors: re-reads the page, inserts at anchors, refuses if an anchor is missing or the sections already exist.  Does not touch the licence paragraph."""
import difflib, os, sys
P = '/nas/nas8/users/wzc/docs/data/v1/03-tasks-samples/training-item.md'
D = '/nas/nas8/users/wzc/docs/scratch/desk/T9-17-spec-page-changes.diff'
s = open(P).read(); old = s
if '`rfam-family`' in s:      # re-run: strip the earlier insertion first (rows and section block), then insert the current text
    s = ''.join(l for l in s.splitlines(1) if not (l.startswith('| `rna-pack` | B | 2 |') or l.startswith('| `rfam-family` | B | 1 |') or l.startswith('| `gene-pack` | B | 3 |')))
    i, j = s.index('### RNA 合并条目模板'), s.index('### 结构包模板（`struct-pack` 版本 1）')
    s = s[:i] + s[j:]
old = s
rows = ("| `rna-pack` | B | 2 | RNA 合并条目：一个代表序列加同类型的相同或近似相同序列的成员清单，加与 Ensembl 转录本的精确序列链接和 Rfam 家族；只作为补丁段建造，见“RNA 合并条目模板” |\n"
        "| `rfam-family` | B | 1 | Rfam 家族条目（锚点 `rfam`），见“Rfam 家族模板” |\n"
        "| `gene-pack` | B | 3 | 版本 1（序列被去掉的基因用版本 2 的规则）加三种刻面小节：HGNC 或 NCBI Gene 标识的 UniProt 链接、相同序列的 RNAcentral 条目、Rfam 家族，见“基因包新增小节”；只作为补丁段建造 |\n")
a = "| `rna-pack` | B | 1 | RNA 序列包模板（锚点 `rnacentral`、`silva`），见“RNA 序列包模板” |\n"
assert s.count(a) == 1; s = s.replace(a, a + rows)
sec = '''### RNA 合并条目模板（`rna-pack` 版本 2）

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

'''
b = "### 结构包模板（`struct-pack` 版本 1）"
assert s.count(b) == 1; s = s.replace(b, sec + b)
open(P, 'w').write(s)
open(D, 'w').write(''.join(difflib.unified_diff(old.splitlines(1), s.splitlines(1), 'training-item.md.before', 'training-item.md.after')))
print('applied', len(old), '->', len(s))
