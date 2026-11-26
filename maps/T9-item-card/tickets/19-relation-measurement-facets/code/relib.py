"""T9-19 recipe code (pure functions, no clock, no randomness). Recipes: appended sections `ligand_affinity` and `bdb_measure` (cpd-pack, pubchem_cid),
own entries `rel-pack` v1 with templates `aseq` (anchor_ns aseq_seq) and `stab` (anchor_ns stab_domain). Row text is rendered from source fields only;
floats are formatted by fixed rules; nothing is typed from memory."""
import hashlib, json, os
SEED = 20261112
RECIPE_SHA = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()
B0, B1 = "<|prot_aa_start|>", "<|prot_aa_end|>"
APPEND_CAP = 32            # lines per appended section
APPEND_BUDGET = 16384      # characters of one appended section (header + lines)
PAGE_BUDGET = 16384        # characters of the lines of one own-entry page
HDR = {
    "ligand_affinity": "Protein-ligand binding affinity (jglaser binding_affinity; values as reported by the dataset, source assays not stated):\n",
    "bdb_measure": "More BindingDB measurements for this compound (not in the activity list above; BindingDB, measured):\n",
}


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode("utf-8")).hexdigest()


def ws(s):
    return " ".join(str(s).split())


def fnum(x, fmt):
    try:
        return fmt % float(x)
    except (TypeError, ValueError):
        return None


def line_ligand(seq, aff_um, neglog):
    p = ["- %s%s%s (%d aa): affinity %s uM" % (B0, seq, B1, len(seq), fnum(aff_um, "%.6g"))]
    n = fnum(neglog, "%.4f")
    if n is not None: p.append("; -log10(affinity in M) " + n)
    return "".join(p)


def line_bdb(r, level):
    t = ws(r["Target Name"]) or "unnamed target"
    s = "- " + t
    org = ws(r["Target Source Organism According to Curator or DataSource"])
    if org: s += " (" + org + ")"
    nch = r["Number of Protein Chains in Target (>1 implies a multichain complex)"]
    if nch == "1" and r["UniProt (SwissProt) Primary ID of Target Chain 1"]: s += "; UniProt " + r["UniProt (SwissProt) Primary ID of Target Chain 1"]
    elif nch and nch != "1": s += "; multichain target (%s chains)" % nch
    ms = []
    for ty in ("Ki", "IC50", "Kd", "EC50"):
        if r[ty + " (nM)"]: ms.append("%s %s nM" % (ty, r[ty + " (nM)"]))
    if r["kon (M-1-s-1)"]: ms.append("kon %s M-1 s-1" % r["kon (M-1-s-1)"])
    if r["koff (s-1)"]: ms.append("koff %s s-1" % r["koff (s-1)"])
    s += ": " + "; ".join(ms)
    if r["pH"]: s += "; pH " + ws(r["pH"])
    if r["Temp (C)"]: s += "; temperature " + ws(r["Temp (C)"]) + " C"
    if r["PMID"]: s += "; PMID " + ws(r["PMID"])
    if r["Article DOI"]: s += "; DOI " + ws(r["Article DOI"])
    if level == "connectivity-only": s += " [match on the connectivity layer only: the stereo layer of the BindingDB structure differs from this compound]"
    return s


def order_key(item_id, kind, row_key):
    return sha("%s|%s|%s|%s" % (SEED, item_id, kind, row_key))


def select_append(item_id, kind, rows):
    """rows: list of (row_key, line). Returns (kept [(row_key,line)], dropped {row_key: reason}). Identical lines: the lowest row_key stays (others duplicate_row).
    Cap APPEND_CAP by hash order, then the character budget in the same order; kept lines are written in hash order."""
    seen = {}; drop = {}
    for rk, ln in sorted(rows):
        if ln in seen: drop[rk] = "duplicate_row"
        else: seen[ln] = rk
    uniq = sorted(((order_key(item_id, kind, rk), rk, ln) for ln, rk in seen.items()))
    kept = []; used = len(HDR[kind])
    for i, (_, rk, ln) in enumerate(uniq):
        if len(kept) >= APPEND_CAP: drop[rk] = "truncated_cap"; continue
        if used + len(ln) + 1 > APPEND_BUDGET: drop[rk] = "truncated_budget"; continue
        kept.append((rk, ln)); used += len(ln) + 1
    return kept, drop


def render_append(kind, kept):
    return HDR[kind] + "".join(ln + "\n" for _, ln in kept) if kept else ""


# ---------------------------------------------------------------- own entries
def aseq_line(r, anchored_on_seq):
    p = ["- "]
    if r["mata_desc"] and anchored_on_seq: p.append("MATa %s x " % ws(r["mata_desc"]))
    p.append("MATalpha %s" % (ws(r["matalpha_desc"]) if r["matalpha_desc"] else "unnamed"))
    if r["matalpha_seq"]: p.append(": %s%s%s" % (B0, r["matalpha_seq"], B1))
    parts = []
    a = fnum(r["affinity"], "%.4f")
    if a is not None:
        lo, up = fnum(r["lower"], "%.4f"), fnum(r["upper"], "%.4f")
        parts.append("affinity " + a + (" (lower %s, upper %s)" % (lo, up) if lo is not None and up is not None else ""))
    n = fnum(r["normalized"], "%.4f")
    if n is not None: parts.append("normalized " + n)
    for k, lab in (("above_background", "above background"), ("sufficient", "sufficient replicate observations")):
        if r[k] is not None: parts.append("%s %s" % (lab, "yes" if str(r[k]) == "True" else "no"))
    if parts: p.append(("; " if r["matalpha_seq"] else ": ") + "; ".join(parts))
    return "".join(p)


def aseq_header(anchor_value, mata_seq, page, npages):
    h = "Yeast-display binding measurements (AlphaSeq, open-alphaseq; measured)%s\n" % ((" (page %d of %d)" % (page + 1, npages)) if npages > 1 else "")
    if anchor_value.startswith("seq:"): h += "MATa sequence: %s%s%s\n" % (B0, mata_seq, B1)
    else: h += "MATa strain: %s\n" % anchor_value[5:]
    return h + "MATalpha partners (affinity with lower and upper bound; normalized affinity):\n"


def stab_header(domain, page, npages):
    return "Protein stability and variant effect measurements (protein-epistasis tables), domain %s%s:\n" % (domain, (" (page %d of %d)" % (page + 1, npages)) if npages > 1 else "")


def stab_line(stem, fields):
    return "- %s: %s" % (stem, "; ".join("%s: %s" % (k, ws(v)) for k, v in fields.items() if k != "column_1"))


def pack_pages(lines, fixed_len):
    """lines: [(row_key, text)] in rendering order; greedy pages whose lines (plus the header length fixed_len) stay within PAGE_BUDGET; an over-long single line is a page of its own."""
    pages = []; cur = []; used = fixed_len
    for rk, ln in lines:
        if cur and used + len(ln) + 1 > PAGE_BUDGET:
            pages.append(cur); cur = []; used = fixed_len
        cur.append((rk, ln)); used += len(ln) + 1
    if cur: pages.append(cur)
    return pages


def _selftest():
    # shortcut: tiny self-check of the pure rules only; full checks are in the ticket's check scripts
    assert line_ligand("MKV", 0.026000000536441803, 7.585026741027832) == "- <|prot_aa_start|>MKV<|prot_aa_end|> (3 aa): affinity 0.026 uM; -log10(affinity in M) 7.5850"
    rows = [("r2", "- a"), ("r1", "- a"), ("r3", "- b")]
    kept, drop = select_append("B:pubchem_cid:1", "ligand_affinity", rows)
    assert drop == {"r2": "duplicate_row"} and sorted(k for k, _ in kept) == ["r1", "r3"]
    assert "above background yes" in aseq_line(dict(mata_desc="a", matalpha_desc="b", matalpha_seq="", affinity=1.0, lower=None, upper=None, normalized=None, above_background=True, sufficient=False), False)
    assert [len(p) for p in pack_pages([("a", "x" * 9000), ("b", "y" * 9000), ("c", "z")], 100)] == [1, 2]


if __name__ == "__main__":
    _selftest(); print("relib selftest ok")
