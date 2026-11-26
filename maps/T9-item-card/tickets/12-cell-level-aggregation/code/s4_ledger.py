#!/usr/bin/env python3
"""T9-12 stage 4: coverage ledger (L1 unit -> cited by items | exclusion reason), difference against the catalog sum, bytes and records covered.
Every catalog row of the scope is one run [0, records). `cited` = the unit appears in the refs of at least one rendered facet (main tables of the three parts).
usage: s4_ledger.py OUT [--tag NAME]"""
import os, sys, json, glob, collections
import pyarrow as pa, pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = sys.argv[1]
TAG = sys.argv[sys.argv.index("--tag") + 1] if "--tag" in sys.argv else "coverage-v2"
U = pq.read_table(HERE + "/../out/units.parquet").to_pylist()
ubk = {u["key"]: u for u in U}
cat_total = sum(r["records"] for r in pq.read_table(HERE + "/../out/scan/rows_0.parquet", columns=["records"]).to_pylist()) + sum(r["records"] for r in pq.read_table(HERE + "/../out/scan/rows_1.parquet", columns=["records"]).to_pylist())
cites = collections.defaultdict(set); roles = collections.defaultdict(set); read_of = {}
for part in ("exp", "gene", "run"):
    p = f"{OUT}/items/{part}/facets.parquet"
    if not os.path.exists(p): continue
    t = pq.read_table(p, columns=["item_id", "refs_json"]).to_pydict()
    for iid, rj in zip(t["item_id"], t["refs_json"]):
        for r in json.loads(rj):
            cites[r["unit"]].add(iid); roles[r["unit"]].add(r["role"]); read_of[r["unit"]] = r["read_key"]
rows = []; byreason = collections.Counter(); byreason_b = collections.Counter(); bykind = collections.defaultdict(collections.Counter)
import s1_tab as _T  # only for the selection rules (no side effects beyond reading units.parquet)
sys.argv = [sys.argv[0], OUT]
chosen_an, chosen_be = _T.CHOSEN_AN, _T.CHOSEN_BE
PREF_MTX = ["aggregated_filtered_normalised_counts", "aggregated_filtered_counts", "aggregated_counts", "expression_tpm"]
mtx_vars = collections.defaultdict(set)
for u in U:
    if u["kind"] == "mtx": mtx_vars[u["exp"]].add(u["variant"])
pref_mtx = {e: next(v for v in PREF_MTX if v in vs) for e, vs in mtx_vars.items() if any(v in vs for v in PREF_MTX)}
bytier = collections.Counter(); bytier_b = collections.Counter()
for u in U:
    k = u["key"]; kind = u["kind"]; disp = None; detail = ""
    if k in cites: disp, detail = "cited", ",".join(sorted(roles[k]))
    elif kind == "foreign": disp, detail = "foreign_accession_file", "file_named_for_another_accession_than_its_directory"
    elif u["alias_of"] is not None: disp, detail = "alias_of_canonical", "dedup_alias_of_" + ("in_scope_canonical" if u["canonical_in_scope"] else "out_of_scope_canonical")
    elif u["group"] == "change-seq" and kind == "geo_tar": disp, detail = "out_of_recipe", "bigwig_tar_segments"
    elif kind == "h5ad": disp, detail = "out_of_recipe", "hdf5_array_chunks_not_compared_with_matrixmarket_values_differ_in_the_10_units_checked_by_the_reviewer"
    elif kind == "config": disp, detail = "out_of_recipe", "pipeline_configuration_xml"
    elif kind in ("software", "clusters"): disp, detail = "out_of_recipe", "pipeline_file_" + kind
    elif kind == "mtx_cols": disp, detail = "identifier_list_not_summarised", "cell_identifiers"
    elif kind == "analytics" and k not in chosen_an: disp, detail = "not_selected", "alt_analytics_table_not_selected_by_preference_rule"
    elif kind == "bulkexpr" and k not in chosen_be: disp, detail = "not_selected", "alt_bulk_table_not_selected_by_preference_rule"
    elif kind in ("idf", "sdrf") : disp, detail = "not_selected", "design_file_not_used_another_design_file_summarised"
    elif kind == "other": disp, detail = "out_of_recipe", "unclassified_stub"
    elif kind == "mtx_rows": disp, detail = "not_selected", "gene_labels_of_matrix_variant_without_gene_list"
    elif kind == "markergenes": disp, detail = "not_selected", "marker_genes_file_beyond_first_3_by_N"
    elif kind == "bulkexpr": disp, detail = "not_selected", "table_beyond_first_4_by_variant_name"
    elif kind == "methods": disp, detail = "facet_truncated", "methods_facet_dropped_by_budget"
    else: disp, detail = "facet_truncated", "unit_facets_cut_by_caps_or_budget"
    if disp == "cited":
        if kind == "fastq": tier = "cited-statistics-only"
        elif kind == "mtx": tier = "cited-unit-aggregated" if pref_mtx.get(u["exp"]) == u["variant"] else "cited-dimension-only"
        else: tier = "cited-unit-aggregated"
    else: tier = "not-cited"
    rb = u["bytes"] if u["alias_of"] is None else 0
    bytier[tier] += u["records"]; bytier_b[tier] += rb
    rows.append(dict(l1_dataset="nas4-supplemental", unit_id=k, cat_row=u["cat_row"], group=u["group"], kind=kind, exp=u["exp"], variant=u["variant"], row_lo=0, row_hi=u["records"], records=u["records"], stored_bytes=rb,
                     disposition=disp, tier=tier, reason_detail=detail, canonical_key=u["alias_of"], n_items=len(cites.get(k, ())), read_key=read_of.get(k)))
    byreason[(disp, detail if disp != "cited" else "")] += u["records"]; byreason_b[(disp, detail if disp != "cited" else "")] += rb
    bykind[(u["group"], kind)][disp] += u["records"]
tot = sum(r["records"] for r in rows)
os.makedirs(f"{OUT}/coverage", exist_ok=True)
pq.write_table(pa.Table.from_pylist(rows), f"{OUT}/coverage/{TAG}.parquet", compression="zstd")
cited_rec = sum(r["records"] for r in rows if r["disposition"] == "cited"); cited_b = sum(r["stored_bytes"] for r in rows if r["disposition"] == "cited")
tot_b = sum(r["stored_bytes"] for r in rows)
res = dict(tag=TAG, catalog_total=cat_total, ledger_total=tot, difference=cat_total - tot, rows=len(rows), cited_records=cited_rec, cited_share=cited_rec / tot, stored_bytes_total=tot_b, cited_stored_bytes=cited_b,
           cited_bytes_share=cited_b / tot_b, by_tier=[dict(tier=t, records=v, stored_bytes=bytier_b[t]) for t, v in sorted(bytier.items(), key=lambda x: -x[1])], by_reason=[dict(disposition=k[0], detail=k[1], records=v, stored_bytes=byreason_b[k]) for k, v in sorted(byreason.items(), key=lambda x: -x[1])],
           by_group_kind={f"{k[0]}|{k[1]}": dict(v) for k, v in sorted(bykind.items())})
json.dump(res, open(f"{OUT}/coverage/{TAG}.summary.json", "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "by_group_kind"}, indent=1)[:4000])
