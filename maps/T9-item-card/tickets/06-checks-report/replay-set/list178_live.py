#!/usr/bin/env python3
"""178-item failure list on the LIVE DEFAULT reader (no env, no path argument): wraps ../code/catalog_failure_repro.py with PER_DS=30, SEED=908101. usage: list178_live.py --out PREFIX [ignored...]"""
import os, runpy, sys
a = sys.argv; out = a[a.index("--out") + 1] + ".json"
ops = a[a.index("--reader-ops") + 1] if "--reader-ops" in a else None; cat = a[a.index("--catalog") + 1] if "--catalog" in a else None
if cat: os.environ["L1_V3_CATALOG"] = cat
else: os.environ.pop("L1_V3_CATALOG", None)
sys.argv = ["catalog_failure_repro.py", out, "30", "908101"] + ([ops] if ops else [])
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../code/catalog_failure_repro.py"), run_name="__main__")
os._exit(0)
