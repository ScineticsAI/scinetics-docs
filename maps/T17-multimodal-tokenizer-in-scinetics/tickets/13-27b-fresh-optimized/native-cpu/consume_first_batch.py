"""Read two supplied native rows through the actual production collator."""
import json,pickle,time
from pathlib import Path

def consume(tokenizer,codec,root):
 import torch
 from llamafactory.data.collator import SFTDataCollatorWith4DAttentionMask
 source=root/'native-cpu/first-batch-source.json';first=json.loads(source.read_text())
 index=root/'native-cpu/first-metadata-index-h.pkl'
 with index.open('rb') as f:ds=pickle.load(f)
 replica=root/'native-cpu/first-data';assert len(ds.batches)==1
 ds.batches=[(replica/'manifest.json',[replica/'input_ids.u32',replica/'labels.i32',replica/'offsets.u64'],ds.batches[0][2],ds.batches[0][3])]
 assert ds.vocab_size==248320 and ds.stats=={'rows':4096,'tokens':797746,'supervised_tokens':519559}
 positions=[0,len(ds)-1];features=[ds[i] for i in positions];original_labels=[list(f['labels']) for f in features];lengths=[len(f['input_ids']) for f in features]
 native_ids=set(tokenizer.get_vocab().values());assert all(all(t in native_ids for t in f['input_ids']) for f in features)
 collator=SFTDataCollatorWith4DAttentionMask(template=codec.template,tokenizer=tokenizer,model=None,pad_to_multiple_of=8,label_pad_token_id=-100,neat_packing=False,attn_implementation='sdpa',compute_dtype=torch.float32)
 batch=collator(features)
 for i,length in enumerate(lengths):
  assert batch['labels'][i,:length].tolist()==original_labels[i]
  assert (batch['labels'][i,length:]==-100).all()
  assert batch['attention_mask'][i,:length].eq(1).all() and batch['attention_mask'][i,length:].eq(0).all()
 targets=[tokenizer.decode([t for t in labels if t!=-100],skip_special_tokens=False) for labels in original_labels]
 assert all(t.endswith('<|im_end|>\n') for t in targets)
 out={'accepted':True,'status':'accepted','state':'ACCEPTED_FIRST_BATCH_FOR_FULL_CPU_BUILD','checked_at':time.time(),'source_first_batch':str(source),'model':'/mnt/h100t-30t/users/wzc/models/t28-20261114-v3/27b-h100-replica','native_tokenizer_len':len(tokenizer),'native_tokenizer_max_id':max(tokenizer.get_vocab().values()),'eos':tokenizer.eos_token_id,'pad':tokenizer.pad_token_id,'model_vocab_size':248320,'metadata_index':str(index),'dataset_stats':ds.stats,'actual_rows_read':positions,'actual_row_lengths':lengths,'collator':'SFTDataCollatorWith4DAttentionMask','batch_shape':list(batch['input_ids'].shape),'labels_preserved':True,'padding_label':-100,'actual_supervised_tokens_in_sample':sum(sum(t!=-100 for t in labels) for labels in original_labels),'complete_assistant_eos':True,'model_loaded':False,'gpu_used':False,'scope':'general_gsm first4096 only; unlock full CPU encoding; not32GPU-ready and not all9lane/3D acceptance'}
 ds.close();path=root/'native-cpu/consumer-first-batch.json';path.write_text(json.dumps(out,indent=2));print(json.dumps({'consumer_gate':out},indent=2),flush=True);return out
