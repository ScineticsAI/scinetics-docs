#!/usr/bin/env python3
"""T9-10: second, small round of spec-page edits (applied after the Phase B review of the first render). Anchored replacements on the CURRENT page; the unified diff is appended to
scratch/desk/T9-10-spec-page-changes.diff.  usage: apply_spec2.py [--dry]"""
import difflib, os, sys
PAGE = "/nas/nas8/users/wzc/docs/data/v1/03-tasks-samples/training-item.md"
DIFF = "/nas/nas8/users/wzc/docs/scratch/desk/T9-10-spec-page-changes.diff"
old = open(PAGE, encoding="utf-8").read()
edits = [
    ("| 一个（Pfam 编号、起止位置） | 16 | 3 | `pfam` |", "| 一个（Pfam 编号、起止位置；位置取 `seq_start`、`seq_end`，不取比对区间 `ali_start`、`ali_end`） | 16 | 3 | `pfam` |"),
    ("| 一个（数据库、伙伴）；同一伙伴的多行聚合 | 32 | 2 | `intact`、`biogrid` |", "| 一个（数据库、伙伴）；同一伙伴的多行聚合，记录数按不同的来源记录计（自相互作用的一条记录两端都并入，只计一次） | 32 | 2 | `intact`、`biogrid` |"),
]
new = old
for a, b in edits:
    assert new.count(a) == 1, ("anchor count", new.count(a), a[:50])
    new = new.replace(a, b)
diff = "".join(difflib.unified_diff(old.splitlines(True), new.splitlines(True), "training-item.md (before round 2)", "training-item.md (after round 2)", n=1))
if "--dry" in sys.argv:
    print(diff); sys.exit(0)
open(DIFF, "a", encoding="utf-8").write("\n# round 2 (same task, applied after the first render was reviewed)\n" + diff)
tmp = PAGE + ".tmp-t910b"
open(tmp, "w", encoding="utf-8").write(new); os.replace(tmp, PAGE)
print("applied round 2")
