"""Same-seed rebuild: runs E1 -> (R1,R2) -> R3 -> B0 -> B1 -> ledger into T919_OUT=<OUT>-rebuild through the executor, every stage from L1 (nothing copied from the first build).
The seed is the constant 20261112 in relib.py; it only enters the hash order of appended-section lines and the build id, no randomness is used. usage: rebuild_driver.py"""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); RUN = HERE + "/../run"
OUTR = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-19-relmeas-20261112-rebuild"
PY = "/nas/nas8/users/wzc/envs/scinetics-data/bin/python"; S = "/nas/nas8/users/wzc/.codex/skills/cluster-resource-executor/scripts/resources.py"
def task(name, argv, workers=1, cores=(4, 8), mem=40, nodes=("node-16", "node-7", "node-3", "node-12")):
    t = {"name": name, "kind": "cpu", "authorized_nodes": list(nodes), "inputs": [{"storage_domain": "h100-nas", "path": "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/manifest.json"}],
         "min_cpu_cores": cores[0], "max_cpu_cores": cores[1], "memory_gib": mem, "output_mount": "/nas/nas6", "output_reserve_gib": 500, "estimated_output_gib": 20, "workers": workers,
         "shardable": workers > 1, "honors_shard_env": workers > 1, "cwd": HERE, "env": {"T919_OUT": OUTR}, "argv": ["bash", "-c", argv], "max_runtime_seconds": 14400}
    json.dump(t, open(f"{RUN}/{name}.json", "w"))
    for attempt in range(30):
        r = subprocess.run(["python3", HERE + "/xrun.py", f"{RUN}/{name}.json"], capture_output=True, text=True)
        ids = [l.split()[1] for l in r.stdout.splitlines() if l.startswith("launched")]
        time.sleep(45)
        sts = []
        for i in ids:
            rid, node = i.split("@")
            sts.append(json.loads(subprocess.run(["python3", S, "status", "--node", node, "--run-id", rid], capture_output=True, text=True).stdout))
        if ids and not any(s["state"] == "FAILED" and "lease" in str(s.get("error")) for s in sts):
            return ids
        os.environ["XSUF"] = "r%d" % attempt   # lease busy: relaunch the failed placement under a new id
    raise SystemExit("could not get leases for " + name)
def wait(ids):
    while True:
        st = [json.loads(subprocess.run(["python3", S, "status", "--node", i.split("@")[1], "--run-id", i.split("@")[0]], capture_output=True, text=True).stdout)["state"] for i in ids]
        if all(s in ("COMPLETE", "FAILED") for s in st): break
        time.sleep(20)
    if any(s != "COMPLETE" for s in st): raise SystemExit("stage failed: %s %s" % (ids, st))
    print(time.strftime("%FT%TZ", time.gmtime()), "done", ids, flush=True)
wait(task("t919rb-e1", f"{PY} -I e1_extract.py", workers=3))
a = task("t919rb-r1", f"{PY} -I r1_cpd_index.py 8 32", cores=(4, 8)); b = task("t919rb-r2", f"{PY} -I r2_seqflags.py", cores=(2, 4), mem=24); wait(a); wait(b)
wait(task("t919rb-r3", f"{PY} -I r3_resolve.py"))
for k in ("ligand_affinity", "bdb_measure", "aseq", "stab"): wait(task("t919rb-b0-" + k.replace("_", ""), f"{PY} -I b0_partition.py {k}"))
ids = [task("t919rb-b1-" + k.replace("_", ""), f"{PY} -I b1_build.py {k}", cores=(4, 8))[0] for k in ("ligand_affinity", "bdb_measure", "aseq", "stab")]
for i in ids: wait([i])
wait(task("t919rb-ledger", f"{PY} -I l1_ledger.py", mem=24))
