"""Read the versioned DATA delivery and its TRAIN reader observation for one task."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_text())


def component(rows, task):
    matches = [row for row in rows if row['name'] == task]
    if len(matches) != 1:
        raise ValueError(f'DATA/TRAIN 核对任务 {task} 的登记，匹配数 {len(matches)}')
    return matches[0]


def lookup(version, task, domain):
    sources = read('scratch/agents/data-interface-sources.json')[version]
    data = read(sources['delivery'])
    if data['parent_snapshot'] != version:
        raise ValueError('DATA 发布版本与查询版本不同')
    c = component(data['components'], task)
    result = dict(version=version, task=task, domain=domain, signed_rows=c['rows'],
                  entry=c.get(domain), entry_scope='登记入口', evidence=sources['delivery'])
    if isinstance(result['entry'], list):
        paths = result['entry']
        result.update(entry=paths[0] if paths else None, registered_entries=len(paths))
    if domain == 'N':
        if not result['entry'] and c.get('batches'):
            result.update(entry=c['batches'][0]['l4_manifest'], entry_scope='首个登记批次')
        if not result['entry']:
            result['entry'] = c.get('l4_catalog_or_snapshot')
        result['reader_scope'] = '本查询未登记 N 正式 reader 验收'
    else:
        train = read(sources['reader'])
        if (ROOT / train['component_authority']).resolve() != (ROOT / sources['delivery']).resolve():
            raise ValueError('TRAIN 读取证据绑定的是另一份 DATA 发布清单')
        t = component(train['components'], task)
        if t['signed_short_counts']['rows'] != c['rows']:
            raise ValueError('DATA/TRAIN 行数不一致')
        probe = t.get('h_probe') or {}
        result.update(data_scope_at_freeze=c.get('data_status'), reader_scope=probe.get('status', '未登记'), observed_at=train['updated_utc'],
                      full_run_consumed_rows=t.get('full_run_consumed_rows'),
                      evidence=sources['reader'])
        if probe.get('status') == 'PAYLOAD_READ':
            result.update(entry=probe['manifest'],entry_scope='实际读过的样本批次', sampled_row=probe.get('row'))
        result['open_items'] = [dict(owner=b['owner'], missing=b['missing']) for b in train['blockers']
                                if task in b.get('components', [])]
    if not result['entry']:
        result['missing'] = f'DATA 补 {domain} 入口绑定'
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('version')
    parser.add_argument('task')
    parser.add_argument('domain', choices=['H','N'])
    args = parser.parse_args()
    try:
        print(json.dumps(lookup(args.version,args.task,args.domain), ensure_ascii=False))
    except (KeyError, ValueError, OSError) as exc:
        parser.exit(1, f'绑定未知，请原 owner 核对字段或版本：{exc}\n')
