import datetime,json,os,time
from pathlib import Path
import torch
import torch.distributed as dist
rank=int(os.environ['RANK']);local=int(os.environ['LOCAL_RANK'])
torch.cuda.set_device(local)
dist.init_process_group('nccl',timeout=datetime.timedelta(seconds=180))
start=time.monotonic();value=torch.tensor([float(rank+1)],device='cuda');dist.all_reduce(value);torch.cuda.synchronize()
world=dist.get_world_size();assert value.item()==world*(world+1)/2
root=Path(os.environ['FORMAL_ROOT']);(root/f'nccl-rank-{rank}.json').write_text(json.dumps({'rank':rank,'world_size':world,'sum':value.item(),'seconds':time.monotonic()-start,'device':torch.cuda.get_device_name(local)}))
dist.destroy_process_group()
