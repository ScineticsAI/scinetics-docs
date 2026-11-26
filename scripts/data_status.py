"""Read registered DATA versions and production receipts once; never scan bus or jobs."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys


def snapshot(root, version=None, task=None):
    cache = {}
    def read(relative):
        path = root / relative
        if str(path) not in cache:
            cache[str(path)] = json.loads(path.read_text())
        return cache[str(path)]
    result = dict(observed_at=datetime.now(timezone.utc).isoformat(), versions=[], tasks=[], missing=[])
    try:
        registry = read('scratch/agents/data-interface-sources.json')
    except (OSError, ValueError) as exc:
        registry = {}
        result['missing'].append({'owner':'DATA','field':'version_registry','detail':str(exc)})
    if version and version not in registry:
        result['missing'].append({'owner':'DATA','field':'version','value':version})
    for name, cfg in registry.items():
        if version and name != version:
            continue
        row = dict(version=name, evidence=cfg.get('delivery'), components=[])
        try:
            data = read(cfg['delivery'])
            if data.get('parent_snapshot') != name:
                raise ValueError('published parent_snapshot differs from registered version')
            row.update(published_at=data.get('published_at'), snapshot_status=data.get('status'))
            for component in data['components']:
                row['components'].append({k:component.get(k) for k in (
                    'name','rows','input_tokens','supervised_tokens','data_status','training_ready')})
            row['observation'] = 'registered_publication'
            # Publication is not TRAIN consumption; bind its independent observation explicitly.
            row['reader'] = dict(observation='unknown', evidence=cfg.get('reader'))
            if cfg.get('reader'):
                try:
                    reader = read(cfg['reader'])
                    authority = reader.get('component_authority')
                    if not authority or (root/authority).resolve() != (root/cfg['delivery']).resolve():
                        raise ValueError('reader not bound to exact registered publication')
                    row['reader'].update(observation='bound_receipt', observed_at=reader.get('updated_utc'),
                                         status=reader.get('status'), blockers=reader.get('blockers', []))
                except (OSError, ValueError, TypeError, KeyError) as exc:
                    row['reader']['missing'] = str(exc)
        except (OSError, ValueError, TypeError, KeyError) as exc:
            row.update(observation='unknown', missing=str(exc))
        result['versions'].append(row)
    try:
        registered = read('scratch/agents/desk-status-sources.json')
    except (OSError, ValueError) as exc:
        registered = {}
        result['missing'].append({'owner':'DATA','field':'task_registry','detail':str(exc)})
    # Reuse the existing status interpreter rather than adding another source schema.
    from desk_status import receipt
    for name, entry in registered.items():
        if not (entry.get('owner','').split('/')[0] in ('DATA','T70','PROT','DNA','RNA','MOL','LIT','PAPERQA','ANTIBODY')):
            continue
        if task and task != name and task not in entry.get('aliases',[]):
            continue
        try:
            result['tasks'].append(receipt(name, entry, root=root))
        except (OSError, ValueError, TypeError, KeyError) as exc:
            result['tasks'].append(dict(task=name,owner=entry.get('owner'),observation='unknown',missing=str(exc)))
    if task and not result['tasks']:
        result['missing'].append({'owner':'DATA','field':'task','value':task})
    result['coverage'] = 'registered sources only; unknown is not zero or completed'
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument('--version')
    parser.add_argument('--task')
    args=parser.parse_args()
    try:
        print(json.dumps(snapshot(args.root,args.version,args.task),ensure_ascii=False))
    except (OSError,ValueError,TypeError,KeyError) as exc:
        print(json.dumps({'status':'UNKNOWN','error':str(exc)},ensure_ascii=False));return 2
    return 0

if __name__=='__main__':
    sys.exit(main())
