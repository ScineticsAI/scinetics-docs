#!/bin/bash
set -e
D=/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/05-build-compound-pack
P=/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111
cd $D/code; export RESOURCE_CPU_CORES=${RESOURCE_CPU_CORES:-16}
PY=/nas/nas8/users/wzc/envs/scinetics-data/bin/python
A="--out $P/patch/isolation_hold --side $P/side --only-held --hold-file $P/patch/isolation_hold/held_dev_test.parquet --units-file $P/patch/isolation_hold/units_dev_test.json --license-mode registry --license-registry $D/item-license-registry.json"
$PY -I build_items.py $A --tag holddt
$PY -I build_items.py $A --tag holddtbodies --bodies-only --dump-mod 1
