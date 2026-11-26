#!/usr/bin/env python3
"""run a builder's own replay script with the reader tree and catalog chosen by ARGUMENT (the builder scripts hard-code sys.path/ops; the reader is preloaded here so they reuse it).
usage: run_builder_replay.py --reader-ops DIR --catalog CATALOG -- SCRIPT.py [script args...]"""
import os, runpy, sys
a = sys.argv[1:]; ro = a[a.index("--reader-ops") + 1] if "--reader-ops" in a else None; cat = a[a.index("--catalog") + 1] if "--catalog" in a else None; i = a.index("--"); script, rest = a[i + 1], a[i + 2:]
if cat: os.environ["L1_V3_CATALOG"] = cat
else: os.environ.pop("L1_V3_CATALOG", None)      # live default mode
sys.path.insert(0, ro or "/nas/nas8/users/wzc/code/scinetics-data/ops")
sys.path.append("/nas/nas8/users/wzc/code/scinetics-data")
from l1_v3 import reader; print("builder-replay reader", reader.__file__, "CATALOG", reader.CATALOG, "env L1_V3_CATALOG", os.environ.get("L1_V3_CATALOG"), flush=True)  # preloaded; the script's own `from l1_v3 import reader` finds this module in sys.modules
sys.argv = [script] + rest
sys.path.insert(1, os.path.dirname(script))
runpy.run_path(script, run_name="__main__")
