#!/usr/bin/env python3
"""T9-13 finalize: per-pack retag summaries, manifest licence_use field (backup kept), ticket-folder registry copies. Additive only."""
import json, os, shutil, time
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TK = os.path.dirname(T)
B6 = "/nas/nas6/users/wzc/datasets/training-items-v1"; B3 = "/nas/nas3/users/wzc/datasets/training-items-v1"
CL, RS = "CLEAN_ALLOW", "INTERNAL_RESEARCH_USER_APPROVED"
src = {r["id"]: r for r in json.load(open(f"{T}/licence-retag-sources.json"))}
def S(*ids): return {i: dict(source=src[i]["source"], tag_class=src[i]["tag_class"], license_string=src[i]["license_string"], evidence=src[i]["evidence"], previous_tag=src[i]["previous_tag"]) for i in ids}
rt10 = json.load(open(f"{T}/results/retag_t910.json")); rc = json.load(open(f"{T}/results/retag_cpd.json"))
rA = json.load(open(f"{B6}/a-20261111-r1/checks/license-retag-t913.json"))
pmc = json.load(open(f"{T}/results/retag_pmcoa.json")); sm = json.load(open(f"{T}/results/retag_small.json"))
a_clean = sum(v.get("items_" + CL, 0) for v in rA["per_dataset"].values()); a_res = sum(v.get("items_" + RS, 0) for v in rA["per_dataset"].values())
A_DS = {r["l1_dataset"]: r for r in rA["dataset_table"]}
PACKS = {
 "a-20261111-r1": dict(dir=f"{B6}/a-20261111-r1", ticket="03-build-a-text", sources=S("T01", "T02", "T03", "T04", "T05", "T06", "T07", "T08", "T09", "T10"),
   tags={CL: dict(items=a_clean, chars=sum(v.get("chars_" + CL, 0) for v in rA["per_dataset"].values())), RS: dict(items=a_res, chars=sum(v.get("chars_" + RS, 0) for v in rA["per_dataset"].values()))},
   tables=["license_retag/by_dataset/part.parquet", "license_retag/by_item/{pes2o-v3,biorxiv-abstracts-api-partial,pmc-common-pile}/<unit16>.parquet", "coverage-final-r5/<ds>/<unit16>.parquet (ledger revision)", "checks/license-retag-t913.json"],
   note="Existing patch/license_hold and license_relabel stay on disk untouched; the retag supersedes them for the default view. coverage-final-r5 = coverage-final-r4 with rows excluded as license_hold moved back to item (isolation_hold, empty_text etc. untouched). Tokens: not stored for A items; chars counted. MegaScience hold was licence-only (see answer)."),
 "prot-pack-s20261111": dict(dir=f"{B3}/prot-pack-s20261111", ticket="04-build-protein-pack", sources=S("P01"), tags={CL: dict(items=150006383, bytes=215016725488), RS: dict(items=0)}, tables=[], note="All items CLEAN_ALLOW (UniProt CC BY 4.0); no per-item table needed."),
 "t9-05-cpd-20261111": dict(dir=f"{B3}/t9-05-cpd-20261111", ticket="05-build-compound-pack", sources=S("C01", "C02", "C03", "C04", "C05", "C06", "C07"),
   tags={CL: dict(items=0), RS: dict(items=124664203, bytes=96303394881, tokens_counted=48645957065, note="every item has a PubChem base (C01 INTERNAL_RESEARCH_USER_APPROVED)")},
   extra=dict(items_with_bindingdb_or_stitch_facets=rc["items"], bytes=rc["bytes"], tokens_estimated=int(rc["bytes"] * 0.5051), items_with_bindingdb=rc["bd"], items_with_stitch=rc["st"], items_with_both=rc["both"]),
   tables=["patch/license_retag_t913/u*.parquet (items whose facets add BindingDB SA or STITCH terms; all items carry the PubChem tag)", "relabel/build3/ (previous labels, untouched)"], note="Previous relabel/build3 labels (PERMITTED_INTERNAL_NONCOMMERCIAL:*, ALLOW) stay on disk; the retag supersedes them."),
 "t9-07-gene-rna-20261111": dict(dir=f"{B6}/t9-07-gene-rna-20261111", ticket="07-build-gene-rna-pack", sources=S("G01", "G02", "G03", "G04", "P01"),
   tags={CL: dict(items=86345 + 46813945, tokens_counted_gene=318600000, tokens_estimated_rna=20400000000), RS: dict(items=0)}, tables=["coverage-final-r3/ledger.parquet (EPDnew 29,597 rows: core_withheld:license_hold -> not_built, total unchanged)"], note="EPDnew has no items; its licence string (CC BY 4.0) is recorded, the records are not built."),
 "struct-pack-s20261111": dict(dir=f"{B6}/struct-pack-s20261111", ticket="08-build-wwpdb-structure-pack", sources=S("S01"), tags={CL: dict(items=257681, tokens_counted=3945845288), RS: dict(items=0)}, tables=[], note="wwPDB CC0."),
 "t9-09-zinc20-20261111": dict(dir=f"{B6}/t9-09-zinc20-20261111", ticket="09-build-long-tail", sources=S("L01"), tags={CL: dict(items=0), RS: dict(items=1884016434, tokens_estimated=295600000000, note="66,186-item sample estimate from T9-09")}, tables=[], note="Dataset-level tag: every item is INTERNAL_RESEARCH_USER_APPROVED, licence 'unverified'."),
 "t9-09-pmc-oa-20261111": dict(dir=f"{B6}/t9-09-pmc-oa-20261111", ticket="09-build-long-tail", sources=S("L02"), tags={CL: dict(items=pmc["by_tag"][CL]), RS: dict(items=pmc["by_tag"][RS])}, by_code=pmc["by_code"],
   tables=["patch/license_retag_t913/license_retag.parquet (all 159,195 items)"], note="Ledger coverage has no licence exclusion rows (the earlier hold lived in patch/license_hold and patch/license_label); no ledger revision needed, referenced stays 51,825 article records."),
 "t9-11-small-20261111": dict(dir=f"{B6}/t9-11-small-20261111", ticket="11-small-datasets", sources=S("M01", "M02"), tags={CL: dict(items=0), RS: dict(items=398296, bytes=sm["main|bytes"] + sm["qm9|bytes"])},
   tables=["patch/license_retag_t913/{main,qm9}.parquet"], note="The qm9 reference question (patch/qm9_reference_candidates) is separate and untouched."),
 "t9-10-prot-facets-20261111": dict(dir=f"{B6}/t9-10-prot-facets-20261111", ticket="10-protein-bridge-facets", sources=S("F01", "F02", "F03", "F04", "F05", "F06", "F07", "F08"),
   tags={CL: dict(items=rt10["total_items"] - rt10["items"], bytes=rt10["total_bytes"] - rt10["bytes"]), RS: dict(items=rt10["items"], bytes=rt10["bytes"])},
   extra={k: v for k, v in rt10.items() if k.startswith("items_with_")}, tables=["patch/license_retag_t913/b*.parquet (items with GOA, IntAct or BioLiP3 facets)"],
   note="Counts from items/B/prot-pack-v3 at run time (final layout of T9-10). The base prot-pack item (all CLEAN_ALLOW) exists for every item (base_content_sha256)."),
 "t9-12-cell-agg-20261112": dict(dir=f"{B6}/t9-12-cell-agg-20261112", ticket="12-cell-level-aggregation", sources=S("X01", "X02"), tags={CL: dict(items=71468, note="ae_exp 1,810 + ae_gene 69,658 (Expression Atlas, CC BY 4.0 from the EBI page)"), RS: dict(items=506, note="sra_run 506 (ENA Change-seq, unverified)")},
   tables=["patch/license_retag_t913/items_all.parquet (explicit, all 71,974 items: item_id, source, tag_class, license_string, evidence)"], note="Final build, 71,974 items. items_present_at_run.parquet (506 rows) is an earlier partial table, superseded by items_all.parquet."),
}
SUMMARY = {}
for name, p in PACKS.items():
    d = dict(pack=name, licence_use="internal non-commercial research only", written_utc=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), basis="user decision 2026-11-12 (T9-13 ## Decision): CLEAN_ALLOW only where permissive terms were found; everything else INTERNAL_RESEARCH_USER_APPROVED with the string found or 'unverified'",
             tag_classes=[CL, RS], sources=p["sources"], counts_by_tag=p["tags"], retag_tables=p["tables"], note=p["note"], source_table=f"{T}/licence-retag-sources.csv", ticket_table=f"{T}/licence-table.md",
             previous_registry=f"{TK}/{p['ticket']}/item-license-registry.json (previous content kept; this file supersedes it for tags)")
    if "extra" in p: d["extra_counts"] = p["extra"]
    if "by_code" in p: d["items_by_license_code"] = p["by_code"]
    if name == "a-20261111-r1": d["per_dataset"] = rA["dataset_table"]; d["ledger_r5"] = {k: rA[k] for k in ("catalog", "item_records", "excluded", "difference")}
    SUMMARY[name] = d
    od = f"{p['dir']}/license_retag_t913"; os.makedirs(od, exist_ok=True)
    json.dump(d, open(f"{od}/pack_retag.json", "w"), indent=1, ensure_ascii=False)
    json.dump(d, open(f"{TK}/{p['ticket']}/item-license-registry.t913.json", "w") if p["ticket"] not in () else None, indent=1, ensure_ascii=False) if True else None
    mp = f"{p['dir']}/manifest.json"
    if os.path.exists(mp):
        m = json.load(open(mp))
        if "licence_use" not in m:
            shutil.copyfile(mp, mp + ".pre-t913")
            m["licence_use"] = dict(statement="internal non-commercial research only", tag_classes=[CL, RS], counts_by_tag=p["tags"], retag_table=f"{od}/pack_retag.json", source_table=f"{T}/licence-retag-sources.csv")
            json.dump(m, open(mp + ".t", "w"), indent=1); os.replace(mp + ".t", mp)
    else:
        json.dump(dict(licence_use="internal non-commercial research only", tag_classes=[CL, RS], retag_table=f"{od}/pack_retag.json"), open(f"{od}/manifest-licence-addendum.json", "w"), indent=1)
json.dump(SUMMARY, open(f"{T}/results/retag_summary.json", "w"), indent=1, ensure_ascii=False)
print("ok", len(SUMMARY))
