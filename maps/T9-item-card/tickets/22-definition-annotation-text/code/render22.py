"""T9-22 renderers (recipe `defn-pack` v1 and the compound section `pc_annotation`). Pure functions: no clock, no randomness, no file access.
Each render_* takes plain dicts/lists read from L1 and returns (body, facets) with facets = [(kind, facet_key, evidence_level, rendered_fragment)]."""
import hashlib, re

SEED = 20261112
CAPS = dict(synonym=32, parent=16, xref=32, alt=16, related=32, member=64, pmid=20, ref=8, dr=32, section=8)
BUDGET = 24576        # chars of all capped lines of one item; the definition itself is core and never cut


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def select(item_id, kind, rows, cap):
    """rows = [(facet_key, evidence, text)]; cap rule of the spec: (evidence asc, sha256(seed|item|kind|key) asc) first `cap`; returns (kept sorted by key bytes, n_total)."""
    rows = sorted(set(rows), key=lambda r: (r[1], sha("%d|%s|%s|%s" % (SEED, item_id, kind, r[0]))))
    kept = rows[:cap]
    return sorted(kept, key=lambda r: r[0].encode("utf-8")), len(rows)


def fit(lines_by_kind, core_chars):
    """apply the char budget to the capped lines in rendering order; a line that does not fit is dropped (later shorter ones are still tried)."""
    used = core_chars; out = {}; dropped = {}
    for kind, lines in lines_by_kind:
        out[kind] = []; dropped[kind] = 0
        for key, ev, text in lines:
            if used + len(text) + 1 <= BUDGET:
                out[kind].append((key, ev, text)); used += len(text) + 1
            else:
                dropped[kind] += 1
    return out, dropped


# ---------------------------------------------------------------- InterPro
MEMBER_DBS = ("PFAM", "PROSITE", "PROFILE", "SMART", "CDD", "PRINTS", "PANTHER", "PIRSF", "HAMAP", "NCBIFAM", "SSF", "CATHGENE3D", "SFLD", "PROSITEDOC", "MOBIDB", "ANTIFAM", "CATH", "GENE3D")
COUNT_DBS = ("PDB", "PDBE", "REACTOME", "METACYC", "GP", "IUPHAR", "SWISSPROT", "CAZY", "GENPROP", "INTERPRO")


def render_interpro(p, abstract_clean, names):
    """p = payload dict of an `entry` record; names = {IPR: name} of all entries."""
    iid = p["source_record_id"]; item_id = "B:interpro:" + iid
    attrs = {a["key"]: a["value"] for a in (p["attributes"] or [])}
    head = "InterPro entry %s: %s" % (iid, p["name"] or "")
    core = [head]
    if p["entry_type"]: core.append("Type: " + p["entry_type"].replace("_", " "))
    if attrs.get("short_name"): core.append("Short name: " + attrs["short_name"])
    if p["protein_count"] is not None: core.append("Proteins matched in UniProtKB: %d" % p["protein_count"])
    if abstract_clean: core.append("Description: " + abstract_clean)          # paragraphs/list items are separate lines
    core_chars = sum(len(x) + 1 for x in core)
    xr = p["cross_references"] or []
    member = [("%s:%s" % (x["database"], x["identifier"]), 2, "%s %s" % (x["database"], x["identifier"])) for x in xr if x["database"] in MEMBER_DBS]
    ec = [("EC:" + x["identifier"], 2, x["identifier"]) for x in xr if x["database"] == "EC"]
    pm = [("PMID:%s" % x["identifier"], 2, "PMID %s" % x["identifier"]) for x in xr if x["database"] == "PUBMED"]
    rel = [("REL:" + x["identifier"], 2, "%s (%s)" % (x["identifier"], names[x["identifier"]]) if x["identifier"] in names else x["identifier"]) for x in (p["relationships"] or [])]
    sel = {}
    tot = {}
    for kind, rows, cap in (("member", member, CAPS["member"]), ("ec", ec, 16), ("related", rel, CAPS["related"]), ("pmid", pm, CAPS["pmid"])):
        sel[kind], tot[kind] = select(item_id, kind, rows, cap)
    # the line texts are built from the kept entries; the budget is applied to the finished lines
    lines = []
    def L_(kind, label, sep):
        if sel[kind]: lines.append((kind, "%s: %s." % (label, sep.join(r[2] for r in sel[kind]))))
    L_("member", "Member database signatures", "; "); L_("ec", "Enzyme classification (EC)", "; "); L_("related", "Related InterPro entries", "; ")
    cnt = {d: sum(1 for x in xr if x["database"] == d) for d in COUNT_DBS}
    cl = ", ".join("%s %d" % (d, n) for d, n in cnt.items() if n)
    if cl: lines.append(("counts", "Cross-reference counts: %s." % cl))
    L_("pmid", "Literature", ", ")
    body_lines = list(core); dropped = {}
    used = core_chars
    for kind, text in lines:
        if used + len(text) + 1 <= BUDGET: body_lines.append(text); used += len(text) + 1
        else: dropped[kind] = 1
    body = "\n".join(body_lines) + "\n"
    kept = {k: len(v) for k, v in sel.items()}
    facets = [("entry", iid, 2, head)]
    if abstract_clean: facets.append(("definition", iid, 2, "Description: " + abstract_clean))
    for k, rows in sel.items():
        for key, ev, t in rows: facets.append((k, key, ev, t))
    return body, dict(facets=facets, total=tot, kept=kept, dropped=dropped, def_chars=len(abstract_clean), name_chars=len(p["name"] or ""))


# ---------------------------------------------------------------- Pfam
def render_pfam(acc, txt, seed_gf, clan, mlen):
    """txt = pfamA.txt fields dict (field_1..), seed_gf = [(tag,value)], clan = (clan_acc, clan_name) or None, mlen = model length or None."""
    item_id = "B:pfam:" + acc
    f = txt
    ws = lambda s: re.sub(r"\s+", " ", s or "").strip()
    nz = lambda x: "" if (x or "").strip() == "NULL" else ws(x)          # the Pfam database dump writes NULL for an empty field
    fam_id, desc, typ, comment = nz(f["field_2"]), nz(f["field_4"]), nz(f["field_7"]), nz(f["field_8"])
    ver = next((v for t, v in seed_gf if t == "AC"), "")
    head = "Pfam family %s (%s): %s" % (acc, fam_id, desc)
    core = [head]
    if typ: core.append("Type: " + typ)
    if ver and ver != acc: core.append("Accession with version: " + ver)
    if clan and clan[0]: core.append("Clan: %s (%s)" % (clan[0], clan[1]))
    if mlen: core.append("Model length: %d" % mlen)
    if comment: core.append("Comment: " + comment)
    core_chars = sum(len(x) + 1 for x in core)
    # references: consecutive RN/RM/RT/RA/RL lines; only PMID and title are rendered
    refs = []; cur = None
    for t, v in seed_gf:
        if t == "RN": cur = dict(pmid="", title=""); refs.append(cur)
        elif cur is not None and t == "RM": cur["pmid"] = v.strip()
        elif cur is not None and t == "RT": cur["title"] = (cur["title"] + " " + v).strip()
    rrows = [("PMID:" + r["pmid"], 2, ("PMID %s: %s" % (r["pmid"], ws(r["title"]))) if r["title"] else "PMID " + r["pmid"]) for r in refs if r["pmid"]]
    drs = []
    for t, v in seed_gf:
        if t == "DR":
            parts = [x.strip() for x in v.split(";") if x.strip()]
            if parts: drs.append(("DR:" + " ".join(parts), 2, " ".join(parts)))
    wk = [("WK:" + v, 2, v.strip()) for t, v in seed_gf if t == "WK" and v.strip()]
    pi = [("PI:" + v, 2, v.strip().rstrip(";")) for t, v in seed_gf if t == "PI" and v.strip()]
    sel = {}; tot = {}
    for kind, rows, cap in (("ref", rrows, CAPS["ref"]), ("dr", drs, CAPS["dr"]), ("wiki", wk, 4), ("prev", pi, 8)):
        sel[kind], tot[kind] = select(item_id, kind, rows, cap)
    lines = []
    if sel["ref"]: lines.append(("ref", "References: " + " | ".join(r[2] for r in sel["ref"])))
    if sel["dr"]: lines.append(("dr", "Cross-references: " + "; ".join(r[2] for r in sel["dr"]) + "."))
    if sel["wiki"]: lines.append(("wiki", "Wikipedia: " + "; ".join(r[2] for r in sel["wiki"]) + "."))
    if sel["prev"]: lines.append(("prev", "Previous identifiers: " + "; ".join(r[2] for r in sel["prev"]) + "."))
    body_lines = list(core); dropped = {}; used = core_chars
    for kind, text in lines:
        if used + len(text) + 1 <= BUDGET: body_lines.append(text); used += len(text) + 1
        else: dropped[kind] = 1
    body = "\n".join(body_lines) + "\n"
    facets = [("family", acc, 2, head)]
    if comment: facets.append(("definition", acc, 2, "Comment: " + comment))
    if clan and clan[0]: facets.append(("clan", clan[0], 2, "Clan: %s (%s)" % (clan[0], clan[1])))
    for k, rows in sel.items():
        for key, ev, t in rows: facets.append((k, key, ev, t))
    return body, dict(facets=facets, total=tot, kept={k: len(v) for k, v in sel.items()}, dropped=dropped, def_chars=len(comment) + len(desc), name_chars=len(fam_id))


# ---------------------------------------------------------------- GO
SYN_SCOPES = ("EXACT", "BROAD", "NARROW", "RELATED")


def render_go(go_id, name, namespace, obsolete, definition, def_refs, tags):
    """tags = {key: [values]} of the obo stanza."""
    item_id = "B:go:" + go_id
    head = "Gene Ontology term %s: %s" % (go_id, name)
    core = [head, "Namespace: " + (namespace or "").replace("_", " ")]
    if obsolete: core.append("Status: obsolete")
    if definition: core.append("Definition: " + definition)
    if def_refs: core.append("Definition references: " + def_refs)
    comment = " ".join(re.sub(r"\s+", " ", c).strip() for c in tags.get("comment", []))
    if comment: core.append("Comment: " + comment)
    core_chars = sum(len(x) + 1 for x in core)
    syn = []
    for s in tags.get("synonym", []):
        m = re.match(r'^"(.*)"\s+(EXACT|BROAD|NARROW|RELATED)\b', s)
        if m: syn.append((m.group(2) + ":" + m.group(1), 2, (m.group(2).lower(), m.group(1))))
    par = []
    for s in tags.get("is_a", []):
        a, _, n = s.partition(" ! "); par.append(("is_a:" + a.strip(), 2, "is_a %s (%s)" % (a.strip(), n.strip()) if n else "is_a " + a.strip()))
    for s in tags.get("relationship", []):
        a, _, n = s.partition(" ! "); par.append(("rel:" + a.strip(), 2, "%s (%s)" % (a.strip(), n.strip()) if n else a.strip()))
    alt = [("alt:" + s, 2, s) for s in tags.get("alt_id", [])]
    xr = [("xref:" + s, 2, s.strip()) for s in tags.get("xref", [])]
    rep = [("rep:" + s, 2, s) for s in tags.get("replaced_by", [])]
    con = [("con:" + s, 2, s) for s in tags.get("consider", [])]
    sel = {}; tot = {}
    for kind, rows, cap in (("synonym", syn, CAPS["synonym"]), ("parent", par, CAPS["parent"]), ("alt", alt, CAPS["alt"]), ("xref", xr, CAPS["xref"]), ("replaced_by", rep, 8), ("consider", con, 8)):
        sel[kind], tot[kind] = select(item_id, kind, rows, cap)
    lines = []
    if sel["synonym"]:
        by = {}
        for key, ev, (sc, tx) in sel["synonym"]: by.setdefault(sc, []).append(tx)
        for sc in ("exact", "broad", "narrow", "related"):
            if sc in by: lines.append(("synonym", "Synonyms (%s): %s." % (sc, "; ".join(by[sc]))))
    if sel["parent"]: lines.append(("parent", "Parent terms: " + "; ".join(r[2] for r in sel["parent"]) + "."))
    if sel["alt"]: lines.append(("alt", "Alternative identifiers: " + ", ".join(r[2] for r in sel["alt"]) + "."))
    if sel["replaced_by"]: lines.append(("replaced_by", "Replaced by: " + ", ".join(r[2] for r in sel["replaced_by"]) + "."))
    if sel["consider"]: lines.append(("consider", "Consider instead: " + ", ".join(r[2] for r in sel["consider"]) + "."))
    if sel["xref"]: lines.append(("xref", "Cross-references: " + "; ".join(r[2] for r in sel["xref"]) + "."))
    body_lines = list(core); dropped = {}; used = core_chars
    for kind, text in lines:
        if used + len(text) + 1 <= BUDGET: body_lines.append(text); used += len(text) + 1
        else: dropped[kind] = dropped.get(kind, 0) + 1
    body = "\n".join(body_lines) + "\n"
    facets = [("term", go_id, 2, head)]
    if definition: facets.append(("definition", go_id, 2, "Definition: " + definition))
    if comment: facets.append(("comment", go_id, 2, "Comment: " + comment))
    for k, rows in sel.items():
        for key, ev, t in rows: facets.append((k, key, ev, t if isinstance(t, str) else "%s: %s" % t))
    return body, dict(facets=facets, total=tot, kept={k: len(v) for k, v in sel.items()}, dropped=dropped, def_chars=len(definition or "") + len(comment), name_chars=len(name or ""),
                      syn_chars=sum(len(r[2][1]) for r in sel["synonym"]))


# ---------------------------------------------------------------- PubChem
def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def render_pc_source(source_name, description, license_note, license_url):
    item_id = "B:pubchem_annotation_source:" + slug(source_name)
    lines = ["PubChem annotation source: " + source_name, "Description: " + re.sub(r"\s+", " ", description or "").strip()]
    if license_note: lines.append("Licence note given by the source: " + re.sub(r"\s+", " ", license_note).strip())
    if license_url: lines.append("Licence URL: " + license_url.strip())
    return "\n".join(lines) + "\n", dict(def_chars=len(description or ""))


def pc_line(source_name, source_id, name, text_values):
    txt = " ".join(re.sub(r"\s+", " ", t).strip() for t in text_values if isinstance(t, str) and t.strip())
    nm = re.sub(r"\s+", " ", name or "").strip()
    if nm and nm.lower() not in txt.lower(): txt = nm + ": " + txt
    return "- %s %s: %s" % (source_name, source_id, txt), txt


PC_HEAD = "Annotations from PubChem source records (text as given by the source; the source descriptions are in the items B:pubchem_annotation_source:*):\n"
