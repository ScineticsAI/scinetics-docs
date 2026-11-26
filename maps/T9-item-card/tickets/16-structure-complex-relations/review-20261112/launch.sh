#!/bin/bash
# launch.sh NAME NODE CORES MEM_GIB MAX_SECONDS script args...   (reviewer; same executor mechanism as the worker's run/launch.sh)
set -e
T=/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/16-structure-complex-relations/review-20261112; R=$T/run; X=/nas/nas8/users/wzc/.codex/skills/cluster-resource-executor/scripts
NAME=$1; NODE=$2; CORES=$3; MEM=$4; MAXS=$5; shift 5
python3 - "$NAME" "$NODE" "$CORES" "$MEM" "$MAXS" "$@" <<'P'
import json,sys
name,node,cores,mem,maxs=sys.argv[1:6]; argv=sys.argv[6:]
T="/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/16-structure-complex-relations/review-20261112"
t={"name":name,"kind":"cpu","authorized_nodes":[node],"gpus_per_worker":0,"min_cpu_cores":max(1,int(cores)//2),"max_cpu_cores":int(cores),"memory_gib":int(mem),
 "output_mount":"/nas/nas6","output_reserve_gib":500,"estimated_output_gib":1,"workers":1,"shardable":False,"cwd":T,
 "argv":["/usr/bin/prlimit","--as=%d"%(int(mem)*2**30*2),"/nas/nas8/users/wzc/envs/scinetics-data/bin/python","-I"]+argv,"max_runtime_seconds":int(maxs),"inputs":[]}
json.dump(t,open(f"{T}/run/{name}.json","w"),indent=1)
P
python3 $X/resources.py probe --out $R/$NAME.snap.json --task $R/$NAME.json >/dev/null
python3 $X/resources.py plan --snapshot $R/$NAME.snap.json --task $R/$NAME.json --out $R/$NAME.plan.json >/dev/null
python3 $X/resources.py launch --plan $R/$NAME.plan.json --run-id $NAME-0 | tee $R/$NAME.launch0.log
