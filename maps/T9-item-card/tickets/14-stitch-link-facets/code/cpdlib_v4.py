"""Recipe cpd-pack version 4 = version 2 (or 3 for an item whose own molecule is a protected record) with one changed section:
the STITCH `protein_link` facets of the item are the T9-14 selection (score >= 700, ranked by score, then Swiss-Prot first, then accession; cap 32)
and the section header states how many proteins qualify and how many are shown. Items without a v4 protein_link facet render exactly as v2/v3.
Pure functions; no clock, no randomness. Imports the unchanged T9-05 library copies next to this file."""
import cpdlib as L, cpdlib_v3 as L3

RECIPE_VERSION = 4
CAP_PROTEIN_LINK = 32
MIN_SCORE = 700
OLD_HDR = "Associated proteins (STITCH database-integrated candidates, not experiments):"


def new_hdr(n_total, n_shown):
    return ("Associated proteins (STITCH database-integrated candidates, not experiments; %d with combined score >= %d, %d shown by score):"
            % (n_total, MIN_SCORE, n_shown))


def select_v4(item_id, cands, seed=L.SEED):
    """Like cpdlib.select, but protein_link facets keep their pre-computed order (render_key = zero-padded rank) and cap 32."""
    caps = dict(L.CAPS, protein_link=CAP_PROTEIN_LINK)
    total, kept_by, out = {}, {}, []
    groups = {}
    for c in cands:
        groups.setdefault(c["facet_kind"], []).append(c)
    used = 0
    for k in L.ORDER:
        g = groups.get(k)
        if not g:
            continue
        total[k] = len(g)
        if k == "protein_link":
            g.sort(key=lambda c: c["render_key"])
        else:
            g.sort(key=lambda c: (c["evidence_level"], L.sha("%s|%s|%s|%s" % (seed, item_id, k, c["facet_key"]))))
        for c in g[:caps[k]]:
            n = len(L.frag(k, c["payload"])) + 1
            if k in ("structure", "identifiers") or used + n <= L.BUDGET:
                if k not in ("structure", "identifiers"):
                    used += n
                out.append(c)
        kept_by[k] = sum(1 for c in out if c["facet_kind"] == k)
    trunc = any(kept_by.get(k, 0) < v for k, v in total.items())
    return out, total, kept_by, trunc


def render_v4(cid, facets, n_total_protein, held=False):
    """facets: kept facets (dicts as in cpdlib.render_v2). n_total_protein: all qualifying proteins of the compound (from the patch table)."""
    base = (L3.render_v3 if held else L.render_v2)(cid, facets)
    shown = sum(1 for f in facets if f["facet_kind"] == "protein_link")
    if shown == 0:
        return base
    assert base.count(OLD_HDR) == 1
    return base.replace(OLD_HDR, new_hdr(n_total_protein, shown), 1)
