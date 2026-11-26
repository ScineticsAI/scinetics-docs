#!/usr/bin/env python3
"""T9-22 same-seed rebuild of the compound annotation segment into a NEW directory: extract -> lookup (one shard, all items) -> seg. usage: rebuild_pc.py OUT TAG"""
import os, subprocess, sys
out, tag = sys.argv[1:3]
d = os.path.dirname(os.path.abspath(__file__))
assert not os.path.exists("%s/%s" % (out, tag)), "rebuild directory must not exist"
env = dict(os.environ); env.pop("RESOURCE_SHARD_INDEX", None); env.pop("RESOURCE_SHARD_COUNT", None)
for mode in ("extract", "lookup", "seg"):
    subprocess.check_call([sys.executable, "-s", d + "/build_pcseg.py", mode, out, tag], env=env)
