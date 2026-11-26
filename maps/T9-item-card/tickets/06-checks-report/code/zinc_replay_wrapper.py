#!/usr/bin/env python3
"""T9-06: run the T9-09 builder's OWN zinc replay (zinc_check.replay) with a new seed, writing the result into a T9-06 path instead of the builder's output dir.
usage: zinc_replay_wrapper.py N SEED RESULT_JSON"""
import os, shutil, sys
n, seed, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
sys.path.insert(0, "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/09-build-long-tail/code")
import zinc_check as zc
tmp = outp + ".dir"; os.makedirs(tmp, exist_ok=True); zc.CK = tmp
zc.replay(n, seed)
shutil.copy("%s/replay_%d.json" % (tmp, seed), outp)
