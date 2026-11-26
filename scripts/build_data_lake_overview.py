#!/usr/bin/env python3
"""Render existing registry/receipt metadata; never scan production payloads.

python3 scripts/build_data_lake_overview.py --preview-dir /tmp/data-lake-preview
The preview is private staging output, not a switch of the production site.
"""
import argparse
import csv
import html
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'archive/maps/T51-sft-eval-l4-delivery-20261117/tickets/10-original-qwen-reencode'
LABELS = {
    'biomatrix_molecule_interaction': 'BioMatrix 小分子与交互',
    'biomatrix_protein_text': 'BioMatrix 蛋白文本',
    'dna_four_sources': 'DNA 四来源', 'molecule_rule_20k': '小分子规则指令',
    'rna_mrl_crioff': 'RNA MRL / CRI-Off', 'rna_new_seven': 'RNA 七端点',
    'general_gsm': 'GSM', 'general_no_robots': 'No Robots', 'general_tulu': 'Tulu',
}
COLORS = ['#147d92', '#193a62', '#d88435', '#8a6bb4', '#6a8190', '#9a4f59']


def read_json(path):
    return json.loads((ROOT / path).read_text())


def fmt(value):
    return f'{value:,}'


def chart(title, rows, unit):
    """Linear bars with exact values and accessible fallback text."""
    chart_id = "chart-" + str(sum(ord(c) for c in title))
    maximum = max((r[1] for r in rows), default=1) or 1
    height = 80 + 42 * len(rows)
    body = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {height}" role="img" aria-labelledby="{chart_id}-title {chart_id}-desc">',
            f'<title id="{chart_id}-title">{html.escape(title)}</title><desc id="{chart_id}-desc">单位：{html.escape(unit)}。' +
            '；'.join(html.escape(f'{r[0]} {fmt(r[1])}') for r in rows) + '</desc>',
            '<rect width="100%" height="100%" fill="#fff"/>',
            f'<g font-family="system-ui,sans-serif" fill="#193a62"><text x="20" y="30" font-size="19">{html.escape(title)}</text>',
            f'<text x="20" y="53" font-size="13">单位：{html.escape(unit)} · 线性坐标 · 各行口径见来源表</text>']
    for index, (label, count) in enumerate(rows):
        y = 75 + index * 42
        body += [f'<text x="20" y="{y+18}" font-size="14">{html.escape(label)}</text>',
                 f'<rect x="270" y="{y}" width="{500*count/maximum:.2f}" height="25" rx="4" fill="{COLORS[index % len(COLORS)]}"/>',
                 f'<text x="790" y="{y+18}" font-size="14">{fmt(count)}</text>']
    return ''.join(body) + '</g></svg>'


def build(preview):
    captured = datetime.now(timezone.utc).isoformat(timespec='seconds')
    registry = {}
    for layer in ('l1', 'l2', 'l3', 'l4'):
        with (ROOT / f'data_lake/registry/{layer}.csv').open(newline='') as stream:
            registry[layer] = list(csv.DictReader(stream))
    snapshot = read_json(f'{SOURCE}/full-snapshot.json')
    consumer = read_json(f'{SOURCE}/consumer-final.json')
    protein = read_json('scratch/protein-desk/docs-refresh-20261118/facts.json')
    observed = datetime.fromtimestamp(consumer['checked_at'], timezone.utc).isoformat(timespec='seconds')
    # Copy only small receipt fields, not the thousands of batch paths.
    lanes = [{k: row[k] for k in ('lane_id', 'records', 'pending_records', 'input_tokens', 'supervised_tokens')}
             for row in snapshot['lanes']]
    payload = dict(generated_at=captured, delivery_observed_at=observed,
                   sources=[f'{SOURCE}/full-snapshot.json', f'{SOURCE}/consumer-final.json'],
                   registry=registry, lanes=lanes, protein=protein,
                   totals=consumer['published_dataset_stats'],
                   pending=consumer['pending_source_rows'], accepted=consumer['accepted'],
                   acceptance_scope=consumer['scope'])
    assets = ROOT / 'data_lake/reports/assets'
    assets.mkdir(exist_ok=True)
    charts = {
        'registry': chart('四层登记表规模', [(k.upper(), len(v)) for k, v in registry.items()], '登记行；不同层不可相加'),
        'sft-records': chart('原版 Qwen 文本 SFT：九路已发布行数', [(LABELS[r['lane_id']], r['records']) for r in lanes], '交付行；不是唯一实体'),
        'sft-supervision': chart('原版 Qwen 文本 SFT：九路监督规模', [(LABELS[r['lane_id']], r['supervised_tokens']) for r in lanes], '监督 tokens；不代表实际训练曝光'),
    }
    for name, svg in charts.items():
        (assets / f'20261118-{name}.svg').write_text(svg)
    (assets / '20261118-overview.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n')
    lane_header = '| 数据路 | 已发布行 | 待处理来源行 | 输入 tokens | 监督 tokens |\n|---|---:|---:|---:|---:|\n'
    lane_rows = ''.join(f"| {LABELS[r['lane_id']]} | {fmt(r['records'])} | {fmt(r['pending_records'])} | {fmt(r['input_tokens'])} | {fmt(r['supervised_tokens'])} |\n" for r in lanes)
    protein_table = '| 蛋白资产 | 观察产出 | 来源时点（UTC） | 下游状态 |\n|---|---|---|---|\n'
    protein_html = ''
    for fact in protein['facts']:
        if fact['asset'].startswith('T48'):
            continue
        metrics = '；'.join(f"{fmt(v['value'])} {v['unit']}" for k, v in fact['metrics'].items() if k in {'structure_items', 'views', 'cpu_sa_rows', 'overlength_rows', 'feature_rows', 'mother_records', 'generated'} and v['value'] is not None)
        row = [fact['asset'], metrics, fact['observed_at_utc'], fact['l4_status']]
        protein_table += '| ' + ' | '.join(row) + ' |\n'
        protein_html += '<tr>' + ''.join('<td>' + html.escape(x) + '</td>' for x in row) + '</tr>'
    inventory = '| 登记表 | 登记行 | 状态分布 | 来源观察时间 |\n|---|---:|---|---|\n'
    for key, rows in registry.items():
        statuses = '；'.join(f'{name} {count}' for name, count in Counter(r['status'] for r in rows).items())
        times = sorted({r['observed_at'] for r in rows if r['observed_at']})
        missing = sum(not r['observed_at'] for r in rows)
        stamp = ' / '.join(times) or '未提供'
        if missing:
            stamp += f'；{missing} 行未提供观察时间'
        inventory += f'| [{key.upper()}](../registry/{key}.csv) | {len(rows)} | {statuses} | {stamp} |\n'
    report = f'''# 数据资产展示与文档盘点

生成时间：{captured}。本页只读取现有登记表和生产回执，不扫描来源正文。**最近成果尚未完全汇入旧登记表**：L2/L3 主表仍以旧快照为主，不能把主表行数当作完整资产量。最新文本 SFT 已有独立消费回执；蛋白结构构造与特征编码另列。

## 近期可交付成果

原版 Qwen 文本 SFT 九路发布 **{fmt(consumer['published_dataset_stats']['rows'])} 行**，输入 **{fmt(consumer['published_dataset_stats']['tokens'])} tokens**，监督 **{fmt(consumer['published_dataset_stats']['supervised_tokens'])} tokens**；来源 {fmt(consumer['original_source_rows'])} 行中另有 **{fmt(consumer['pending_source_rows'])} 行 pending**。观察时间 {observed}。

TRAIN 已接收九路代表性首尾 18 行并通过实际 collator；范围为文本 loader/labels/EOS/PAD，不含 3D 特征、全内容检查或训练效果。来源：[发布快照](../../{SOURCE}/full-snapshot.json)、[消费回执](../../{SOURCE}/consumer-final.json)。资产身份、tokenizer 与读取入口见[L4 交付档案](../l4.md#原版-qwen-文本-sft)。

![九路已发布行数](assets/20261118-sft-records.svg)

{lane_header}{lane_rows}
![九路监督规模](assets/20261118-sft-supervision.svg)

蛋白结构理解的最新规则构造、SaProt 特征及 LLM 改写分别见[蛋白档案](../by-modality/protein.md)。结构项、指令视图和上表文本行不合并为唯一蛋白数；旧词表产物不算原版 Qwen 新交付。

## 蛋白近期构造与编码

{protein_table}
原始指令产出与编码特征分别展示；各行采用自己的回执时点。详情和逐批依据见[蛋白档案](../by-modality/protein.md)。

## 登记完整性

![四层登记行数](assets/20261118-registry.svg)

{inventory}
这些是登记表的行数，L1 一行是来源单元，L2 是来源覆盖，L3 是条目包，L4 是发布或副本；既不是四层漏斗，也不是转换率。来源属于 L1，与是否转换、是否正式登记分别记录。空观察时间不由文件修改时间替代。

## 文档更新范围与缺口

| 入口 | 本轮处理 | 仍需维护的内容 |
|---|---|---|
| 来源与 L1 档案 | 保留 raw / 已转换 / 登记三种维度；展示 L1 全部登记状态 | 部分行无观察时间；登记缺行不表示磁盘无来源 |
| L2 科学证据 | 明示 11 月 4 日覆盖快照边界 | 新来源 L2 实际产出尚未汇入统一覆盖表 |
| L3 条目档案 | 加入近期 SFT/结构构造入口，保留各包身份 | 主登记表仍主要是 11 月 13 日包级快照，不代表近期全部批次 |
| L4 交付档案 | 补齐九路原版 Qwen 文本交付与消费边界；旧 p2/p3 单列 | 3D encoder/features 与模型实际训练曝光不由文本验收代替 |
| 模态档案 | 更新蛋白；跨模态九路交付统一引用当前 L4 档案 | 其他模态页的旧 tokenizer 数字保留版本身份，不冒称全部刷新 |
| 展示站 | 生成表格、三张 SVG 图及可搜索/筛选的静态预览 | 线上仍由站点发布指针决定；本次未切换线上发布 |

机器附件：[展示快照](assets/20261118-overview.json)。重建命令：`python3 scripts/build_data_lake_overview.py --preview-dir /tmp/data-lake-preview`。生成器只刷新本页与同名展示附件，不启动数据作业，不改生产 manifest。
'''
    (ROOT / 'data_lake/reports/20261118-data-overview.md').write_text(report)
    preview.mkdir(parents=True, exist_ok=True)
    (preview / 'data-overview.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n')
    for layer in registry:
        (preview / f'{layer}.csv').write_bytes((ROOT / f'data_lake/registry/{layer}.csv').read_bytes())
    def cells(row, tag='td'):
        return ''.join(f'<{tag}>{html.escape(str(value))}</{tag}>' for value in row)
    trs = ''.join('<tr>' + cells([LABELS[r['lane_id']], fmt(r['records']), fmt(r['pending_records']), fmt(r['input_tokens']), fmt(r['supervised_tokens'])]) + '</tr>' for r in lanes)
    catalog = ''.join('<tr data-layer="' + layer.upper() + '">' + cells([layer.upper(), r['name'], r['status'], r['scale'], r['scale_unit'], r['observed_at'] or '未提供']) + '</tr>' for layer, rows in registry.items() for r in rows)
    cards = ''.join(f'<article><span>{label}</span><strong>{fmt(value)}</strong></article>' for label, value in [
        ('已发布文本行', payload['totals']['rows']), ('输入 tokens', payload['totals']['tokens']),
        ('监督 tokens', payload['totals']['supervised_tokens']), ('待处理来源行', payload['pending'])])
    css = '''*{box-sizing:border-box}body{margin:0;background:#f3f6f8;color:#183449;font:16px/1.6 system-ui,sans-serif}main{max-width:1320px;margin:auto;padding:36px 24px}a{color:#08778a}h1{font-size:clamp(28px,4vw,42px);margin:12px 0}h2{margin-top:0}p{max-width:100ch}.eyebrow{letter-spacing:.12em;color:#147d92}.note{color:#566b79}.cards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px;margin:28px 0}.cards article,section{background:white;border:1px solid #dbe4e9;border-radius:14px;padding:24px}.cards strong{display:block;font-size:clamp(20px,2.3vw,32px);margin-top:8px;font-variant-numeric:tabular-nums}section{margin:22px 0}.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:12px;border-bottom:1px solid #e1e8ec;vertical-align:top}th{background:#eef4f6;white-space:nowrap}td{font-variant-numeric:tabular-nums}svg{width:100%;height:auto}.controls{display:flex;gap:12px;flex-wrap:wrap;margin:14px 0}input,select{font:inherit;padding:10px;border:1px solid #9eafb9;border-radius:6px}input{flex:1;min-width:180px}.pill{display:inline-block;padding:5px 12px;border-radius:6px;background:#e2f1f0;color:#14675e}.warning{border-left:4px solid #d88435;padding-left:15px}footer{margin:30px 0;color:#566b79}@media(max-width:740px){main{padding:20px 12px}.cards{grid-template-columns:repeat(2,minmax(0,1fr))}.cards article,section{padding:15px}}'''
    script = '''const q=document.querySelector('#query'),l=document.querySelector('#layer');function filter(){let n=0;document.querySelectorAll('#catalog tbody tr').forEach(r=>{const show=(!l.value||r.dataset.layer===l.value)&&r.textContent.toLowerCase().includes(q.value.toLowerCase());r.hidden=!show;if(show)n++});document.querySelector('#shown').textContent=n+' 行匹配'}q.addEventListener('input',filter);l.addEventListener('change',filter);filter();'''
    page = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>数据资产总览 · Scinetics</title><style>{css}</style></head><body><main>
<header><div class="eyebrow">SCINETICS / DATA LAKE</div><h1>数据资产与训练交付</h1><p>从原始来源，到任务条目，再到模型可读取的训练资产。</p><span class="pill">文本消费接口已接收</span><p class="note">生成：{captured} · 交付观察：{observed} · 静态预览，非实时监控</p></header>
<div class="cards">{cards}</div><p class="warning">近期成果未全部汇入旧登记表。登记行、交付行、结构处理项与唯一实体分别计量；此页文本消费验收不包含 3D 特征或能力收益。</p>
<section><h2>九路文本 SFT 交付</h2><p>原版 Qwen，不扩词表；TRAIN 代表性首尾 18 行与实际 collator 已接收。{fmt(payload["pending"])} 行 pending 单列，不能写成全量无缺口完成。</p>{charts['sft-records']}<div class="scroll"><table><thead><tr>{cells(['数据路','已发布行','待处理来源行','输入 tokens','监督 tokens'],'th')}</tr></thead><tbody>{trs}</tbody></table></div></section>
<section><h2>蛋白近期构造与编码</h2><p>结构规则指令、CPU AA+3Di、GPU 特征与 LLM 改写分开记录；各行采用自己的回执时点，未编码不算训练交付。</p><div class="scroll"><table><thead><tr>{cells(['资产','观察产出','来源时点（UTC）','下游状态'],'th')}</tr></thead><tbody>{protein_html}</tbody></table></div></section>
<section><h2>有效监督规模</h2><p>各数据路的监督 tokens；不是训练 step、模型曝光量或质量评分。</p>{charts['sft-supervision']}</section>
<section><h2>四层资产登记</h2><p>下图只表示登记行数。各层单位不同，不能解释为转换漏斗或覆盖率。</p>{charts['registry']}<div class="controls"><label>层级 <select id="layer"><option value="">全部</option><option>L1</option><option>L2</option><option>L3</option><option>L4</option></select></label><label for="query">搜索</label><input id="query" type="search" placeholder="来源、状态、单位…"><span id="shown" aria-live="polite"></span></div><div class="scroll"><table id="catalog"><thead><tr>{cells(['层','资产名称','登记状态','规模','单位','来源观察时间'],'th')}</tr></thead><tbody>{catalog}</tbody></table></div><p>下载原登记表：<a href="l1.csv">L1</a> · <a href="l2.csv">L2</a> · <a href="l3.csv">L3</a> · <a href="l4.csv">L4</a> · <a href="data-overview.json">展示 JSON</a></p></section>
<footer>内部非商业研究 · docs/data_lake 是维护正本 · 当前页为生成的展示副本，未切换线上发布。数据来源：{SOURCE}/full-snapshot.json 与 consumer-final.json；登记来源：data_lake/registry/*.csv。</footer></main><script>{script}</script></body></html>'''
    (preview / 'index.html').write_text(page)
    print(json.dumps(dict(preview=str(preview / 'index.html'), generated_at=captured,
                          registry_rows={k: len(v) for k, v in registry.items()},
                          published_rows=payload['totals']['rows']), ensure_ascii=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview-dir', type=Path, required=True)
    build(parser.parse_args().preview_dir)
