import json,os,sys,time,resource
from pathlib import Path
os.environ.update(CUDA_VISIBLE_DEVICES='',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',TOKENIZERS_PARALLELISM='false',HF_HUB_OFFLINE='1')
base=Path('/mnt/h100t-30t/users/wzc/runs/t17-13-27b-fresh-20261118-b2486')
sys.path[:0]=[str(base/'source/src'),str(base/'env-overlay'),'/mnt/h100t-30t/users/wzc/streaming-fast-20261117/attempt-a2/deps']
import fcntl
lockdir=Path("/tmp")/f"cluster-resource-executor-{os.getuid()}"
lockdir.mkdir(mode=0o700,exist_ok=True)
locks=[]
for cpu in [*range(8),*range(64,72)]:
 f=(lockdir/f"cpu-{cpu}.lock").open("a+");fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f)
Path(__file__).with_name("prepare-pid.json").write_text(json.dumps({"pid":os.getpid(),"time":time.time(),"cpu_locks":16}))
from scinetics.common import native_codec,supervised_tokens
root=Path(__file__).parent;source=json.loads((root/'sample-messages.json').read_text());started=time.time()
model='/mnt/h100t-30t/users/wzc/models/t28-20261114-v3/27b-h100-replica'
codec,tok=native_codec(model);assert len(tok)<=248320 and max(tok.get_vocab().values())<248320 and tok.eos_token_id==248046 and tok.pad_token_id==248044
rows=[]
for record in source['records']:
 messages=list(record['messages']);assert messages[-1]['role']=='assistant'
 system=None
 if messages[0]['role']=='system':system=messages.pop(0)['content']
 ids,labels=codec._encode_data_example(messages[:-1],messages[-1:],system,None,[],[],[])
 assert len(ids)<=32768 and max(ids)<248320
 count=supervised_tokens(ids,labels,tok,messages[-1]['content'])
 rows.append({'row':record['row'],'input_ids':ids,'labels':labels,'input_tokens':len(ids),'supervised_tokens':count})
 (root/'prepare-progress.json').write_text(json.dumps({'state':'running','rows':len(rows),'time':time.time()}))
(root/'sample-encoded.json').write_text(json.dumps({'source':source['source'],'range':source['range'],'rows':rows,'model':model,'global_batch':16,'pad_id':248044,'eos_id':248046}))
u=resource.getrusage(resource.RUSAGE_SELF)
(root/'cpu-ready.json').write_text(json.dumps({'state':'CPU_READY','rows':len(rows),'input_tokens':sum(r['input_tokens'] for r in rows),'supervised_tokens':sum(r['supervised_tokens'] for r in rows),'max_length':max(r['input_tokens'] for r in rows),'wall_seconds':time.time()-started,'cpu_seconds':u.ru_utime+u.ru_stime,'time':time.time(),'model':model,'named_vocab':len(tok)},indent=2))
print((root/'cpu-ready.json').read_text(),flush=True)

for lock in locks:lock.close()
