#!/usr/bin/env python3
"""T9-10 check: does the explicit identifier rule used here (primary accession, else unique declared secondary; isoform tokens held) agree with the released bridge
(20261108-expansion) on a seeded sample of its rows?  For each bridge file: reservoir sample (seed 20261111) of N rows; token = native_reference; compare
my resolution (anchor accession) with the bridge's anchor on UNIQUE_REFERENCE_CANDIDATE rows, and my rule code with the bridge tier on the other tiers.
usage: check_bridge.py OUT_JSON N"""
import json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duckdb, numpy as np
import common as C, extlib as X
B = "/nas/nas6/users/wzc/datasets/_l2_bridges/20261108-expansion/protein/"
FILES = ["family-full-v1/prot_go__uniprot_reference", "family-full-v1/prot_interpro__uniprot_reference", "family-full-v1/prot_pfam__uniprot_reference",
         "full-v1/ixn_intact__uniprot", "full-v1/ixn_biogrid__uniprot", "full-v1/ixn_reactome_biopax__uniprot", "full-v1/ixn_reactome_graph__uniprot",
         "full-v1/ixn_reactome_sbml__uniprot", "full-v1/prot_biolip3__uniprot"]
out, n = sys.argv[1], int(sys.argv[2])
M = X.Maps(); con = duckdb.connect(); con.execute("PRAGMA threads=4; PRAGMA memory_limit='16GB'")
res = {}
for f in FILES:
    isl = "anchor_ids" in [r[0] for r in con.execute("DESCRIBE SELECT * FROM read_parquet('%s%s.parquet')" % (B, f)).fetchall()]
    aexpr = "anchor_ids[1]" if isl else "anchor_candidates[1].anchor_id"
    rows = con.execute("SELECT native_reference, tier, n_anchor, %s AS anchor FROM read_parquet('%s%s.parquet') USING SAMPLE reservoir(%d ROWS) REPEATABLE (20261111)" % (aexpr, B, f, n)).fetchall()
    toks = [r[0] for r in rows]
    rule, akey, part = M.resolve(toks)
    agree = collections.Counter()
    for (nr, tier, na, anchor), r, k in zip(rows, rule, akey):
        mine = ("ANCHOR:" + C.dec(k)) if r in (X.R_PRIM, X.R_SEC) else {X.R_NOID: "NOID", X.R_ISO: "ISO", X.R_NOTFOUND: "NOTFOUND", X.R_AMBIG: "AMBIG"}[int(r)]
        if tier == "UNIQUE_REFERENCE_CANDIDATE" and na == 1:
            agree["unique:" + ("same_anchor" if mine == "ANCHOR:" + (anchor or "").replace("uniprot:", "") else ("my_" + mine.split(":")[0] if not mine.startswith("ANCHOR") else "different_anchor"))] += 1
        else:
            agree[tier + ":" + mine.split(":")[0]] += 1
    res[f] = dict(sample=len(rows), counts=dict(agree))
    print(f, dict(agree), flush=True)
json.dump(res, open(out, "w"), indent=1)
