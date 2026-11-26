#!/usr/bin/env python3
"""J2: manifest.json of the v5 segment (final tag only; interim tags are listed separately and excluded)."""
import os, sys, json, glob, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import *
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""): h.update(b)
    return h.hexdigest()
def du(d):
    n = b = 0
    for dp, _, fs in os.walk(d):
        for f in fs: n += 1; b += os.lstat(os.path.join(dp, f)).st_size
    return n, b
M = {"build_id": "t9-15-cpd-facets-20261112", "seed": 20261111, "recipe": {"id": "cpd-pack", "versions": [5], "note": "T9-14 holds cpd-pack 4"},
     "recipe_code_sha256": {f: sha(f"{HERE}/{f}") for f in ("cpdlib_v4.py", "b1_build_v4.py", "a3_chembl.py", "a4_chebi.py", "a5_coconut_spectra.py", "a7_bioassay_rows.py", "a7b_bioassay_agg.py", "a8_pc_side.py", "a9_cap_activity.py", "g1_ledger.py")},
     "t905_code_sha256_used": {f: sha(f"{HERE}/../../05-build-compound-pack/code/{f}") for f in ("cpdlib.py", "units.py")},
     "inputs": {"l1_catalog_2d_sdf_units": "/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet", "l1_catalog_w1_and_pubchem_cid": "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101 (v2 catalog, explicit; not _catalog/l1-v3)",
                "pubchem_cid_l1_read_as_released": PC, "w1_l1_root": W1L1, "w1_l2_chebi": L2W1 + "/chem_chebi_pg", "t905_pack": P05, "chebi_bridge": "/nas/nas6/users/wzc/datasets/_l2_bridges/20261111-t905-chebi-pubchem",
                "protected_register": "/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1"},
     "tables": {}, "files": [], "interim_not_in_manifest": {}}
for d in ("items/final", "facets/final", "stats/final", "bodies/final", "bioassay/rows"):
    n, b = du(f"{OUT}/{d}"); M["tables"][d] = dict(files=n, bytes=b)
for pat in ("side/*.parquet", "side/*.json", "cand/*.parquet", "lookup/*.parquet", "lookup/*.json", "patch/license_retag_t915/*"):
    for f in sorted(glob.glob(f"{OUT}/{pat}")): M["files"].append(dict(path=os.path.relpath(f, OUT), bytes=os.path.getsize(f), sha256=sha(f)))
for t in ("items/full1", "items/full2", "items/test1", "items/rebuild1", "items/rebuild2", "items/rebuild3", "facets/full1", "facets/full2", "facets/test1", "facets/rebuild1", "facets/rebuild2", "facets/rebuild3", "stats/full1", "stats/full2", "stats/test1", "stats/rebuild1", "stats/rebuild2", "stats/rebuild3", "bodies/full1", "bodies/full2", "bodies/test1"):
    if os.path.isdir(f"{OUT}/{t}"):
        n, b = du(f"{OUT}/{t}"); M["interim_not_in_manifest"][t] = dict(files=n, bytes=b)
M["licence_use"] = "internal non-commercial research only"; M["licence_registry"] = "licence-registry.t915.json (copy next to this file)"
json.dump(M, open(OUT + "/manifest.json", "w"), indent=1)
import shutil; shutil.copy(HERE + "/../licence-registry.t915.json", OUT + "/licence-registry.t915.json")
print(json.dumps({k: M[k] for k in ("tables", "interim_not_in_manifest")}, indent=1))
