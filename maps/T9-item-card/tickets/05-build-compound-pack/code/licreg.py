"""Item-layer licence registry loader. A source is ALLOW (class PERMITTED_INTERNAL_NONCOMMERCIAL:<id>) unless its RECORDED terms
(field recorded_terms) name NC, SA or ND; then it is HOLD with id HOLD:<id>. 'unknown' or absent terms do not hold (desk decision)."""
import json, re
NC_SA_ND = re.compile(r"(\bNC\b|\bSA\b|\bND\b|non[-\s]?commercial|share[-\s]?alike|no[-\s]?deriv)", re.I)


def load(path):
    r = json.load(open(path)); ids, ver = {}, {}
    for e in r["permitted_internal_noncommercial"]:
        held = bool(NC_SA_ND.search(e.get("recorded_terms", "")))
        ids[e["source_id"]] = ("HOLD:" if held else "PERMITTED_INTERNAL_NONCOMMERCIAL:") + e["source_id"]
        ver[ids[e["source_id"]]] = ("HOLD", 2) if held else ("ALLOW", 1)
    r["item_license_ids"] = ids; r["license_table"] = ver
    return r
