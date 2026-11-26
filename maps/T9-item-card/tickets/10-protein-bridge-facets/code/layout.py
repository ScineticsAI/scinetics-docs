#!/usr/bin/env python3
"""T9-10: final directory layout (renames inside the output directory only, no copies, no deletes):
build/items -> items/B/prot-pack-v3 ; build/facets -> facets/B/prot-pack-v3 ; build/outcome -> outcome ; build/hits -> isolation/hits ; build/stats -> stats-build.  usage: layout.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
m = [("build/items", "items/B/prot-pack-v3"), ("build/facets", "facets/B/prot-pack-v3"), ("build/outcome", "outcome"), ("build/hits", "isolation/hits"), ("build/stats", "stats-build")]
for a, b in m:
    sa, sb = os.path.join(C.OUT, a), os.path.join(C.OUT, b)
    if os.path.exists(sb): print("exists", b); continue
    os.makedirs(os.path.dirname(sb), exist_ok=True); os.rename(sa, sb); print("moved", a, "->", b)
