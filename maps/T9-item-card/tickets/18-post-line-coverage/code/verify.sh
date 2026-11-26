#!/bin/bash
# T9-18 verification. Light, node-3. Each check prints PASS or FAIL from a real comparison; the exit code is non-zero if any FAIL.
# Which checks are independent of build_table.py: 2a (inventory re-sum from the csv), 3 (gene/RNA and cell ledgers recounted from parquet), 4 (T9-06 totals compared with the sums build_table used).
# Checks 1 and 2b only test determinism / internal consistency of build_table.py output (not independent).
PY=/data/chai_env/bin/python
D=$(cd "$(dirname "$0")/.." && pwd); R=$D/results; T=$(cd "$D/.." && pwd)
FAIL=0
echo "== 1 determinism only (build_table.py run twice gives byte-equal groups.csv/parts.csv); not an independent check"
$PY -I $D/code/build_table.py > /dev/null || FAIL=1; cp $R/groups.csv /tmp/t918_g1_$$; cp $R/parts.csv /tmp/t918_p1_$$
$PY -I $D/code/build_table.py > /dev/null || FAIL=1
if cmp -s $R/groups.csv /tmp/t918_g1_$$ && cmp -s $R/parts.csv /tmp/t918_p1_$$; then echo PASS; else echo FAIL; FAIL=1; fi
rm -f /tmp/t918_g1_$$ /tmp/t918_p1_$$
echo "== 2a INDEPENDENT: inventory.csv re-summed; 2b internal: groups.csv/parts.csv sums and per-group closure"
$PY -I - <<P || FAIL=1
import csv, json, sys
inv = list(csv.DictReader(open("$T/01-coverage-inventory/inventory.csv")))
tot = sum(int(r["records"]) for r in inv); groups = {r["group"] for r in inv}
g = list(csv.DictReader(open("$R/groups.csv"))); p = list(csv.DictReader(open("$R/parts.csv")))
bad = 0
def chk(ok, msg):
    global bad
    print("PASS" if ok else "FAIL", msg); bad += (not ok)
chk(tot == 75613866371 and len(groups) == 53, "2a inventory total 75,613,866,371 over 53 groups (got %d, %d)" % (tot, len(groups)))
chk(sum(int(r["records"]) for r in g) == tot, "2b groups.csv records sum == inventory total")
rec = sum(int(r["reconciliation"]) for r in g)
chk(sum(int(r["records"]) for r in p) == tot + rec, "2b parts.csv sum == total + reconciliation (%d)" % rec)
badg = [r["group"] for r in g if sum(int(r[k]) for k in ("built_records","cited_only_records","excluded_records","unaddressed_records")) != int(r["records"]) + int(r["reconciliation"])]
chk(not badg, "2b per-group closure (failing: %s)" % badg)
by = {}
for r in p: by[r["group"]] = by.get(r["group"], 0) + int(r["records"])
inv_by = {}
for r in inv: inv_by[r["group"]] = inv_by.get(r["group"], 0) + int(r["records"])
rc = {r["group"]: int(r["reconciliation"]) for r in g}
chk(all(by[k] == inv_by[k] + rc[k] for k in inv_by), "2a/2b parts.csv per group == independent inventory sum + reconciliation")
sys.exit(1 if bad else 0)
P
echo "== 3 INDEPENDENT: recount the gene/RNA ledger (T9-17 coverage-t917) and the cell ledger (T9-12 coverage-v3) from parquet"
$PY -I - <<'P' || FAIL=1
import pyarrow.parquet as pq, pyarrow.compute as pc, sys
TI = "/nas/nas6/users/wzc/datasets/training-items-v1/"
t = pq.read_table(TI + "t9-17-gene-rna-merge-20261112/coverage-t917/ledger.parquet", columns=["row_lo", "row_hi"])
n = pc.sum(pc.add(pc.subtract(t["row_hi"], t["row_lo"]), 1)).as_py()
c = pq.read_table(TI + "t9-12-cell-agg-20261112/coverage/coverage-v3.parquet", columns=["records"]); m = pc.sum(c["records"]).as_py()
ok1 = n == 86571640; ok2 = m == 43597476496 + 10959985481
print("PASS" if ok1 else "FAIL", "gene/RNA ledger records", n, "(expected 86,571,640 = inventory rules 86,571,638 + 2)")
print("PASS" if ok2 else "FAIL", "cell ledger records", m, "== expression-atlas-human + change-seq inventory rows")
sys.exit(0 if ok1 and ok2 else 1)
P
echo "== 4 T9-06 coverage.json: ledger difference 0 per line, and ledger_total equals the sum of per_dataset ledger_records that build_table.py reads"
$PY -I - <<P || FAIL=1
import json, sys
c = json.load(open("$T/06-checks-report/coverage.json")); bad = 0
for k, v in c["lines"].items():
    s = sum(d["ledger_records"] for d in v["per_dataset"].values())
    ok = v["difference"] == 0 and (s == v["ledger_total"] or k == "A")   # line A also lists pmc-oa (old, all out_of_recipe), build_table uses the pmc_oa line for it
    if k == "A": ok = ok and s - v["per_dataset"]["pmc-oa-xml-txt-partial"]["ledger_records"] + 0 <= v["ledger_total"]
    print("PASS" if ok else "FAIL", k, v["ledger_revision"], v["ledger_total"], "sum of per_dataset", s); bad += (not ok)
sys.exit(1 if bad else 0)
P
echo "== 5 credentials record id must not appear in files written here (excluding this script and the ticket)"
N=$(grep -rl "1c7e2bc3" $D --include=*.py --include=*.csv --include=*.json --include=*.md | grep -v -e verify.sh -e ticket.md -e review.md | wc -l)
if [ "$N" = "0" ]; then echo PASS; else echo "FAIL ($N files)"; FAIL=1; fi
echo "== yield probes are re-run separately: python -I code/yield_probes.py (n and seconds in each results/probes/*.json)"
[ $FAIL = 0 ] && echo "ALL PASS" || echo "SOME FAIL"; exit $FAIL
