#!/usr/bin/env python3
"""Mechanical candidates for the commit review (rules B1, B3, B4, B5, B7 in
development/internal/commit-review.md). Read-only; prints a report, always exits 0.
usage: commit-mech-check.py <commit>"""
import os, re, subprocess, sys

C = sys.argv[1]
def git(*a, check=True):
    r = subprocess.run(["git", *a], capture_output=True)
    return r.stdout.decode("utf-8", "replace") if (r.returncode == 0 or not check) else ""

BAD_EXT = (".whl", ".tar", ".tar.gz", ".tgz", ".zip", ".pt", ".pth", ".safetensors", ".bin", ".ckpt", ".so", ".parquet", ".npy", ".npz")
SECRET = re.compile(r"(AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY|(?i:(token|secret|passwd|password|api[_-]?key))\s*[:=]\s*['\"]?[A-Za-z0-9_\-./+]{16,})")
DATEVER = re.compile(r"(20\d\d-\d\d-\d\d|\bv\d+(\.\d+)*\b|状态[:：]|进度)")
LINK = re.compile(r"\]\(([^)\s]+)\)")

rows = [l.split("\t") for l in git("diff-tree", "--root", "-r", "--no-commit-id", "--name-status", "-M", C).splitlines() if l]
out = {"B1": [], "B3": [], "B4": [], "B5": [], "B7": []}

TOP = git("rev-parse", "--show-toplevel").strip()
def exists(path):
    # in the commit tree, or on disk (ignored areas such as scratch/ are never in the tree)
    if subprocess.run(["git", "cat-file", "-e", f"{C}:{path}"], capture_output=True).returncode == 0:
        return True
    return os.path.exists(os.path.join(TOP, path))

numstat = {}
for l in git("diff-tree", "--root", "-r", "--no-commit-id", "--numstat", "-M", C).splitlines():
    p = l.split("\t")
    if len(p) == 3:
        numstat[p[2]] = p[:2]

MAXF = 400
big = len(rows) > MAXF
if big:
    print(f"## 注意：提交改动 {len(rows)} 个文件，超过 {MAXF}，只做路径和大小级检查，不做逐行检查。建议拆成小提交。")
perfile = {}
if not big:
    cur_f = None
    for line in git("show", "--format=", "-U0", "-M", C).splitlines():
        if line.startswith("+++ b/"):
            cur_f = line[6:]; perfile.setdefault(cur_f, [])
        elif cur_f is not None:
            perfile[cur_f].append(line)

for r in rows:
    st, path = r[0][0], r[-1]
    if st == "D":
        if path.startswith("archive/") or path.startswith("data_lake/registry/") or path.endswith("decisions.md"):
            out["B4"].append(f"{path}: 删除")
        continue
    low = path.lower()
    if low.endswith(BAD_EXT):
        out["B1"].append(f"{path}: 禁止入库的文件类型")
    else:
        size = git("cat-file", "-s", f"{C}:{path}", check=False).strip()
        if size.isdigit() and int(size) > 1_000_000 and not low.endswith((".md", ".csv", ".json", ".txt", ".yaml", ".yml", ".py", ".sh")):
            out["B1"].append(f"{path}: {int(size)/1e6:.1f} MB 非文本文件")
    if st in "MR" and path.startswith("archive/") and st != "R":
        out["B4"].append(f"{path}: 修改既有归档文件")
    if st in "MR" and (path.startswith("data_lake/registry/") or path.endswith("decisions.md")):
        add, dele = numstat.get(path, ["?", "?"])
        if dele not in ("0", "?"):
            out["B4"].append(f"{path}: 删除或改写 {dele} 行（新增 {add} 行）")
    if st in "M" and path.endswith(".csv") and not path.startswith(("archive/", "data_lake/registry/")):
        add, dele = numstat.get(path, ["?", "?"])
        if dele not in ("0", "?"):
            out["B4"].append(f"{path}: CSV 删除或改写 {dele} 行（新增 {add} 行），需确认是否冻结盘点记录")
    if path.endswith("/map.md") and path.startswith("maps/"):
        n = len(git("show", f"{C}:{path}", check=False))
        if n > 12000:
            out["B3"].append(f"{path}: {n} 个字符")
    if path.endswith(".md"):
        cur = None
        for line in perfile.get(path, []):
            m = re.match(r"@@ -\S+ \+(\d+)", line)
            if m:
                cur = int(m.group(1)); continue
            if line.startswith("+") and not line.startswith("+++") and cur is not None:
                txt = line[1:]
                for t in LINK.findall(txt):
                    if re.match(r"^(https?:|mailto:|#|/)", t):
                        continue
                    tgt = os.path.normpath(os.path.join(os.path.dirname(path), t.split("#")[0]))
                    if t.split("#")[0] and not exists(tgt) and not os.path.isabs(t):
                        out["B5"].append(f"{path}:{cur}: 链接目标不存在 {t}")
                if "/design/" in path and DATEVER.search(txt):
                    out["B7"].append(f"{path}:{cur}: {txt.strip()[:100]}")
                cur += 1
    for line in perfile.get(path, []):
        if (not low.endswith((".csv", ".tsv", ".json", ".jsonl"))) and line.startswith("+") and not line.startswith("+++") and SECRET.search(line):
            out["B1"].append(f"{path}: 疑似凭据 → {line[1:60]}…")
            break

names = {"B1": "禁止入库/凭据", "B3": "map.md 超 12000 字符", "B4": "冻结记录被删改", "B5": "断链", "B7": "设计页日期/版本/状态"}
print(f"## 机械检查候选（{C[:10]}；需审查者打开确认，不等于结论）")
any_ = False
for k in ("B1", "B3", "B4", "B5", "B7"):
    if out[k]:
        any_ = True
        print(f"- {k} {names[k]}：")
        for x in out[k][:20]:
            print(f"  - {x}")
        if len(out[k]) > 20:
            print(f"  - …另有 {len(out[k]) - 20} 条")
chk = "\n".join(l for l in git("show", "--check", "--format=", C, check=False).splitlines() if l.startswith(("tools/", "scripts/", "development/", "CONTRIBUTING", "AGENTS", "data_lake/design")) or l.startswith("+") is False and ".md:" in l and not l.startswith("archive/")).strip()
if chk:
    any_ = True
    print("- git show --check（空白问题）：")
    for x in chk.splitlines()[:10]:
        print(f"  - {x}")
if not any_:
    print("- 机械检查没有候选。")
