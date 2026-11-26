#!/usr/bin/env python3
"""T9-10 round 3: facet_key per kind, line order, partner text, BioGRID/BioLiP3 merge wording. Anchored edits on the CURRENT page (licence paragraph untouched);
unified diff appended to scratch/desk/T9-10-spec-page-changes.diff. usage: apply_spec3.py [--dry]"""
import difflib, os, sys
PAGE = "/nas/nas8/users/wzc/docs/data/v1/03-tasks-samples/training-item.md"
DIFF = "/nas/nas8/users/wzc/docs/scratch/desk/T9-10-spec-page-changes.diff"
old = open(PAGE, encoding="utf-8").read()
NEW_PARA = '''**刻面主键与行序。** 外部刻面的 `facet_key` 按类型定义（截断排序的哈希取它）：`go_goa` 为 `GO:<7 位编号>`；`domain_match` 为 `IPR<6 位编号>|<特征库登录号>|<起>-<止>`（来源没有位置时写 -1）；`pfam_region` 为 `PF<5 位编号>|<起>-<止>`；`interaction` 为 `<0 或 1>|<伙伴文本>`（0 是 IntAct，1 是 BioGRID；伙伴文本是行首的伙伴写法，例如 `UniProt P49418`，不含基因符号，自相互作用时仍是该蛋白自己的 `UniProt <登录号>`）；`pathway` 为 Reactome 通路稳定编号；`ligand` 为 `<大写 PDB 条目>|<链>|<配体>|<序号>|<位点代码>`。`render_key` 等于 `facet_key`。每个小节内的行按 `facet_key` 的字符串（按字符码点）升序排列，小节按上表顺序；同一输入、同一种子，行序与哪些行被保留都由此确定。

**隔离。** 追加的文本不含序列。'''
edits = [
    ("BioGRID 取每一方 `Alt IDs` 里 `uniprot/swiss-prot:`、`uniprot/trembl:` 开头的全部标识符（只能指向一个锚点）；BioLiP3 取 `uniprot_id` 列（逗号分隔，只能指向一个锚点）；",
     "BioGRID 取每一方 `Alt IDs` 里 `uniprot/swiss-prot:`、`uniprot/trembl:` 开头的全部标识符，其中能对到锚点的标识符必须都指向同一个锚点才并入（对不上的标识符忽略，指向多个锚点则歧义）；BioLiP3 取 `uniprot_id` 列（逗号分隔），能对到锚点的标识符同样必须指向同一个锚点；"),
    ("其余写来源里的原始标识符；方法、类型取括号里的名称",
     "其余按来源写：IntAct 的 `uniprotkb:` 标识符写 `UniProt <原登录号>`，其他写主标识符原文；BioGRID 的主标识符是 `entrez gene/locuslink:<编号>` 时写 `NCBI Gene <编号>`，否则写原文；方法、类型取括号里的名称"),
    ("**隔离。** 追加的文本不含序列。", NEW_PARA),
]
new = old
for a, b in edits:
    assert new.count(a) == 1, ("anchor count", new.count(a), a[:40])
    new = new.replace(a, b)
diff = "".join(difflib.unified_diff(old.splitlines(True), new.splitlines(True), "training-item.md (before round 3)", "training-item.md (after round 3)", n=1))
if "--dry" in sys.argv:
    print(diff); sys.exit(0)
open(DIFF, "a", encoding="utf-8").write("\n# round 3 (facet_key per kind, line order, partner text, BioGRID/BioLiP3 merge wording)\n" + diff)
tmp = PAGE + ".tmp-t910c"; open(tmp, "w", encoding="utf-8").write(new); os.replace(tmp, PAGE); print("applied round 3")
