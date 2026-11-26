"""One h07 lease with real group ownership and a fixed original deadline."""
import datetime
import fcntl
import json
import os
from pathlib import Path
import resource
import signal
import socket
import subprocess
import time

ROOT = Path('/mnt/h100t-30t/users/wzc/runs/t17-14-zero2-h07-20261118-r4')
PY = '/mnt/h100t-30t/users/wzc/envs/t17-fp8-20261116-r1/bin/python'
DEADLINE = datetime.datetime.fromisoformat('2026-11-18T18:07:04.797836+00:00').timestamp()


def write(path, value):
    temporary = path.with_suffix(path.suffix+'.tmp')
    temporary.write_text(json.dumps(value, indent=2))
    temporary.replace(path)


def stop(child):
    if child is None:
        return
    try:
        os.killpg(child.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    try:
        child.wait(timeout=20)
    except subprocess.TimeoutExpired:
        os.killpg(child.pid, signal.SIGKILL)
        child.wait()


def main():
    assert socket.gethostname() == 'h07'
    allocation = json.loads((ROOT/'packet/allocation.json').read_text())
    assert allocation['node'] == 'h07' and allocation['gpu_indices'] == list(range(8))
    assert time.time() < datetime.datetime.fromisoformat(allocation['start_by'].replace('Z','+00:00')).timestamp()
    intent = (ROOT/'launch.intent').open('x')
    intent.write(json.dumps({'pid':os.getpid(),'time':time.time(),'allocation':allocation['allocation_id']}))
    intent.close()
    cpus = allocation['cpu_affinity']
    assert len(cpus) == 16
    os.sched_setaffinity(0, cpus)
    handles = []
    child = None
    started = time.time()
    cutoff=min(DEADLINE,1795005284.5349588,started+allocation.get('max_runtime_seconds',13200))
    phase = 'lease'
    outcomes = []
    def status(state):
        steps = 0
        for file in ROOT.glob('*/metrics.jsonl'):
            steps += sum(1 for _ in file.open())
        write(ROOT/'status.json', {'run_id':ROOT.name,'node':'h07','state':state,'phase':phase,'steps':steps,'supervisor_pid':os.getpid(),'child_pid':child.pid if child else None,'started_at':started,'time':time.time(),'deadline':cutoff,'outcomes':outcomes,'gpu_allocation_hours':8*(time.time()-started)/3600})
    def interrupted(*_):
        raise SystemExit(143)
    signal.signal(signal.SIGTERM, interrupted)
    signal.signal(signal.SIGINT, interrupted)
    terminal = 'FAILED'
    try:
        assert json.loads((ROOT/'checkpoint-mode-probe.json').read_text())['state']=='PASS'
        lockdir = Path('/tmp')/f'cluster-resource-executor-{os.getuid()}'
        lockdir.mkdir(mode=0o700,exist_ok=True)
        assert not lockdir.is_symlink() and lockdir.stat().st_uid == os.getuid() and not lockdir.stat().st_mode & 0o077
        with (lockdir/'allocation.lock').open('a+') as gate:
            fcntl.flock(gate, fcntl.LOCK_EX)
            gpu_rows = subprocess.check_output(['nvidia-smi','--query-gpu=index,uuid,memory.used','--format=csv,noheader,nounits'],text=True).strip().splitlines()
            assert len(gpu_rows) == 8
            names = [f'cpu-{i}' for i in cpus]
            for row in gpu_rows:
                _, uuid, used = [part.strip() for part in row.split(',')]
                assert int(used) < 20, row
                names.append(uuid)
            for name in names:
                handle = (lockdir/(name+'.lock')).open('a+')
                fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
                handles.append(handle)
            assert not subprocess.check_output(['nvidia-smi','--query-compute-apps=pid','--format=csv,noheader,nounits'],text=True).strip()
            write(ROOT/'lease.json',{'pid':os.getpid(),'allocation_id':allocation['allocation_id'],'cpus':cpus,'gpus':gpu_rows,'time':started})
        environment = {**os.environ,'CUDA_VISIBLE_DEVICES':'0,1,2,3,4,5,6,7','OMP_NUM_THREADS':'2','MKL_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'2','TOKENIZERS_PARALLELISM':'false','HF_HUB_OFFLINE':'1','NCCL_DEBUG':'WARN','MAX_JOBS':'2','TORCHINDUCTOR_COMPILE_THREADS':'1','CUDA_HOME':'/usr/local/cuda-12.8','PATH':'/mnt/h100t-30t/users/wzc/envs/t17-fp8-20261116-r1/bin:/mnt/h100t-30t/users/wzc/envs/adt-rl/bin:/usr/local/cuda-12.8/bin:'+os.environ.get('PATH','')}
        assert json.loads((ROOT/'cpu-optimizer-probe.json').read_text())['state']=='CPU_ADAM_STEP_PASS'
        sequence = json.loads((ROOT/'packet/sequence.json').read_text())
        for i, config in enumerate(sequence):
            if config.get('select_best'):
                reference = [json.loads(line) for line in (ROOT/'bf16-offload-m1/metrics.jsonl').read_text().splitlines()] if (ROOT/'bf16-offload-m1/complete.json').exists() else []
                choices = []
                for candidate in sequence[:4]:
                    folder = ROOT/candidate['name']
                    if not (folder/'complete.json').exists():continue
                    measurements = [json.loads(line) for line in (folder/'metrics.jsonl').read_text().splitlines()]
                    if len(measurements)!=3:continue
                    numeric_ok = bool(reference) and all(abs(a['loss']-b['loss'])<=0.03 for a,b in zip(measurements,reference))
                    numeric_ok = numeric_ok and abs(measurements[0]['grad_norm']/reference[0]['grad_norm']-1)<=0.15
                    if candidate['precision']=='fp8':
                        profile = folder/'fp8-kernel-profile-rank0.json'
                        numeric_ok = numeric_ok and profile.exists() and json.loads(profile.read_text())['fp8_kernel_observed']
                    if numeric_ok:
                        score=sum(r['input_tokens'] for r in measurements[1:])/sum(r['seconds'] for r in measurements[1:])
                        choices.append((score,candidate))
                write(ROOT/'selection.json', {'choices':[{'name':v['name'],'input_tps':s} for s,v in choices],'loss_absolute_tolerance':0.03,'first_grad_relative_tolerance':0.15,'excluded_first_update':True,'time':time.time()})
                if not choices:
                    outcomes.append({'phase':config['name'],'skipped':'no numerically acceptable complete screen'});continue
                chosen=max(choices,key=lambda pair:pair[0])[1]
                config={**chosen,**{key:config[key] for key in ('name','steps','save','timeout_seconds','restore','requires') if key in config}}
                write(ROOT/'packet'/f"{config['name']}.json",config)
            phase = config['name']
            if config.get('requires') and not (ROOT/config['requires']/'complete.json').exists():
                outcomes.append({'phase':phase,'skipped':'required candidate incomplete'})
                continue
            if time.time()+120 >= cutoff:
                outcomes.append({'phase':phase,'skipped':'original deadline'})
                break
            argv = [PY,'-m','torch.distributed.run','--standalone','--nnodes=1','--nproc_per_node=8','--master_port='+str(29840+i),str(ROOT/'packet/measure.py'),str(ROOT/'packet'/f'{phase}.json')]
            end = min(cutoff-60,time.time()+config.get('timeout_seconds',1800))
            with (ROOT/f'{phase}.log').open('x') as log:
                child = subprocess.Popen(argv, env=environment, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
                write(ROOT/f'{phase}-launch.json',{'pid':child.pid,'supervisor_pid':os.getpid(),'argv':argv,'started_at':time.time(),'deadline':end})
                while child.poll() is None:
                    status('RUNNING')
                    if time.time() >= end:
                        break
                    time.sleep(5)
                timed_out = child.poll() is None
                stop(child)
                exit_code = child.returncode
                outcomes.append({'phase':phase,'rc':exit_code,'timed_out':timed_out,'time':time.time()})
                child = None
                status('RUNNING')
                if exit_code and not phase.startswith('fp8'):
                    tail=(ROOT/f'{phase}.log').read_text(errors='replace')
                    if 'out of memory' not in tail.lower() and 'outofmemoryerror' not in tail.lower():
                        raise RuntimeError(f'identified_execution_failure_requires_owner_fix:{phase}')
        terminal = 'COMPLETED'
    except BaseException as error:
        write(ROOT/'runner-error.json',{'error':repr(error),'time':time.time()})
        raise
    finally:
        stop(child)
        child = None
        for handle in handles:
            handle.close()
        u = resource.getrusage(resource.RUSAGE_CHILDREN)
        write(ROOT/'release.json',{'time':time.time(),'cpu_seconds':u.ru_utime+u.ru_stime,'cpu_source':'RUSAGE_CHILDREN (torchrun waited)','gpu_allocation_hours':8*(time.time()-started)/3600,'locks_closed':True,'compute_processes':subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,used_gpu_memory','--format=csv,noheader'],text=True),'outcomes':outcomes})
        status(terminal)


if __name__ == '__main__':
    main()
