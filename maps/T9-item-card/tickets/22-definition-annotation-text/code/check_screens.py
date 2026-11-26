#!/usr/bin/env python3
"""T9-22 protected-record screens, run again over ALL written texts (every split) in a fresh process, with positive controls.
channels: text13 (13-gram containment, screen-v1), InChIKey register (68,639 keys), PDB-id (contextual rule of screen-v1 + bare-token rule), secret patterns.
usage: check_screens.py MAIN PC OUTJSON"""
import os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable, "-s"] + sys.argv)
import collections, glob, hashlib, json, re
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import pyarrow as pa, pyarrow.parquet as pq
from ops.pool_mvp_v1 import screen_v1 as S
MAIN, PC, OUTJ = sys.argv[1:4]
SC = S.Screener(S.B + "/screen-v1")
CPD = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111"
prot_keys = set(pq.read_table(CPD + "/patch/isolation_hold/protected_keys.parquet", columns=["inchikey"])["inchikey"].to_pylist())
pdb_ids = {x.lower() for x in json.load(open(S.B + "/screen-v1/protected/pdb_ids.json"))}
IK = re.compile(r"\b[A-Z]{14}-[A-Z]{10}-[A-Z]\b"); TOK = re.compile(r"(?<![A-Za-z0-9-])([0-9][A-Za-z0-9]{3})(?![A-Za-z0-9-])")
SECRET = [re.compile(p, re.I) for p in [r"BEGIN [A-Z ]*PRIVATE KEY", r"\b(password|passwd|pwd|secret|api[_-]?key|token)\s*[=:]\s*\S", r"\bAKIA[0-9A-Z]{16}\b", r"bearer\s+[A-Za-z0-9+/=_-]{40,}"]]
texts = []        # (kind, item_id, split, text)
for ns in ("go", "interpro", "pfam", "pcsrc"):
    items = {r["item_id"]: r["split"] for r in pq.read_table("%s/items/B/defn-pack-v1/%s.parquet" % (MAIN, ns), columns=["item_id", "split"]).to_pylist()}
    for r in pq.read_table("%s/bodies/%s.parquet" % (MAIN, ns)).to_pylist(): texts.append((ns, r["item_id"], items[r["item_id"]], r["body"]))
for r in pq.read_table(PC + "/seg/pc_annotation/part-0.parquet", columns=["item_id", "split", "append_text"]).to_pylist(): texts.append(("pc_annotation", r["item_id"], r["split"], r["append_text"]))
res = {"texts": len(texts), "by_kind_split": {}, "screen": collections.Counter(), "exact_items": []}
def scan(txt):
    ik = [m for m in IK.findall(txt) if m in prot_keys]
    toks = [m.lower() for m in TOK.findall(txt) if re.search(r"[A-Za-z]", m) and m.lower() in pdb_ids]
    sec = [i for i, p in enumerate(SECRET) if p.search(txt)]
    return ik, toks, sec
nik = ntok = nsec = 0; tokex = []
for kind, iid, sp, t in texts:
    res["by_kind_split"]["%s|%s" % (kind, sp)] = res["by_kind_split"].get("%s|%s" % (kind, sp), 0) + 1
    for chn, r, ev in SC.screen_body(t):
        res["screen"]["%s:%s" % (chn, r)] += 1
        if r == "HIT_EXACT": res["exact_items"].append((kind, iid, sp, chn, ev))
    ik, toks, sec = scan(t); nik += bool(ik); ntok += bool(toks); nsec += bool(sec)
    if toks and len(tokex) < 10: tokex.append((iid, toks[:3]))
res["screen"] = dict(res["screen"]); res["inchikey_hits"] = nik; res["pdb_bare_token_hits"] = ntok; res["pdb_token_examples"] = tokex; res["secret_hits"] = nsec
# positive controls
ptexts = []
for lab, s in S.text_items():
    if len(S.words(s)) < 13: continue
    r = SC.text(s)
    if r is not None and r[0] == "HIT_EXACT": ptexts.append(s)
    if len(ptexts) >= 300: break
pc_ = {"protected_text13": dict(items=int(len(SC.npi)), grams=int(len(SC.G))), "protected_inchikeys": len(prot_keys), "protected_pdb_ids": len(pdb_ids), "distinct_protected_texts_used": len(set(ptexts))}
ctl = {}
for kind in ("go", "interpro", "pfam", "pcsrc", "pc_annotation"):
    for sp in ("train", "dev", "test"):
        rows = sorted([t for t in texts if t[0] == kind and t[2] == sp], key=lambda t: hashlib.sha256(("ctl|" + t[1]).encode()).hexdigest())[:100]
        if not rows: ctl["%s|%s" % (kind, sp)] = dict(rows=0); continue
        neg = sum(1 for t in rows if (SC.text(t[3]) or ("",))[0] == "HIT_EXACT")
        pos = sum(1 for i, t in enumerate(rows) if (SC.text(t[3] + "\n" + ptexts[i % len(ptexts)]) or ("",))[0] == "HIT_EXACT")
        ctl["%s|%s" % (kind, sp)] = dict(rows=len(rows), real_exact=neg, with_distinct_protected_text_appended_exact=pos)
pc_["text13_controls"] = ctl
k0 = sorted(prot_keys)[0]; p0 = sorted(pdb_ids)[0]
pc_["inchikey_control"] = dict(constructed_detected=bool(scan("compound " + k0 + " here")[0]), constructed_other_detected=bool(scan("compound AAAAAAAAAAAAAA-BBBBBBBBBB-C here")[0]))
pc_["pdb_control"] = dict(constructed_protected_detected=bool(scan("entry " + p0.upper() + " here")[1]) if re.search(r"[A-Za-z]", p0) else "first id has no letter", constructed_context_rule=SC.parent("PDB entry %s binds" % p0.upper()))
pc_["secret_control"] = dict(constructed=sum(1 for c in ["-----BEGIN RSA PRIVATE KEY-----", "x password=abc", "AKIAABCDEFGHIJKLMNOP"] if scan(c)[2]))
res["controls"] = pc_
# the hold
ev = []
for f in sorted(glob.glob(MAIN + "/events/*.parquet")) + [PC + "/events/pcdesc.parquet"]: ev += pq.read_table(f).to_pylist()
held = [e for e in ev if e["result"] == "HIT_EXACT"]
present = {t[1] for t in texts}
res["held_by_events"] = len(held); res["held_items_present_in_tables"] = sum(1 for e in held if e["item_id"] in present and not e["item_id"].startswith("B:pubchem_cid"))
res["held_by_split"] = dict(collections.Counter(e["split"] for e in held))
os.makedirs(MAIN + "/patch/isolation_hold", exist_ok=True)
pq.write_table(pa.Table.from_pylist(held, schema=pa.schema([("item_id", pa.string()), ("split", pa.string()), ("channel", pa.string()), ("result", pa.string()), ("evidence", pa.string())])), MAIN + "/patch/isolation_hold/held_items.parquet", compression="zstd")
json.dump(res, open(OUTJ, "w"), indent=1, default=str); print(json.dumps({k: v for k, v in res.items() if k != "exact_items"}, indent=1, default=str)[:4000])
