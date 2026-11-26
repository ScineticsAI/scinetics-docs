"""prot-pack recipe version 2 = prot-pack v1 with the `seq` facet optional.
When a `seq` facet is rendered the output is byte-identical to recipe 1 (checked on a sample, see results/recipe_equivalence.json);
when `seq` is absent (withheld by the protected registry) the 'Sequence (...)' header and the sequence line are omitted and every
other section renders as in recipe 1. Imports the ticket-02 reference renderer for helpers; does not edit it."""
import hashlib
from pathlib import Path
import protpack as PP
RI = PP.RI
SELF_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def render_prot_pack_v2(item, facets):
    L, by = [], {}
    for f in RI.order(facets, RI.PROT_ORDER):
        by.setdefault(f["facet_kind"], []).append(f["payload"])
    a = by["annot"][0]
    L.append("Protein: " + RI.ws(a["name"]))
    L.append("UniProt: %s (%s); %s" % (item["anchor_value"], a["entry_name"], a["status"]))
    L.append("Organism: %s (NCBI taxon %s)" % (RI.ws(a["organism"]).rstrip("."), a["taxid"]))
    if a.get("gene"):
        L.append("Gene: " + a["gene"])
    L.append("Keywords: " + RI.ws(a["keywords"]))
    if "seq" in by:
        s = by["seq"][0]
        assert len(s["sequence"]) == s["length"], "sequence length != declared length"
        L.append("Sequence (%d aa):" % s["length"])
        L.append(RI.PROT_BEGIN + s["sequence"] + RI.PROT_END)
    if "location" in by:
        L.append("Subcellular location: " + "; ".join(RI.eco(x["text"]).rstrip(".") for x in by["location"]) + ".")
    if "feature" in by:
        L.append("Features:")
        for x in by["feature"]:
            L.append("- %s %d..%d: %s" % (RI.FEATURE_LABEL.get(x["type"], x["type"]), x["start"], x["end"], x["note"]))
    if "go" in by:
        L.append("Gene Ontology:")
        for x in by["go"]:
            L.append("- %s %s (%s; %s)" % (x["id"], x["term"], x["aspect"], x["code"]))
    if "domain" in by:
        L.append("Domains and families:")
        for x in by["domain"]:
            L.append("- %s %s %s" % (x["db"], x["id"], x["name"]))
    if "literature" in by:
        L.append("Literature:")
        for x in by["literature"]:
            L.append("- PMID %s: %s" % (x["pmid"], RI.ws(x["title"])))
    if "crossref" in by:
        L.append("Cross-references: " + "; ".join("%s %s" % (x["db"], x["id"]) for x in by["crossref"]) + ".")
    return "\n".join(L) + "\n"


def render(item_row, kept):
    facets = [{"facet_idx": i, "facet_kind": f["facet_kind"], "state": "rendered", "render_key": f["render_key"],
               "payload": f["payload"]} for i, f in enumerate(kept)]
    return render_prot_pack_v2(item_row, facets)
