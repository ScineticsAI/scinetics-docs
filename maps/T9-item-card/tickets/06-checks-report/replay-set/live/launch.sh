#!/bin/bash
# LIVE DEFAULT replay: no --reader-ops, no --catalog ("-"), L1_V3_CATALOG unset inside the task (env -u). quick groups first.
cd /nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/06-checks-report/replay-set
P=/nas/nas8/users/wzc/envs/scinetics-data/bin/python; O=$PWD/results/live
S="$P submit_replay.py"
T906_SCRIPT=list178_live.py $S liveL 4 16 1 $O-L - - x > live/sub_L.log 2>&1 &
sleep 3; $S liveR 8 48 6 $O-R - - rna --n-scale 0.3 > live/sub_R.log 2>&1 &
sleep 3; $S liveW 8 48 6 $O-W - - struct --n-scale 0.3 > live/sub_W.log 2>&1 &
sleep 3; $S liveS 8 48 6 $O-S - - small --n-scale 0.3 > live/sub_S.log 2>&1 &
sleep 3; $S liveG 8 48 6 $O-G - - gene --n-scale 0.3 > live/sub_G.log 2>&1 &
sleep 3; $S liveZ 8 220 6 $O-Z - - zinc > live/sub_Z.log 2>&1 &
sleep 3; $S liveB 14 64 12 $O-B - - pmc_oa,protein,compound > live/sub_B.log 2>&1 &
sleep 3; $S liveA 26 64 24 $O-A - - A > live/sub_A.log 2>&1 &
wait
