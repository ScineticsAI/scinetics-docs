import json, subprocess, sys, time, os
name, nodes, mem = sys.argv[1], sys.argv[2], int(sys.argv[3]); cmd = sys.argv[4:]
T = os.path.dirname(os.path.abspath(__file__))
R = "/nas/nas8/users/wzc/.codex/skills/cluster-resource-executor/scripts/resources.py"
t = {"name": name, "kind": "cpu", "authorized_nodes": nodes.split(","), "gpus_per_worker": 0, "min_cpu_cores": 1, "max_cpu_cores": 1,
     "memory_gib": mem, "output_mount": "/nas/nas6", "output_reserve_gib": 50, "estimated_output_gib": 0.1, "workers": 1, "shardable": False,
     "cwd": T, "argv": ["/usr/bin/prlimit", "--as=%d" % (mem * 2 * 2**30), "/nas/nas8/users/wzc/envs/scinetics-data/bin/python", "-I", *cmd],
     "max_runtime_seconds": 7200, "inputs": []}
tj = f"{T}/{name}.json"; json.dump(t, open(tj, "w"), indent=1)
sh = lambda *a: subprocess.run(["python3", R, *a], capture_output=True, text=True)
p = sh("probe", "--task", tj, "--out", f"{T}/{name}.snap.json"); print(p.stdout[-200:], p.stderr[-300:])
p = sh("plan", "--snapshot", f"{T}/{name}.snap.json", "--task", tj, "--out", f"{T}/{name}.plan.json"); print(p.stdout[-200:], p.stderr[-300:])
rid = f"{name}-{int(time.time())}"
p = sh("launch", "--plan", f"{T}/{name}.plan.json", "--placement", "0", "--run-id", rid); print(rid, p.stdout[-400:], p.stderr[-300:])
