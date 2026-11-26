#!/usr/bin/env python3
"""T9-22: cost of option (a) (definition sections on the protein items) by a sample. For sampled protein items of prot-pack v3 (T9-10 facets: domain_match IPR|PF|range, pfam_region PF|range, go_goa GO)
count the DISTINCT InterPro, Pfam and GO ids each item lists and price a definition section per id with the length of the standalone definition item (a-full: whole body) and of the definition text alone (a-def).
usage: est_a.py MAINDIR OUTJSON"""
import glob, json, os, sys, collections
import pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1); pa.set_io_thread_count(1)
main, outp = sys.argv[1:3]
F = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-10-prot-facets-20261111/facets/B/prot-pack-v3/"
N_ITEMS_V3 = 124817862
cost = {}
for ns in ("interpro", "pfam", "go"):
    t = pq.read_table("%s/items/B/defn-pack-v1/%s.parquet" % (main, ns), columns=["anchor_value", "n_chars", "def_chars", "n_tokens_text"]).to_pylist()
    for r in t: cost[(ns, r["anchor_value"])] = (r["n_chars"], r["def_chars"], r["n_tokens_text"])
files = sorted(glob.glob(F + "*.parquet")); pick = [files[i] for i in range(0, len(files), 32)]
n_items = 0; tot = collections.Counter(); rows = 0; seen_ids = collections.Counter()
for f in pick:
    pf = pq.ParquetFile(f)
    for g in range(0, pf.metadata.num_row_groups, 4):
        t = pf.read_row_group(g, columns=["item_id", "facet_kind", "facet_key"]).to_pylist()
        by = collections.defaultdict(lambda: {"interpro": set(), "pfam": set(), "go": set()})
        for r in t:
            k, key = r["facet_kind"], r["facet_key"]; d = by[r["item_id"]]; rows += 1
            if k == "domain_match":
                a = key.split("|"); d["interpro"].add(a[0]); d["pfam"].add(a[1]) if len(a) > 2 and a[1].startswith("PF") else None
            elif k == "pfam_region": d["pfam"].add(key.split("|")[0])
            elif k == "go_goa": d["go"].add(key)
        ids = sorted(by)[:-1]                      # the last item of a row group may continue in the next one
        for it in ids:
            n_items += 1
            for ns in ("interpro", "pfam", "go"):
                for x in by[it][ns]:
                    c = cost.get((ns, x)); tot["ids_" + ns] += 1
                    if c is None: tot["missing_" + ns] += 1; continue
                    tot["full_" + ns] += c[0]; tot["def_" + ns] += c[1]; tot["tok_" + ns] += c[2]
res = dict(sampled_items=n_items, sampled_facet_rows=rows, files=len(pick), basis="row groups 0,4,8,12 of every 32nd bucket file of prot-pack v3 facets; last item of each row group dropped", totals=dict(tot),
           per_item={k: v / n_items for k, v in tot.items()})
for kind in ("full", "def"):
    s = sum(tot["%s_%s" % (kind, ns)] for ns in ("interpro", "pfam", "go"))
    res["a_%s_chars_per_item" % kind] = s / n_items; res["a_%s_chars_all_v3_items_estimate" % kind] = s / n_items * N_ITEMS_V3
res["a_full_tokens_per_item"] = sum(tot["tok_" + ns] for ns in ("interpro", "pfam", "go")) / n_items
res["a_full_tokens_all_v3_items_estimate"] = res["a_full_tokens_per_item"] * N_ITEMS_V3
res["b_tokens_standalone_items_total"] = sum(v[2] for v in cost.values())
res["b_chars_standalone_items_total"] = sum(v[0] for v in cost.values()); res["b_def_chars_total"] = sum(v[1] for v in cost.values())
json.dump(res, open(outp, "w"), indent=1); print(json.dumps(res, indent=1)[:2000])
