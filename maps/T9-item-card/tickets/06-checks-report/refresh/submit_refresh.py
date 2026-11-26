#!/usr/bin/env python3
"""submit one refresh_line.py run through cluster-resource-executor (CPU only), retrying on lease conflicts. usage: submit_refresh.py LINE CORES MEM_GIB [refresh_line args...]
workers = cores (duckdb threads / pool size); leases = workers actually started."""
import json, subprocess, sys, time, os
SK = "/nas/nas8/users/wzc/.codex/skills/cluster-resource-executor/scripts/resources.py"; H = os.path.dirname(os.path.abspath(__file__))
line, cores, mem = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); extra = sys.argv[4:]
for k in range(20):
    runid = "t9-06rf-%s-%s%s" % (line, time.strftime("%H%M%S", time.gmtime()), k)
    task = dict(name="t9-06rf-" + line, kind="cpu", authorized_nodes=os.environ.get("T906_NODES", "node-16,node-7,node-12").split(","), gpus_per_worker=0, min_cpu_cores=min(8, cores), max_cpu_cores=cores, memory_gib=mem,
                output_mount="/nas/nas3", output_reserve_gib=50, estimated_output_gib=1, workers=1, shardable=False, cwd=H,
                argv=["/usr/bin/env", "-u", "L1_V3_CATALOG", "T906_MEM_GB=%d" % mem, "/nas/nas8/users/wzc/envs/scinetics-data/bin/python", "-I", "refresh_line.py", line, "--workers", str(cores)] + extra, max_runtime_seconds=14400, inputs=[])
    tp, sp, pp = [H + "/logs/%s-%s.json" % (runid, x) for x in ("task", "snap", "plan")]
    json.dump(task, open(tp, "w"), indent=1)
    ok = True
    for a in (["probe", "--task", tp, "--out", sp], ["plan", "--snapshot", sp, "--task", tp, "--out", pp]):
        r = subprocess.run(["python3", SK] + a, capture_output=True, text=True)
        if r.returncode: print("FAIL", a[0], r.stderr[-300:]); ok = False; break
    if not ok: time.sleep(30); continue
    pl = json.load(open(pp))["placements"]
    r = subprocess.run(["python3", SK, "launch", "--plan", pp, "--placement", "0", "--run-id", runid], capture_output=True, text=True)
    rd = json.loads(r.stdout)["run_dir"] if r.returncode == 0 else None
    time.sleep(30)
    st = json.load(open(rd + "/status.json")) if rd else {}
    print(time.strftime("%T"), line, runid, pl[0]["node"], pl[0]["cpu_cores"], st.get("state"), st.get("error"), flush=True)
    if st.get("state") != "FAILED": break
    time.sleep(20)
