#!/usr/bin/env python3
"""D1: isolation controls for the v4 segment. (1) text13 positive control: protected texts must say HIT_EXACT; negative: appended text of dumped bodies. (2) the dumped bodies (1/20000 hash sample) re-screened: ext part must have 0 HIT_EXACT.
(3) InChIKey channel: v4 items with a protected full InChIKey (anchor_all.held) must be 0 while the held set is non-empty. Writes results/d1_iso.json"""
import os, sys, json, glob
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable, "-s"] + sys.argv)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
from common import *
import duckdb, pyarrow.parquet as pq
from ops.pool_mvp_v1 import screen_v1 as S
SC = S.Screener(S.B + "/screen-v1")
R = {"text13": {"protected_items": int(len(SC.npi)), "grams": int(len(SC.G))}}
n = ex = ne = 0
for lab, s in S.text_items():
    if len(S.words(s)) < 13: continue
    n += 1
    if n % 50 != 1: continue
    r = SC.text(s); ne += 1; ex += int(r is not None and r[0] == "HIT_EXACT")
    if ne >= 300: break
R["text13"]["positive_control"] = dict(texts_tested=ne, hit_exact=ex, stream_items_scanned=n)
tot = hit = 0
for f in glob.glob(f"{OUT}/bodies/final/*.parquet"):
    for item_id, body in zip(*[pq.read_table(f)[c].to_pylist() for c in ("item_id", "body")]):
        i = body.find("\nPubChem title: ")
        ext = body[i + 1:] if i >= 0 else ""
        if not ext: continue
        tot += 1; r = SC.text(ext); hit += int(r is not None and r[0] == "HIT_EXACT")
R["text13"]["dumped_bodies_ext_screened"] = dict(n=tot, hit_exact=hit)
con = duckdb.connect()
R["inchikey_channel"] = dict(zip(["held_set_items", "v4_items_with_held_key"], con.execute(f"""select (select count(*) from read_parquet('{OUT}/lookup/anchor_all.parquet') where held),
   (select count(*) from read_parquet('{OUT}/items/final/u*.parquet') i join read_parquet('{OUT}/lookup/anchor_all.parquet') a on a.cid = cast(i.anchor_value as bigint) where a.held)""").fetchone()))
json.dump(R, open(HERE + "/../results/d1_iso.json", "w"), indent=1); print(json.dumps(R, indent=1))
