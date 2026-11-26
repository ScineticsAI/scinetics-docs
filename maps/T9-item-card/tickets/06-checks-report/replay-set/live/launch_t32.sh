#!/bin/bash
# rerun on the ticket-32 reader tree + candidate2
cd /nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/06-checks-report/replay-set
P=/nas/nas8/users/wzc/envs/scinetics-data/bin/python; O=$PWD/results/t32
T32=/nas/nas8/users/wzc/docs/maps/T2-l1-all-v3/tickets/32-fastq-payload-column/ops; C2=/nas/nas3/users/wzc/datasets/_catalog-v3-candidate2-20261112
S="$P submit_replay.py"
$S t32F 8 48 6 $O-f12 $T32 $C2 f12 --f12-n 150 > live/sub_t32F.log 2>&1 &
sleep 3; T906_SCRIPT=list178_live.py $S t32L 4 16 1 $O-L $T32 $C2 x > live/sub_t32L.log 2>&1 &
sleep 3; T906_SCRIPT=replay_set.py $S t32LS 8 48 6 $O-LS $T32 $C2 x --ledger $PWD/ledger-sample.jsonl > live/sub_t32LS.log 2>&1 &
sleep 3; $S t32B 14 64 12 $O-B $T32 $C2 pmc_oa,protein,compound > live/sub_t32B.log 2>&1 &
sleep 3; $S t32S 8 48 6 $O-S $T32 $C2 small --n-scale 0.3 > live/sub_t32S.log 2>&1 &
sleep 3; $S t32W 8 48 6 $O-W $T32 $C2 struct --n-scale 0.3 > live/sub_t32W.log 2>&1 &
sleep 3; $S t32R 8 48 6 $O-R $T32 $C2 rna --n-scale 0.3 > live/sub_t32R.log 2>&1 &
sleep 3; $S t32G 8 48 6 $O-G $T32 $C2 gene --n-scale 0.3 > live/sub_t32G.log 2>&1 &
sleep 3; $S t32Z 8 220 6 $O-Z $T32 $C2 zinc > live/sub_t32Z.log 2>&1 &
sleep 3; $S t32A 26 64 24 $O-A $T32 $C2 A > live/sub_t32A.log 2>&1 &
wait
