#!/usr/bin/env python3
"""N-only private rolling backup. No source deletion, no symlink traversal, no hashes."""
import concurrent.futures
import fcntl
import json
import os
from pathlib import Path
import shlex
import stat
import subprocess
import sys
import time

DOCS = Path('/nas/nas8/users/wzc/docs')
ROOT = DOCS/'scratch/infra/t79-08-full-sync'
OLD = DOCS/'scratch/infra/nas-backup-queue-20261121'
DEST = '/root/nfsdata/users/wzc/rolling-n-pool-t79-08'
SCRIPT = Path(__file__).resolve()
MAX_BATCH = 512 * 1024**2
FLOOR = 10 * 1024**4
SESSION = '01a1ffa7-6631-77e3-9a03-977f927a5f5a'
SERVICE = 'scinetics-n-wzc-full-sync'


def now():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def read(p, default=None):
    try:
        return json.loads(Path(p).read_text())
    except FileNotFoundError:
        return default


def save(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + '.tmp')
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')
    os.replace(tmp, p)


def run(argv, timeout=60, check=True):
    return subprocess.run(argv, capture_output=True, text=True, timeout=timeout, check=check)


def ssh(code, timeout=60):
    return run(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=8','h01', code], timeout)


def remote(code, *args, timeout=60):
    return ssh('sudo -n python3 -c '+shlex.quote(code)+' '+ ' '.join(shlex.quote(str(x)) for x in args), timeout)


def free_check(needed):
    free = int(remote('import os; s=os.statvfs("/root/nfsdata"); print(s.f_bavail*s.f_frsize)').stdout)
    if free - needed < FLOOR:
        raise RuntimeError('10 TiB destination reserve would be crossed')
    return free


def exclusions():
    paths = [x['source'] for x in read(OLD/'jobs.json', [])]
    paths += [x['source'] for x in read(DOCS/'scratch/desk/stop-20261122/t55-frozen-backup-sources.json', [])]
    paths += [read(DOCS/'maps/T79-nas-backup/tickets/06-n-stream-first/status.json')['source']]
    return paths


def held_volumes():
    return read(ROOT/'held-volumes.json', {})


def discover(volume):
    if volume in held_volumes():
        raise RuntimeError('WAITING_STORAGE: source probe suspended for '+volume)
    root = Path('/nas')/volume/'users/wzc'
    # lstat and scandir do not follow directory links into another pool/user.
    result = []
    with os.scandir(root) as entries:
        for item in entries:
            st = item.stat(follow_symlinks=False)
            result.append(dict(source=item.path, directory=stat.S_ISDIR(st.st_mode), size=st.st_size))
    return result


def scan(job, folder):
    root = Path(job['source'])
    excluded = set(exclusions())
    chunks, names, size, files, total = [], [], 0, 0, 0
    folder.mkdir(parents=True, exist_ok=True)
    base = root if job['directory'] else root.parent
    def flush():
        nonlocal names, size
        if names:
            p = folder/f'{len(chunks):06d}.list'
            p.write_bytes(b''.join(os.fsencode(x)+b'\0' for x in names))
            chunks.append(dict(kind='files', listing=str(p), bytes=size, entries=len(names)))
            names, size = [], 0
    def add(path):
        nonlocal size, files, total
        st = path.lstat()
        rel = str(path.relative_to(base))
        n = st.st_size if stat.S_ISREG(st.st_mode) else 0
        files += 1
        total += n
        if n > MAX_BATCH:
            flush()
            chunks.append(dict(kind='large', relative=rel, bytes=n, mtime_ns=st.st_mtime_ns))
        else:
            if size+n > MAX_BATCH or len(names) >= 10000:
                flush()
            names.append(rel)
            size += n
    if str(root) in excluded:
        return dict(chunks=[], bytes=0, entries=0, delegated=True)
    if job['directory']:
        for current, dirs, leaves in os.walk(root, followlinks=False, onerror=lambda e: (_ for _ in ()).throw(e)):
            dirs[:] = sorted(x for x in dirs if str(Path(current)/x) not in excluded)
            for name in dirs + sorted(leaves):
                p = Path(current)/name
                if str(p) not in excluded:
                    add(p)
    else:
        add(root)
    flush()
    return dict(chunks=chunks, bytes=total, entries=files, source_base=str(base), planned_at=now())


def rsync(source, target, listing=None):
    argv = ['rsync','-a','--no-recursive','--dirs','--partial-dir=.t79-partial','--bwlimit=8192',
            '--timeout=180','--protect-args','-e','ssh -o BatchMode=yes -o ConnectTimeout=8',
            '--rsync-path=sudo -n rsync']
    if listing:
        argv += ['--from0','--files-from='+listing]
    argv += [str(source), 'h01:'+target]
    return run(argv, timeout=7200)


def large(job, plan, chunk, folder, index, target):
    index = folder.parent.name+'-'+str(index)
    source = Path(plan['source_base'])/chunk['relative']
    remote_done = target.rstrip('/')+'/.t79-large-'+str(index)+'.done'
    complete = remote('import os,sys; print(int(os.path.exists(sys.argv[1])))',remote_done).stdout.strip()
    if complete == '1':
        return
    st = source.stat()
    signature = (chunk['bytes'], chunk['mtime_ns'])
    if (st.st_size, st.st_mtime_ns) != signature:
        raise RuntimeError('rolling large file changed since plan; replan required: '+str(source))
    output = target.rstrip('/')+'/'+chunk['relative']
    control = DEST+'/.t79-control/'+job['id']+'/source-stats.json'
    existing = remote('import os,sys,json; p,c=sys.argv[1:]; d=json.load(open(c)) if os.path.exists(c) else {}; s=os.stat(p) if os.path.isfile(p) and not os.path.islink(p) else None; print(json.dumps(d.get(p) if s and d.get(p,[None])[0]==s.st_size else None))',output,control).stdout
    if json.loads(existing) == list(signature):
        return
    # Segment names bind this plan/cycle. Normal rsync temp updates, never append on mutable input.
    staging = target.rstrip('/')+'/.t79-segments-'+str(index)
    remote('import os,sys; os.makedirs(sys.argv[1],mode=0o700,exist_ok=True)', staging)
    free_check(2 * chunk['bytes'] + MAX_BATCH)
    cache = Path('/tmp/t79-08-private-segments')/folder.parent.name/job['id']
    cache.mkdir(parents=True,exist_ok=True,mode=0o700)
    local = cache/'segment.bin'
    with source.open('rb') as src:
        for offset in range(0, chunk['bytes'], MAX_BATCH):
            marker = folder/f'large-{index}-{offset}.done'
            if marker.exists():
                continue
            free_check(2 * chunk['bytes'] + MAX_BATCH)
            src.seek(offset)
            with local.open('wb') as out:
                remaining = min(MAX_BATCH, chunk['bytes']-offset)
                while remaining:
                    block = src.read(min(8*1024**2, remaining))
                    if not block:
                        raise RuntimeError('source truncated during rolling copy')
                    out.write(block)
                    remaining -= len(block)
            rsync(local, staging+'/'+f'{offset:020d}')
            marker.touch()
            local.unlink()
    st = source.stat()
    if (st.st_size, st.st_mtime_ns) != signature:
        raise RuntimeError('rolling large file changed during copy; segments not assembled: '+str(source))
    output = target.rstrip('/')+'/'+chunk['relative']
    remote('''import os,sys,shutil,json
stage,dest,size,mtime,marker,mode,control=sys.argv[1:]; os.makedirs(os.path.dirname(dest),exist_ok=True)
tmp=dest+'.t79-assembling'
with open(tmp,'wb') as out:
 for name in sorted(os.listdir(stage)):
  if name.isdigit():
   with open(stage+'/'+name,'rb') as inp: shutil.copyfileobj(inp,out,8*1024**2)
if os.stat(tmp).st_size != int(size): raise RuntimeError('segment assembly size differs')
os.utime(tmp,ns=(int(mtime),int(mtime))); os.chmod(tmp,int(mode)); os.replace(tmp,dest)
os.makedirs(os.path.dirname(control),mode=0o700,exist_ok=True)
data=json.load(open(control)) if os.path.exists(control) else {}
data[dest]=[int(size),int(mtime)]
with open(control+'.tmp','w') as f: json.dump(data,f)
os.replace(control+'.tmp',control)
open(marker,'w').close()
shutil.rmtree(stage)
''', staging, output, chunk['bytes'], chunk['mtime_ns'], remote_done, stat.S_IMODE(st.st_mode), control, timeout=7200)


def transfer(job, cycle):
    folder = ROOT/'cycles'/str(cycle)/job['id']
    folder.mkdir(parents=True, exist_ok=True)
    state = read(folder/'status.json', {})
    if state.get('status') == 'COPIED_ROLLING':
        return state
    source = Path(job['source'])
    target = DEST+'/'+str(source).removeprefix('/nas/')
    if not job['directory']:
        target = target.rsplit('/',1)[0]
    state.update(status='PLANNING', source=str(source), target=target, consistency='rolling', updated_at=now())
    save(folder/'status.json', state)
    if not (folder/'plan.json').exists():
        run([sys.executable,str(SCRIPT),'scan',json.dumps(job),str(folder)], timeout=3600)
    plan = read(folder/'plan.json')
    state.update(status='TRANSFERRING', planned_bytes=plan['bytes'], planned_entries=plan['entries'])
    save(folder/'status.json', state)
    remote('import os,sys; os.umask(0o077); os.makedirs(sys.argv[1],mode=0o700,exist_ok=True)', target)
    for index, chunk in enumerate(plan['chunks']):
        marker = folder/f'{index:06d}.done'
        if marker.exists():
            continue
        free_check(2*chunk['bytes']+MAX_BATCH)
        if chunk['kind'] == 'files':
            rsync(plan['source_base']+'/', target+'/', chunk['listing'])
        else:
            large(job, plan, chunk, folder, index, target)
        marker.touch()
        state.update(completed_batches=index+1, updated_at=now())
        save(folder/'status.json', state)
    state.update(status='COPIED_ROLLING', finished_at=now(), updated_at=now())
    save(folder/'status.json', state)
    return state


def make_queue():
    inventory = read(OLD/'inventory.json', {}).get('nodes', {})
    queue, missing = [], []
    for volume in ['nas4','nas2','nas3','nas7','nas8','nas1','nas5','nas6']:
        if volume in held_volumes():
            missing.append(dict(volume=volume, error='WAITING_STORAGE', **held_volumes()[volume]))
            continue
        try:
            found = json.loads(run([sys.executable,str(SCRIPT),'discover',volume], timeout=15).stdout)
            known = inventory.get(volume, {}).get('entries', {})
            found.sort(key=lambda x: known.get(x['source'], x['size']))
            for item in found:
                if item['source'] in exclusions():
                    continue
                item['id'] = volume+'-'+os.fsencode(Path(item['source']).name).hex()
                queue.append(item)
        except (subprocess.SubprocessError, OSError) as e:
            missing.append(dict(volume=volume, error=str(e), observed_at=now()))
    save(ROOT/'queue.json', queue)
    save(ROOT/'missing.json', missing)
    save(ROOT/'delegated-sources.json', exclusions())
    return queue


def serve():
    ROOT.mkdir(parents=True, exist_ok=True)
    with (ROOT/'sync.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX|fcntl.LOCK_NB)
        remote('import os; os.umask(0o077); os.makedirs('+repr(DEST)+',mode=0o700,exist_ok=True); os.chmod("/root/nfsdata/users/wzc",0o700)')
        meta = read(ROOT/'progress.json', dict(cycle=1))
        while True:
            queue = read(ROOT/'queue.json') or make_queue()
            for job in queue:
                meta.update(pid=os.getpid(), status='RUNNING', current=job, updated_at=now())
                save(ROOT/'progress.json', meta)
                try:
                    transfer(job, meta['cycle'])
                except Exception as e:
                    folder = ROOT/'cycles'/str(meta['cycle'])/job['id']
                    st = read(folder/'status.json', {})
                    st.update(status='WAITING_ERROR', error=str(e), stderr=getattr(e,'stderr',None), updated_at=now())
                    save(folder/'status.json', st)
            meta.update(status='CYCLE_FINISHED_ROLLING', updated_at=now(), next_cycle_at=time.time()+43200)
            save(ROOT/'progress.json', meta)
            time.sleep(43200)
            meta['cycle'] += 1
            make_queue()


def measure(volume):
    path='/nas/'+volume+'/users/wzc'
    out={'path':path,'observed_at':now()}
    if volume in held_volumes():
        out.update(held_volumes()[volume])
        out.update(filesystem={'skipped':'WAITING_STORAGE'}, allocated={'skipped':'WAITING_STORAGE'})
        return out
    for name, argv, seconds in [('filesystem',['df','-B1',path],12),('allocated',['du','-sx','-B1',path],30)]:
        try:
            p=run(argv,timeout=seconds,check=False)
            out[name]=dict(returncode=p.returncode,stdout=p.stdout,stderr=p.stderr)
        except subprocess.TimeoutExpired:
            out[name]={'error':'timeout '+str(seconds)+'s'}
    return out


def inventory():
    with (ROOT/'inventory.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        report=dict(observed_at=now(), consistency='rolling; no frozen snapshot claim',
                    progress=read(ROOT/'progress.json'), missing=read(ROOT/'missing.json',[]),
                    delegated_sources=read(ROOT/'delegated-sources.json',[]))
        report['held_volumes']=held_volumes()
        report['missing']=[m for m in report['missing'] if m['volume'] not in report['held_volumes']]
        report['missing'] += [dict(volume=v,error='WAITING_STORAGE',**info) for v,info in report['held_volumes'].items()]
        report['old_queue']=[read(p) for p in sorted((OLD/'jobs').glob('*/status.json'))]
        report['old_queue_pending']=[j['id'] for j in read(OLD/'jobs.json',[]) if not any(s['id']==j['id'] and s['status']=='COMPLETE' for s in report['old_queue'])]
        cycle=(report['progress'] or {}).get('cycle',1)
        report['jobs']=[read(p) for p in sorted((ROOT/'cycles'/str(cycle)).glob('*/status.json'))]
        done={s['source'] for s in report['jobs'] if s.get('status')=='COPIED_ROLLING'}
        report['pending']=[j['source'] for j in read(ROOT/'queue.json',[]) if j['source'] not in done]
        report['next_batch']=report['pending'][:5]
        report['remaining_bytes']='unknown until all source walks complete; nas5/nas6 and incomplete nas8 inventory prevent total'
        report['known_planned_bytes']=sum(s.get('planned_bytes',0) for s in report['jobs'])
        report['copied_rolling_bytes']=sum(s.get('planned_bytes',0) for s in report['jobs'] if s.get('status')=='COPIED_ROLLING')
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            report['source_usage']=list(pool.map(measure,['nas'+str(i) for i in range(1,9)]))
        try:
            report['target_usage']=remote('import os,json; s=os.statvfs("/root/nfsdata"); print(json.dumps(dict(free_bytes=s.f_bavail*s.f_frsize,total_bytes=s.f_blocks*s.f_frsize)))').stdout.strip()
            report['private_usage']=ssh('sudo -n timeout 30 du -sx -B1 '+shlex.quote(DEST),timeout=40).stdout.strip()
        except Exception as e:
            report['target_error']=str(e)
        for name in [SERVICE+'.service',SERVICE+'-inventory.timer','scinetics-nas-n-backup.service']:
            report[name]=run(['systemctl','--user','show',name,'-p','ActiveState','-p','MainPID','-p','NextElapseUSecRealtime','-p','UnitFileState'],check=False).stdout
        errors=[s.get('source','unknown')+': WAITING_ERROR '+s.get('error','').split('Command ')[0] for s in report['jobs'] if s.get('status')=='WAITING_ERROR']
        errors += [m['volume']+': '+m['error'] for m in report['missing'] if m['volume']!='nas1' and m['volume'] not in report['held_volumes']]
        if 'target_error' in report:
            errors.append(report['target_error'])
        for usage in report['source_usage']:
            for field in ('filesystem','allocated'):
                item=usage[field]
                if item.get('error') or item.get('returncode',0):
                    errors.append(usage['path']+': '+field+' '+item.get('error','exit '+str(item.get('returncode'))))
        if 'ActiveState=active' not in report[SERVICE+'.service']:
            errors.append(SERVICE+': service is not active')
        errors=sorted(set(errors))
        report['errors']=errors
        report['finished_at']=now()
        save(ROOT/'report.json',report)
        text=(f"# N 用户滚动同步盘点\n\n盘点时间：{report['finished_at']}。一致性：rolling。\n\n"
              f"本轮目录完成 {len(done)} / {len(read(ROOT/'queue.json',[]))}；计划量 {report['known_planned_bytes']} 字节；已复制目录逻辑量 {report['copied_rolling_bytes']} 字节。\n\n"
              f"剩余总字节未知：nas5/nas6不可达、nas8盘点不完整；缺项见 report.json。原队列仍未完成 {len(report['old_queue_pending'])} / 50。\n\n"
              f"下一批：{json.dumps(report['next_batch'],ensure_ascii=False)}\n\n"
              f"定时器：\n```\n{report[SERVICE+'-inventory.timer']}```\n")
        (ROOT/'report.md').write_text(text)
        # Stable event IDs only wake the original driver on a changed failure set.
        previous=read(ROOT/'alert.json',{})
        if errors and (errors!=previous.get('errors') or previous.get('returncode') != 0):
            event=str(int(time.time()))
            result=run([sys.executable,'/nas/nas8/users/wzc/research-harness/tools/agent_delivery.py','deliver',
                        '--project',str(DOCS),'--session',SESSION,'--message-id','t79-08-alert-'+event,
                        '--message','T79-08 后台盘点发现异常，请读取 '+str(ROOT/'report.json')+'；原服务不重启，普通进度不唤醒。'],timeout=50,check=False)
            save(ROOT/'alert.json',dict(errors=errors,at=now(),returncode=result.returncode,receipt=result.stdout,stderr=result.stderr))


if __name__=='__main__':
    os.umask(0o077)
    mode=sys.argv[1]
    if mode=='discover':
        print(json.dumps(discover(sys.argv[2])))
    elif mode=='scan':
        save(Path(sys.argv[3])/'plan.json', scan(json.loads(sys.argv[2]),Path(sys.argv[3])))
    elif mode=='serve':
        serve()
    elif mode=='inventory':
        inventory()
