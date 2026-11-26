#!/usr/bin/env python3
"""T9-10 bridge reinforcement (additive, new directory): (1) secondary-accession table (token -> primary anchor or ambiguous), (2) ambiguous identifier rows kept as candidates
(not merged), per source unit, with the tokens and the anchors they point to.  Reads L1 and the accession maps only.  usage: bridge_out.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
import common as C, extlib as X
import check_a as CA

def main():
    out = C.BRIDGE_OUT; os.makedirs(out, exist_ok=True)
    CA.init()
    sk = np.load(C.OUT + "/maps/sec_key.npy"); st = np.load(C.OUT + "/maps/sec_target.npy"); sn = np.load(C.OUT + "/maps/sec_n.npy")
    t = pa.table({"secondary_accession": [C.dec(k) for k in sk], "primary_accession": [C.dec(x) if x >= 0 else None for x in st], "n_owner_entries": sn.astype(np.int32)})
    C.atomic_write(t, out + "/secondary-accessions/secondary_to_primary.parquet")
    su = pq.read_table(C.OUT + "/src_units.parquet").to_pylist()
    rows = []
    for u in su:
        if u["rule"] not in ("intact", "biogrid", "biolip", "pfam_regions", "gaf", "p2ipr", "react_sbml"):
            continue
        stt = pq.read_table("%s/state/%05d.parquet" % (C.OUT, u["src_id"]))["s"].to_numpy()
        want = set(np.nonzero(stt == X.S_AMBIG)[0].tolist())
        if not want: continue
        pre, w = X.rid_fmt(u["output"], u["layout"])
        for r in CA.rows_of(u):
            o = r["ordinal"]
            if o not in want: continue
            p = r.get("payload"); rule = u["rule"]
            if rule == "biolip": toks = [x.strip() for x in (r["uniprot_id"] or "").split(",") if x.strip()]; fld = "uniprot_id"
            elif rule == "pfam_regions": toks = [p["pfamseq_acc"]]; fld = "pfamseq_acc"
            elif rule == "intact":
                toks = []
                for sd in ("#ID(s) interactor A", "ID(s) interactor B"): toks += [x[len("uniprotkb:"):] for x in (p["fields"][sd] or "").split("|") if x.startswith("uniprotkb:")][:1]
                fld = "ID(s) interactor A/B"
            elif rule == "biogrid":
                toks = []
                for sd in ("Alt IDs Interactor A", "Alt IDs Interactor B"): toks += [x.split(":", 1)[1] for x in (p["fields"][sd] or "").split("|") if x.startswith("uniprot/swiss-prot:") or x.startswith("uniprot/trembl:")]
                fld = "Alt IDs Interactor A/B"
            else: continue
            res = [CA.res1(tk) for tk in toks]
            rows.append(dict(source_group=u["group"], l1_dataset=u["dataset"], src_id=u["src_id"], l1_record_id=pre + (str(o).zfill(w) if w else str(o)), field=fld, tokens=toks,
                             resolutions=[("%s:%s" % (k, C.dec(a)) if a is not None else k) for k, a, _ in res], evidence_level=5, status="candidate_not_merged"))
    C.atomic_write(pa.Table.from_pylist(rows), out + "/ambiguous-candidates/ambiguous_identifier_rows.parquet")
    json.dump({"rule": "token = primary accession of a built item -> PRIMARY; else unique declared secondary accession -> DECLARED_SECONDARY; a secondary owned by >1 entries, or one interactor side pointing at >1 anchors -> ambiguous candidate (this table), not merged; isoform/chain-suffixed and non-matching tokens are not merged",
               "secondary_tokens": int(len(sk)), "secondary_multi_owner": int((sn > 1).sum()), "ambiguous_rows": len(rows), "from": "T9-10 prot-pack recipe 3; code maps/T9-item-card/tickets/10-protein-bridge-facets/code/"},
              open(out + "/README.json", "w"), indent=1)
    print("ambiguous rows", len(rows), "secondary", len(sk))

if __name__ == "__main__":
    main()
