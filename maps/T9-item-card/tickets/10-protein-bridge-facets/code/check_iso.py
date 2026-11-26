#!/usr/bin/env python3
"""T9-10: the protected sets are non-empty and the three screens can fire (positive controls), so a zero count elsewhere is not vacuous.
 text13: protected set size; positive control = first N text items of the screen-v1 protected text stream with >= 13 words (their own texts) -> SC.text must say HIT_EXACT (some can be boilerplate-limited, count reported).
 pdb ids: set size; positive control = synthetic BioLiP-like rows carrying protected ids go through facets_lig and must come out protected; negative control = ids not in the set.
 line floor: registry B size; positive control = rendered sequence line of 20 protected-sequence items (patch segment) found by the same prefix search; negative control = 20 unprotected items not found.
usage: check_iso.py OUT_JSON"""
import hashlib, json, os, sys
os.environ.setdefault("PYTHONHASHSEED", "0")
if os.environ["PYTHONHASHSEED"] != "0" or sys.flags.hash_randomization:
    os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable, "-s"] + sys.argv)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, HERE + "/../../04-build-protein-pack/code"); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data/ops"); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import numpy as np, pyarrow.parquet as pq
import common as C, render_ext as RX, protpack as PP
from ops.pool_mvp_v1 import screen_v1 as S
from l1_v3 import reader
SC = S.Screener(S.B + "/screen-v1")
res = {"text13": {"protected_items": int(len(SC.npi)), "grams": int(len(SC.G))}, "pdb": {"protected_ids": len(SC.pdb)}}
# text positive control
n = ex = ne = 0; labels = []
for lab, s in S.text_items():
    if len(S.words(s)) < 13: continue
    n += 1
    if n % 50 != 1: continue
    r = SC.text(s); ne += 1
    ex += int(r is not None and r[0] == "HIT_EXACT")
    if ne >= 300: break
res["text13"]["positive_control"] = dict(texts_tested=ne, hit_exact=ex, stream_items_scanned=n)
# a negative control: ext-like lines of real recipe output do not hit
res["text13"]["negative_control_constructed"] = SC.text("- IPR000001 Kringle; PS50070 1..80\n- IPR000001 Kringle; SM00130 5..80 and then some other words to make this exceed thirteen words in total")
# pdb ids
ids = sorted(SC.pdb)[:5]
rows = [dict(src=0, ord=i, pdb=x.lower(), chain="A", ccd="HEM", res="2.0", bs="A1", cs="", ec="", pmid="", aff="", serial=1, site="BS01") for i, x in enumerate(ids)]
rows += [dict(src=0, ord=9, pdb="0zzz", chain="A", ccd="HEM", res="2.0", bs="A1", cs="", ec="", pmid="", aff="", serial=1, site="BS01")]
pdbset = {x.upper() for x in SC.pdb}
fl = RX.facets_lig(rows, pdbset)
res["pdb"]["positive_control"] = dict(protected_rows=len(ids), flagged=sum(1 for f in fl if f.get("protected")), negative_row_flagged=sum(1 for f in fl if f["key"].startswith("0ZZZ") and f.get("protected")))
# line floor registry
B = np.load(C.PACK + "/protected/seqB_prefix.npy", mmap_mode="r")
res["line_floor"] = {"registry_B_prefixes": int(len(B))}
fs = sorted(__import__("glob").glob(C.PACK + "/items/B/prot-pack-v2-nosec/*.parquet"))[:3]
rows = []
for f in fs:
    rows += pq.read_table(f, columns=["l1_dataset", "l1_key", "l1_ordinal"]).to_pylist()[:7]
found = 0
for r in rows[:20]:
    row = reader.read_record("%s:%012d" % (r["l1_key"], r["l1_ordinal"]), dataset=r["l1_dataset"], columns=["sequence"])
    h = hashlib.sha256((PP.RI.PROT_BEGIN + row["sequence"] + PP.RI.PROT_END).encode()).digest(); p = np.uint64(int.from_bytes(h[:8], "big")); k = np.searchsorted(B, p)
    found += int(k < len(B) and B[k] == p)
res["line_floor"]["positive_control"] = dict(protected_sequence_items_tested=len(rows[:20]), found=found)
u = pq.read_table(C.PACK + "/items/B/prot-pack-v1/uniprot-swiss-prot__input-6e3bca6ea9b6f35d__part-00000.parquet", columns=["l1_dataset", "l1_key", "l1_ordinal"]).to_pylist()[:20]
nf = 0
for r in u:
    row = reader.read_record("%s:%012d" % (r["l1_key"], r["l1_ordinal"]), dataset=r["l1_dataset"], columns=["sequence"])
    h = hashlib.sha256((PP.RI.PROT_BEGIN + row["sequence"] + PP.RI.PROT_END).encode()).digest(); p = np.uint64(int.from_bytes(h[:8], "big")); k = np.searchsorted(B, p)
    nf += int(k < len(B) and B[k] == p)
res["line_floor"]["negative_control"] = dict(items_tested=len(u), found=nf)
json.dump(res, open(sys.argv[1], "w"), indent=1); print(json.dumps(res, indent=1))
