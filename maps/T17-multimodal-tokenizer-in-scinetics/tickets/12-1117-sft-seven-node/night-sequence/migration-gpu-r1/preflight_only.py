import concurrent.futures,json,subprocess,time
from pathlib import Path
p=Path(__file__).resolve().parent
root='/mnt/h100t-30t/users/wzc/runs/t17-48rank-native-gate-20261118-r074'
def check(host):
 cmd='CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 taskset -c 0-7,64-71 /mnt/h100t-30t/users/wzc/envs/adt-rl/bin/python '+root+'/packet/preflight.py'
 r=subprocess.run(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=8',host,cmd],text=True,capture_output=True,timeout=100)
 (p/(host+'-fixed-preflight.log')).write_text(r.stdout+r.stderr)
 return {'host':host,'time':time.time(),'rc':r.returncode}
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:results=list(pool.map(check,[f'h{i:02}' for i in range(3,9)]))
(p/'preflight-cache.json').write_text(json.dumps(results,indent=2)+'\n');assert all(r['rc']==0 for r in results)
