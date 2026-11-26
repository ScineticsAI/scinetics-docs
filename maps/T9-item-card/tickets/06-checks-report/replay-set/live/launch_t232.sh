#!/bin/bash
cd /nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/06-checks-report/replay-set
P=/nas/nas8/users/wzc/envs/scinetics-data/bin/python; O=$PWD/results/t232
T=/nas/nas8/users/wzc/docs/maps/T2-l1-all-v3/tickets/31-combined-slot/recompose-t232/ops; C2=/nas/nas3/users/wzc/datasets/_catalog-v3-candidate2-20261112
$P submit_replay.py t232F 8 48 6 $O-fastq $T $C2 f12 --f12-n 150 --f12-ds nas4-supplemental:fastq > live/sub_t232F.log 2>&1 &
sleep 3; T906_SCRIPT=replay_set.py $P submit_replay.py t232LS 8 48 6 $O-LS $T $C2 x --ledger $PWD/ledger-sample.jsonl > live/sub_t232LS.log 2>&1 &
sleep 3; $P submit_replay.py t232A 26 64 24 $O-A $T $C2 A > live/sub_t232A.log 2>&1 &
wait
