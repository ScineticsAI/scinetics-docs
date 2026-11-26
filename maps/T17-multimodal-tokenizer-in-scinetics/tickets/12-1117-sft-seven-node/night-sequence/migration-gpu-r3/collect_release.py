import json,subprocess,concurrent.futures
from pathlib import Path
p=Path(__file__).resolve().parent;remote='/mnt/n/wzc/nas8/users/wzc/docs/'+str(p.relative_to('/nas/nas8/users/wzc/docs'))+'/release_probe.py'
def probe(host):
 r=subprocess.run(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=8',host,'python3',remote],capture_output=True,text=True,timeout=20)
 (p/(host+'-release.stderr')).write_text(r.stderr);assert r.returncode==0,r.stderr
 v=json.loads(r.stdout);(p/(host+'-release.json')).write_text(json.dumps(v,indent=2)+'\n');return v
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:a=list(ex.map(probe,[f'h{i:02}' for i in range(3,9)]))
(p/'release-all.json').write_text(json.dumps(a,indent=2)+'\n');assert all(x['release_verified'] for x in a)
