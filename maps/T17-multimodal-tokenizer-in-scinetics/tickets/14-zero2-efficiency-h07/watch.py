"""Persistent, read-only GPU watcher; no launches, retries, or process signals."""
import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, '/nas/nas8/users/wzc/research-harness/tools')
from execution_notify import notify as reliable_notify

HERE = Path(__file__).parent.resolve()
ROOT = '/mnt/h100t-30t/users/wzc/runs/t17-14-zero2-h07-20261118-r4'
DEADLINE = datetime.datetime.fromisoformat('2026-11-18T18:07:04.797836+00:00').timestamp()
PRIMARY_SESSION = '01a1ee0b-6b06-7832-86fb-efd89be0c36c'
ESCALATE_SESSION = '01a1e03a-3549-7700-bee5-8d2dcb5fed01'
last = None
last_change = time.time()
notified = set()
pending = []
(HERE/'watch-pid.json').write_text(json.dumps({'pid':os.getpid(),'time':time.time(),'deadline':DEADLINE,'mode':'read-only step/result observation'}))


def notify(message):
    subprocess.run(['python3','scratch/bus/bus.py','post','--from','TRAIN-B-WATCH','--to','T17-DRIVER','--kind','blocker','--line',message,'--link',str(HERE/'watch-state.json')],cwd='/nas/nas8/users/wzc/docs',check=False)
    contract={'task_id':'T17-14-R4','department':'TRAIN','state_file':str(HERE/'watch-state.json'),'deadline':'2026-11-18T18:07:04.797836Z','ack_timeout':25,'driver_response_timeout':120,'handling_timeout':600,'notification_retry_seconds':30}
    pending.append({'contract':contract,'status':'blocked','reason':message})


while time.time() < DEADLINE:
    try:
        result = subprocess.run(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=8','h07',f'cat {ROOT}/status.json'],capture_output=True,text=True,timeout=15,check=True)
        state = json.loads(result.stdout)
        counts = (state['steps'],len(state['outcomes']))
        if counts != last:
            if last is not None:
                for alert in pending:alert['resolved']=True
            last = counts
            last_change = time.time()
        observation = {'pid':os.getpid(),'checked_at':time.time(),'last_count_change':last_change,'steps':state['steps'],'candidate_outcomes':len(state['outcomes']),'source':ROOT+'/status.json','reported':state,'read_only':True}
        (HERE/'watch-state.json').write_text(json.dumps(observation,indent=2))
        if state['state'] in ('COMPLETED','FAILED'):
            if 'terminal' not in notified:
                notify(f"h07 T17-14 terminal={state['state']}，真实已完成更新计数{state['steps']}，候选结果{len(state['outcomes'])}；请读release与逐候选metrics，terminal不表示验收通过。")
                notified.add('terminal')
        if time.time()-last_change > 900 and state['phase'] not in notified:
            notify(f"h07 T17-14 {state['phase']} 连续15分钟没有optimizer step/候选完成计数增加；当前{state['steps']}steps。只读watcher未自动重启，请owner检查实际phase日志。")
            notified.add(state['phase'])
    except Exception as error:
        (HERE/'watch-error.json').write_text(json.dumps({'time':time.time(),'error':repr(error)}))
        if time.time()-last_change > 900 and 'unreachable' not in notified:
            notify('h07 T17-14 watcher连续15分钟无新业务计数且当前读取失败；请核实际远端进程/日志，不据PID称健康。')
            notified.add('unreachable')
    for alert in list(pending):
        try:
            receipt=reliable_notify(alert,'/nas/nas8/users/wzc/docs',PRIMARY_SESSION,ESCALATE_SESSION,timeout_ms=5000)
            (HERE/'watch-notification.json').write_text(json.dumps(receipt,indent=2))
            if receipt.get('phase')=='resolved' or ('terminal' in notified and receipt.get('attention_started')):pending.remove(alert)
        except Exception as error:
            (HERE/'watch-notification-error.json').write_text(json.dumps({'time':time.time(),'error':repr(error)}))
    if 'terminal' in notified and not pending:break
    time.sleep(30)
