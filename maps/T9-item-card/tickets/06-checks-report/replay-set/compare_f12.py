#!/usr/bin/env python3
"""compare_f12.py CONTROL_PREFIX RUN_PREFIX  (prefixes of results/<prefix>.csv and .summary.json written by replay_set.py --lines f12)
Per group: n, failed in control, failed in run, digest differences (same record id, different got_sha256), ids only in one run. Control = same ids/seed on another catalog;
for the nas4-supplemental:fastq group the draft catalog has no v3 rows, so the control read goes through the reader's v2 fallback. Exit code 1 if any run failure or digest difference."""
import collections, csv, json, sys
c, r = sys.argv[1:3]; D = "results/"
def load(p): return {x["record_id"]: x for x in csv.DictReader(open(D + p + ".csv")) if x["line"] == "f12"}
A, B = load(c), load(r); by = collections.defaultdict(lambda: collections.Counter())
for k in set(A) | set(B):
    g = (A.get(k) or B.get(k))["dataset"]; by[g]["n"] += k in B
    if k in A and k in B:
        by[g]["ctl_failed"] += A[k]["ok"] != "True"; by[g]["run_failed"] += B[k]["ok"] != "True"; by[g]["digest_differs"] += A[k]["got_sha256"] != B[k]["got_sha256"]
    else: by[g]["only_in_one"] += 1
print("| group | n | failed in control | failed in run | digest differences | ids only in one |\n|---|---:|---:|---:|---:|---:|"); bad = 0
for g, v in sorted(by.items()): print("| %s | %d | %d | %d | %d | %d |" % (g, v["n"], v["ctl_failed"], v["run_failed"], v["digest_differs"], v["only_in_one"])); bad += v["run_failed"] + v["digest_differs"] + v["only_in_one"]
for k, x in B.items():
    if x["ok"] != "True": print("FAIL", x["dataset"], k[:60], x["error"][:160])
sys.exit(1 if bad else 0)
