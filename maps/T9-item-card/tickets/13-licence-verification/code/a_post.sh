#!/bin/bash
PY=/nas/nas8/users/wzc/envs/sglang-d2-b4822bae-20261013/bin/python
$PY -I /nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/13-licence-verification/code/a_fix.py /nas/nas6/users/wzc/datasets/training-items-v1/a-20261111-r1 && $PY -I /nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/13-licence-verification/code/a_retag.py /nas/nas6/users/wzc/datasets/training-items-v1/a-20261111-r1 aggregate
