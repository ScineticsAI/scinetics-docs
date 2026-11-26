"""T9-10 recipe `prot-pack` version 3: version 1 (or version 2 when the protected `seq` facet is withheld) body, followed by external-source sections.
Pure functions: facets from candidate rows, deterministic selection (spec 'Scale control' rule 2), rendering. No clock, no randomness.
The base body is produced by the T9-04 renderers unchanged; this module only builds the appended text."""
import hashlib, re

EXT_ORDER = ["go_goa", "domain_match", "pfam_region", "interaction", "pathway", "ligand"]
EXT_CAPS = {"go_goa": 64, "domain_match": 32, "pfam_region": 16, "interaction": 32, "pathway": 16, "ligand": 32}
EXT_HEADERS = {
    "go_goa": "Gene Ontology annotations (GOA; terms not among the entry's own GO cross-references):",
    "domain_match": "Domain and family matches (InterPro protein-to-entry matches):",
    "pfam_region": "Pfam domain regions:",
    "interaction": "Protein interactions (IntAct, BioGRID; one line per partner and database):",
    "pathway": "Reactome pathways (protein is a participant):",
    "ligand": "Ligand binding sites (BioLiP3, from experimental complex structures):",
}
EXT_BUDGET = 16384
GO_EXP = {"EXP", "IDA", "IPI", "IMP", "IGI", "IEP", "HTP", "HDA", "HMP", "HGI", "HEP"}
# item-layer licence registry ids (see item-license-registry.json); strictness 2 = desk-approved, licence text not verified
LIC = {"go_goa": ("goa", "go-ontology"), "domain_match": ("interpro",), "pfam_region": ("pfam",), "pathway": ("reactome",), "ligand": ("biolip3",)}
LIC_IXN = {0: ("intact",), 1: ("biogrid",)}
WS = re.compile(r"\s+")


def ws(s):
    return WS.sub(" ", s or "").strip()


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def ev_go(code):
    return 2 if code in GO_EXP else 3


def _num(s):
    try:
        return float(s)
    except ValueError:
        return None


def top(counter, n):
    return [k for k, _ in sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))[:n]]


def facets_go(rows, goterm, base_go_keys):
    """rows: list of dict(go, code, aspect, rel, src, ord). One facet per GO id; best row = min (ev, code, relation, src, ord)."""
    by = {}
    for r in rows:
        by.setdefault(r["go"], []).append(r)
    out = []
    for g, rs in by.items():
        best = min(rs, key=lambda r: (ev_go(r["code"]), r["code"], r["rel"] or "", r["src"], r["ord"]))
        key = "GO:%07d" % g
        f = dict(kind="go_goa", key=key, rk=key, ev=ev_go(best["code"]), src=[(r["src"], r["ord"]) for r in rs], best=(best["src"], best["ord"]),
                 frag="- %s %s (%s; %s; %s)" % (key, ws(goterm[g][0]), best["aspect"], best["code"], best["rel"]), dupbase=key in base_go_keys, lic=LIC["go_goa"], mode="best")
        out.append(f)
    return out


def facets_ipr(rows):
    seen, out = {}, []
    for r in rows:
        k = "IPR%06d|%s|%d-%d" % (r["ipr"], r["sig"], r["s"], r["e"])
        if k in seen:
            seen[k]["src"].append((r["src"], r["ord"])); continue
        co = (" %d..%d" % (r["s"], r["e"])) if r["s"] >= 0 and r["e"] >= 0 else ""
        nm = ws(r["name"])
        f = dict(kind="domain_match", key=k, rk=k, ev=3, src=[(r["src"], r["ord"])], best=(r["src"], r["ord"]),
                 frag="- IPR%06d%s; %s%s" % (r["ipr"], (" " + nm) if nm else "", r["sig"], co), dupbase=False, lic=LIC["domain_match"], mode="first")
        seen[k] = f; out.append(f)
    return out


def facets_pfam(rows, pfn):
    seen, out = {}, []
    for r in rows:
        k = "PF%05d|%d-%d" % (r["pf"], r["s"], r["e"])
        if k in seen:
            seen[k]["src"].append((r["src"], r["ord"])); continue
        sh, ds, _ = pfn[r["pf"]][:3]
        f = dict(kind="pfam_region", key=k, rk=k, ev=3, src=[(r["src"], r["ord"])], best=(r["src"], r["ord"]),
                 frag="- PF%05d %s; %s; %d..%d" % (r["pf"], ws(sh), ws(ds), r["s"], r["e"]), dupbase=False, lic=LIC["pfam_region"], mode="first")
        seen[k] = f; out.append(f)
    return out


def facets_ixn(rows, akey):
    by, seen = {}, set()
    for r in rows:
        if (r["db"], r["pk"], r["src"], r["ord"]) in seen:      # a self-interaction record yields one row per side; count the record once
            continue
        seen.add((r["db"], r["pk"], r["src"], r["ord"]))
        by.setdefault((r["db"], r["pk"]), []).append(r)
    out = []
    for (db, pk), rs in by.items():
        meth, typ, pm, sc, sym = {}, {}, set(), [], ""
        for r in rs:
            for m in (r["method"] or "").split("|"):
                if m: meth[m] = meth.get(m, 0) + 1
            for m in (r["itype"] or "").split("|"):
                if m: typ[m] = typ.get(m, 0) + 1
            for p in (r["pmid"] or "").split("|"):
                if p.isdigit(): pm.add(int(p))
            for c in (r["score"] or "").split("|"):
                v = _num(c.rsplit(":", 1)[-1]) if ":" in c else None
                if v is not None: sc.append(v)
            if not sym and r["sym"]: sym = r["sym"]
        self_ = any(r["pakey"] == akey for r in rs)
        partner = "this protein (self-interaction)" if self_ else (pk + ((" (" + ws(sym) + ")") if sym else ""))
        parts = [partner + ":", ("IntAct" if db == 0 else "BioGRID") + ";", "%d record%s" % (len(rs), "" if len(rs) == 1 else "s")]
        s = " ".join(parts)
        if meth: s += "; methods: " + ", ".join(ws(x) for x in top(meth, 3))
        if typ: s += "; types: " + ", ".join(ws(x) for x in top(typ, 2))
        if pm: s += "; PMID " + ", ".join(str(x) for x in sorted(pm)[:3])
        if sc: s += "; %s %s" % ("MI score" if db == 0 else "score", ("%g" % max(sc)))
        k = "%d|%s" % (db, pk)
        out.append(dict(kind="interaction", key=k, rk=k, ev=2, src=[(r["src"], r["ord"]) for r in rs], best=(rs[0]["src"], rs[0]["ord"]), frag="- " + s, dupbase=False, lic=LIC_IXN[db], mode="all"))
    return out


def facets_pw(rows):
    seen, out = {}, []
    for r in rows:
        k = r["stable"]
        if k in seen:
            seen[k]["src"].append((r["src"], r["ord"])); continue
        f = dict(kind="pathway", key=k, rk=k, ev=2, src=[(r["src"], r["ord"])], best=(r["src"], r["ord"]), frag="- %s %s" % (k, ws(r["pname"])), dupbase=False, lic=LIC["pathway"], mode="first")
        seen[k] = f; out.append(f)
    return out


def residues(s, n=30):
    t = (s or "").split()
    return " ".join(t[:n]) + (" ..." if len(t) > n else "")


def facets_lig(rows, protected_pdb):
    """protected_pdb: set of upper-case PDB ids whose rows are withheld (state withheld_protected, reported by the caller)."""
    seen, out = {}, []
    for r in rows:
        k = "%s|%s|%s|%d|%s" % (r["pdb"].upper(), r["chain"], r["ccd"], r["serial"], r["site"])
        if k in seen:
            seen[k]["src"].append((r["src"], r["ord"])); continue
        s = "- %s in PDB %s chain %s" % (r["ccd"], r["pdb"].upper(), r["chain"])
        if r["res"]: s += " (resolution %s A)" % r["res"]
        if r["bs"]: s += "; binding site residues %s" % residues(r["bs"])
        if r["cs"]: s += "; catalytic site residues %s" % residues(r["cs"])
        if r["ec"]: s += "; EC %s" % r["ec"]
        if r["pmid"]: s += "; PMID %s" % r["pmid"]
        if r["aff"]: s += "; affinity %s" % ws(r["aff"])
        f = dict(kind="ligand", key=k, rk=k, ev=1, src=[(r["src"], r["ord"])], best=(r["src"], r["ord"]), frag=s, dupbase=False, lic=LIC["ligand"], mode="first",
                 protected=r["pdb"].upper() in protected_pdb)
        seen[k] = f; out.append(f)
    return out


def select(facets, item_id, seed, hold=frozenset()):
    """-> kept (render order), dropped list with reason in {'dupbase','protected','license','truncated'}; applies caps then the shared character budget.
    hold: item-layer source ids whose registry verdict is not ALLOW; facets of those sources are withheld (state withheld_license) before any cap."""
    by = {}
    dropped = []
    for f in facets:
        if hold and any(l in hold for l in f["lic"]):
            dropped.append((f, "license")); continue
        if f["dupbase"]:
            dropped.append((f, "dupbase")); continue
        if f.get("protected"):
            dropped.append((f, "protected")); continue
        by.setdefault(f["kind"], []).append(f)
    kept, used, total = [], 0, {}
    for kind in EXT_ORDER:
        cand = by.get(kind, [])
        if not cand:
            continue
        total[kind] = len(cand)
        cand.sort(key=lambda f: (f["ev"], sha("%s|%s|%s|%s" % (seed, item_id, kind, f["key"])), f["key"]))
        for f in cand[EXT_CAPS[kind]:]:
            dropped.append((f, "truncated"))
        keep = []
        for f in cand[:EXT_CAPS[kind]]:
            n = len(f["frag"]) + 1
            if used + n <= EXT_BUDGET:
                used += n; keep.append(f)
            else:
                dropped.append((f, "truncated"))
        kept += sorted(keep, key=lambda f: (f["rk"], f["key"]))
    return kept, dropped, total


def render_ext(kept):
    """kept: facets in render order -> appended text ('' if none)."""
    L = []
    for kind in EXT_ORDER:
        rows = [f for f in kept if f["kind"] == kind]
        if rows:
            L.append(EXT_HEADERS[kind])
            L += [f["frag"] for f in rows]
    return "\n".join(L) + "\n" if L else ""
