#!/bin/bash
cd /nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/23-ledger-repointing/review-code
D=/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs
for k in "$@"; do
  for try in 1 2 3 4; do
    out=$(python3 launch.py rv-rc-$k node-16,node-12,node-7,node-3 32 $PWD/chk3.py $k 2>&1 | tail -2 | head -1)
    rid=$(echo "$out" | awk '{print $1}'); echo "$k $rid"
    for i in $(seq 1 120); do sleep 5; st=$(python3 -c "import json;s=json.load(open('$D/$rid/status.json'));print(s['state'],s.get('error'),s.get('exit_code'))" 2>/dev/null); case "$st" in RUNNING*|STARTING*|PREFLIGHT*) ;; *) break;; esac; done
    echo "$k $rid $st"; case "$st" in COMPLETE*) break;; esac; sleep 10
  done
done
