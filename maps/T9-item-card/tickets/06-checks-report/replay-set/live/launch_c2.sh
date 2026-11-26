#!/bin/bash
# regression of the live-default groups on candidate2 (slot-1 reader tree + candidate2 catalog), sizes as results-live-default
cd /nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/06-checks-report/replay-set
P=/nas/nas8/users/wzc/envs/scinetics-data/bin/python; O=$PWD/results/c2
S1=/nas/nas8/users/wzc/docs/maps/T2-l1-all-v3/tickets/31-combined-slot/ops; C2=/nas/nas3/users/wzc/datasets/_catalog-v3-candidate2-20261112
S="$P submit_replay.py"
$S c2B 14 64 12 $O-B $S1 $C2 pmc_oa,protein,compound > live/sub_c2B.log 2>&1 &
sleep 3; $S c2S 8 48 6 $O-S $S1 $C2 small --n-scale 0.3 > live/sub_c2S.log 2>&1 &
sleep 3; $S c2W 8 48 6 $O-W $S1 $C2 struct --n-scale 0.3 > live/sub_c2W.log 2>&1 &
sleep 3; $S c2R 8 48 6 $O-R $S1 $C2 rna --n-scale 0.3 > live/sub_c2R.log 2>&1 &
sleep 3; $S c2G 8 48 6 $O-G $S1 $C2 gene --n-scale 0.3 > live/sub_c2G.log 2>&1 &
sleep 3; $S c2Z 8 220 6 $O-Z $S1 $C2 zinc > live/sub_c2Z.log 2>&1 &
sleep 3; $S c2A 26 64 24 $O-A $S1 $C2 A > live/sub_c2A.log 2>&1 &
wait
