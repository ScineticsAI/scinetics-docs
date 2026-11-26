#!/usr/bin/env python3
"""submit one replay_set.py job through cluster-resource-executor (CPU only), retrying on lease conflicts.
usage: submit_replay.py NAME CORES MEM_GIB WORKERS OUTPREFIX READER_OPS CATALOG LINES [extra replay_set args...]"""
import json, subprocess, sys, time, os
SK = "/nas/nas8/users/wzc/.codex/skills/cluster-resource-executor/scripts/resources.py"
H = os.path.dirname(os.path.abspath(__file__))
name, cores, mem, workers, outp, ops, cat, lines = sys.argv[1:9]; extra = sys.argv[9:]
for k in range(15):
    runid = "t9-06rs-%s-%s%s" % (name, time.strftime("%H%M%S", time.gmtime()), k)
    task = dict(name="t9-06rs-" + name, kind="cpu", authorized_nodes=os.environ.get("T906_NODES", "node-16,node-7,node-3,node-12").split(","), gpus_per_worker=0, min_cpu_cores=min(8, int(cores)), max_cpu_cores=int(cores), memory_gib=int(mem),
                output_mount="/nas/nas3", output_reserve_gib=100, estimated_output_gib=1, workers=1, shardable=False, cwd=H,
                argv=["/usr/bin/env", "-u", "L1_V3_CATALOG", "/usr/bin/prlimit", "--as=%d" % int(int(mem) * 0.9 * 2**30), "/nas/nas8/users/wzc/envs/scinetics-data/bin/python", "-I"] + (os.environ["T906_SCRIPT"].split() if os.environ.get("T906_SCRIPT") else ["replay_set.py"]) + ([] if ops == "-" else ["--reader-ops", ops]) + ([] if cat == "-" else ["--catalog", cat]) + ["--out", outp,
                      "--workers", workers, "--lines", lines] + extra, max_runtime_seconds=14400, inputs=[])
    tp, sp, pp = [H + "/results/%s-%s.json" % (runid, x) for x in ("task", "snap", "plan")]
    json.dump(task, open(tp, "w"), indent=1)
    for a in (["probe", "--task", tp, "--out", sp], ["plan", "--snapshot", sp, "--task", tp, "--out", pp]):
        r = subprocess.run(["python3", SK] + a, capture_output=True, text=True)
        if r.returncode: print("FAIL", a[0], r.stderr[-300:]); sys.exit(1)
    pl = json.load(open(pp))["placements"]
    r = subprocess.run(["python3", SK, "launch", "--plan", pp, "--placement", "0", "--run-id", runid], capture_output=True, text=True)
    rd = json.loads(r.stdout)["run_dir"] if r.returncode == 0 else None
    time.sleep(40)
    st = json.load(open(rd + "/status.json")) if rd else {}
    print(time.strftime("%T"), name, runid, pl[0]["node"], pl[0]["cpu_cores"], st.get("state"), st.get("error"), flush=True)
    if st.get("state") != "FAILED": break
    time.sleep(30)
