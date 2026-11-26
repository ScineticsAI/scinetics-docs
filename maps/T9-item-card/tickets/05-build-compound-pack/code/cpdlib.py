"""T9-05 compound pack: recipe cpd-pack v2, facet building, deterministic truncation, license registry.

Pure functions; no clock, no randomness. Recipe v1 stays in maps/T9-item-card/tickets/02-item-spec/render_items.py
(untouched); v2 = v1 bytes for items whose facets are all v1 kinds and has at most one name, plus new sections.
"""
import hashlib, re

SEED = 20261111
RECIPE_ID, RECIPE_VERSION = "cpd-pack", 2
ORDER = ["structure", "names", "identifiers", "properties", "activity", "reaction",
         "protein_link", "literature", "crossref"]
CAPS = {"structure": 1, "names": 8, "identifiers": 4, "properties": 1, "activity": 32, "reaction": 16,
        "protein_link": 16, "literature": 20, "crossref": 32}
BUDGET = 24576        # chars for all facets except structure (cpd has no seq)
PROPS = ["XLogP3", "TPSA", "heavy atoms", "H-bond donors", "H-bond acceptors", "rotatable bonds", "net charge"]
SMI_B, SMI_E = "<|mol_smi_start|>", "<|mol_smi_end|>"
SIDE = {"has_side": "side, role not stated", "has_product_side": "product side", "has_substrate_side": "substrate side",
        "has_substrate_or_product_side": "substrate or product side"}

# license registry (T1-19 source_registry.csv verdicts; unregistered sources default HOLD). strictness: higher = stricter
LICENSES = {
    "pubchem-unregistered": ("HOLD", 2), "bindingdb-unregistered": ("HOLD", 2),
    "stitch-unregistered": ("HOLD", 2), "pubchemqc-unregistered": ("HOLD", 2),
    "rhea-unregistered": ("HOLD", 2), "spice-unregistered": ("HOLD", 2),
    "chebi-cc-by-4.0": ("ALLOW", 1),
}
SRC_LICENSE = {"pubchem-2d-sdf": "pubchem-unregistered", "bindingdb": "bindingdb-unregistered",
               "stitch": "stitch-unregistered", "pubchemqc": "pubchemqc-unregistered",
               "rhea": "rhea-unregistered", "spice": "spice-unregistered", "pubchem-cid": "pubchem-unregistered"}


def ws(s):
    return re.sub(r"\s+", " ", s).strip()


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode("utf-8")).hexdigest()


def split_of(ns, val):
    b = int(sha("item-split|%s:%s" % (ns, val))[:8], 16) % 10000
    return "test" if b < 50 else "dev" if b < 100 else "train"


# ---------------- fragments (one string per facet, rendered text without trailing newline) ----------------
def frag(kind, p):
    if kind == "structure":
        return SMI_B + p["smiles"] + SMI_E
    if kind == "names":
        return ws(p["name"])
    if kind == "identifiers":
        return "%s|%s|%s" % (p["inchikey"], p["formula"], p["mw"])
    if kind == "properties":
        return "; ".join("%s %s" % (k, p[k]) for k in PROPS if k in p)
    if kind == "activity":
        s = "- UniProt %s %s (%s): %s %s nM" % (p["uniprot"], ws(p["target"])[:80], ws(p["organism"])[:60], p["type"], p["value"])
        return s + ("; PMID %s" % p["pmid"] if p.get("pmid") else "")
    if kind == "reaction":
        return "- Rhea:%s (%s)" % (p["rhea"], SIDE.get(p["side"], p["side"]))
    if kind == "protein_link":
        return "- UniProt %s (%s); STITCH combined score %s/1000" % (p["uniprot"], p["status"], p["score"])
    if kind == "literature":
        return "- PMID %s" % p["pmid"] + (": " + ws(p["title"]) if p.get("title") else "")
    if kind == "crossref":
        return "%s %s" % (p["db"], p["id"])
    raise KeyError(kind)


def render_v2(cid, facets):
    """facets: list of dict(facet_kind, render_key, facet_idx, payload) already filtered to state=rendered."""
    rank = {k: i for i, k in enumerate(ORDER)}
    by = {}
    for f in sorted(facets, key=lambda f: (rank[f["facet_kind"]], f["render_key"], f["facet_idx"])):
        by.setdefault(f["facet_kind"], []).append(f["payload"])
    L = []
    names = by.get("names", [])
    L.append("Compound: " + (ws(names[0]["name"]) if names else "PubChem CID " + cid))
    L.append("PubChem CID: " + cid)
    i = by["identifiers"][0]
    L.append("InChIKey: " + i["inchikey"])
    L.append("Molecular formula: %s (molecular weight %s)" % (i["formula"], i["mw"]))
    L.append("SMILES:")
    L.append(frag("structure", by["structure"][0]))
    if "properties" in by:
        L.append("Computed properties (PubChem): " + frag("properties", by["properties"][0]) + ".")
    if len(names) > 1:
        L.append("Other names: " + "; ".join(ws(n["name"]) for n in names[1:]) + ".")
    if "activity" in by:
        L.append("Bioactivity (BindingDB, measured):")
        L += [frag("activity", p) for p in by["activity"]]
    if "protein_link" in by:
        L.append("Associated proteins (STITCH database-integrated candidates, not experiments):")
        L += [frag("protein_link", p) for p in by["protein_link"]]
    if "reaction" in by:
        L.append("Reactions (Rhea, matched through ChEBI):")
        L += [frag("reaction", p) for p in by["reaction"]]
    if "literature" in by:
        L.append("Literature (PubChem CID-PMID):")
        L += [frag("literature", p) for p in by["literature"]]
    if "crossref" in by:
        L.append("Cross-references: " + "; ".join(frag("crossref", p) for p in by["crossref"]) + ".")
    return "\n".join(L) + "\n"


# ---------------- selection / truncation (spec "规模控制") ----------------
def select(item_id, cands, seed=SEED):
    """cands: list of dict(facet_kind, facet_key, evidence_level, ...) with state already set.
    returns (kept list in render order, total_by_kind, kept_by_kind, truncated)."""
    total, kept_by, out = {}, {}, []
    rank = {k: i for i, k in enumerate(ORDER)}
    groups = {}
    for c in cands:
        groups.setdefault(c["facet_kind"], []).append(c)
    used = 0
    for k in ORDER:
        g = groups.get(k)
        if not g:
            continue
        total[k] = len(g)
        g.sort(key=lambda c: (c["evidence_level"], sha("%s|%s|%s|%s" % (seed, item_id, k, c["facet_key"]))))
        sel = g[:CAPS[k]]
        for c in sel:
            n = len(frag(k, c["payload"])) + 1
            if k in ("structure", "identifiers") or used + n <= BUDGET:
                if k not in ("structure", "identifiers"):
                    used += n
                out.append(c)
        kept_by[k] = sum(1 for c in out if c["facet_kind"] == k)
    trunc = any(kept_by.get(k, 0) < v for k, v in total.items())
    return out, total, kept_by, trunc
