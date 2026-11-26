import importlib.util,json,struct,tempfile
from pathlib import Path
p=Path(__file__).parent;spec=importlib.util.spec_from_file_location('reader',p/'native-reader/binary_sft.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
with tempfile.TemporaryDirectory() as d:
 r=Path(d);(r/'input_ids.u32').write_bytes(struct.pack('<III',248045,100,248046));(r/'labels.i32').write_bytes(struct.pack('<iii',-100,100,248046));(r/'offsets.u64').write_bytes(struct.pack('<QQ',0,3))
 meta={'schema':'sft-l4-u32-i32-v1','vocab_size':248320,'encoding_vocab_size':248077,'template':'qwen3_5_nothink','rows':1,'tokens':3,'supervised_tokens':2,'files':{'input_ids.u32':{},'labels.i32':{},'offsets.u64':{}}};(r/'manifest.json').write_text(json.dumps(meta))
 snap={'schema':'sft-candidate-l4-path-snapshot-v1','tokenizer_contract':{'vocab_size':248320,'encoding_vocab_size':248077,'chat_eos_id':248046,'labels_ignore_index':-100},'lanes':[{'batch_manifest_paths':['manifest.json']} ]};(r/'snapshot.json').write_text(json.dumps(snap))
 try:m.snapshot_manifests(r/'snapshot.json')
 except ValueError:pass
 else:raise AssertionError('legacy implicit264472 accepted native snapshot')
 paths=m.snapshot_manifests(r/'snapshot.json',expected_vocab=248320);ds=m.BinarySFTDataset(paths,vocab_size=248320,max_length=32768);assert ds[0]['input_ids']==[248045,100,248046] and ds[0]['labels']==[-100,100,248046];assert ds.stats=={'rows':1,'tokens':3,'supervised_tokens':2};ds.close()
print('PASS native248320/model vs248077/tokenizer metadata; legacy264472 remains guarded; actual binary row/labels unchanged')
