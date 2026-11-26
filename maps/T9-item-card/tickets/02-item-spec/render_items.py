#!/usr/bin/env python3
"""Reference renderers for the three recipes (A-doc v1, prot-pack v1, cpd-pack v1).

usage: render_items.py <in_dir> <out_dir>
Reads hand-written sample items (item row + facets with payload), writes one
<item_id-safe>.txt per item plus items.jsonl with computed content_sha256.
Deterministic: no clock, no randomness, no dict-order dependence.
"""
import hashlib, json, re, sys
from pathlib import Path

PROT_ORDER = ["seq", "annot", "location", "feature", "go", "domain", "interaction",
              "reaction", "structure", "ligand", "literature", "crossref", "cluster_member"]
CPD_ORDER = ["structure", "names", "identifiers", "properties", "activity", "reaction",
             "protein_link", "literature", "crossref"]
FEATURE_LABEL = {"TRANSMEM": "Transmembrane", "REGION": "Region", "COMPBIAS": "Compositional bias",
                 "DOMAIN": "Domain", "MOTIF": "Motif", "SIGNAL": "Signal peptide", "CHAIN": "Chain"}
CPD_PROPS = ["XLogP3", "TPSA", "heavy atoms", "H-bond donors", "H-bond acceptors",
             "rotatable bonds", "net charge"]
PROT_BEGIN, PROT_END = "<|prot_aa_start|>", "<|prot_aa_end|>"
SMI_BEGIN, SMI_END = "<|mol_smi_start|>", "<|mol_smi_end|>"


def ws(s):               # collapse source line-wrap newlines and runs of blanks
    return re.sub(r"\s+", " ", s).strip()


def eco(s):              # drop {ECO:...} evidence tags
    return re.sub(r"\s+([;.,])", r"\1", ws(re.sub(r"\{ECO:[^}]*\}", "", s)))


def rendered(facets):
    return [f for f in facets if f["state"] == "rendered"]


def order(facets, kinds):
    rank = {k: i for i, k in enumerate(kinds)}
    return sorted(rendered(facets), key=lambda f: (rank[f["facet_kind"]], f["render_key"], f["facet_idx"]))


def render_A_doc_v1(item, facets):
    f = [x for x in facets if x["facet_kind"] == "text_span" and x["state"] == "rendered"]
    assert len(f) == 1
    p = f[0]["payload"]
    text = "\n\n".join(p[k] for k in p["fields"]).replace("\r\n", "\n")
    end = f[0]["span_end"] if f[0]["span_end"] is not None else len(text)
    return text[f[0]["span_start"]:end]          # verbatim slice, no added newline


def render_prot_pack_v1(item, facets):
    L, by = [], {}
    for f in order(facets, PROT_ORDER):
        by.setdefault(f["facet_kind"], []).append(f["payload"])
    a = by["annot"][0]
    L.append("Protein: " + ws(a["name"]))
    L.append("UniProt: %s (%s); %s" % (item["anchor_value"], a["entry_name"], a["status"]))
    L.append("Organism: %s (NCBI taxon %s)" % (ws(a["organism"]).rstrip("."), a["taxid"]))
    if a.get("gene"):
        L.append("Gene: " + a["gene"])
    L.append("Keywords: " + ws(a["keywords"]))
    s = by["seq"][0]
    assert len(s["sequence"]) == s["length"], "sequence length != declared length"
    L.append("Sequence (%d aa):" % s["length"])
    L.append(PROT_BEGIN + s["sequence"] + PROT_END)
    if "location" in by:
        L.append("Subcellular location: " + "; ".join(eco(x["text"]).rstrip(".") for x in by["location"]) + ".")
    if "feature" in by:
        L.append("Features:")
        for x in by["feature"]:
            L.append("- %s %d..%d: %s" % (FEATURE_LABEL.get(x["type"], x["type"]), x["start"], x["end"], x["note"]))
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
            L.append("- PMID %s: %s" % (x["pmid"], ws(x["title"])))
    if "crossref" in by:
        L.append("Cross-references: " + "; ".join("%s %s" % (x["db"], x["id"]) for x in by["crossref"]) + ".")
    return "\n".join(L) + "\n"


def render_cpd_pack_v1(item, facets):
    L, by = [], {}
    for f in order(facets, CPD_ORDER):
        by.setdefault(f["facet_kind"], []).append(f["payload"])
    names = by.get("names", [])
    L.append("Compound: " + (ws(names[0]["name"]) if names else "PubChem CID " + item["anchor_value"]))
    L.append("PubChem CID: " + item["anchor_value"])
    i = by["identifiers"][0]
    L.append("InChIKey: " + i["inchikey"])
    L.append("Molecular formula: %s (molecular weight %s)" % (i["formula"], i["mw"]))
    L.append("SMILES:")
    L.append(SMI_BEGIN + by["structure"][0]["smiles"] + SMI_END)
    if "properties" in by:
        p = by["properties"][0]
        L.append("Computed properties (PubChem): " + "; ".join("%s %s" % (k, p[k]) for k in CPD_PROPS if k in p) + ".")
    return "\n".join(L) + "\n"


RECIPES = {("A-doc", 1): render_A_doc_v1, ("prot-pack", 1): render_prot_pack_v1,
           ("cpd-pack", 1): render_cpd_pack_v1}


def main(src, dst):
    src, dst = Path(src), Path(dst)
    dst.mkdir(parents=True, exist_ok=True)
    rows = []
    for fp in sorted(src.glob("*.json")):
        d = json.loads(fp.read_text(encoding="utf-8"))
        item, facets = d["item"], d["facets"]
        body = RECIPES[(item["recipe_id"], item["recipe_version"])](item, facets)
        b = body.encode("utf-8")
        (dst / (fp.stem + ".txt")).write_bytes(b)
        row = dict(item)
        row.update(content_sha256=hashlib.sha256(b).hexdigest(), n_chars=len(body), n_bytes=len(b),
                   facets_kept=len(facets), facets_rendered=len(rendered(facets)))
        rows.append(row)
    rows.sort(key=lambda r: r["item_id"])
    (dst / "items.jsonl").write_bytes("".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in rows).encode("utf-8"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
