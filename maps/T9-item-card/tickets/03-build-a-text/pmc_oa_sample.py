#!/usr/bin/env python3
"""Read-only look at the 318,669 pmc-oa-xml-txt-partial records (reason out_of_recipe). Full light pass over 5 columns + a random sample (n, seed) with node names.
usage: pmc_oa_sample.py OUT.json N SEED"""
import collections, glob, json, random, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_a as B, pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1)
out, N, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
files = []
for u in B.list_units(["pmc-oa-xml-txt-partial"]):
    for part, f in enumerate(sorted(glob.glob(u["output"] + "/records/*.parquet"))): files.append((u["key"][:16], part, f))
cols = ["record_id", "record_kind", "payload.source_member_id", "payload.representation", "payload.fragment_index", "payload.source_bytes"]
members = collections.defaultdict(lambda: [set(), 0, None]); kinds = collections.Counter(); reps = collections.Counter(); rows = []
for key, part, f in files:
    pf = pq.ParquetFile(f); base = len(rows)
    for g in range(pf.metadata.num_row_groups):
        t = pf.read_row_group(g, columns=cols, use_threads=False)
        p = t.column("payload").combine_chunks()
        for rid, k, m, r, fi, sb in zip(t["record_id"].to_pylist(), t["record_kind"].to_pylist(), p.field("source_member_id").to_pylist(), p.field("representation").to_pylist(), p.field("fragment_index").to_pylist(), p.field("source_bytes").to_pylist()):
            kinds[k] += 1; reps[r] += 1; x = members[(m, r)]; x[0].add(fi); x[1] += 1; x[2] = sb
            rows.append((key, part, len(rows) - base, rid))
rng = random.Random(SEED); pick = rng.sample(range(len(rows)), min(N, len(rows)))
smp = collections.Counter(); ex = []
byfile = collections.defaultdict(list)
for i in pick: byfile[(rows[i][0], rows[i][1])].append(rows[i][2])
fmap = {(k, p): f for k, p, f in files}
for (k, p), rws in byfile.items():
    t = pq.read_table(fmap[(k, p)], columns=["payload"])
    pay = t.column("payload").combine_chunks(); have = {x.name for x in pay.type}
    for r in rws:
        nodes = (pay.field("nodes")[r].as_py() if "nodes" in have else None) or []; text = (pay.field("text")[r].as_py() if "text" in have else None) or ""
        names = collections.Counter(n["name"] for n in nodes if n["kind"] == "element")
        smp["records"] += 1; smp["has_text_field"] += bool(text); smp["text_chars_total"] += len(text)
        smp["has_body_node"] += "body" in names; smp["has_article_node"] += "article" in names; smp["has_abstract_node"] += "abstract" in names
        smp["fragment0"] += pay.field("fragment_index")[r].as_py() == 0
        node_text = sum(len(n["text"] or "") + len(n["tail"] or "") for n in nodes); smp["node_text_chars"] += node_text
        if len(ex) < 3: ex.append(dict(rep=pay.field("representation")[r].as_py(), frag=pay.field("fragment_index")[r].as_py(), n_nodes=len(nodes), node_text_chars=node_text, top_names=dict(names.most_common(6)), text_head=text[:100]))
dist = collections.Counter(len(v[0]) for v in members.values())
byrep = collections.Counter(k[1] for k in members)
txtfrag = collections.Counter(len(v[0]) for k, v in members.items() if k[1] == 'txt')
res = dict(records=len(rows), kinds=dict(kinds), representations=dict(reps), distinct_members=len(members), distinct_members_by_representation=dict(byrep), txt_members_by_n_fragments={str(k): v for k, v in sorted(txtfrag.items())[:6]}, members_by_n_fragments={str(k): v for k, v in sorted(dist.items())[:12]},
           fragments_per_member_max=max(dist), sample_n=len(pick), sample_seed=SEED, sample=dict(smp), examples=ex)
json.dump(res, open(sys.argv[1], "w"), indent=1); print(json.dumps(res, indent=1)[:2500])
