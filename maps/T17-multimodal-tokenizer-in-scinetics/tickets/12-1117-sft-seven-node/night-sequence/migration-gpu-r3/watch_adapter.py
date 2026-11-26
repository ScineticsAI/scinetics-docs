"""Existing read-only watch; read actual H files over approved TRAIN SSH."""
import subprocess,sys
r=subprocess.run(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=5','h03','python3 /mnt/h100t-30t/users/wzc/runs/t17-48rank-native-gate-20261118-r2401/packet/watch_probe.py'],capture_output=True,text=True,timeout=20)
if r.returncode:sys.stderr.write(r.stderr);raise SystemExit(r.returncode)
print(r.stdout,end='')
