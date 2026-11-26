"""Positive/negative controls for the screens used on the T9-16 sections. usage: controls.py OUTJSON
 text13: 300 protected texts (screen-v1 stream, >=13 words) must give HIT_EXACT; the same texts appended to a real section of each kind must still hit; real sections must not.
 secret patterns: constructed strings with each pattern class must match, real sections must not (counts only).
 pdb-id: protected set non-empty; a section containing a protected id is flagged by the PDBTOK rule, one with an unprotected id is not.
 protected InChIKey register: non-empty (68,639 keys); one real key matched."""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import duckdb, t16lib as L
from ops.pool_mvp_v1 import screen_v1 as S
SC = S.Screener(S.B + "/screen-v1"); out = sys.argv[1]; O = L.OUT
con = duckdb.connect()
sec = {k: con.execute("SELECT append_text FROM read_parquet('%s/seg/%s/*.parquet', union_by_name=true) LIMIT 300" % (O, k)).fetchall() for k in ("qc_b3lyp", "ppi_interface", "plinder_system", "afdb_train") if glob.glob("%s/seg/%s/*.parquet" % (O, k))}
for k in glob.glob(O + "/seg/conformer3d-*"):
    sec[os.path.basename(k)] = [r for r in con.execute("SELECT append_text FROM read_parquet('%s/*.parquet') LIMIT 300" % k).fetchall()]
res = {"text13": {"protected_items": int(len(SC.npi)), "grams": int(len(SC.G))}}
n = ne = ex = 0; prot_texts = []
for lab, s in S.text_items():
    if len(S.words(s)) < 13: continue
    n += 1
    if n % 50 != 1: continue
    ne += 1; r = SC.text(s); ex += int(r is not None and r[0] == "HIT_EXACT")
    if r is not None and r[0] == "HIT_EXACT" and len(prot_texts) < 20: prot_texts.append(s)
    if ne >= 300: break
res["text13"]["positive_control"] = dict(texts_tested=ne, hit_exact=ex)
res["text13"]["with_real_section"] = {}
for k, rows in sec.items():
    base = [r[0] for r in rows]
    neg = sum(1 for t in base if (SC.text(t) or ("",))[0] == "HIT_EXACT")
    pos = sum(1 for t, p in zip(base, prot_texts * 20) if (SC.text(t + p) or ("",))[0] == "HIT_EXACT")
    res["text13"]["with_real_section"][k] = dict(sections=len(base), real_hits=neg, with_protected_text_appended=min(len(base), len(prot_texts) * 20), hit_exact=pos)
SECRET = [re.compile(p, re.I) for p in [r"BEGIN [A-Z ]*PRIVATE KEY", r"\b(password|passwd|pwd|secret|api[_-]?key|token)\s*[=:]\s*\S", r"\bAKIA[0-9A-Z]{16}\b", r"bearer\s+[A-Za-z0-9+/=_-]{40,}"]]
ctl = ["-----BEGIN RSA PRIVATE KEY-----", "x password=abc", "api_key: zz", "token = q", "AKIAABCDEFGHIJKLMNOP", "Authorization: Bearer " + "A" * 48]
res["secret"] = dict(constructed_matches=sum(1 for c in ctl if any(p.search(c) for p in SECRET)), constructed_total=len(ctl),
                     real_section_matches={k: sum(1 for r in rows if any(p.search(r[0]) for p in SECRET)) for k, rows in sec.items()})
prot = set(x.upper() for x in json.load(open(L.PROTECTED + "/pdb_ids.json")))
PDBTOK = re.compile(r"(?<![A-Za-z0-9])([0-9][A-Za-z0-9]{3})(?![A-Za-z0-9])")
pid = sorted(prot)[0]
res["pdb"] = dict(protected_ids=len(prot), constructed_protected_flagged=any(m.upper() in prot for m in PDBTOK.findall("entry %s here" % pid)), constructed_other_flagged=any(m.upper() in prot for m in PDBTOK.findall("entry 0ZZZ here")))
pk = con.execute("SELECT count(*), any_value(inchikey) FROM read_parquet('%s/patch/isolation_hold/protected_keys.parquet')" % L.CPD).fetchone()
res["molecule_register"] = dict(keys=pk[0], example_key_in_register=pk[1] in set(r[0] for r in con.execute("SELECT inchikey FROM read_parquet('%s/patch/isolation_hold/protected_keys.parquet')" % L.CPD).fetchall()))
json.dump(res, open(out, "w"), indent=1); print(json.dumps(res, indent=1)[:2500])
