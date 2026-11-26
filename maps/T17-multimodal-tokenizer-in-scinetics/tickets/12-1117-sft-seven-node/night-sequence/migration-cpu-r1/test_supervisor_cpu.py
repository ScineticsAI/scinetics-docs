"""Small stdlib CPU checks: actual exec FD lock lifetime + cleanup decision branch."""
import ast,fcntl,json,os,signal,subprocess,tempfile,time,types
from pathlib import Path
p=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as td:
 lock=Path(td)/'cpu.lock';pidfile=Path(td)/'pid'
 # Launcher exits; business exec retains fd and therefore lock independently.
 code='import os,fcntl,subprocess,sys; f=open(sys.argv[1],"a+");fcntl.flock(f,fcntl.LOCK_EX);os.set_inheritable(f.fileno(),True);c=subprocess.Popen([sys.executable,"-c","import time;time.sleep(10)"],pass_fds=(f.fileno(),));open(sys.argv[2],"w").write(str(c.pid))'
 subprocess.run(['python3','-c',code,str(lock),str(pidfile)],check=True)
 business=int(pidfile.read_text());held=False
 with lock.open('a+') as f:
  try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:held=True
  assert held,'launcher exit incorrectly released live business lock'
  os.kill(business,signal.SIGTERM)
  for _ in range(100):
   try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);break
   except BlockingIOError:time.sleep(.01)
  else:raise AssertionError('lock not released after business exit')
 # Execute only the pure inspector from actual source; no real systemd invocation.
 tree=ast.parse((p/'supervise_cpu.py').read_text());fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='inspect')
 ns={'known_group':None,'unit':'test.service','Path':Path,'child':types.SimpleNamespace(poll=lambda:None)}
 ns['call']=lambda _:types.SimpleNamespace(stdout='LoadState=not-found\nActiveState=inactive\n')
 exec(compile(ast.Module(body=[fn],type_ignores=[]),'<actual-inspect>','exec'),ns)
 assert ns['inspect']()['verified'] is False,'missing unit without wait completion is not exit evidence'
 ns['child']=types.SimpleNamespace(poll=lambda:0)
 assert ns['inspect']()['verified'] is True
 ns['call']=lambda _:types.SimpleNamespace(stdout='LoadState=loaded\nActiveState=active\nMainPID=99\n')
 assert ns['inspect']()['verified'] is False,'client exit must not clear active service'
 ns['call']=lambda _:None
 assert ns['inspect']()['verified'] is False,'failed inspection must not clear resource claim'
 print(json.dumps({'passed':True,'actual_fd_lifetime':'lock held after launcher exit; freed after business exit','cleanup_cases':4,'scope':'stdlib CPU only; not real systemd cgroup enforcement'}))
