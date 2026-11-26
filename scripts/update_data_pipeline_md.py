#!/usr/bin/env python3
"""Render a read-only Markdown view of existing aggregate pipeline receipts."""
from datetime import datetime, timezone
from pathlib import Path
import json
import hashlib
import os
import tempfile
import sqlite3
import argparse

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'archive/data/data-lake-20261115/reports/legacy-pipeline-status.md'
RESOURCE = Path('/nas/nas7/AI4AI/experiments/data/20261022_resource_expansion/live-status.json')
PMC = Path('/nas/nas7/AI4AI/experiments/data/20261022_ark_priority_pmc')
PARALLEL = Path('/nas/nas7/AI4AI/experiments/data/20261022_parallel_production/live-status.json')
PUBCHEM_V10 = Path('/nas/nas7/AI4AI/experiments/data/20261023_pubchem_remaining_v1/registration-v10')


def stamp(value):
    if value is None:
        return '未知'
    return datetime.fromtimestamp(float(value), timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')


def read(path):
    try:
        return json.loads(path.read_text()), None
    except (OSError, json.JSONDecodeError) as exc:
        return {}, f'{type(exc).__name__}: {exc}'


def num(value):
    return f'{value:,}' if isinstance(value, int) else str(value if value is not None else '未知')


def state(value):
    return {'COMPLETE': '已完成', 'RUNNING': '运行中', 'FAILED': '失败',
            'PARTIAL': '部分完成'}.get(value, value or '未知')


def worker(data, key):
    state = data.get('workers', {}).get(key, {})
    if not state:
        return '未知'
    return '运行中' if state.get('alive') else '已停止'


def pubchem_candidate():
    """Read the versioned candidate receipt, never infer it from legacy worker state."""
    receipt, error = read(PUBCHEM_V10/'registration-receipt.json')
    if error:
        return None, error
    try:
        source_path = PUBCHEM_V10/'sources.json'
        actual = hashlib.sha256(source_path.read_bytes()).hexdigest()
        if actual != receipt['files']['sources.json']:
            raise ValueError('sources.json SHA-256 does not match registration receipt')
        sources = json.loads(source_path.read_text())
        if receipt.get('state') != 'REGISTERED_CANDIDATE' or not receipt.get('candidate_only'):
            raise ValueError('registration state is not candidate-only')
        if len(sources) != receipt['source_count']:
            raise ValueError('source denominator does not match registration receipt')
        complete = sum(s.get('candidate_state') == 'COMPLETE_SOURCE_CANDIDATE' for s in sources)
        records = sum(s['candidate_records'] for s in sources)
        review = sum(s['candidate_needs_review'] for s in sources)
        remaining = sum(s['remaining_records'] for s in sources)
        if complete != receipt['complete_sources'] or remaining != receipt['remaining_records']:
            raise ValueError('candidate source state does not match registration receipt')
        return {'complete':complete,'total':len(sources),'records':records,
                'review':review,'remaining':remaining}, None
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return None, f'{type(exc).__name__}: {exc}'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    resource, err_r = read(RESOURCE)
    parallel, err_p = read(PARALLEL)
    pmc_state, _ = read(PMC/'state.json')
    pmc_launch, _ = read(PMC/'launch.json')
    pmc_counts={};pmc_usage={};pmc_alive=None
    try:
        with sqlite3.connect('file:'+str(PMC/'queue.sqlite')+'?mode=ro',uri=True,timeout=2) as db:
            pmc_counts=dict(db.execute('SELECT status,count(*) FROM jobs GROUP BY status'))
        with sqlite3.connect('file:'+str(PMC/'budget.sqlite')+'?mode=ro',uri=True,timeout=2) as db:
            n,t=db.execute('SELECT count(*),coalesce(sum(actual),0) FROM calls').fetchone()
            pmc_usage={'requests':n,'tokens':t}
        cmd=Path('/proc')/str(pmc_launch.get('pid'))/'cmdline'
        pmc_alive=(cmd.exists() and str(PMC/'run.py').encode() in cmd.read_bytes()) if pmc_launch.get('pid') else None
    except (OSError,sqlite3.Error):pass
    now = datetime.now(timezone.utc)
    rtime = resource.get('at')
    ptime = parallel.get('observed_at')
    fresh = lambda value: ('最近 10 分钟内更新' if value and now.timestamp()-float(value)<600 else '超过 10 分钟未更新' if value else '无回执')
    q = resource.get('qwen', {}).get('counts', {})
    g = resource.get('graphs', {})
    ark = parallel.get('ark', {}).get('counts', {})
    nucleic_known = isinstance(parallel.get('nucleic'), list)
    nucleic = parallel.get('nucleic', []) if nucleic_known else []
    complete_nucleic = sum(x.get('state', {}).get('state') == 'COMPLETE' for x in nucleic)
    pub = parallel.get('pubchem_state', {}).get('value', {})
    pub_candidate, pub_candidate_error = pubchem_candidate()
    lines = [
        '# 旧生产任务回执视图',
        '',
        '本页读取旧生产任务的原始回执，仅保留其历史范围和最近可见状态；不代表当前 L1–L4 进度。当前契约见[四层框架](../../../../data_lake/design/layers.md)，当前任务见[研究状态](../../../../STATUS.md)。',
        '',
        f'**页面生成时间：** {now.strftime("%Y-%m-%d %H:%M:%S UTC")}  ',
        f'**资源扩展回执：** {stamp(rtime)} — {fresh(rtime)}  ',
        f'**并行处理回执：** {stamp(ptime)} — {fresh(ptime)}',
        '',
        '方法依据见[冻结的历史方法](../../d1-stage-status-20261025/pipeline-methods.md)，不作为当前构造契约。',
        '',
        '## 最新观察进展',
        '',
        '| 处理任务 | 最近回执 | 执行进程 | 范围与未完成边界 |',
        '|---|---|---|---|',
        f'| UniRef50 | {state(resource.get("uniref_state", {}).get("state"))}；{num(resource.get("uniref", {}).get("records"))} 条记录 | {worker(resource,"uniref_pid")} | 仅代表序列来源记录；实体合并另行核验。 |',
        f'| 核酸查询解析 | {state(resource.get("nucleic_query_state", {}).get("state"))}；{num(resource.get("nucleic_query", {}).get("records"))} 条记录 | {worker(resource,"nucleic_query_pid")} | 字面序列分组不等于科学上的 `same_as`。 |',
        f'| TrEMBL | {state(resource.get("trembl_state", {}).get("state"))}；{num(resource.get("trembl", {}).get("records"))} 条记录 | {worker(resource,"trembl_pid")} | 未审核记录仍保留来源身份。 |',
        f'| PubChem 2D 旧生产快照 | {num(g.get("complete_files"))}/{num(g.get("total_files"))} 个文件完成；{num(g.get("building_files"))} 个遗留BUILDING状态；{num(g.get("needs_review"))} 条待复核 | {worker(resource,"pubchem_graph_pid")} | 旧回执已过期，BUILDING不等于进程仍运行。 |',
        (f'| PubChem 2D v10候选登记 | {num(pub_candidate["complete"])}/{num(pub_candidate["total"])} 个来源候选闭合；{num(pub_candidate["records"])} 条记录；{num(pub_candidate["review"])} 条待复核；剩余{num(pub_candidate["remaining"])}条 | 登记已冻结 | 原源规则解析候选；继承的旧生产来源未在本轮重审，不代表化学身份或D1准入。 |' if pub_candidate else f'| PubChem 2D v10候选登记 | 回执不可用 | 未知 | {pub_candidate_error} |'),
        f'| Qwen 文本视图 | {num(q.get("done"))} 完成；{num(q.get("failed"))} 失败；{num(q.get("pending"))} 待处理；{num(q.get("running"))} 运行中 | {worker(resource,"qwen_pid")} | 完成项通过程序检查，语义验收另行进行。 |',
        f'| 豆包 PMC 原始文献 | {pmc_state.get("state", "未知")}；{num(pmc_counts.get("done"))} 完整通过；{num(pmc_counts.get("partial"))} 部分通过；{num(pmc_counts.get("failed"))} 失败；{num(pmc_counts.get("running"))} 执行中 | {"未知" if pmc_alive is None else "运行中" if pmc_alive else "已停止"} | 来源17文件渐进遍历，非全库完成；累计{num(pmc_usage.get("requests"))}请求、{num(pmc_usage.get("tokens"))}已报告tokens；450 RPM/90万TPM，长文本试运行通过后上限128并发。 |',
        f'| Ark 限定文本批次 | {num(ark.get("done"))} 完成；{num(ark.get("failed"))} 失败 | {worker(parallel,"ark_pid")} | 只覆盖限定来源片段，失败项仍保留。 |',
        f'| 核酸并行文件 | 已列出的 {num(len(nucleic) if nucleic_known else None)} 个文件中 {num(complete_nucleic if nucleic_known else None)} 个完成 | {worker(parallel,"nucleic_pid")} | 不代表全部原始来源完成。 |',
        f'| PubChem CID 索引 | {state(pub.get("state"))} | {worker(parallel,"pubchem_pid")} | 仅索引构建，与图解析分开。 |',
        '',
        f'状态依据：`{RESOURCE}` 与 `{PARALLEL}`。数字只覆盖这些旧任务，不能汇总为当前库存或发布量。',
    ]
    for error in (err_r, err_p):
        if error:
            lines += ['', f'**回执读取错误：** {error}']
    content='\n'.join(lines)+'\n'
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=args.output.parent, prefix='.pipeline-', delete=False) as file:
        file.write(content)
        temp=Path(file.name)
    temp.replace(args.output)

if __name__ == '__main__':
    main()
