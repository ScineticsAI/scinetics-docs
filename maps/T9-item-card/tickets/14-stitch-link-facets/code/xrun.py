"""Wrapper: probe -> plan -> launch every placement of a cluster-resource-executor CPU task.
usage: xrun.py <task.json> [--wait-nodes node-7,node-16]   run ids = <name>-<i>; writes <task>.plan.json next to it."""
import json, subprocess, sys, os, time
S = "/nas/nas8/users/wzc/.codex/skills/cluster-resource-executor/scripts/resources.py"
task = os.path.abspath(sys.argv[1]); base = task[:-5]
subprocess.run(["python3", S, "probe", "--task", task, "--out", base + ".snap.json"], check=True, stdout=subprocess.DEVNULL)
subprocess.run(["python3", S, "plan", "--snapshot", base + ".snap.json", "--task", task, "--out", base + ".plan.json"], check=True, stdout=subprocess.DEVNULL)
plan = json.load(open(base + ".plan.json")); name = plan["task"]["name"]
print("plan status", plan.get("status"), [(p["node"], p["cpu_cores"], p.get("host_memory_gib")) for p in plan["placements"]], "excluded", str(plan.get("excluded"))[:300])
for i, p in enumerate(plan["placements"]):
    rid = f"{name}{os.environ.get('XSUF','')}-{i}"
    lf = open(base + f".launch{os.environ.get('XSUF','')}{i}.log", "w")
    pr = subprocess.Popen(["python3", S, "launch", "--plan", base + ".plan.json", "--placement", str(i), "--run-id", rid], stdout=lf, stderr=subprocess.STDOUT, start_new_session=True)
    print("launched", f"{rid}@{p['node']}", "pid", pr.pid)
    time.sleep(2)
