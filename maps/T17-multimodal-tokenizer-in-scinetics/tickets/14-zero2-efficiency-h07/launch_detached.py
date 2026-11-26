"""Launch the existing bounded native supervisor independently of any terminal."""
import json
from pathlib import Path
import subprocess
import sys
import time

root=Path(__file__).parent.parent
assert not (root/'launch.intent').exists()
with (root/'supervisor.log').open('x') as log:
    child=subprocess.Popen([sys.executable,str(root/'packet/node_run.py')],cwd=root,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
receipt={'supervisor_pid':child.pid,'time':time.time(),'run_id':root.name,'terminal_dependency':False}
(root/'detached-launch.json').write_text(json.dumps(receipt,indent=2))
print(json.dumps(receipt),flush=True)
