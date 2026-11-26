"""Invoke the unchanged migration entry, adding B-only measurement after its adapter."""
import argparse
import runpy
import sys
from pathlib import Path
from measure import install as install_measurement

parser = argparse.ArgumentParser()
parser.add_argument('--migration-entry', required=True)
args, forwarded = parser.parse_known_args()
entry = Path(args.migration_entry).resolve()
sys.path.insert(0, str(entry.parent))
import migration_adapter
original_install = migration_adapter.install


def install(workflow, recipe, config):
    original_install(workflow, recipe, config)
    install_measurement(workflow, config, warmup=2)


migration_adapter.install = install
sys.argv = [str(entry), *forwarded]
runpy.run_path(str(entry), run_name='__main__')
