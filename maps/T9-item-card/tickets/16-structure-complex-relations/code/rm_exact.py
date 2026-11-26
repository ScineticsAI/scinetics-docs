"""Remove exactly one folder after checks (user-approved deletion via the desk, 2026-11-12): path must resolve (no symlink anywhere) to
/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-bands-spec-20261112/_superseded_wrong_bands . usage: rm_exact.py PATH"""
import os, shutil, sys
want = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-bands-spec-20261112/_superseded_wrong_bands"
p = sys.argv[1]
assert p == want, p
assert os.path.realpath(p) == want and not os.path.islink(p), "symlink or moved"
n = sum(len(f) for _, _, f in os.walk(p)); b = sum(os.path.getsize(os.path.join(d, x)) for d, _, f in os.walk(p) for x in f)
print("removing", p, "files", n, "bytes", b, flush=True)
for d, ds_, fs in os.walk(p):
    for x in ds_:
        assert not os.path.islink(os.path.join(d, x))
shutil.rmtree(p)
print("removed; exists:", os.path.exists(p), flush=True)
