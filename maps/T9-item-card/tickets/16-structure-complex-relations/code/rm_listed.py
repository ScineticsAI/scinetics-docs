"""Remove exactly the paths of an approved list (TSV: ticket, realpath, files, bytes), after re-verifying each: path is in the list, realpath == path, no symlink in it, file count equal, du -sb <= listed bytes.
Anything failing is skipped and reported. No wildcards, no parents. usage: rm_listed.py LIST OUTJSON"""
import json, os, shutil, subprocess, sys, time
lst, oj = sys.argv[1:3]
rows = [l.rstrip("\n").split("\t") for l in open(lst) if l.strip()]
allowed = {r[1]: r for r in rows}
def df(m): s = os.statvfs(m); return s.f_bavail * s.f_frsize
R = {"list": lst, "started_utc": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "df_before": {m: df(m) for m in ("/nas/nas5", "/nas/nas6")}, "paths": []}
tot = 0
for t, p, f, b in rows:
    e = {"ticket": t, "path": p, "listed_files": int(f), "listed_bytes": int(b)}
    try:
        assert p in allowed and os.path.isabs(p) and "*" not in p and os.path.realpath(p) == p and not os.path.islink(p), "path check"
        nl = subprocess.run(["find", p, "-type", "l"], capture_output=True, text=True).stdout.count("\n"); assert nl == 0, "symlink inside"
        nf = int(subprocess.run("find %r -type f | wc -l" % p, shell=True, capture_output=True, text=True).stdout); assert nf == int(f), "file count %d" % nf
        du = int(subprocess.run(["du", "-sb", p], capture_output=True, text=True).stdout.split()[0]); assert 0 < du <= int(b), "du %d" % du
        shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
        assert not os.path.exists(p)
        e.update(status="removed", bytes_removed=du, files_removed=nf); tot += du
    except Exception as ex:
        e.update(status="SKIPPED", reason=str(ex))
    R["paths"].append(e); print(e, flush=True)
R["total_bytes_removed"] = tot; R["df_after"] = {m: df(m) for m in ("/nas/nas5", "/nas/nas6")}
json.dump(R, open(oj, "w"), indent=1); print(json.dumps({k: R[k] for k in ("df_before", "df_after", "total_bytes_removed")}))
