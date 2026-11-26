import json,pickle,socket,sys,time
from pathlib import Path
root=Path('/mnt/h100t-30t/users/wzc/runs/t17-48rank-native-gate-20261118-r2401');sys.path[:0]=[str(root/'source/src'),str(root/'env-overlay'),'/mnt/h100t-30t/users/wzc/streaming-fast-20261117/attempt-a2/deps']
from scinetics.data.binary_sft import validate_recipe
validate_recipe(json.loads((root/'packet/recipe106.json').read_text()))
import torch,transformers,deepspeed
import llamafactory.train.sft.workflow
config=json.loads((root/'packet/config.json').read_text())
with open(config['binary_sft']['metadata_index'],'rb') as stream:dataset=pickle.load(stream)
snapshot=json.loads((root/'packet/candidate-h-paths.json').read_text());results=[];batch_index=0
for lane in snapshot['lanes']:
 row_index=dataset.ends[batch_index-1] if batch_index else 0
 row=dataset[row_index];results.append({'row':row_index,'length':len(row['input_ids']),'targets':sum(x!=-100 for x in row['labels'])})
 batch_index+=len(lane['batch_manifest_paths'])
dataset.close()
print(json.dumps({'hostname':socket.gethostname(),'time':time.time(),'rows':results,'environment':{'torch':torch.__version__,'transformers':transformers.__version__,'deepspeed':deepspeed.__version__},'model_vocab':json.loads((Path(config['base_checkpoint'])/'config.json').read_text())['text_config']['vocab_size']}),flush=True)
