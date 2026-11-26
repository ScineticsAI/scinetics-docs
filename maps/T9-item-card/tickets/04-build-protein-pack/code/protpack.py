#!/usr/bin/env python3
"""T9-04 protein pack: L1 v3 UniProt record (+children) -> facets -> truncation -> prot-pack v1 body.

Pure functions, no clock, no randomness. Rendering is delegated to the reference renderer of T9-02
(maps/T9-item-card/tickets/02-item-spec/render_items.py), loaded by path and hashed.
"""
import hashlib, importlib.util, json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF = HERE.parent.parent / "02-item-spec" / "render_items.py"
_spec = importlib.util.spec_from_file_location("render_items_ref", REF)
RI = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(RI)
RECIPE_CODE_SHA256 = hashlib.sha256(REF.read_bytes()).hexdigest()

CAPS = {"seq": 1, "annot": 1, "location": 8, "feature": 64, "go": 64, "domain": 32, "interaction": 32,
        "reaction": 16, "structure": 16, "ligand": 32, "literature": 20, "crossref": 48, "cluster_member": 16}
ORDER = RI.PROT_ORDER
CHAR_BUDGET = 24576
LINE_KINDS = {"location", "feature", "go", "domain", "literature", "crossref"}   # kinds with a row format in recipe 1

FEATURE_KEEP = {"TRANSMEM", "REGION", "COMPBIAS", "DOMAIN", "MOTIF", "SIGNAL", "ZN_FING", "DNA_BIND", "REPEAT",
                "ACT_SITE", "BINDING", "SITE", "TOPO_DOM", "INTRAMEM", "PEPTIDE", "PROPEP", "TRANSIT", "COILED",
                "LIPID", "CARBOHYD", "DISULFID", "CROSSLNK", "MOD_RES"}
DOMAIN_DB = {"InterPro", "Pfam"}
CROSSREF_DB = {"AlphaFoldDB", "EMBL", "RefSeq", "GeneID", "KEGG", "Ensembl", "HGNC", "MGI", "FlyBase", "SGD",
               "WormBase", "TAIR", "MIM", "CTD", "PIR", "OrthoDB", "STRING"}
GO_EXPERIMENTAL = {"EXP", "IDA", "IPI", "IMP", "IGI", "IEP", "HTP", "HDA", "HMP", "HGI", "HEP"}
ECO_CURATED = {"ECO:0000269", "ECO:0000303", "ECO:0000305", "ECO:0000250", "ECO:0000244", "ECO:0000312", "ECO:0000313"}

# license registry: dataset -> (license_id, class, strictness). Unregistered source = HOLD (no registry row exists).
LICENSE = {"uniprot-swiss-prot": ("cc-by-4.0", "ALLOW", 1), "uniprot-trembl": ("cc-by-4.0", "ALLOW", 1),
           "uniref50": ("cc-by-4.0", "ALLOW", 1)}
UNREGISTERED = ("UNREGISTERED", "HOLD", 9)


def lic(dataset, kind, override=None):
    if override and (dataset, kind) in override:
        return override[(dataset, kind)]
    return LICENSE.get(dataset, UNREGISTERED)


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def split_of(ns, value):
    b = int(sha("item-split|%s:%s" % (ns, value))[:8], 16) % 10000
    return "test" if b < 50 else ("dev" if b < 100 else "train")


def cc_blocks(cc_lines):
    """CC lines (ordered text) -> list of (topic, text)."""
    blocks, cur = [], None
    for t in cc_lines:
        if t.startswith("-!- "):
            if cur:
                blocks.append(cur)
            topic, _, rest = t[4:].partition(":")
            cur = [topic.strip(), rest.strip()]
        elif t.startswith("---"):
            if cur:
                blocks.append(cur)
            cur = None
        elif cur is not None:
            cur[1] += "\n" + t
    if cur:
        blocks.append(cur)
    return [(a, b) for a, b in blocks]


def name_of(desc, entry_name):
    for tag in ("RecName: Full=", "SubName: Full=", "AltName: Full="):
        i = desc.find(tag)
        if i >= 0:
            s = desc[i + len(tag):]
            s = re.split(r";\s|;$|\s\{ECO", s)[0]
            return s.strip()
    return entry_name


def gene_of(gn):
    m = re.search(r"Name=([^;{]+)", gn or "")
    return m.group(1).strip() if m else None


def feat_note(q):
    m = re.search(r'/note="(.*?)"(?:\n/|$)', q or "", re.S)
    if m:
        return re.sub(r"\s+", " ", m.group(1)).strip()
    m = re.search(r'/ligand="(.*?)"(?:\n/|$)', q or "", re.S)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def feat_ev(q, reviewed):
    m = re.search(r"/evidence=\"?([^\"\n]+)", q or "")
    if not m:
        return 2 if reviewed else 3
    codes = re.findall(r"ECO:\d+", m.group(1))
    return 2 if any(c in ECO_CURATED for c in codes) else 3


def parse_loc(loc):
    m = re.fullmatch(r"[<>?]?(\d+)(?:\.\.[<>?]?(\d+))?", loc.strip())
    if not m:
        return None
    a = int(m.group(1))
    return a, int(m.group(2)) if m.group(2) else a


def refs_from_lines(rows):
    """rows: ordered (tag, text) for tags RN/RX/RT -> list of (pmid, title)."""
    out, cur = [], None
    for tag, text in rows:
        if tag == "RN":
            if cur:
                out.append(cur)
            cur = {"pmid": None, "rt": []}
        elif cur is not None and tag == "RX":
            m = re.search(r"PubMed=(\d+)", text)
            if m:
                cur["pmid"] = m.group(1)
        elif cur is not None and tag == "RT":
            cur["rt"].append(text)
    if cur:
        out.append(cur)
    res = []
    for c in out:
        if c["pmid"] and c["rt"]:
            t = "\n".join(c["rt"]).strip()
            t = re.sub(r';$', '', t).strip().strip('"')
            if t:
                res.append((c["pmid"], t))
    return res


def make_facets(rec, feats, cc, refs, xrefs, dataset, override=None):
    """-> list of candidate facets (dict: kind,key,payload,render_key,ev,state,license)."""
    reviewed = rec["src_status"] == "Reviewed"
    base = 2 if reviewed else 3
    F = []

    def add(kind, key, payload, rk, ev):
        l = lic(dataset, kind, override)
        F.append({"facet_kind": kind, "key": key, "payload": payload, "render_key": rk, "ev": ev,
                  "lic": l, "state": "rendered" if l[1] == "ALLOW" else "withheld_license"})

    add("seq", "seq", {"length": rec["length"], "sequence": rec["sequence"]}, "", base)
    add("annot", "annot", {"name": name_of(rec["description"] or "", rec["entry_name"]), "entry_name": rec["entry_name"],
                           "status": rec["src_status"], "organism": rec["organism"] or "", "taxid": rec["taxid"] or "",
                           "gene": gene_of(rec["src_gene_names"]), "keywords": rec["src_keywords"] or ""}, "", base)
    for i, (topic, text) in enumerate(cc):
        if topic == "SUBCELLULAR LOCATION":
            t = text.split("Note=")[0].strip()
            if t:
                add("location", "cc%d" % i, {"text": t}, str(i), 3 if "ECO:0000255" in t or "ECO:0000256" in t else base)
        elif topic == "CATALYTIC ACTIVITY":
            add("reaction", "cc%d" % i, {"text": text}, str(i), base)
    for k, (key, loc, q) in enumerate(feats):
        if key not in FEATURE_KEEP:
            continue
        p = parse_loc(loc or "")
        note = feat_note(q)
        if p is None or not note:
            continue
        add("feature", "%s|%s|%s" % (key, loc, note), {"type": key, "start": p[0], "end": p[1], "note": note},
            "%09d" % p[0], feat_ev(q, reviewed))
    seen = set()
    for db, i, rest in xrefs:
        if db == "GO":
            m = re.match(r"([CFP]):(.*?);\s*([A-Z]+)", rest or "")
            if m and i not in seen:
                seen.add(i)
                add("go", i, {"id": i, "aspect": m.group(1), "term": m.group(2).strip(), "code": m.group(3)}, i,
                    2 if m.group(3) in GO_EXPERIMENTAL else 3)
        elif db in DOMAIN_DB:
            nm = (rest or "").split(";")[0].strip().rstrip(".")
            add("domain", "%s:%s" % (db, i), {"db": db, "id": i, "name": nm}, "%s:%s" % (db, i), base)
        elif db == "PDB":
            add("structure", i, {"id": i}, i, 1)
        elif db in CROSSREF_DB:
            add("crossref", "%s|%s" % (db, i), {"db": db, "id": i}, db, base)
    for pmid, title in refs:
        add("literature", pmid, {"pmid": pmid, "title": title}, "%012d" % int(pmid), base)
    return F


def frag_len(f):
    """character length of the rendered line(s) of a facet (approximate budget unit = length of its row text)."""
    p, k = f["payload"], f["facet_kind"]
    if k == "annot":
        return len(p["name"]) + len(p["keywords"]) + len(p["organism"]) + 60
    if k == "location":
        return len(RI.eco(p["text"])) + 2
    if k == "feature":
        return len(p["note"]) + 24
    if k == "go":
        return len(p["term"]) + 24
    if k == "domain":
        return len(p["name"]) + len(p["id"]) + 14
    if k == "literature":
        return len(RI.ws(p["title"])) + 16
    if k == "crossref":
        return len(p["id"]) + len(p["db"]) + 3
    return 0


def truncate(facets, item_id, seed):
    """Spec 'Scale control': drop withheld, cap per kind by (ev, sha256(seed|item|kind|key)), then 24,576-char budget."""
    total, kept = {}, {}
    rendered = [f for f in facets if f["state"] == "rendered"]
    by = {}
    for f in rendered:
        by.setdefault(f["facet_kind"], []).append(f)
    out = []
    used = 0
    for kind in ORDER:
        cand = by.get(kind, [])
        if not cand:
            continue
        total[kind] = len(cand)
        cand.sort(key=lambda f: (f["ev"], sha("%s|%s|%s|%s" % (seed, item_id, kind, f["key"]))))
        sel = cand[:CAPS[kind]]
        if kind == "annot":          # required: counted in the budget, never dropped
            keep = sel
            used += frag_len(sel[0])
        elif kind in ("seq", "structure", "reaction", "ligand", "interaction", "cluster_member"):
            keep = sel
        else:
            keep = []
            for f in sel:
                n = frag_len(f)
                if used + n <= CHAR_BUDGET:
                    used += n
                    keep.append(f)
        kept[kind] = len(keep)
        out += keep
    return out, total, kept


def render(item_row, kept):
    facets = []
    for i, f in enumerate(kept):
        facets.append({"facet_idx": i, "facet_kind": f["facet_kind"], "state": "rendered",
                       "render_key": f["render_key"], "payload": f["payload"]})
    return RI.render_prot_pack_v1(item_row, facets)


def fragment(f):
    """Text of the rows a facet renders (mirrors render_items.render_prot_pack_v1 lines). '' = kind has no row format."""
    p, k = f["payload"], f["facet_kind"]
    if k == "seq":
        return RI.PROT_BEGIN + p["sequence"] + RI.PROT_END
    if k == "annot":
        return json.dumps(p, sort_keys=True, ensure_ascii=False)
    if k == "location":
        return RI.eco(p["text"]).rstrip(".")
    if k == "feature":
        return "- %s %d..%d: %s" % (RI.FEATURE_LABEL.get(p["type"], p["type"]), p["start"], p["end"], p["note"])
    if k == "go":
        return "- %s %s (%s; %s)" % (p["id"], p["term"], p["aspect"], p["code"])
    if k == "domain":
        return "- %s %s %s" % (p["db"], p["id"], p["name"])
    if k == "literature":
        return "- PMID %s: %s" % (p["pmid"], RI.ws(p["title"]))
    if k == "crossref":
        return "%s %s" % (p["db"], p["id"])
    return ""
