#!/bin/bash
set -e
export T905_OUT=/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111
D=/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/05-build-compound-pack
cd $D/code; export RESOURCE_CPU_CORES=${RESOURCE_CPU_CORES:-12}
PY=/nas/nas8/users/wzc/envs/scinetics-data/bin/python
$PY -I build_items.py --tag lickcheck --license-mode registry --license-registry $D/item-license-registry.json --units-file $D/run/rebuild_units.json
$PY -I verify_relabel.py
