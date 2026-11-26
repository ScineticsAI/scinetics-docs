"""Construct declared-batch metadata caches; no token/label traversal."""
import argparse,importlib.util,json,pickle,sys,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--snapshot',required=True);p.add_argument('--output',required=True);p.add_argument('--h-output');a=p.parse_args();here=Path(__file__).parent
sys.path.insert(0,'/nas/nas8/users/wzc/code/scinetics-sft-c0-ready-20261117/src')
import scinetics.data
spec=importlib.util.spec_from_file_location('scinetics.data.binary_sft',here/'native-reader/binary_sft.py');module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
start=time.monotonic();manifests=module.snapshot_manifests(a.snapshot,expected_vocab=248320);ds=module.BinarySFTDataset(manifests,vocab_size=248320,max_length=32768,preserve_declared_paths=True);ds.close()
def save(path):
 path=Path(path);assert not path.exists(),'never overwrite an existing native index';tmp=path.with_suffix(path.suffix+'.tmp')
 with tmp.open('wb') as f:pickle.dump(ds,f)
 tmp.replace(path)
save(a.output)
if a.h_output:
 def h(path):
  path=Path(path);assert str(path).startswith('/nas/'),str(path);return Path('/mnt/n01'+str(path).removeprefix('/nas'))
 ds.batches=[(h(manifest),[h(path) for path in paths],rows,tokens) for manifest,paths,rows,tokens in ds.batches];save(a.h_output)
print(json.dumps({'stats':ds.stats,'batches':len(ds.batches),'model_vocab_size':248320,'metadata_only_seconds':time.monotonic()-start,'N_index':a.output,'H_mapped_index':a.h_output,'purpose':'declared metadata cache; no token traversal or tokenizer modification'},indent=2),flush=True)
