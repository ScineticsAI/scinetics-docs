"""T9-19 checks (reads only built tables + registries; the sequence registry is loaded fresh from seqB_full.json, not from R2's flag table).
1 protected sequences over ALL splits: every rendered jglaser/open-alphaseq/epistasis record's sequence-line hash is not in the register; counts per split; controls: the held records are
  non-empty and the same check flags them; a planted register entry is flagged.
2 protected molecules: rendered jglaser and BindingDB records' ligand InChIKey (full) not in the 68,639-key register; held records flagged by the same check; connectivity-only count reported.
3 text13: the screen-v1 Screener positive control on protected text items (must HIT_EXACT) and on built text (count of screen_* ledger states).
4 counts: bytes of rendered text per kind. Output results/checks.json. PYTHONHASHSEED=0 is required by the Screener."""
import os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable, "-s"] + sys.argv)
import collections, glob, itertools, json
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import t919 as T
O = T.OUT; R = {}
SEL = sys.argv[1] if len(sys.argv) > 1 else "all"   # section: jglaser, aseq, epi, mol, text, bytes, all (sections run as parallel jobs)
reg = set(json.load(open(T.PROT_PACK + "/protected/seqB_full.json"))) if SEL in ("all", "jglaser", "aseq", "epi") else set(); R["register_entries"] = len(reg)
prot_keys = set(pq.read_table(O + "/idx/protected_keys.parquet")["inchikey"].to_pylist()); R["protected_keys"] = len(prot_keys)
led = {g: pq.read_table(f"{O}/ledger/final/{g}.parquet") for g in ("jglaser-binding-affinity", "open-alphaseq", "protein-epistasis", "bindingdb")}
def split_map(kind):
    sp = {}
    for f in glob.glob(f"{O}/seg/{kind}/*.parquet") if kind in ("ligand_affinity", "bdb_measure") else glob.glob(f"{O}/items/B/rel-pack-v1/{kind}/*.parquet"):
        t = pq.read_table(f, columns=["item_id", "split"]); sp.update(zip(t["item_id"].to_pylist(), t["split"].to_pylist()))
    return sp
# ---- 1 sequences
def seq_hits(group, cols_loader, states):
    """records in `states` whose any sequence hash is in the register"""
    want = {r for r, s in zip(led[group]["record_id"].to_pylist(), led[group]["state"].to_pylist()) if s in states}
    n = hit = 0; hitids = []
    for rid, shas in cols_loader(want):
        n += 1
        if any(x in reg for x in shas): hit += 1; hitids.append(rid)
    return n, hit, hitids
def jg_loader(want):
    for f in glob.glob(f"{O}/rec/jglaser/*.parquet"):
        t = pq.read_table(f, columns=["record_id", "seq_sha"])
        for r, s in zip(t["record_id"].to_pylist(), t["seq_sha"].to_pylist()):
            if r in want: yield r, [s] if s else []
def aq_loader(want):
    for f in glob.glob(f"{O}/rec/aseq/*.parquet"):
        t = pq.read_table(f, columns=["record_id", "mata_sha", "matalpha_sha"])
        for r, a, b in zip(t["record_id"].to_pylist(), t["mata_sha"].to_pylist(), t["matalpha_sha"].to_pylist()):
            if r in want: yield r, [x for x in (a, b) if x]
def ep_loader(want):
    for f in glob.glob(f"{O}/rec/epi/*.parquet"):
        t = pq.read_table(f, columns=["record_id", "seq_sha_json"])
        for r, s in zip(t["record_id"].to_pylist(), t["seq_sha_json"].to_pylist()):
            if r in want: yield r, json.loads(s)
for g, ld in (("jglaser-binding-affinity", jg_loader), ("open-alphaseq", aq_loader), ("protein-epistasis", ep_loader)):
    if SEL not in ("all", {"jglaser-binding-affinity": "jglaser", "open-alphaseq": "aseq", "protein-epistasis": "epi"}[g]): continue
    n, h, _ = seq_hits(g, ld, {"rendered"}); n2, h2, _ = seq_hits(g, ld, {"protected_sequence"})
    R["seq_" + g] = dict(rendered_checked=n, rendered_register_hits=h, held_records=n2, held_flagged_by_same_check=h2)
    assert h == 0 and n2 > 0 and h2 == n2 or g == "open-alphaseq" and h == 0
if reg: R["seq_planted_control"] = (lambda x: dict(planted=x, flagged=x in reg))(next(iter(reg)))
# per-split counts of rendered rows (all splits are checked: the check above has no split filter)
for kind, g in (() if SEL not in ("all", "bytes") else  (("ligand_affinity", "jglaser-binding-affinity"), ("bdb_measure", "bindingdb"), ("aseq", "open-alphaseq"), ("stab", "protein-epistasis"))):
    sp = split_map(kind); c = collections.Counter()
    for it, s in zip(led[g]["item_id"].to_pylist(), led[g]["state"].to_pylist()):
        if s == "rendered": c[sp.get(it, "?")] += 1
    R["rendered_records_by_split_" + kind] = dict(c)
# ---- 2 molecules
def keys_of(group, state):
    want = {r for r, s in zip(led[group]["record_id"].to_pylist(), led[group]["state"].to_pylist()) if s == state}
    out = {}
    if group == "jglaser-binding-affinity":
        for f in glob.glob(f"{O}/rec/jglaser/*.parquet"):
            t = pq.read_table(f, columns=["record_id", "inchikey"])
            for r, k in zip(t["record_id"].to_pylist(), t["inchikey"].to_pylist()):
                if r in want: out[r] = k
    else:
        for f in glob.glob(f"{O}/rec/bdb/*.parquet"):
            t = pq.read_table(f, columns=["record_id", "c:Ligand InChI Key"])
            for r, k in zip(t["record_id"].to_pylist(), t["c:Ligand InChI Key"].to_pylist()):
                if r in want: out[r] = k
    return out
for g in (("jglaser-binding-affinity", "bindingdb") if SEL in ("all", "mol") else ()):
    ren = keys_of(g, "rendered"); held = keys_of(g, "protected_molecule")
    R["mol_" + g] = dict(rendered_checked=len(ren), rendered_in_register=sum(1 for k in ren.values() if k in prot_keys), held_records=len(held), held_flagged_by_same_check=sum(1 for k in held.values() if k in prot_keys),
                         rendered_connectivity_only_with_register=sum(1 for k in ren.values() if k and k[:14] in {p[:14] for p in prot_keys}) if g == "bindingdb" else None)
# ---- 3 text13 control
from ops.pool_mvp_v1 import screen_v1 as S
SC = S.Screener(S.B + "/screen-v1") if SEL in ("all", "text") else None
pos = [] if SC is None else [t for _, t in itertools.islice((x for x in S.text_items() if len(x[1].split()) >= 40), 300)]
if SC: R["text13_positive_control"] = dict(n=len(pos), hit_exact=sum(1 for t in pos if (SC.text(t) or ("",))[0] == "HIT_EXACT"))
if SC: R["text13_positive_inside_built_line"] = dict(n=len(pos[:100]), hit_exact=sum(1 for t in pos[:100] if (SC.text("- stem: a: 1; b: 2\n- " + t + "\n- stem: c: 3\n") or ("",))[0] == "HIT_EXACT"))
R["screen_states_in_ledgers"] = {g: dict(collections.Counter(s for s in led[g]["state"].to_pylist() if s.startswith("screen_"))) for g in led}
# ---- 4 bytes
for kind in (("ligand_affinity", "bdb_measure") if SEL in ("all", "bytes") else ()):
    t = [pq.read_table(f, columns=["n_bytes", "n_kept", "n_candidates"]).to_pydict() for f in glob.glob(f"{O}/seg/{kind}/*.parquet")]
    R["bytes_" + kind] = dict(items=sum(len(x["n_bytes"]) for x in t), bytes=sum(sum(x["n_bytes"]) for x in t), lines=sum(sum(x["n_kept"]) for x in t))
for kind in (("aseq", "stab") if SEL in ("all", "bytes") else ()):
    t = [pq.read_table(f, columns=["n_bytes", "n_facets"]).to_pydict() for f in glob.glob(f"{O}/items/B/rel-pack-v1/{kind}/*.parquet")]
    R["bytes_" + kind] = dict(items=sum(len(x["n_bytes"]) for x in t), bytes=sum(sum(x["n_bytes"]) for x in t), lines=sum(sum(x["n_facets"]) for x in t))
T.write_json(R, os.path.dirname(os.path.abspath(__file__)) + "/../results/checks_%s_%s.json" % ("rebuild" if "rebuild" in O else "main", SEL)); print(json.dumps(R, indent=1))
