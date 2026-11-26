#!/usr/bin/env python3
"""对比核心存储里的发布目录与 data_lake/registry，列出未登记的目录。

默认只读（dry-run）：打印未登记目录和“登记了但存储里没有”的行，不写任何文件。
--apply 才把未登记目录追加为新行；只追加，不改、不删既有行，也不读数据本体。
scale 只在加 --du 时用 du 读取（NFS 上可能很慢），否则留空。

用法：python3 scripts/registry_sync.py [--storage-root /mnt/nfsdata] [--layer l3] [--apply] [--du]
"""
import argparse, csv, datetime, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REG = ROOT / 'data_lake/registry'
PREFIX = 'users/wzc/datasets/'
COLS = ['layer', 'id', 'name', 'class', 'location', 'manifest', 'sha256', 'scale',
        'scale_unit', 'observed_at', 'upstream', 'status', 'note']
L3COLS = COLS[:9] + ['admitted_items', 'admission_status'] + COLS[9:]
# 表 -> (layer 列, 存储里的层目录, id 深度, 默认 class, 列)
LAYERS = {
    'raw': ('RAW', 'raw', 3, 'raw', COLS), 'l1': ('L1', 'level_1', 3, '已转换', COLS),
    'l2': ('L2', 'level_2', 3, 'L2', COLS), 'l3': ('L3', 'level_3', 3, 'L3发布', L3COLS),
    'l4': ('L4', 'level_4', 4, 'L4发布', COLS),
}


def scan(base, depth):
    """列出 base 下指定深度的真实目录（不跟随符号链接；跳过层目录下第一级 _ 开头的工作区，如 _work）。
    更深层的 `_task-pending` 是登记过的暂放条目族，不跳过。"""
    out = []

    def walk(d, rel, n):
        try:
            entries = sorted(os.scandir(d), key=lambda e: e.name)
        except OSError:
            return
        for e in entries:
            if not e.is_dir(follow_symlinks=False) or (n == depth and e.name.startswith('_')):
                continue
            if n == 1:
                out.append(f'{rel}{e.name}')
            else:
                walk(e.path, f'{rel}{e.name}/', n - 1)

    walk(base, '', depth)
    return out


def registered(name):
    """某层表与 ledger 中该层的 id 集合，以及表自身的 location 集合。"""
    layer, ldir = LAYERS[name][:2]
    ids, locs = set(), set()
    for f in (REG / f'{name}.csv', REG / 'ledger.csv', REG / 'l1.csv'):
        for r in csv.DictReader(open(f, newline='')):
            if f.name == 'ledger.csv' and r['layer'] != layer:
                continue
            if f.name == 'l1.csv' and not (name != 'l1' and r['location'].startswith(f'{PREFIX}{ldir}/')):
                if name != 'l1':
                    continue
            ids.add(r['id'])
            locs.add(r['location'])
    return ids, locs


def du_gb(path):
    try:
        out = subprocess.run(['du', '-sB1', path], capture_output=True, text=True, timeout=3600)
        return f'{int(out.stdout.split()[0]) / 1e9:.3f}'
    except (subprocess.TimeoutExpired, IndexError, ValueError):
        return ''  # 读不到就留空，不写 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--storage-root', default='/mnt/nfsdata')
    ap.add_argument('--layer', choices=list(LAYERS), help='只处理一层，默认全部')
    ap.add_argument('--apply', action='store_true', help='追加未登记目录；默认只打印')
    ap.add_argument('--du', action='store_true', help='用 du 填 scale（慢；十进制 GB，scale_unit 写 GB du(日期)）')
    ap.add_argument('--verbose', action='store_true', help='列出登记但存储中没有的行')
    args = ap.parse_args()
    today = datetime.date.today().isoformat()
    base = Path(args.storage_root) / PREFIX.rstrip('/')
    total_new = 0
    for name in ([args.layer] if args.layer else LAYERS):
        layer, ldir, depth, cls, cols = LAYERS[name]
        found = scan(base / ldir, depth)
        ids, locs = registered(name)
        # 深度可变的 raw：已登记 id 的前缀或后代都算已登记
        # 已登记 = id 或 location 命中（raw 原件可登记在 l1.csv 的 class=raw 行里，id 末段可带运行号）；
        # raw 允许更深的 id，前缀关系也算命中
        new = [i for i in found if i not in ids and f'{PREFIX}{ldir}/{i}' not in locs and not (
            name == 'raw' and any(x.startswith(i + '/') or i.startswith(x + '/') for x in ids))]
        gone = [r for r in csv.DictReader(open(REG / f'{name}.csv', newline=''))
                if not (Path(args.storage_root) / r['location']).exists()]
        print(f'{layer}: 存储 {len(found)} 个目录，未登记 {len(new)} 个，登记但存储中没有 {len(gone)} 行'
              + ('（迁移未完成时目标路径尚不存在，--verbose 看明细）' if gone and not args.verbose else ''))
        if args.verbose:
            for r in gone:
                print('  登记但不在存储', r['id'])
        for i in new[:50]:
            print('  未登记', i)
        if len(new) > 50:
            print(f'  …另 {len(new) - 50} 个')
        total_new += len(new)
        if args.apply and new:
            rows = []
            for i in new:
                p = base / ldir / i
                r = {c: '' for c in cols}
                r.update(layer=layer, id=i, name=(i.split('/')[1] if name in ('raw', 'l1', 'l2') else i.split('/')[-1]), **{'class': cls},
                         location=f'{PREFIX}{ldir}/{i}', observed_at=today, status='active',
                         note=f'存储盘点追加({today});条目族/来源名与 class 待 owner 确认')
                mf = p / 'manifest.json'
                if mf.exists():
                    r['manifest'] = f'{PREFIX}{ldir}/{i}/manifest.json'
                if args.du:
                    r['scale'] = du_gb(str(p))
                    r['scale_unit'] = f'GB du({today})' if r['scale'] else ''
                rows.append(r)
            path = REG / f'{name}.csv'
            with open(path, 'rb') as f:  # 末尾缺换行就补上，避免新行粘到上一行
                f.seek(-1, os.SEEK_END)
                tail = f.read(1)
            with open(path, 'a', newline='') as f:
                if tail != b'\n':
                    f.write('\r\n')
                csv.DictWriter(f, cols, extrasaction='ignore').writerows(rows)
            print(f'  已追加 {len(rows)} 行到 {name}.csv')
    print('dry-run，未写任何文件' if not args.apply else '已追加；请跑 scripts/check_registry.py 并在提交说明里写明依据')
    return 0


if __name__ == '__main__':
    sys.exit(main())
