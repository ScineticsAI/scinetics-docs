#!/bin/bash
# J4 chain: same-seed rebuild on 12 sampled units (+bodies), registry-mode build on 2 units, then check_items.py
set -e
export T905_TAG=build3
export T905_OUT=/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111
PY=/nas/nas8/users/wzc/envs/scinetics-data/bin/python
D=/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/05-build-compound-pack
cd $D/code
export RESOURCE_CPU_CORES=${RESOURCE_CPU_CORES:-12}
$PY -I build_items.py --tag rebuild --units-file $D/run/rebuild_units.json --dump-mod 50
$PY -I build_items.py --tag registry --license-mode registry --units-file $D/run/registry_units.json
$PY -I check_items.py
