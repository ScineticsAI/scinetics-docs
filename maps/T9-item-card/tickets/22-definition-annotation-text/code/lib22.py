"""T9-22 shared helpers: source units, text cleaning, parsers. Pure functions (no clock, no randomness)."""
import glob, os, re
import pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1); pa.set_io_thread_count(1)

V2 = "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/"
L1 = "/nas/nas2/users/wzc/datasets"
UNIT = {
    "interpro": L1 + "/source-1b5a15586ce7/l1/20261103-xml-go-v2/input-37b8f4aea38493f5b335",
    "pfam_clans": L1 + "/source-0975d15c28a0/l1/20261101-slim-v1/input-c4ed50441e353b7f",
    "pfam_hmmdat": L1 + "/source-0975d15c28a0/l1/20261102-pfam/input-59ef243b62bc243e829b",
    "pfam_hmm": L1 + "/source-0975d15c28a0/l1/20261102-pfam/input-771b86251ff338c3f2e6",
    "pfam_seed": L1 + "/source-0975d15c28a0/l1/20261102-pfam/input-27cf7245e0ac287a1250",
    "pfam_txt": L1 + "/source-0975d15c28a0/l1/20261102-pfam-slim-v1/input-b67449cb2a8235fe8404",
    "pfam_version": L1 + "/source-0975d15c28a0/l1/20261102-pfam/input-17c843e2aee9e7f3b916",
    "go_obo": L1 + "/source-545bc49813eb/l1/20261103-xml-go/input-bb4e079e2c9ea9126293",
    "go_owl": L1 + "/source-545bc49813eb/l1/20261103-xml-go/input-c38413c4213b0cb2cfe1",
}
PCDS = "pubchem-description-text"
OUTROOT = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-22-defn-text-20261112"
SEED = 20261112


def files(unit):
    return sorted(glob.glob(unit + "/records/*.parquet"))


def iter_unit(unit, columns=None):
    """yield (ordinal, record_id, payload dict, raw bytes|None) over a unit in part/row-group order; row index inside the unit = running count."""
    for f in files(unit):
        pf = pq.ParquetFile(f)
        for g in range(pf.metadata.num_row_groups):
            t = pf.read_row_group(g, columns=columns or ["ordinal", "record_id", "payload", "raw_record"])
            o = t["ordinal"].to_pylist(); r = t["record_id"].to_pylist(); p = t["payload"].to_pylist(); w = t["raw_record"].to_pylist()
            for i in range(len(o)):
                yield o[i], r[i], p[i], w[i]


def ws(s):
    return re.sub(r"\s+", " ", s or "").strip()


# ---- InterPro: abstract_text keeps the places where <cite> tags were removed as bracket groups of only whitespace/commas
CITE_EMPTY = re.compile(r"\s*\[[\s,;]*\]")


def clean_abstract(a):
    return ws(CITE_EMPTY.sub("", a or ""))


# ---- GO obo
DEF_RE = re.compile(r'^"(.*)"\s*\[(.*)\]\s*$', re.S)


def split_def(d):
    m = DEF_RE.match(d or "")
    if not m:
        return ws((d or "").strip('"')), ""
    return ws(m.group(1).replace('\\"', '"')), ws(m.group(2))


SYN_RE = re.compile(r'^"(.*)"\s+(EXACT|BROAD|NARROW|RELATED)\b')


def go_tags(tags):
    out = {}
    for t in tags or []:
        out.setdefault(t["key"], []).append(t["value"])
    return out


# ---- Pfam seed header
def seed_header(raw):
    """Stockholm seed record -> (list of (tag, text) from the leading '#=GF' lines up to 'SQ', header bytes, bytes of the rest)."""
    txt = raw.decode("utf-8", "replace") if isinstance(raw, (bytes, bytearray)) else raw
    gf = []; hb = 0
    for ln in txt.split("\n"):
        if ln.startswith("# STOCKHOLM"):
            continue
        if not ln.startswith("#=GF "):
            break
        tag, _, val = ln[5:].partition(" ")
        if tag == "SQ":
            break
        gf.append((tag, val.strip())); hb += len(ln.encode()) + 1
    return gf, hb, len(txt.encode()) - hb


# ---- InterPro abstract from the entry XML in `raw_record` (the payload field `abstract_text` flattens the inline tags with pretty-print whitespace: "Ca 2+ -dependent", "( )")
import xml.etree.ElementTree as ET
_L_TIGHT, _R_TIGHT, _BLOCK = "\ue000", "\ue001", "\ue002"


def _inline(e):
    s = e.text or ""
    for c in e:
        s += _child(c) + (c.tail or "")
    return s


def _child(c):
    t = c.tag.lower()
    if t == "cite": return ""
    if t == "db_xref": return c.get("dbkey") or ""
    if t in ("sup", "sub"): return _L_TIGHT + _inline(c) + _R_TIGHT
    if t in ("p", "pre", "ul", "ol"): return _BLOCK + _inline(c) + _BLOCK
    if t == "li": return _BLOCK + "- " + _inline(c) + _BLOCK
    return _inline(c)


def _tidy(s):
    s = ws(s)
    s = re.sub(r"\s*" + _L_TIGHT, "", s)
    s = re.sub(_R_TIGHT + r"\s+(?=[-,.;:)\]])", "", s)
    s = s.replace(_R_TIGHT, "")
    s = re.sub(r"\s*\[[\s,;]*\]", "", s)
    s = re.sub(r"\(\s+", "(", s); s = re.sub(r"\s+([),.;:])", r"\1", s)
    return ws(s)


def abstract_from_xml(raw):
    """-> abstract text: every paragraph, list item and <pre> block on its own line (list items start with "- "), inline sup/sub tight, cite markers dropped, db_xref replaced by its key.
    Returns None if the XML cannot be parsed."""
    try:
        root = ET.fromstring(raw)
    except ET.ParseError:
        return None
    ab = root.find("abstract")
    if ab is None: return ""
    return "\n".join(x for x in (_tidy(part) for part in _inline(ab).split(_BLOCK)) if x)


# ---- protected PDB ids written into a text (screen-v1 only checks the contexts "PDB entry <id>" / "pdb_id: <id>"): a bare 4-character token with a digit first and a letter inside,
# not glued to letters, digits or hyphens (UUID segments are not ids), that is in the protected id set.
PDBTOK = re.compile(r"(?<![A-Za-z0-9-])([0-9][A-Za-z0-9]{3})(?![A-Za-z0-9-])")


def pdb_token_hits(text, pdb_ids):
    return sorted({m.lower() for m in PDBTOK.findall(text) if re.search(r"[A-Za-z]", m) and m.lower() in pdb_ids})
