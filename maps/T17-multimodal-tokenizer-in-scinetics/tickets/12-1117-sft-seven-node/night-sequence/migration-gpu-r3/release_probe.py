import os,json,time,socket,pathlib,subprocess,fcntl
root='/mnt/h100t-30t/users/wzc/runs/t17-48rank-native-gate-20261118-r2401';run=[]
for p in pathlib.Path('/proc').iterdir():
 try:
  if not p.name.isdigit() or p.stat().st_uid!=os.getuid():continue
  cmd=(p/'cmdline').read_bytes().replace(b'\0',b' ').decode(errors='replace')
  if root in cmd:run.append({'pid':int(p.name),'cmdline':cmd})
 except (FileNotFoundError,PermissionError,ProcessLookupError):pass
rows=subprocess.check_output(['nvidia-smi','--query-gpu=index,uuid,memory.used','--format=csv,noheader,nounits'],text=True)
apps=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,used_memory,gpu_uuid','--format=csv,noheader,nounits'],text=True)
locks={};base=pathlib.Path('/tmp')/f'cluster-resource-executor-{os.getuid()}'
for name in [f'cpu-{x}' for x in list(range(8))+list(range(64,72))]+[row.split(',')[1].strip() for row in rows.splitlines()]:
 with (base/(name+'.lock')).open('a+') as f:
  try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks[name]='free';fcntl.flock(f,fcntl.LOCK_UN)
  except BlockingIOError:locks[name]='held'
print(json.dumps({'host':socket.gethostname(),'time':time.time(),'run_processes':run,'gpu_rows':rows,'compute_apps':apps,'locks':locks,'release_verified':not run and not apps.strip() and all(x=='free' for x in locks.values())},indent=2))
