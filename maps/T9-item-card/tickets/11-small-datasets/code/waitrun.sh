#!/bin/bash
# usage: waitrun.sh node:runid ...   exits when all are COMPLETE/FAILED; prints states
S=/nas/nas8/users/wzc/.codex/skills/cluster-resource-executor/scripts/resources.py
while true; do
  all=1; out=""
  for a in "$@"; do n=${a%%:*}; r=${a##*:}
    st=$(python3 $S status --node $n --run-id $r | tail -1 | python3 -c "import sys,json;d=json.loads(sys.stdin.read());print(d['state'],d.get('exit_code'))")
    out="$out $r=$st"; case "$st" in COMPLETE*|FAILED*|STOPPED*|*TIMEOUT*) ;; *) all=0;; esac
  done
  [ $all = 1 ] && { echo "$out"; exit 0; }
  sleep 20
done
