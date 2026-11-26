import datetime,json,subprocess,time
from pathlib import Path
p=Path(__file__).resolve().parent;assert not (p/'watch-pid.json').exists()
a=json.loads((p/'run-window.json').read_text());a['deadline_epoch']=a['deadline'];c={'task_id':'T17-R2401','owner':'/root/c0_sft_ready_launch','state_file':str(p/'watch-state.json'),'deadline':datetime.datetime.fromtimestamp(a['deadline_epoch'],datetime.timezone.utc).isoformat(),'poll_seconds':30,'stale_seconds':600,'startup_timeout':600,'ack_timeout':40,'probe_argv':['python3',str(p/'watch_adapter.py')],'escalation_argv':['execution-notify','--project','/nas/nas8/users/wzc/docs','--session','01a1e03a-3549-7700-bee5-8d2dcb5fed01','--escalate-session','01a1ea79-3c8c-79d2-8e93-fb227147a314']}
(p/'execution-contract.json').write_text(json.dumps(c,indent=2)+'\n')
with (p/'watch.log').open('a') as log:
 w=subprocess.Popen(['python3','/nas/nas8/users/wzc/research-harness/tools/execution_watch.py','--contract',str(p/'execution-contract.json')],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
time.sleep(2);assert w.poll() is None;(p/'watch-pid.json').write_text(json.dumps({'pid':w.pid,'time':time.time(),'deadline':a['deadline_epoch'],'live':True}))
