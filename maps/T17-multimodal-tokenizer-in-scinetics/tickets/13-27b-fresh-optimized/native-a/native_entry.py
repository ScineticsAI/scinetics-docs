import functools,json,os,sys
from pathlib import Path
p=Path(sys.argv[1]);c=json.loads((p/'config.json').read_text());r=json.loads((p/'recipe.json').read_text())
assert c['ready_to_launch'] is True and c['phase_manifest_accepted'] is True,'native data/phase not accepted'
assert c['encoder_mode']=='off','real encoder sidecar integration remains separately gated; never silently drop routes'
assert not r.get('resume_from_checkpoint') and int(os.environ['WORLD_SIZE'])==32
root=Path(c['run_root']);cache=Path('/tmp')/f'scinetics-{os.getuid()}'/root.name/f"rank-{os.environ['RANK']}";cache.mkdir(parents=True,exist_ok=True)
for key,sub in [('TRITON_CACHE_DIR','triton'),('TORCHINDUCTOR_CACHE_DIR','inductor'),('TORCH_EXTENSIONS_DIR','extensions')]:os.environ[key]=str(cache/sub)
sys.path.insert(0,c['source_src'])
from transformers.models.qwen3_5 import modeling_qwen3_5
assert modeling_qwen3_5.is_fast_path_available
import scinetics.data.binary_sft as binary
binary.snapshot_manifests=functools.partial(binary.snapshot_manifests,expected_vocab=248320)
from llamafactory.train.sft import workflow
from native_adapter import install
install(workflow,r,c)
from scinetics.train.sft.workflow import main
main(str(p/'config.json'),config=c,recipe=r)
