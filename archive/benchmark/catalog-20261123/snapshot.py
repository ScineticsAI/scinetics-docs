"""Snapshot existing scientific evaluation inputs; no inference, scoring or source edits."""
import collections
import csv
import hashlib
import json
from pathlib import Path
import shutil

H = Path('/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1')
D = H / 'source/evaluation/data'
ROOT = Path('/nas/nas7/AI4AI/benchmarks/scientific-v1')
DOC = Path(__file__).resolve().parent

def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()

files = []
def copy(src, rel, expected=None):
    dst = ROOT / rel
    digest = sha(src)
    if expected and digest != expected:
        raise ValueError(f'Historical hash mismatch: {src}')
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        if sha(dst) != digest:
            raise ValueError(f'Refuse overwrite: {dst}')
    else:
        shutil.copyfile(src, dst)
    if sha(dst) != digest:
        raise ValueError(f'Copy mismatch: {dst}')
    files.append(dict(path=str(rel), source=str(src), resolved_source=str(src.resolve()),
                      bytes=dst.stat().st_size, sha256=digest, historical_hash_checked=bool(expected)))
    return dst

rows=[]
prep=json.loads((H/'standard/cases-prepared.json').read_text())
copy(H/'standard/cases-prepared.json',Path('metadata/cases-prepared.json'))
for e in prep['endpoints']:
    base=Path('prepared')/e['suite']/e['task']
    for name,key in [('cases.jsonl','case_sha256'),('scorer-labels.jsonl','label_sha256'),('train-exemplars.json',None)]:
        src=Path(e['directory'])/name
        if src.exists(): copy(src,base/name,e.get(key) if key else None)
    rows.append(dict(suite=e['suite'],source_task=e['task'],records=e['requests'],path=str(ROOT/base),
                     scope='historical_only_excluded' if e['task'] in ('CMP','DMP') else 'registered_family',
                     status='inputs_hash_verified_not_rerun'))
for src in sorted(D.glob('*.json')):
    copy(src,Path('metadata/legacy-data')/src.name)
for src in sorted(D.glob('*cases.jsonl')):
    dst=copy(src,Path('prepared/legacy')/src.name)
    counts=collections.Counter()
    with dst.open() as f:
        for line in f:
            x=json.loads(line)
            counts[str(x.get('task',x.get('task_name','UNSPECIFIED')))]+=1
    for task,n in counts.items():
        rows.append(dict(suite=src.stem,source_task=task,records=n,path=str(dst),scope='historical_input_variant',status='inputs_hash_verified_not_rerun'))
manifest=json.loads((D/'smolinstruct-manifest.json').read_text())
for item in manifest['files']:
    rel=Path(item['archive_member'])
    if str(rel).startswith(('raw/test/','core_tag/','template/')):
        dst=copy(D/'smolinstruct'/rel,Path('prepared/SMolInstruct')/rel,item['sha256'])
        if rel.suffix=='.jsonl':
            n=sum(1 for _ in dst.open())
            rows.append(dict(suite='SMolInstruct',source_task=rel.stem,records=n,path=str(dst),scope='raw_test',status='inputs_hash_verified_not_rerun'))
refs={p.name:str(p.resolve()) for p in D.iterdir() if p.is_dir()}
refs['historical-results']=str(H)
for name,target in refs.items():
    p=ROOT/'external'/name
    p.parent.mkdir(parents=True,exist_ok=True)
    if p.is_symlink():
        if str(p.resolve())!=target: raise ValueError(f'Refuse relink {p}')
    elif p.exists(): raise ValueError(f'Refuse replace {p}')
    else: p.symlink_to(target,target_is_directory=True)
receipt=dict(version='scientific-v1',date='2026-10-20',status='INPUT_SNAPSHOT_ONLY_NO_NEW_SCORES',
             files=files,external_references=refs,inventory_rows=len(rows),
             bytes=sum(f['bytes'] for f in files),endpoint_counts=dict(collections.Counter(e['suite'] for e in prep['endpoints'])))
(ROOT/'inventory.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
with (DOC/'inputs.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(DOC/'snapshot-receipt.json').write_text(json.dumps({k:v for k,v in receipt.items() if k not in ('files','external_references')},indent=2)+'\n')
print(json.dumps({k:v for k,v in receipt.items() if k not in ('files','external_references')}))
