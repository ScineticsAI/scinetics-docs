"""T9-15 recipe cpd-pack version 5: version-3/2 body unchanged + appended external sections (title, synonyms, date, ChEBI, ChEMBL, COCONUT, spectra, BioAssay).
Pure functions; no clock, no randomness. Lists inside payloads are sorted here (SQL list order is not trusted)."""
import json, re, hashlib
SEED = 20261111
RECIPE_ID, RECIPE_VERSION = "cpd-pack", 5
ORDER = ["pc_title", "pc_synonym", "pc_date", "chebi", "chembl_drug", "chembl_activity", "np", "spectra", "bioassay"]
CAPS = {"pc_title": 1, "pc_synonym": 32, "pc_date": 1, "chebi": 2, "chembl_drug": 4, "chembl_activity": 32, "np": 2, "spectra": 2, "bioassay": 1}
BUDGET = 16384   # characters for all appended facets of one item (the base body keeps its own 24,576 budget)
REL = [("is_a", "is a"), ("has_role", "has role"), ("has_functional_parent", "has functional parent")]
SRC_LABEL = {"gnps": "GNPS", "massbank": "MassBank"}


def ws(s):
    return re.sub(r"\s+", " ", str(s)).strip()


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode("utf-8")).hexdigest()


def _lst(x):
    if x is None: return []
    if isinstance(x, str): x = json.loads(x)
    return sorted({ws(v) for v in x if v is not None and ws(v) != ""})


def _cap(xs, n, k=None):
    xs = xs[:n]
    return xs


def _num(x):
    try:
        f = float(x)
        return str(int(f)) if f == int(f) else ("%g" % f)
    except (TypeError, ValueError):
        return None


def frag(kind, p):
    """Rendered text of one facet (lines joined by \\n, no trailing newline)."""
    if kind == "pc_title": return "PubChem title: " + ws(p["title"])
    if kind == "pc_synonym": return ws(p["synonym"])
    if kind == "pc_date": return "PubChem record created: %s." % ws(p["date"])
    if kind == "chebi":
        L = ["ChEBI: %s %s%s" % (p["chebi_id"].replace("CHEBI:", "CHEBI:"), ws(p.get("name") or ""), (" (%s-star)" % ws(p["stars"])) if p.get("stars") not in (None, "") else "")]
        L[0] = L[0].rstrip()
        if p.get("definition"): L.append("Definition (ChEBI): " + ws(p["definition"])[:600])
        par = _lst(p.get("parents"))
        if par:
            parts = []
            for key, lab in REL:
                xs = [x.split("|", 1)[1] for x in par if x.split("|", 1)[0] == key][:16]
                if xs: parts.append("%s %s" % (lab, "; ".join(xs)))
            if parts: L.append("Classification (ChEBI): " + ". ".join(parts) + ".")
        syn = [s[:80] for s in _lst(p.get("synonyms"))][:12]
        if syn: L.append("Synonyms (ChEBI): " + "; ".join(syn) + ".")
        org = _lst(p.get("organisms"))[:16]
        if org: L.append("Found in (ChEBI): " + "; ".join(org) + ".")
        xr = _lst(p.get("xrefs"))[:16]
        if xr: L.append("Cross-references (ChEBI): " + "; ".join(x.replace("|", " ", 1) for x in xr) + ".")
        return "\n".join(L)
    if kind == "chembl_drug":
        head = "ChEMBL: " + ws(p["chembl_id"])
        if p.get("pref_name"): head += " " + ws(p["pref_name"])
        bits = []
        if p.get("molecule_type"): bits.append(ws(p["molecule_type"]))
        mp = _num(p.get("max_phase"))
        if mp is not None: bits.append("max clinical phase " + mp)
        fa = _num(p.get("first_approval"))
        if fa is not None: bits.append("first approved " + fa)
        flags = [n for n, k in (("oral", "oral"), ("black box warning", "black_box_warning"), ("natural product", "natural_product"), ("prodrug", "prodrug"), ("withdrawn", "withdrawn")) if _num(p.get(k)) == "1"]
        if flags: bits.append(", ".join(flags))
        L = [head + (" (" + "; ".join(bits) + ")" if bits else "")]
        mech = []
        for m in _lst(p.get("mechanisms"))[:8]:
            a, b, c = (m.split("|") + ["", ""])[:3]
            mech.append(("%s: %s" % (a.lower(), b) if a else b) + (" [%s]" % c if c else ""))
        if mech: L.append("Mechanism of action (ChEMBL): " + "; ".join(mech) + ".")
        ind = []
        for m in _lst(p.get("indications")):
            a, b = (m.split("|") + [""])[:2]
            ind.append((a, _num(b)))
        ind = sorted(ind, key=lambda t: (-(float(t[1]) if t[1] is not None else -1), t[0]))[:12]
        if ind: L.append("Indications (ChEMBL): " + "; ".join("%s%s" % (a, (" (phase %s)" % b) if b is not None else "") for a, b in ind) + ".")
        atc = [x.replace("|", " ", 1).strip() for x in _lst(p.get("atc"))][:6]
        if atc: L.append("ATC (ChEMBL): " + "; ".join(atc) + ".")
        syn = [x.replace("|", ": ", 1)[:80] for x in _lst(p.get("synonyms"))][:12]
        if syn: L.append("Synonyms (ChEMBL): " + "; ".join(syn) + ".")
        return "\n".join(L)
    if kind == "chembl_activity":
        rel = p.get("relation") if p.get("relation") not in (None, "=") else ""
        s = "- UniProt %s %s (%s): %s %s%s nM" % (p["uniprot"], ws(p.get("target") or "")[:80], ws(p.get("organism") or "")[:60], ws(p["type"]), rel, _num(p["value"]) or ws(p["value"]))
        s = ws(s)
        if p.get("pchembl") not in (None, ""): s += "; pChEMBL " + (_num(p["pchembl"]) or ws(p["pchembl"]))
        if p.get("pmid") not in (None, ""): s += "; PMID " + _num(p["pmid"])
        return s
    if kind == "np":
        L = ["Natural product (COCONUT %s): %s" % (ws(p["identifier"]), ws(p.get("name") or ""))]
        L[0] = L[0].rstrip().rstrip(":")
        cl = [ws(p.get(k) or "") for k in ("chemical_super_class", "chemical_class", "chemical_sub_class")]
        cl = [c for c in cl if c]
        if cl or p.get("direct_parent"): L.append("Classification (COCONUT): " + "; ".join(cl) + ((" (direct parent: %s)" % ws(p["direct_parent"])) if p.get("direct_parent") else ""))
        npc = [("pathway", p.get("np_pathway")), ("superclass", p.get("np_superclass")), ("class", p.get("np_class"))]
        npc = ["%s %s" % (a, ws(b)) for a, b in npc if b and ws(b)]
        if npc: L.append("NP Classifier: " + "; ".join(npc) + ".")
        org = sorted({ws(x) for x in str(p.get("organisms") or "").split("|") if ws(x)})[:16]
        if org: L.append("Found in organisms (COCONUT): " + "; ".join(org) + ".")
        col = sorted({ws(x) for x in str(p.get("collections") or "").split("|") if ws(x)})[:12]
        if col: L.append("Collections: " + "; ".join(col) + ".")
        tail = []
        if p.get("np_likeness") not in (None, ""): tail.append("NP-likeness " + ws(p["np_likeness"]))
        if p.get("annotation_level") not in (None, ""): tail.append("annotation level " + ws(p["annotation_level"]))
        if p.get("contains_sugar") not in (None, ""): tail.append("contains sugar " + ws(p["contains_sugar"]))
        if p.get("cas"): tail.append("CAS " + ws(p["cas"])[:60])
        if tail: L.append("; ".join(tail) + ".")
        d = sorted({ws(x) for x in str(p.get("dois") or "").split("|") if ws(x)})[:6]
        if d: L.append("DOI: " + "; ".join(d) + ".")
        return "\n".join(L)
    if kind == "spectra":
        parts = ["%s spectra" % p["n_spectra"]]
        for k, lab in (("ionmodes", "ion modes"), ("precursor_types", "precursor types"), ("instrument_types", "instrument types")):
            xs = _lst(p.get(k))[:12]
            if xs: parts.append("%s: %s" % (lab, ", ".join(xs)))
        if p.get("precursor_mz_min") is not None: parts.append("precursor m/z %.4f-%.4f" % (float(p["precursor_mz_min"]), float(p["precursor_mz_max"])))
        if p.get("n_peaks_min") is not None: parts.append("peaks per spectrum %s-%s" % (p["n_peaks_min"], p["n_peaks_max"]))
        return "Reference mass spectra (%s): %s." % (SRC_LABEL.get(p["source"], p["source"]), "; ".join(parts))
    if kind == "bioassay":
        s = "PubChem BioAssay (deposited results): tested in %d assays; active in %d, inactive in %d, inconclusive in %d, unspecified in %d" % (p["tested"], p["active"], p["inactive"], p["inconclusive"], p["unspecified"])
        if p.get("other"): s += ", other in %d" % p["other"]
        s += "."
        a = sorted(int(x) for x in (p.get("active_aids") or []))
        if a: s += " Active in AID %s%s." % (", ".join(map(str, a)), (" and %d more" % (p["active"] - len(a))) if p["active"] > len(a) else "")
        return s
    raise KeyError(kind)


def render_ext(facets):
    """facets: list of dict(facet_kind, render_key, facet_idx, payload) kept; returns appended text (ends with \\n) or ''."""
    rank = {k: i for i, k in enumerate(ORDER)}
    by = {}
    for f in sorted(facets, key=lambda f: (rank[f["facet_kind"]], f["render_key"], f["facet_idx"])):
        by.setdefault(f["facet_kind"], []).append(frag(f["facet_kind"], f["payload"]))
    L = []
    for k in ORDER:
        xs = by.get(k)
        if not xs: continue
        if k == "pc_synonym": L.append("Synonyms (PubChem): " + "; ".join(xs) + ".")
        elif k == "chembl_activity": L.append("Bioactivity (ChEMBL, measured):"); L += xs
        else: L += xs
    return ("\n".join(L) + "\n") if L else ""


def select(item_id, cands, seed=SEED):
    """cands: dict(facet_kind, facet_key, evidence_level, payload, n_total) -> (kept in render order, total_by_kind, kept_by_kind, truncated)."""
    total, kept_by, out = {}, {}, []
    groups = {}
    for c in cands: groups.setdefault(c["facet_kind"], []).append(c)
    used = 0
    for k in ORDER:
        g = groups.get(k)
        if not g: continue
        total[k] = max(len(g), max(int(c.get("n_total") or 1) for c in g))
        g.sort(key=lambda c: (c["evidence_level"], sha("%s|%s|%s|%s" % (seed, item_id, k, c["facet_key"]))))
        n = 0
        for c in g[:CAPS[k]]:
            m = len(frag(k, c["payload"])) + 1
            if used + m <= BUDGET:
                used += m; out.append(c); n += 1
        kept_by[k] = n
    trunc = any(kept_by.get(k, 0) < v for k, v in total.items())
    return out, total, kept_by, trunc
