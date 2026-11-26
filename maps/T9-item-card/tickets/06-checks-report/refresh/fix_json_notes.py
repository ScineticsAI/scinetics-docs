#!/usr/bin/env python3
"""one-off annotation of the refresh result JSONs after review (does not change any measured value):
 (a) l17.json: the two mis-specified cross-checks get 'superseded_by' (also in cross_checks_unequal);
 (b) every builder replay record gets 'really_read' (what the script read, from its source), because 'L1_V3_CATALOG_explicit' only says the env variable was set.
usage: fix_json_notes.py"""
import json, os
D = ["/nas/nas3/users/wzc/datasets/training-items-v1/t9-06-checks-20261111/refresh/", os.path.dirname(os.path.abspath(__file__)) + "/results/"]
READ = {"replay_append": "reader.py with the draft catalog (CATALOG printed by the run)", "replay_gene3": "reader.py with the draft catalog (catalog_used in its result)",
        "e1_replay": "direct read of L1 records/part-*.parquet; env variable set, not used", "check_v4": "direct read of unit dirs and pack tables; env variable set, not used",
        "replay_struct": "direct read of L1 part files (ppi) and the shared PLINDER copy; env variable set, not used", "replay_afdb": "direct read of L1 member files; env variable set, not used",
        "replay17": "direct read of L1 parts by record id; env variable set, not used", "checks17": "pack tables and protected registries only; env variable set, not used", "d1_iso_check": "pack tables and text13 data; env variable set, not used"}
SUP = {"gene-pack v3 rows minus withheld_protected": "section 4 of report-5: items-gf rows minus patch/gene_v3_deductions (1 gene) = 86,345; this check used the wrong flag (withheld_protected counts withheld facets, not dropped genes)",
       "gene-pack v3 bytes": "section 4 of report-5: items-gf bytes minus the bytes of the 1 deducted gene (29,819) = 645,926,041 = fix17.json; this check compared the undeducted table"}
for d in D:
    for ln in ("l14", "l15", "l16", "l16b", "l17"):
        p = d + ln + ".json"
        if not os.path.exists(p): continue
        j = json.load(open(p))
        for r in j["sections"].get("builder_replays", []):
            for k, v in READ.items():
                if r["name"].startswith(k): r["really_read"] = v
        for lst in (j["cross_checks"], j["cross_checks_unequal"]):
            for x in lst:
                if x["name"] in SUP and ln == "l17": x["superseded_by"] = SUP[x["name"]]
        j["annotated_after_review"] = "really_read and superseded_by fields added by refresh/fix_json_notes.py; no measured value changed"
        json.dump(j, open(p, "w"), indent=1, default=str)
print("ok")
