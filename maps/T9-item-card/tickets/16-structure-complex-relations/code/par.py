"""par.py K script.py args... : run K shard processes of script.py (RESOURCE_SHARD_INDEX/COUNT in env), wait, exit non-zero if any fails."""
import os, subprocess, sys
k = int(sys.argv[1]); here = os.path.dirname(os.path.abspath(__file__))
ps = []
for i in range(k):
    e = dict(os.environ, RESOURCE_SHARD_INDEX=str(i), RESOURCE_SHARD_COUNT=str(k))
    ps.append(subprocess.Popen([sys.executable, "-I", here + "/" + sys.argv[2]] + sys.argv[3:], env=e))
rc = [p.wait() for p in ps]; print("exit codes", rc, flush=True); sys.exit(1 if any(rc) else 0)
