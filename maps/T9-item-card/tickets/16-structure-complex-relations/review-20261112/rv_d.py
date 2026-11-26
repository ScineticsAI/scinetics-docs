"""Reviewer controls for the screens (own run): text13 positive control appended to real sections, pdb-id rule over ALL ppi/plinder sections plus injected positives, held/protected logic positive control."""
import os, sys, json, re, random, time
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import duckdb
from ops.pool_mvp_v1 import screen_v1 as S
O = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-20261112"
OUT = sys.argv[1]; R = {}
con = duckdb.connect(); con.execute("PRAGMA threads=8; PRAGMA memory_limit='24GB'")
SC = S.Screener(S.B + "/screen-v1"); R["screener_grams"] = int(len(SC.G))
prot_texts = []; n = 0
for lab, s in S.text_items():
    if len(S.words(s)) < 13: continue
    n += 1
    if n % 40 != 1: continue
    r = SC.text(s)
    prot_texts.append((s, r is not None and r[0] == "HIT_EXACT"))
    if len(prot_texts) >= 300: break
R["text13_protected_alone"] = dict(n=len(prot_texts), hit=sum(1 for _, h in prot_texts if h))
hitters = [s for s, h in prot_texts if h]
random.seed(3)
for kind in ("qc_b3lyp", "ppi_interface", "plinder_system"):
    base = [r[0] for r in con.execute("SELECT append_text FROM read_parquet('%s/seg/%s/*.parquet') USING SAMPLE reservoir(300 ROWS) REPEATABLE (9)" % (O, kind)).fetchall()]
    neg = sum(1 for t in base if (SC.text(t) or ("",))[0] == "HIT_EXACT")
    pos = sum(1 for t in base if (SC.text(t + random.choice(hitters)) or ("",))[0] == "HIT_EXACT") if hitters else None
    R["text13_" + kind] = dict(sections=len(base), real_hits=neg, with_protected_text_appended=len(base), hit_after_append=pos)
prot = set(x.upper() for x in json.load(open("/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1/protected/pdb_ids.json")))
TOK = re.compile(r"(?<![A-Za-z0-9])([0-9][A-Za-z0-9]{3})(?![A-Za-z0-9])")
for kind in ("ppi_interface", "plinder_system"):
    rows = con.execute("SELECT anchor_value, append_text FROM read_parquet('%s/seg/%s/*.parquet')" % (O, kind)).fetchall()
    # pdb-id rule: any protected id (own id included, to count how often the own id appears) over all sections
    other = own_only = 0; toks_total = 0
    for a, t in rows:
        ids = set(m.upper() for m in TOK.findall(t))
        toks_total += len(ids)
        hit = ids & prot
        if hit - {a.upper()}: other += 1
        if a.upper() in prot: own_only += 1
    pid = sorted(prot)[0]; inj = sum(1 for a, t in rows[:300] if (set(m.upper() for m in TOK.findall(t + "- ref %s\n" % pid)) & prot) - {a.upper()})
    R["pdbid_" + kind] = dict(sections=len(rows), sections_with_other_protected_id=other, sections_whose_own_anchor_is_protected=own_only, distinct_4char_tokens_seen_per_section_avg=round(toks_total / len(rows), 2), injected_positive_flagged=inj, injected_n=min(300, len(rows)))
json.dump(R, open(OUT, "w"), indent=1); print(json.dumps(R, indent=1))
