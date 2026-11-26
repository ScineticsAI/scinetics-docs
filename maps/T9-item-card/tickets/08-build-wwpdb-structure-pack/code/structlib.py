"""T9-08 struct-pack: wwPDB entry anchor (B:pdb:<ID>). Pure functions: parse -> facets -> select/truncate -> render.
Recipe definition: ../recipe-struct-pack.md. No clock, no randomness, no dict-order dependence.
The same functions are used by the bulk builder (build_struct.py, direct parquet reads) and the replayer (replay.py, via ops/l1_v3/reader.py).
"""
import hashlib, re

RECIPE_ID = "struct-pack"
SEED_DEFAULT = 20261111
CAPS = {"entity": 128, "ligand": 32, "uniprot": 64, "literature": 20}
KIND_ORDER = ["entity", "seq", "ligand", "uniprot", "literature", "coord_polymer", "coord_ligand"]
TEXT_BUDGET = 24576            # chars of kept entity/ligand/uniprot/literature lines (spec scale-control rule 3; seq and coordinates excluded)
COORD_CAP = {"coord_polymer": 24576, "coord_ligand": 8192}   # chars of coordinate lines per section (recipe parameter)
EVIDENCE = {"entity": 2, "seq": 1, "ligand": 1, "uniprot": 2, "literature": 2, "coord_polymer": 1, "coord_ligand": 1}
LICENSE_ID = "PERMITTED_INTERNAL_NONCOMMERCIAL:wwpdb"
PROT = ("<|prot_aa_start|>", "<|prot_aa_end|>")
DNA = ("<|dna_seq_start|>", "<|dna_seq_end|>")
RNA = ("<|rna_seq_start|>", "<|rna_seq_end|>")

# ---------------------------------------------------------------- mmCIF mini parser (only wanted categories)
TOK = re.compile(r"""'(?:[^']|'(?=\S))*'(?=\s|$)|"(?:[^"]|"(?=\S))*"(?=\s|$)|\S+""")
WANT = {"struct", "struct_keywords", "citation", "struct_ref", "chem_comp", "pdbx_entity_nonpoly", "entity",
        "entity_src_gen", "entity_src_nat", "entity_src_syn"}


def blocks(text):
    """yield (category, [lines]) for wanted categories; blocks end at a '#' line outside a ';' text field."""
    cur, in_txt = [], False
    for ln in text.split("\n"):
        if in_txt:
            cur.append(ln)
            if ln.startswith(";"):
                in_txt = False
            continue
        if ln.startswith("#"):
            if cur:
                yield cur
            cur = []
            continue
        if ln.startswith(";"):
            in_txt = True
        cur.append(ln)
    if cur:
        yield cur


def tokens(lines):
    out, i, n = [], 0, len(lines)
    while i < n:
        ln = lines[i]
        if ln.startswith(";"):
            buf = [ln[1:]]
            i += 1
            while i < n and not lines[i].startswith(";"):
                buf.append(lines[i]); i += 1
            out.append(("t", "\n".join(buf)))
            i += 1
            continue
        for m in TOK.finditer(ln):
            s = m.group()
            if s[0] in "'\"" and len(s) >= 2 and s[-1] == s[0]:
                out.append(("q", s[1:-1]))
            else:
                out.append(("u", s))
        i += 1
    return out


def parse(text):
    """-> {category: [ {item: value or None} ]} for WANT categories."""
    res = {}
    for b in blocks(text):
        first = next((l for l in b if l.strip()), "")
        if first.startswith("loop_"):
            body = b[b.index(first) + 1:]
            loop = True
        else:
            body, loop = b, False
        m = re.match(r"_([A-Za-z0-9_]+)\.", next((l for l in body if l.startswith("_")), ""))
        if not m or m.group(1) not in WANT:
            continue
        cat = m.group(1)
        tk = tokens(body)
        rows = []
        if loop:
            names, i = [], 0
            while i < len(tk) and tk[i][0] == "u" and tk[i][1].startswith("_"):
                names.append(tk[i][1].split(".", 1)[1]); i += 1
            vals = [None if (k == "u" and v in ("?", ".")) else v for k, v in tk[i:]]
            nn = len(names)
            for j in range(0, len(vals) - nn + 1, nn):
                rows.append(dict(zip(names, vals[j:j + nn])))
        else:
            d, i = {}, 0
            while i + 1 < len(tk):
                if tk[i][0] == "u" and tk[i][1].startswith("_"):
                    k, v = tk[i + 1]
                    d[tk[i][1].split(".", 1)[1]] = None if (k == "u" and v in ("?", ".")) else v
                    i += 2
                else:
                    i += 1
            rows.append(d)
        res.setdefault(cat, []).extend(rows)
    return res


def ws(s):
    return re.sub(r"\s+", " ", s).strip() if s is not None else ""


# ---------------------------------------------------------------- facets
def split_bucket(ns, val):
    return int(hashlib.sha256(("item-split|%s:%s" % (ns, val)).encode()).hexdigest()[:8], 16) % 10000


def sel_hash(seed, item_id, kind, key):
    return hashlib.sha256(("%s|%s|%s|%s" % (seed, item_id, kind, key)).encode()).hexdigest()


def seq_bounds(poly_type):
    p = (poly_type or "").lower()
    if p.startswith("polypeptide"):
        return PROT
    if p == "polydeoxyribonucleotide":
        return DNA
    if p == "polyribonucleotide":
        return RNA
    return ("", "")


def seq_unit(poly_type):
    p = (poly_type or "").lower()
    return "aa" if p.startswith("polypeptide") else "nt"


def make_candidates(main, cif, pdb):
    """all candidate facets before selection: list of dict(kind, key, render_key, evidence, text, ...). main: L1 main row dict."""
    C = []
    ents = {e["id"]: e for e in (main.get("src_entities") or [])}
    eparse = {r["id"]: r for r in cif.get("entity", [])}
    ref_by_ent = {}
    for r in cif.get("struct_ref", []):
        ref_by_ent.setdefault(r.get("entity_id"), []).append(r)
    org = {}
    for cat, col in (("entity_src_gen", "pdbx_gene_src_scientific_name"), ("entity_src_nat", "pdbx_organism_scientific"), ("entity_src_syn", "organism_scientific")):
        for r in cif.get(cat, []):
            if r.get(col) and r.get("entity_id"):
                org.setdefault(r["entity_id"], set()).add(ws(r[col]))
    n_chain = {}
    for c in (main.get("chains") or []):
        n_chain[c["entity_id"]] = n_chain.get(c["entity_id"], 0) + 1
    for eid in sorted(ents, key=lambda x: (len(x), x)):
        e = ents[eid]
        if e["type"] != "polymer":
            continue
        seq = re.sub(r"\s+", "", e.get("seq_can") or "")
        pe = eparse.get(eid, {})
        parts = [e.get("poly_type") or "polymer"]
        nm = e.get("pdbx_number_of_molecules")
        if nm:
            parts.append("%s cop%s" % (nm, "y" if nm == "1" else "ies"))
        if e.get("pdbx_strand_id"):
            parts.append("chains " + e["pdbx_strand_id"])
        line = "- Entity %s (%s): %s" % (eid, ", ".join(parts), ws(e.get("pdbx_description")) or "unnamed")
        if pe.get("pdbx_ec"):
            line += "; EC " + ws(pe["pdbx_ec"])
        if org.get(eid):
            line += "; source organism: " + ", ".join(sorted(org[eid]))
        ek = "%06d|%s" % (int(eid) if eid.isdigit() else 0, eid)
        C.append(dict(kind="entity", key=eid, render_key=ek, text=line, poly_type=e.get("poly_type"), has_seq=bool(seq)))
        if seq:
            b0, b1 = seq_bounds(e.get("poly_type"))
            C.append(dict(kind="seq", key=eid, render_key=ek, text="  Sequence (%d %s): %s%s%s" % (len(seq), seq_unit(e.get("poly_type")), b0, seq, b1),
                          seq=seq, poly_type=e.get("poly_type"), line_for_hash="%s%s%s" % (b0, seq, b1)))
    cc = {r["id"]: r for r in cif.get("chem_comp", [])}
    for r in cif.get("pdbx_entity_nonpoly", []):
        eid, comp = r.get("entity_id"), r.get("comp_id")
        e = ents.get(eid, {})
        if comp in ("HOH", "DOD") or e.get("type") == "water":
            continue
        c = cc.get(comp, {})
        name = ws(r.get("name") or c.get("name"))
        line = "- %s (%s): %s" % (comp, ws(c.get("formula")) or "formula n/a", name or "unnamed")
        nm = e.get("pdbx_number_of_molecules")
        if nm:
            line += "; %s cop%s" % (nm, "y" if nm == "1" else "ies")
        ek = "%06d|%s" % (int(eid) if (eid or "").isdigit() else 0, eid)
        C.append(dict(kind="ligand", key=eid, render_key=ek, text=line, comp=comp))
    for r in cif.get("struct_ref", []):
        if (r.get("db_name") or "").upper() != "UNP" or not r.get("pdbx_db_accession"):
            continue
        rid = r.get("id") or ""
        eid = r.get("entity_id") or ""
        ek = "%06d|%s" % (int(eid) if eid.isdigit() else 0, rid.rjust(6, "0"))
        C.append(dict(kind="uniprot", key=rid, render_key=ek, text="- Entity %s: UniProt %s (%s)" % (eid, r["pdbx_db_accession"], ws(r.get("db_code"))),
                      uniprot=r["pdbx_db_accession"], entity_id=eid))
    for r in cif.get("citation", []):
        cid = r.get("id") or ""
        pm, doi = r.get("pdbx_database_id_PubMed"), r.get("pdbx_database_id_DOI")
        title = ws(r.get("title"))
        if not (pm or doi or title):
            continue
        head = ("PMID %s" % pm) if pm else (("DOI %s" % doi) if doi else "Citation")
        line = "- %s: %s" % (head, title or "untitled")
        jx = " ".join(x for x in (ws(r.get("journal_abbrev")), ws(r.get("year"))) if x)
        ex = [x for x in (jx, ("DOI " + doi) if (doi and pm) else "") if x]
        if ex:
            line += " (" + "; ".join(ex) + ")"
        C.append(dict(kind="literature", key=cid, render_key=("0" if cid == "primary" else "1") + "|" + cid, text=line, pmid=pm, doi=doi))
    return C


def select(cands, seed, item_id):
    """deterministic cap + budget. returns (kept list in render order, totals{kind}, kept{kind}, truncated bool, dropped list)"""
    totals, kept = {}, {}
    chosen = []
    trunc = False
    byk = {}
    for c in cands:
        byk.setdefault(c["kind"], []).append(c)
    for k in KIND_ORDER:
        L = byk.get(k, [])
        totals[k] = len(L)
        if k in CAPS and len(L) > CAPS[k]:
            L = sorted(L, key=lambda c: (EVIDENCE[k], sel_hash(seed, item_id, k, c["key"])))[:CAPS[k]]
            trunc = True
        chosen += [dict(c, evidence=EVIDENCE[k]) for c in sorted(L, key=lambda c: (c["render_key"], c["key"]))]
    # seq follows its entity
    ent_kept = {c["key"] for c in chosen if c["kind"] == "entity"}
    chosen = [c for c in chosen if c["kind"] != "seq" or c["key"] in ent_kept]
    # char budget for text kinds, in render order, later shorter facets still tried (spec rule 3)
    used, final = 0, []
    for k in KIND_ORDER:
        for c in [c for c in chosen if c["kind"] == k]:
            if k in ("entity", "ligand", "uniprot", "literature"):
                if used + len(c["text"]) + 1 > TEXT_BUDGET:
                    trunc = True
                    continue
                used += len(c["text"]) + 1
            final.append(c)
    ent_kept = {c["key"] for c in final if c["kind"] == "entity"}
    final = [c for c in final if c["kind"] != "seq" or c["key"] in ent_kept]
    for k in KIND_ORDER:
        kept[k] = sum(1 for c in final if c["kind"] == k)
    return final, totals, kept, trunc


# ---------------------------------------------------------------- coordinates
def coord_sections(main, atoms):
    """atoms: dict of column lists (record_type, model, element, atom_name, alt_id, label_comp_id, label_asym_id, label_seq_id, x, y, z), file order.
    Returns {'coord_polymer': [lines], 'coord_ligand': [lines]} (all lines, before the char cap). Model = smallest model number of the record;
    alt_id: blank or the first alt_id of the atom position (lowest letter) -- here: blank or 'A'."""
    dec = main.get("coord_decimals")
    dec = 3 if dec is None else int(dec)
    sc = 10.0 ** dec
    fmt = "%%.%df" % dec
    ents = {e["id"]: e for e in (main.get("src_entities") or [])}
    kind_of = {}
    for c in (main.get("chains") or []):
        e = ents.get(c["entity_id"], {})
        if c["entity_type"] == "polymer":
            p = (e.get("poly_type") or "").lower()
            kind_of[c["label_asym_id"]] = "prot" if p.startswith("polypeptide") else "na"
        elif c["entity_type"] in ("non-polymer", "branched"):
            kind_of[c["label_asym_id"]] = "lig"
    def xyz(i):
        o = []
        for c in ("x", "y", "z"):
            v = atoms[c][i]
            if v is not None:
                o.append(fmt % (v / sc))
            else:
                t = atoms["fmt_%s_text" % c][i]
                try:
                    o.append(fmt % float(t))
                except (TypeError, ValueError):
                    o.append("?")
        return " ".join(o)

    def seqid(i):
        v = atoms["label_seq_id"][i]
        return str(v) if v is not None else (atoms["fmt_label_seq_id_text"][i] or ".")

    mdl = atoms["model"]
    m0 = min(m for m in mdl if m is not None) if any(m is not None for m in mdl) else None
    poly, lig = {}, {}
    order_p, order_l = [], []
    n = len(mdl)
    for i in range(n):
        if mdl[i] != m0:
            continue
        a = atoms["alt_id"][i]
        if a not in (None, "", "A", "."):
            continue
        asym = atoms["label_asym_id"][i]
        k = kind_of.get(asym)
        if k is None:
            continue
        nm = atoms["atom_name"][i]
        if k == "prot" and nm == "CA" or k == "na" and nm == "C4'":
            poly.setdefault(asym, []).append("%s %s %s %s" % (asym, atoms["label_comp_id"][i], seqid(i), xyz(i)))
            if asym not in order_p:
                order_p.append(asym)
        elif k == "lig" and (atoms["element"][i] or "") != "H":
            lig.setdefault(asym, []).append("%s %s %s %s" % (asym, atoms["label_comp_id"][i], nm, xyz(i)))
            if asym not in order_l:
                order_l.append(asym)
    chain_rank = {c["label_asym_id"]: j for j, c in enumerate(main.get("chains") or [])}
    sp = [l for a in sorted(poly, key=lambda a: chain_rank.get(a, 1 << 30)) for l in poly[a]]
    sl = [l for a in sorted(lig, key=lambda a: chain_rank.get(a, 1 << 30)) for l in lig[a]]
    return {"coord_polymer": sp, "coord_ligand": sl, "model": m0}


ATOM_COLS = ["record_id", "record_type", "model", "element", "atom_name", "alt_id", "label_comp_id", "label_asym_id", "label_seq_id", "x", "y", "z", "fmt_x_text", "fmt_y_text", "fmt_z_text", "fmt_label_seq_id_text"]


def filter_atoms(t):
    """arrow table of atoms -> rows that can matter for the coordinate facets (CA / C4' / non-water HETATM). Shared by builder and replayer."""
    import pyarrow as pa, pyarrow.compute as pc
    nm = pc.is_in(t["atom_name"].cast(pa.string()), value_set=pa.array(["CA", "C4'"]))
    het = pc.equal(t["record_type"].cast(pa.string()), "HETATM")
    notw = pc.invert(pc.is_in(t["label_comp_id"].cast(pa.string()), value_set=pa.array(["HOH", "DOD"])))
    return t.filter(pc.or_(nm, pc.and_(het, notw)))


def cap_lines(lines, cap):
    """keep leading whole lines while sum(len+1) <= cap. returns kept list."""
    used, out = 0, []
    for l in lines:
        if used + len(l) + 1 > cap:
            break
        used += len(l) + 1
        out.append(l)
    return out


# ---------------------------------------------------------------- render
def header_lines(main, cif, pdb):
    st = (cif.get("struct") or [{}])[0]
    kw = (cif.get("struct_keywords") or [{}])[0]
    title = ws(st.get("title")) or "untitled"
    L = ["PDB entry %s: %s" % (pdb, title)]
    if kw.get("pdbx_keywords"):
        L.append("Classification: " + ws(kw["pdbx_keywords"]))
    if kw.get("text"):
        L.append("Keywords: " + ws(kw["text"]))
    meth = ws(main.get("method")) or "unknown"
    res = main.get("resolution_text")
    s = "Method: %s" % meth
    if res:
        s += "; resolution %s A" % res
    s += "; deposited %s; released %s" % (main.get("deposit_date") or "n/a", main.get("release_date") or "n/a")
    L.append(s)
    return L


def line_sha(l):
    return hashlib.sha256(l.encode()).hexdigest()


def render(main, cif, pdb, final, coord_kept, withhold_seq_coord=False, drop=frozenset()):
    """final: kept facets (render order). coord_kept: {'coord_polymer': [lines], 'coord_ligand': [lines]} already capped.
    withhold_seq_coord: recipe version 2 (protected): no seq and no coordinate facets.
    drop: sha256 of single text lines (header lines or facet lines) that a protected-text exact hit makes the patch omit (recipe version 2 only)."""
    L = [l for l in header_lines(main, cif, pdb) if line_sha(l) not in drop]
    final = [c for c in final if line_sha(c["text"]) not in drop]
    ent = [c for c in final if c["kind"] == "entity"]
    seqs = {c["key"]: c for c in final if c["kind"] == "seq"}
    if ent:
        L.append("Polymer entities:")
        for c in ent:
            L.append(c["text"])
            if c["key"] in seqs and not withhold_seq_coord:
                L.append(seqs[c["key"]]["text"])
    for kind, title in (("ligand", "Ligands and ions:"), ("uniprot", "UniProt references:"), ("literature", "Literature:")):
        xs = [c for c in final if c["kind"] == kind]
        if xs:
            L.append(title)
            L += [c["text"] for c in xs]
    if not withhold_seq_coord:
        for kind, head, tot in (("coord_polymer", "Backbone coordinates (model %s, Angstrom; CA of protein residues, C4' of nucleotides; chain, residue, label_seq_id, x y z):", "total_polymer"),
                                ("coord_ligand", "Ligand coordinates (model %s, Angstrom; non-hydrogen atoms; chain, residue, atom, x y z):", "total_ligand")):
            ls = coord_kept.get(kind)
            if ls:
                L.append(head % coord_kept["model"])
                L += ls
                if coord_kept[tot] > len(ls):
                    L.append("(%d more lines omitted)" % (coord_kept[tot] - len(ls)))
    return "\n".join(L) + "\n"
