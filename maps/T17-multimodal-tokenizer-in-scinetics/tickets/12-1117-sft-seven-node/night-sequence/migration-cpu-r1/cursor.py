"""Explicit continuation of the seeded global permutation, independently of world size."""
import json
from pathlib import Path
import torch
from torch.utils.data import Sampler

class RemainingPermutation(Sampler):
    def __init__(self,n,consumed,seed=42):
        assert 0<=consumed<n
        self.n,self.consumed,self.seed=n,consumed,seed
    def __len__(self):return self.n-self.consumed
    def __iter__(self):
        order=torch.randperm(self.n,generator=torch.Generator().manual_seed(self.seed))
        for index in range(self.consumed,self.n):yield int(order[index])
    def set_epoch(self,epoch):
        assert epoch==0,'new-epoch policy must be specified separately'

def check_consumed_prefix(root,n,steps=104,world=56,micro=4,seed=42):
    """Use logged training positions, not data content, to certify the continuation cursor."""
    order=torch.randperm(n,generator=torch.Generator().manual_seed(seed))
    for rank in range(world):
        records={}
        for line in (Path(root)/f'actual-consumption-rank-{rank}.jsonl').read_text().splitlines():
            r=json.loads(line);s=r['optimizer_step_before']
            if s<steps:
                assert s not in records,'ambiguous repeated consumed step'
                records[s]=r['rows']
        assert sorted(records)==list(range(steps)),'missing consumption positions'
        for step,rows in records.items():
            pos=(step*world+rank)*micro
            assert rows==order[pos:pos+micro].tolist(),f'original seed/order mismatch rank{rank}step{step}'
    return {'next_rows48':order[steps*world*micro:steps*world*micro+192].reshape(48,4).tolist(),'next_global_position':steps*world*micro,'seed':seed,'epoch':0,'original_world':world,'original_steps':steps,'input_rows':n,'verified':'all completed logged positions match original permutation'}

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--run',required=True);p.add_argument('--rows',type=int,default=25705482);p.add_argument('--out',required=True);a=p.parse_args()
    Path(a.out).write_text(json.dumps(check_consumed_prefix(a.run,a.rows),indent=2)+'\n')
