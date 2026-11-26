#!/usr/bin/env python3
"""T9-22 seed control: the same builder with a different build seed (only the cap tie-break and the build_seed column may change). usage: build22_seedctl.py SEED defs OUT TAG"""
import os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable, "-s"] + sys.argv)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
seed = int(sys.argv[1]); sys.argv = [sys.argv[0]] + sys.argv[2:]
import lib22, render22, build22
lib22.SEED = seed; render22.SEED = seed
build22.main()
