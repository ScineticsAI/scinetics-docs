#!/bin/bash
# regression on the LIVE DEFAULT after the window closed: no env, no --catalog, no --reader-ops (live ops tree)
cd /nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/06-checks-report/replay-set
P=/nas/nas8/users/wzc/envs/scinetics-data/bin/python; O=$PWD/results/ld
S="$P submit_replay.py"
$S ldF 26 64 24 $O-f12 - - f12 --f12-n 150 > live/sub_ldF.log 2>&1 &
sleep 4; T906_SCRIPT=replay_set.py $S ldLS 8 48 6 $O-LS - - x --ledger $PWD/ledger-sample.jsonl > live/sub_ldLS.log 2>&1 &
sleep 4; T906_SCRIPT=list178_live.py $S ldL 4 16 1 $O-L - - x > live/sub_ldL.log 2>&1 &
sleep 4; $S ldA 26 64 24 $O-A - - A > live/sub_ldA.log 2>&1 &
sleep 4; $S ldB 14 64 12 $O-B - - pmc_oa,protein,compound > live/sub_ldB.log 2>&1 &
sleep 4; $S ldZ 8 220 6 $O-Z - - zinc > live/sub_ldZ.log 2>&1 &
sleep 4; $S ldR 8 48 6 $O-R - - rna --n-scale 0.3 > live/sub_ldR.log 2>&1 &
sleep 4; $S ldW 8 48 6 $O-W - - struct --n-scale 0.3 > live/sub_ldW.log 2>&1 &
sleep 4; $S ldS 8 48 6 $O-S - - small --n-scale 0.3 > live/sub_ldS.log 2>&1 &
sleep 4; $S ldG 8 48 6 $O-G - - gene --n-scale 0.3 > live/sub_ldG.log 2>&1 &
wait
