#!/usr/bin/env python3
"""只读检查 data_lake/registry 的结构；不读数据，不算哈希，不碰存储。

规则出处：data_lake/registry/README.md（列、id、location、status）与
development/internal/naming.md（L3/L4 目录命名）。
  ERROR  结构违规，退出码 1
  WARN   命名违规；既有目录（old-to-new.csv 备注“沿用旧名”）不检查，--strict 时也算失败
用法：python3 scripts/check_registry.py [--strict]
"""
import argparse, csv, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REG = ROOT / 'data_lake/registry'
COLS = ['layer', 'id', 'name', 'class', 'location', 'manifest', 'sha256', 'scale',
        'scale_unit', 'observed_at', 'upstream', 'status', 'note']
L3COLS = COLS[:9] + ['admitted_items', 'admission_status'] + COLS[9:]
# 文件 -> (layer 列取值, location 的层目录, id 深度, 期望列)；raw 允许更深，L1 中 class=raw 的行可落在 raw/
FILES = {
    'raw': ('RAW', 'raw', 3, COLS), 'l1': ('L1', 'level_1', 3, COLS),
    'l2': ('L2', 'level_2', 3, COLS), 'l3': ('L3', 'level_3', 3, L3COLS),
    'l4': ('L4', 'level_4', 4, COLS),
}
STATUS = {'active', 'unregistered', 'built', 'historical-snapshot', 'not-built',
          'deletion-authorized-pending-receipt', 'deleted'}
SEG = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
BAD = re.compile(r'(^|-)(l[1-4]|t[0-9]+|m[0-9]+|r[0-9]+|v[0-9]+|final|new|tmp|pilot|staging)(-|$)')
PREFIX = 'users/wzc/datasets/'


def rows(path):
    with open(path, newline='') as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def grandfathered():
    """old-to-new.csv 中备注含“沿用旧名”的新路径。"""
    p = REG / 'old-to-new.csv'
    if not p.exists():
        return set()
    return {r['新路径'].rstrip('/') for r in csv.DictReader(open(p, newline=''))
            if '沿用旧名' in r['备注']}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--strict', action='store_true', help='命名警告也视为失败')
    args = ap.parse_args()
    errors, warns = [], []
    old = grandfathered()
    seen = {}
    for name, (layer, ldir, depth, cols) in FILES.items():
        path = REG / f'{name}.csv'
        fields, rs = rows(path)
        if fields != cols:
            errors.append(f'{name}.csv: 列与规范不符 {fields}')
            continue
        for i, r in enumerate(rs, 2):
            at = f'{name}.csv:{i} {r["id"]}'
            if r['layer'] != layer:
                errors.append(f'{at}: layer 应为 {layer}')
            if (name, r['id']) in seen:
                errors.append(f'{at}: id 重复，首次在第 {seen[(name, r["id"])]} 行')
            seen[(name, r['id'])] = i
            if r['status'] not in STATUS:
                errors.append(f'{at}: status {r["status"]!r} 不在枚举内')
            loc = r['location']
            if loc.startswith('/') or '/mnt/' in loc or '/nas/' in loc:
                errors.append(f'{at}: location 不是相对存储根的路径 {loc}')
            elif loc != f'{PREFIX}{ldir}/{r["id"]}' and not (
                    r['class'] == 'raw' and loc.startswith(f'{PREFIX}raw/' + '/'.join(r['id'].split('/')[:2]) + '/')):
                errors.append(f'{at}: location 与 id 不一致 {loc}')
            n = len(r['id'].split('/'))
            if n != depth and not (name == 'raw' and n > depth):
                errors.append(f'{at}: id 应为 {depth} 段')
            if name in ('l3', 'l4') and loc not in old:
                segs = r['id'].split('/')
                for s in segs:
                    if not s.startswith('_') and not SEG.match(s):
                        warns.append(f'{at}: 目录段 {s!r} 不匹配 [a-z0-9-]')
                m = BAD.search(segs[-1])
                if m:
                    warns.append(f'{at}: 发布名含禁用词 {m.group(0).strip("-")!r}')
    # ledger：列同 l3，layer 取四层；同层同 id 在 ledger 与层表中不应同时存在，ledger 内 id 不重复
    fields, rs = rows(REG / 'ledger.csv')
    if fields != L3COLS:
        errors.append(f'ledger.csv: 列与规范不符 {fields}')
    else:
        lname = {'L1': 'l1', 'L2': 'l2', 'L3': 'l3', 'L4': 'l4'}
        lseen = {}
        for i, r in enumerate(rs, 2):
            k = (r['layer'], r['id'])
            if k in lseen:
                errors.append(f'ledger.csv:{i} {r["id"]}: id 重复，首次在第 {lseen[k]} 行')
            lseen[k] = i
            if r['layer'] in lname and (lname[r['layer']], r['id']) in seen:
                warns.append(f'ledger.csv:{i} {r["id"]}: 同一 id 已在 {lname[r["layer"]]}.csv 登记')
            if r['layer'] not in ('L1', 'L2', 'L3', 'L4'):
                errors.append(f'ledger.csv:{i} {r["id"]}: layer {r["layer"]!r}')
            if r['status'] not in STATUS:
                errors.append(f'ledger.csv:{i} {r["id"]}: status {r["status"]!r} 不在枚举内')
    for msg in errors:
        print('ERROR', msg)
    for msg in warns:
        print('WARN ', msg)
    print(f'ERROR {len(errors)}  WARN {len(warns)}  （既有目录豁免 {len(old)} 个路径）')
    print('WARN 分布:', dict(Counter(w.split(":")[0] for w in warns)))
    return 1 if errors or (args.strict and warns) else 0


if __name__ == '__main__':
    sys.exit(main())
