#!/usr/bin/env python3
"""Run one MoleculeNet task partition and its independent full audit."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PYTHON = sys.executable


def main():
    assert len(sys.argv) == 2
    name = sys.argv[1]
    assert '/' not in name and name.endswith('.native.jsonl.gz')
    for script in ('20261024-w1-moleculenet-structures.py',
                   '20261024-w1-moleculenet-structures-audit.py'):
        subprocess.run([PYTHON, str(HERE / script), name], check=True)


if __name__ == '__main__':
    main()
