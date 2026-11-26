"""Expose only the existing T79 N structure releases to wzc, read-only."""
import concurrent.futures
import json
from pathlib import Path
import shlex
import subprocess
import sys

REMOTE = r"""
import json,os,pwd,stat,subprocess,pathlib
source='/root/nfsdata/teams/scinetics/datasets/n-pool'
base=pathlib.Path('/mnt/scinetics-primary')
target=base/'data'
def run(args):return subprocess.check_output(args,text=True).strip()
actual=run(['findmnt','-n','-o','SOURCE','--target','/root/nfsdata'])
assert actual=='10.212.106.5:/nfs/2026-11-20-10T',actual
user=pwd.getpwnam('wzc')
assert user.pw_uid==2100
assert os.path.isdir(source)
if base.exists():
 assert not base.is_symlink() and base.stat().st_uid==user.pw_uid and stat.S_IMODE(base.stat().st_mode)==0o700
else:
 base.mkdir(mode=0o700);os.chown(base,user.pw_uid,user.pw_gid)
target.mkdir(exist_ok=True)
unit=run(['systemd-escape','--path','--suffix=mount',str(target)])
content=f'''[Unit]
Description=T79 versioned N structure releases for wzc, read only
RequiresMountsFor={source}
ConditionPathIsMountPoint=/root/nfsdata
After=remote-fs.target
[Mount]
What={source}
Where={target}
Type=none
Options=bind,ro
[Install]
WantedBy=multi-user.target
'''
p=pathlib.Path('/etc/systemd/system')/unit
if p.exists():assert p.read_text()==content,'different existing mount unit'
else:p.write_text(content)
subprocess.run(['systemctl','daemon-reload'],check=True)
subprocess.run(['systemctl','enable','--now',unit],check=True,capture_output=True)
mount=json.loads(run(['findmnt','-J','-o','SOURCE,TARGET,OPTIONS','--mountpoint',str(target)]))
assert 'ro' in mount['filesystems'][0]['options'].split(',')
print(json.dumps(dict(unit=unit,mount=mount,source=source,target=str(target),account='wzc',uid=user.pw_uid,enabled=run(['systemctl','is-enabled',unit]),active=run(['systemctl','is-active',unit]))))
"""

def install(host):
    result=subprocess.run(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=8',host,'sudo -n python3 -c '+shlex.quote(REMOTE)],capture_output=True,text=True,timeout=60)
    return dict(host=host,returncode=result.returncode,stdout=result.stdout,stderr=result.stderr)

if __name__=='__main__':
    hosts=sys.argv[1:]
    root=Path('scratch/infra/t79-primary-entry');root.mkdir(parents=True,exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for result in pool.map(install,hosts):
            (root/(result['host']+'-reader-mount.json')).write_text(json.dumps(result,indent=2)+'\n')
            print(json.dumps(result))
