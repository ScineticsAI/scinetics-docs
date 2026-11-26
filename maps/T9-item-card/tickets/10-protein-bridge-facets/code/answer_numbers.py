import json, sys
R = "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/10-protein-bridge-facets/results/"
A = json.load(open(R + "analysis.json")); L = json.load(open(R + "ledger_summary.json"))
SP, TR = 575748, 149430635; TOT = SP + TR
print("== hit table (anchors with >=1 merged candidate row / kept facet)")
cand = A["candidates"]; kept = A["kept_items_by_kind"]
name = {"go": "go_goa", "ipr": "domain_match", "pfam": "pfam_region", "pw": "pathway", "lig": "ligand"}
def row(label, cs, ct, ks, kt):
    print("%-14s SP cand %9d (%5.1f%%) kept %9d (%5.1f%%) | TrEMBL cand %11d (%5.1f%%) kept %11d (%5.1f%%) | all cand %11d (%5.2f%%) kept %11d (%5.2f%%)" % (label, cs, 100*cs/SP, ks, 100*ks/SP, ct, 100*ct/TR, kt, 100*kt/TR, cs+ct, 100*(cs+ct)/TOT, ks+kt, 100*(ks+kt)/TOT))
for k, n in name.items():
    c = cand[k]; row(n, c.get("uniprot-swiss-prot", {}).get("anchors", 0), c.get("uniprot-trembl", {}).get("anchors", 0), kept[n].get("uniprot-swiss-prot", 0), kept[n].get("uniprot-trembl", 0))
for db in ("intact", "biogrid"):
    c = cand["ixn_by_db"]; row(db, c.get("uniprot-swiss-prot/" + db, {}).get("anchors", 0), c.get("uniprot-trembl/" + db, {}).get("anchors", 0), 0, 0)
row("interaction", cand["ixn"]["uniprot-swiss-prot"]["anchors"], cand["ixn"]["uniprot-trembl"]["anchors"], kept["interaction"].get("uniprot-swiss-prot", 0), kept["interaction"].get("uniprot-trembl", 0))
print("== segment", json.dumps(A["segment"]))
s = A["segment"]; n = sum(v["items"] for v in s.values()); print("segment items", n, "share", n / TOT)
print("== tokens", json.dumps(A["tokens_sample"]))
print("== split", json.dumps(A["segment_split"]))
print("== isolation", A["isolation_events"])
print("== ledger")
for g, v in L["groups"].items(): print(g, v["records"], v["difference"], v["referenced"], v["referenced_share"], json.dumps(v["states"]))
print(L["total_records"], L["total_sum_of_states"], L["difference"])
