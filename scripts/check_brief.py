#!/usr/bin/env python3
"""Project entry point for the task-brief skill's canonical checker."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    runpy.run_path(
        str(Path.home() / ".codex/skills/task-brief/scripts/check_brief.py"),
        run_name="__main__",
    )
