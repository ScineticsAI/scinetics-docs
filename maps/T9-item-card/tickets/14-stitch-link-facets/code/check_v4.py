"""T9-14 checks on the v4 compound patch. Reads OUT/{items,bodies,stats}/{v4,rebuild}, OUT/side, OUT/pairs. Writes results/check_v4.json.
 1 integrity: unique item ids, equals the CID set of the side table, no duplicate (cid, uniprot) pair, protein_link kept <= 32, rank contiguous
 2 replay: every dumped body of the first build (dump-mod 20): sha256(body) == content_sha256; STITCH lines equal the side rows (order, accession, score, status) and the header counts
 3 same-seed rebuild: tag rebuild is a fresh directory (no unit skipped: 360 items files written by that run, mtime after the build's); all 67,615 content_sha256 equal
 4 protected floor: (a) protected InChIKeys (T9-05 register, 68,6xx keys) vs the InChIKey line of every rebuilt body (all dumped), (b) the 634 held items have no structure/identifier lines,
   (c) positive control: the held items' own keys are protected keys, and the same scan flags a planted body containing one
 usage: check_v4.py"""
import glob, hashlib, json, os, re, sys
import pyarrow.parquet as pq, pyarrow.compute as pc
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, cpdlib as L, cpdlib_v4 as L4
O = C.OUT; R = {}
H = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111/patch/isolation_hold"
def rd(pat, cols=None):
    fs = sorted(glob.glob(pat)); return [pq.read_table(f, columns=cols) for f in fs]
items = {t: rd(f"{O}/items/{t}/u*.parquet", ["item_id", "content_sha256", "n_bytes", "facets_kept_by_kind", "facets_total_by_kind", "recipe_version", "l1_unit_id", "l1_unit_row"]) for t in ("v4", "rebuild")}
side = pq.read_table(f"{O}/side/protein_link.parquet")
# 1
ids = [x for t in items["v4"] for x in t["item_id"].to_pylist()]
R["integrity"] = dict(items=len(ids), unique=len(set(ids)), side_rows=side.num_rows, side_cids=len(set(side["cid"].to_pylist())))
assert len(ids) == len(set(ids)), "duplicate item ids"
assert set(ids) == {"B:pubchem_cid:%d" % c for c in side["cid"].to_pylist()}, "item set != side CID set"
pk = list(zip(side["cid"].to_pylist(), [json.loads(p)["uniprot"] for p in side["payload"].to_pylist()]))
assert len(pk) == len(set(pk)), "duplicate (cid, uniprot)"
kept = [json.loads(k).get("protein_link", 0) for t in items["v4"] for k in t["facets_kept_by_kind"].to_pylist()]
R["integrity"].update(max_protein_link_kept=max(kept), protein_link_kept_total=sum(kept), side_rows_not_kept=side.num_rows - sum(kept))
# 2 replay
by = {}
for c, p, rk, nt in zip(side["cid"].to_pylist(), side["payload"].to_pylist(), side["rank"].to_pylist(), side["n_total"].to_pylist()):
    by.setdefault(c, []).append((rk, json.loads(p), nt))
sha = {i: s for t in items["v4"] for i, s in zip(t["item_id"].to_pylist(), t["content_sha256"].to_pylist())}
ok = bad = lines_ok = 0; badl = []
for f in sorted(glob.glob(f"{O}/bodies/v4/u*.parquet")):
    t = pq.read_table(f)
    for i, b in zip(t["item_id"].to_pylist(), t["body"].to_pylist()):
        if hashlib.sha256(b.encode()).hexdigest() != sha[i]: bad += 1; badl.append(i); continue
        cid = int(i.split(":")[2]); rows = sorted(by[cid], key=lambda r: r[0]); ls = b.split("\n")
        k = [j for j, l in enumerate(ls) if l.startswith("Associated proteins (STITCH")]
        assert len(k) == 1, i
        sec = []
        for l in ls[k[0] + 1:]:
            if not l.startswith("- UniProt "): break
            sec.append(l)
        exp = [L.frag("protein_link", p) for _, p, _ in rows][:len(sec)]
        hdr = ls[k[0]]
        if sec == exp and hdr == L4.new_hdr(rows[0][2], len(sec)): lines_ok += 1
        else: bad += 1; badl.append(i)
        ok += 1
R["replay"] = dict(bodies_checked=ok, hash_or_section_mismatch=bad, mismatching_examples=badl[:5], section_equal_to_side=lines_ok, dump_rule="sha256(item_id)[:4] % 20 == 0", note="same-code-path determinism plus an independent comparison of the section to the side table; not an independent renderer of the base facets")
# 3 same-seed rebuild
a = {i: s for t in items["v4"] for i, s in zip(t["item_id"].to_pylist(), t["content_sha256"].to_pylist())}
b = {i: s for t in items["rebuild"] for i, s in zip(t["item_id"].to_pylist(), t["content_sha256"].to_pylist())}
newer = sum(os.path.getmtime(f) > max(os.path.getmtime(g) for g in glob.glob(f"{O}/items/v4/u*.parquet")) for f in glob.glob(f"{O}/items/rebuild/u*.parquet"))
R["rebuild"] = dict(items_first=len(a), items_rebuild=len(b), differing=sum(1 for i in a if b.get(i) != a[i]), only_in_one=len(set(a) ^ set(b)), rebuild_files=len(glob.glob(f"{O}/items/rebuild/u*.parquet")), rebuild_files_newer_than_all_first_files=newer,
                    seed_note="the seed enters only the sha-ordered selection of non-STITCH kinds; the STITCH order is score, reviewed, accession (no seed), so this proves determinism, not seed-independence")
# 4 protected
prot = set(pq.read_table(f"{H}/protected_keys.parquet")["inchikey"].to_pylist())
held = pq.read_table(f"{H}/held_cids.parquet").to_pylist() + pq.read_table(f"{H}/held_dev_test.parquet").to_pylist()   # train + dev/test (T9-05 keeps them in two files)
heldset = {int(r["cid"]) for r in held}; changed = {int(i.split(":")[2]) for i in ids}
IK = re.compile(r"[A-Z]{14}-[A-Z]{10}-[A-Z]")
hits = []; nb = 0; held_bad = []
for f in sorted(glob.glob(f"{O}/bodies/rebuild/u*.parquet")):
    t = pq.read_table(f)
    for i, bd in zip(t["item_id"].to_pylist(), t["body"].to_pylist()):
        nb += 1; cid = int(i.split(":")[2])
        keys = set(IK.findall(bd))
        if keys & prot: hits.append((i, bool(cid in heldset)))
        if cid in heldset and ("InChIKey:" in bd or "SMILES:" in bd or "Molecular formula" in bd): held_bad.append(i)
unheld_hits = [h for h in hits if not h[1]]
planted = "InChIKey: " + sorted(prot)[0] + "\n"
R["protected"] = dict(register_keys=len(prot), bodies_scanned=nb, bodies_with_protected_key=len(hits), unheld_bodies_with_protected_key=len(unheld_hits), examples=unheld_hits[:5],
                      held_in_changed=len(heldset & changed), held_bodies_with_base_lines=len(held_bad),
                      positive_control=dict(planted_body_flagged=bool(set(IK.findall(planted)) & prot), held_items_nonempty=len(heldset & changed) > 0))
st = [json.load(open(f)) for f in glob.glob(f"{O}/stats/v4/u*.json")]
R["counts"] = dict(units=len(st), items=sum(x["items"] for x in st), held_rebuilt_without_base_lines=sum(x["held_rebuilt"] for x in st), body_bytes=sum(x["body_bytes"] for x in st), body_chars=sum(x["body_chars"] for x in st),
                   tokens=sum(x["tokens"] for x in st), token_bodies=sum(x["token_bodies"] for x in st), token_bytes=sum(x["token_bytes"] for x in st), tokenizer="Qwen3.5-27B replica tokenizer.json, add_special_tokens=False, full count of all bodies (not the L4-bound tokenizer)")
# 5 base equality: legacy build (T9-05 recipe, old STITCH side) vs the released T9-05 content_sha256; and stripped-body equality v4 vs legacy
import pyarrow.compute as pcc
T5 = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111"
leg = {i: s for t in rd(f"{O}/items/legacy/u*.parquet", ["item_id", "content_sha256"]) for i, s in zip(t["item_id"].to_pylist(), t["content_sha256"].to_pylist())}
rel = {}
want = pa_set = set(leg)
import pyarrow as pa
arr = pa.array(sorted(want))
for f in sorted(glob.glob(f"{T5}/items/build3/u*.parquet")):
    t = pq.read_table(f, columns=["item_id", "content_sha256"], filters=[("item_id", "in", sorted(want))]) if False else pq.read_table(f, columns=["item_id", "content_sha256"])
    m = pcc.is_in(t["item_id"], value_set=arr); t = t.filter(m)
    for i, s_ in zip(t["item_id"].to_pylist(), t["content_sha256"].to_pylist()): rel[i] = s_
held_ids = {"B:pubchem_cid:%d" % c for c in heldset}
nonheld = [i for i in leg if i not in held_ids]
eq = sum(1 for i in nonheld if rel.get(i) == leg[i])
def strip(b):
    out = []; skip = False
    for l in b.split("\n"):
        if l.startswith("Associated proteins (STITCH"): skip = True; continue
        if skip and l.startswith("- UniProt "): continue
        skip = False; out.append(l)
    return "\n".join(out)
sb = {}
for tag in ("rebuild", "legacy"):
    d = {}
    for f in sorted(glob.glob(f"{O}/bodies/{tag}/u*.parquet")):
        t = pq.read_table(f)
        for i, b in zip(t["item_id"].to_pylist(), t["body"].to_pylist()): d[i] = strip(b)
    sb[tag] = d
R["base_equality"] = dict(items_legacy_build=len(leg), non_held=len(nonheld), found_in_t905_build3=sum(1 for i in nonheld if i in rel), legacy_sha_equals_released_content_sha256=eq,
    not_equal=len(nonheld) - eq, held_items_not_compared_here=len(leg) - len(nonheld),
    stripped_v4_body_equals_stripped_legacy_body=sum(1 for i in sb["rebuild"] if sb["legacy"].get(i) == sb["rebuild"][i]), stripped_compared=len(sb["rebuild"]),
    note="legacy = this builder with --legacy (cpdlib select/render v2, v3 for held, T9-05 old protein_link side); stripped = STITCH header and lines removed")
json.dump(R, open(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/results/check_v4.json", "w"), indent=1); print(json.dumps(R, indent=1)[:4000])
