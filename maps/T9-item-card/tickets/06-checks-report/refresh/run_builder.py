#!/usr/bin/env python3
"""Run ONE builder check script unchanged, with every write-mode open() under a pack or another ticket redirected into the T9-06 checks dir
(the builders' own check scripts write their JSON next to the pack or into their ticket folder; T9-06 must not touch either).
usage: run_builder.py SCRIPT [args...]   env: L1_V3_CATALOG (explicit, set by the caller), PYTHONHASHSEED=0 (set by the caller so the script does not re-exec)
Prints one line 'T906_BUILDER_SCRIPT script reader=<file> CATALOG=<..> env=<..>' first, and 'T906_REDIRECT from -> to' for each redirected write."""
import builtins, io, os, runpy, sys
CHK = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-06-checks-20261111/refresh/builder-out"
PROT = ("/nas/nas6/users/wzc/datasets/training-items-v1/", "/nas/nas3/users/wzc/datasets/training-items-v1/t9-", "/nas/nas8/users/wzc/docs/maps/")
script = os.path.abspath(sys.argv[1]); rest = sys.argv[2:]
_open = builtins.open
def _redir(p):
    ap = os.path.abspath(p)
    if any(ap.startswith(x) for x in PROT) and not ap.startswith(CHK):
        os.makedirs(CHK, exist_ok=True)
        to = os.path.join(CHK, os.path.basename(os.path.dirname(os.path.dirname(script))) + "__" + os.path.basename(ap))
        print("T906_REDIRECT", ap, "->", to, flush=True); return to
    return p
def myopen(f, mode="r", *a, **k):
    if isinstance(f, (str, bytes, os.PathLike)) and any(c in mode for c in "wax"): f = _redir(os.fsdecode(f))
    return _open(f, mode, *a, **k)
_MAP = {}
_orig_redir = _redir
def _redir(p):
    to = _orig_redir(p)
    if to != p: _MAP[os.path.abspath(p)] = to
    return to
_replace = os.replace
def myreplace(src, dst, *a, **k):   # builders write tmp then os.replace(tmp, final): follow the redirect of the tmp file
    s_ = os.path.abspath(os.fsdecode(src))
    if s_ in _MAP: return _replace(_MAP[s_], _redir(os.fsdecode(dst)), *a, **k)
    return _replace(src, dst, *a, **k)
os.replace = myreplace
builtins.open = myopen; io.open = myopen
sys.argv = [script] + rest
sys.path.insert(0, os.path.dirname(script))
import importlib
try:
    sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data/ops")
    from l1_v3 import reader as _r; print("T906_BUILDER_SCRIPT", os.path.basename(script), "reader=" + _r.__file__, "CATALOG=" + str(_r.CATALOG), "env=" + str(os.environ.get("L1_V3_CATALOG")), flush=True)
except Exception as e: print("T906_BUILDER_SCRIPT", os.path.basename(script), "reader import failed", repr(e)[:200], flush=True)
runpy.run_path(script, run_name="__main__")
