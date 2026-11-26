#!/bin/bash
# FULL set on the recomposed tree f17da37d + candidate2 (the A text group and the ledger sample of this tree were run earlier: results/t232-A.*, t232-LS.json)
cd /nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/06-checks-report/replay-set
P=/nas/nas8/users/wzc/envs/scinetics-data/bin/python; O=$PWD/results/t232full
T=/nas/nas8/users/wzc/docs/maps/T2-l1-all-v3/tickets/31-combined-slot/recompose-t232/ops; C2=/nas/nas3/users/wzc/datasets/_catalog-v3-candidate2-20261112
S="$P submit_replay.py"
$S t232fF 26 64 24 $O-f12 $T $C2 f12 --f12-n 150 > live/sub_t232fF.log 2>&1 &
sleep 3; T906_SCRIPT=list178_live.py $S t232fL 4 16 1 $O-L $T $C2 x > live/sub_t232fL.log 2>&1 &
sleep 3; $S t232fB 26 64 24 $O-B $T $C2 pmc_oa,protein,compound > live/sub_t232fB.log 2>&1 &
sleep 3; $S t232fS 8 48 6 $O-S $T $C2 small --n-scale 0.3 > live/sub_t232fS.log 2>&1 &
sleep 3; $S t232fW 8 48 6 $O-W $T $C2 struct --n-scale 0.3 > live/sub_t232fW.log 2>&1 &
sleep 3; $S t232fR 8 48 6 $O-R $T $C2 rna --n-scale 0.3 > live/sub_t232fR.log 2>&1 &
sleep 3; $S t232fG 8 48 6 $O-G $T $C2 gene --n-scale 0.3 > live/sub_t232fG.log 2>&1 &
sleep 3; $S t232fZ 8 220 6 $O-Z $T $C2 zinc > live/sub_t232fZ.log 2>&1 &
wait
