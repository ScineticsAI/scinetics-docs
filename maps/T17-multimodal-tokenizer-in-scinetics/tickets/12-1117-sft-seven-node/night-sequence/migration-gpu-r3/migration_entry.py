"""Candidate GPU entrypoint: no launch until a newGPUallocation and independent review."""
import argparse,json,os,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--config',required=True);p.add_argument('--recipe',required=True);a=p.parse_args()
c=json.loads(Path(a.config).read_text());r=json.loads(Path(a.recipe).read_text())
assert c['world_size']==48 and int(os.environ['WORLD_SIZE'])==48
assert os.environ.get('MIGRATION_STOP_STEP') and os.environ.get('MIGRATION_SAVE_BY_MONOTONIC')
root=Path(c['run_root']);cache=Path('/tmp')/f'scinetics-{os.getuid()}'/root.name/f"rank-{os.environ['RANK']}";cache.mkdir(parents=True,exist_ok=True)
for key,sub in [('TRITON_CACHE_DIR','triton'),('TORCHINDUCTOR_CACHE_DIR','inductor'),('TORCH_EXTENSIONS_DIR','extensions')]:os.environ[key]=str(cache/sub)
sys.path.insert(0,c['source_src'])
from transformers.models.qwen3_5 import modeling_qwen3_5
assert modeling_qwen3_5.is_fast_path_available
from llamafactory.train.sft import workflow
from migration_adapter import install
install(workflow,r,c)
from scinetics.train.sft.workflow import main
main(a.config,config=c,recipe=r)
