#!/bin/bash
# slot-2 tree 35-slot2/ops + candidate2 explicit; digests vs the live-default controls (ld-*.csv / live-*.csv)
cd /nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/06-checks-report/replay-set
P=/nas/nas8/users/wzc/envs/scinetics-data/bin/python; O=$PWD/results/s2
T=/nas/nas8/users/wzc/docs/maps/T2-l1-all-v3/tickets/35-slot2/ops; C2=/nas/nas3/users/wzc/datasets/_catalog-v3-candidate2-20261112
S="$P submit_replay.py"
$S s2F 26 64 24 $O-f12 $T $C2 f12 --f12-n 150 > live/sub_s2F.log 2>&1 &
sleep 4; T906_SCRIPT=replay_set.py $S s2LS 8 48 6 $O-LS $T $C2 x --ledger $PWD/ledger-sample.jsonl > live/sub_s2LS.log 2>&1 &
sleep 4; T906_SCRIPT=list178_live.py $S s2L 4 16 1 $O-L $T $C2 x > live/sub_s2L.log 2>&1 &
sleep 4; $S s2A 26 64 24 $O-A $T $C2 A > live/sub_s2A.log 2>&1 &
sleep 4; $S s2B 14 64 12 $O-B $T $C2 pmc_oa,protein,compound > live/sub_s2B.log 2>&1 &
sleep 4; $S s2Z 8 220 6 $O-Z $T $C2 zinc > live/sub_s2Z.log 2>&1 &
sleep 4; $S s2R 8 48 6 $O-R $T $C2 rna --n-scale 0.3 > live/sub_s2R.log 2>&1 &
sleep 4; $S s2W 8 48 6 $O-W $T $C2 struct --n-scale 0.3 > live/sub_s2W.log 2>&1 &
sleep 4; $S s2S 8 48 6 $O-S $T $C2 small --n-scale 0.3 > live/sub_s2S.log 2>&1 &
sleep 4; $S s2G 8 48 6 $O-G $T $C2 gene --n-scale 0.3 > live/sub_s2G.log 2>&1 &
wait
