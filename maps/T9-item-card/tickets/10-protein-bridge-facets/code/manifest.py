#!/usr/bin/env python3
"""T9-10: write OUT/manifest.json (identity of the build: seed, recipe, code hashes, input identities, counts) and copy the licence registry next to the tables. usage: manifest.py"""
import glob, hashlib, json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
H = os.path.dirname(os.path.abspath(__file__))
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
code = {f: sha(H + "/" + f) for f in ("render_ext.py", "build_b.py", "extract.py", "extlib.py", "common.py", "ledger.py", "j1_accmap.py", "j1b_merge.py", "srcunits.py", "mk_license_registry.py")}
p4 = H + "/../../04-build-protein-pack/code/"
code.update({"T9-04/" + f: sha(p4 + f) for f in ("protpack.py", "render_v2.py", "build_part.py")})
code["T9-02/render_items.py"] = sha(H + "/../../02-item-spec/render_items.py")
m = dict(build_id="t9-10-prot-facets-20261111", seed=C.SEED, recipe=dict(id="prot-pack", version=3, base="prot-pack v1 (v2 for items with the protected seq facet withheld)", segment="items/B/prot-pack-v3"),
         base_pack=C.PACK, code_sha256=code, maps=json.load(open(C.OUT + "/maps/summary.json")),
         src_units=dict(path=C.OUT + "/src_units.parquet", sha256=sha(C.OUT + "/src_units.parquet")),
         license_registry=dict(path="license-registry.json", sha256=sha(H + "/../item-license-registry.json")),
         protected=dict(screen_v1="/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1/protected", seqA_sha256=sha(C.PACK + "/protected/seqA_sha256.json")),
         ledger_summary=json.load(open(C.OUT + "/ledger-summary.json")) if os.path.exists(C.OUT + "/ledger-summary.json") else None)
shutil.copy(H + "/../item-license-registry.json", C.OUT + "/license-registry.json")
json.dump(m, open(C.OUT + "/manifest.json", "w"), indent=1); print("manifest written")
