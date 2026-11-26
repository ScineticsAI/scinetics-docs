"""Recipe cpd-pack version 3 = version 2 plus one rule: an item whose own molecule is a protected record (full InChIKey match
against the protected register) does not render the molecule's own representation (structure, names, identifiers, properties).
The remaining facets render under a two-line header; with no remaining facet the item has no body (coverage: core_withheld/isolation_hold).
An item without withheld base facets renders exactly as version 2."""
import cpdlib as L

BASE = ("structure", "names", "identifiers", "properties")


def render_v3(cid, facets):
    kinds = {f["facet_kind"] for f in facets}
    if "structure" in kinds and "identifiers" in kinds:
        return L.render_v2(cid, facets)
    rank = {k: i for i, k in enumerate(L.ORDER)}
    by = {}
    for f in sorted(facets, key=lambda f: (rank[f["facet_kind"]], f["render_key"], f["facet_idx"])):
        by.setdefault(f["facet_kind"], []).append(f["payload"])
    Ls = ["Compound: PubChem CID " + cid, "PubChem CID: " + cid]
    heads = [("activity", "Bioactivity (BindingDB, measured):"), ("protein_link", "Associated proteins (STITCH database-integrated candidates, not experiments):"),
             ("reaction", "Reactions (Rhea, matched through ChEBI):"), ("literature", "Literature (PubChem CID-PMID):")]
    for k, h in heads:
        if k in by:
            Ls.append(h); Ls += [L.frag(k, p) for p in by[k]]
    if "crossref" in by:
        Ls.append("Cross-references: " + "; ".join(L.frag("crossref", p) for p in by["crossref"]) + ".")
    return "\n".join(Ls) + "\n"
