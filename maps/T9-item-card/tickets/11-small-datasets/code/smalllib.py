"""T9-11 recipe small-mol v1 (B item, anchor inchikey): render + selection. Pure functions.
Template (B body ends with one newline):
  Compound: InChIKey <key>
  InChIKey: <key>
  SMILES:
  <|mol_smi_start|><smiles of the owner record><|mol_smi_end|>
  Source dataset records:
  - <source file>, row <ordinal>[; <field>: <value>; ...]      (one line per kept source_record facet; empty values skipped)
Facets: kind source_record, cap 64, evidence level 2 (as given by the source compilation), selection by (evidence, sha256("<seed>|<item_id>|source_record|<facet_key>")),
fragment total <= 24,576 chars (spec 'Scale control' rule 3); facet_key = '<source file>#<ordinal>'. Whitespace in values folds to single spaces."""
import hashlib, json, re
B0, B1 = "<|mol_smi_start|>", "<|mol_smi_end|>"
RECIPE_ID, RECIPE_VERSION = "small-mol", 1
CAP, TOTAL_CHARS, SEED = 64, 24576, 20261111
LINE_CAP = 4000


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode("utf-8")).hexdigest()


def fold(s):
    return re.sub(r"\s+", " ", str(s)).strip()


def facet_line(src, ordinal, fields_json):
    parts = ["%s, row %s" % (src, ordinal)]
    if fields_json:
        for k, v in json.loads(fields_json).items():
            if v is None: continue
            v = fold(v)
            if v == "": continue
            parts.append("%s: %s" % (fold(k), v))
    line = "; ".join(parts)
    return line if len(line) <= LINE_CAP else line[:LINE_CAP]


def select(item_id, facets):
    """facets: list of (facet_key, line). Returns kept list (ordered for rendering by facet_key) and counts."""
    cand = sorted(facets, key=lambda f: (2, sha("%d|%s|source_record|%s" % (SEED, item_id, f[0]))))
    kept, used = [], 0
    for f in cand:
        if len(kept) >= CAP: break
        n = len(f[1]) + 3
        if used + n > TOTAL_CHARS: continue
        kept.append(f); used += n
    kept.sort(key=lambda f: f[0])
    return kept


def render(key, smiles, kept_lines):
    L = ["Compound: InChIKey " + key, "InChIKey: " + key, "SMILES:", B0 + smiles + B1, "Source dataset records:"]
    L += ["- " + ln for ln in kept_lines]
    return "\n".join(L) + "\n"
