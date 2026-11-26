"""T9-12: what the summaries keep. Counts (gene, experiment) pairs available vs listed in gene items; non-zero entries represented by shown aggregates."""
import sys, re, json, glob, collections
import pyarrow.parquet as pq
OUT = sys.argv[1]
PREF = ["aggregated_filtered_normalised_counts", "aggregated_filtered_counts", "aggregated_counts", "expression_tpm"]
units = {}
for f in glob.glob(f"{OUT}/s2/mtx_unit/*.json"):
    j = json.load(open(f)); units.setdefault(j["exp"], {})[j["variant"]] = j
pairs = elig = 0; entries_pref = 0; entries_all = 0
for e, v in units.items():
    entries_all += sum(j["nnz_counted"] for j in v.values())
    for p in PREF:
        if p in v:
            j = v[p]; entries_pref += j["nnz_counted"]; pairs += j["genes_with_entries"]
            if j["n_cells"] >= 200: elig += j["genes_with_entries"]
            break
t = pq.read_table(f"{OUT}/items/gene/items.parquet", columns=["body"]).column("body").to_pylist()
listed = sum(b.count("% of ") and len(re.findall(r"^- E-[^\n]*non-zero in ", b, re.M)) for b in t)
t2 = pq.read_table(f"{OUT}/items/exp/items.parquet", columns=["body", "mode"]).to_pydict()
top = sum(len(re.findall(r"^- [^\n]*: sum [^\n]*non-zero in ", b, re.M)) for b in t2["body"])
res = dict(single_cell_experiments=len(units), matrix_entries_all_variants=entries_all, matrix_entries_preferred_variants=entries_pref, gene_experiment_pairs_with_entries=pairs, pairs_in_experiments_ge_200_cells=elig,
           pairs_listed_in_gene_items=listed, share_listed_of_eligible=listed / elig, top_gene_lines_in_experiment_items=top)
json.dump(res, open(f"{OUT}/checks/loss.json", "w"), indent=1); print(json.dumps(res, indent=1))
