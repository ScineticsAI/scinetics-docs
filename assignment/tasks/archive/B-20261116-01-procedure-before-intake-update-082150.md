# dzh 的 DNA 数据操作步骤

目标是尽快交出能读取、能回源的训练数据。已有资产直接复用，新来源按需补 L1；只有标签/坐标等含义需要解释时才补 L2。任务书里的库存就是起点。

## 1. 先交一个小批次

在本人目录 `/nas/nas8/users/dzh/dna-training-data/B-20261116-01/` 工作。先读取一个现成 DNA 包，交 20 条样例和读取命令；权限问题逐路径报告，不先搭新框架。

现成入口（以下共同前缀为 `/nas/nas6/users/wzc/datasets/training-items-v1/`）：

- promoter、NT acceptors：`t9-43-new-source-items-20261113-r1/PASS.json`，取 DNA `intake` 分支。
- NT all/donors 与 acceptor 定位侧表：`t9-44-verified-eight-source-items-20261113-r1/PASS.json`。
- 参考片段：`t9-45-ensembl-fragments-20261113-r1/PASS.json`。

沿 PASS 所指文件读取并保留原身份、正文和选择结果。满足需求就引用原文件，不复制出一套新的条目表/选择表。需要改成 messages 时只写新版本，并保留来源 ID。

## 2. 需要原始字段时再读 L1

现有 reader 为 `/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3/reader.py`。`core` 提供定位，表格的序列/标签在 `payload`；NT 尚未 live，用来源私有 catalog。下面读三条作接口自检，不算全量验收：

```bash
PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
import os, sys
os.environ['L1_V3_CATALOG'] = '/nas/nas6/users/wzc/datasets/nt_revised_splice/l1/20261113-t14-10/catalog'
sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3')
import reader as R
n = 0
for unit in sorted(R.units_by_dataset()['nt_revised_splice'], key=lambda x: x['v3_unit']):
    for batch in R.scan_unit(unit['v3_unit'], columns='core'):
        for row in batch.to_pylist():
            p = R.payload(row['record_id'], dataset='nt_revised_splice', unit=unit['v3_unit'])
            assert all(k in p for k in ('sequence', 'name', 'label', 'task'))
            print(row['record_id'], p['task'], repr(p['label']), len(p['sequence']))
            n += 1
            if n == 3:
                R.clear_caches()
                raise SystemExit(0)
assert n == 3, f'expected 3 readable records, got {n}'
PY
```

命令需能读取代码、数据且环境有 pyarrow；缺依赖或权限报具体错误。promoter 取窗口用 GRCh38 Ensembl97、0-based 半开区间、负链反向互补。NT 保留 task、行身份、sequence 和原 label，不猜 0/1 生物含义。无需解释时原生标签可直接作答案。

新增来源：先查现有原件和别名登记；确实缺失才申请大下载。用已有适配器在个人新目录形成记录级 L1 和索引，保留原件定位/版本/校验；不以压缩整个文件冒充 L1。适配器不支持时就补本来源所需代码，不预先造通用转换平台。正式登记由 T2 接收；可在其登记前继续构造带原件引用的 L3 候选，说明当前状态。

## 3. 构造并检查

直接沿用已有可靠格式/脚本；新代码放本人目录。旧 T43/T44 脚本含生产硬编码路径，不原样运行或 import。新数据用 JSONL 或 Parquet，至少让下面信息能读到：

`条目ID、来源记录定位、来源版本、任务、split、正文/messages、原标签或答案。`

- 来源序列和原标签原样保留；规则转换记清楚。CPT 与 SFT 可做不同视图，但不能重复计成新增来源。
- 现有包不变时复用其验证；新构造脚本检查每行必要字段、来源/标签对应，并输出读取、成功、排除和失败数，合计对齐分母。失败有记录，不静默跳过。
- 每个新配方抽固定 20 条回源并复跑（不足则全给）；抽样不能声称全量已核。
- 不直接使用 benchmark 测试题、答案、rubric 及其改写；不另加同源、近重复或家族隔离流程。解释有证据才写，不为填齐 L2 造推断。
- 既有数据不覆盖；新产物固定版本/文件 SHA，写完再交。大扫描和加工走 executor，读写权限及预算按现有项目规则。

## 4. 有一批就交一批

交三样：数据文件或现成固定引用、实际构建/检查脚本与命令、一页结果说明。说明每来源的可用量、新增/复用量、失败与缺口；无需维护多套状态表或独立的校验平台。

先交 promoter 27,097 行与 NT 三组各 30,000 行，再按 benchmark 需求补 GUE 和 Carbon-X 相关训练来源。9+5 个端点不设为首批交付前置手续，来源缺失逐项补。L2 无需时不交空表；生产 catalog/选择表/冻结发布的适配在实际接入时处理，不提前压到小批次构造上。

数据可用与正式上线分别说明。T2/T9 接收时复用已有生产合同，交接所需材料直接从该批数据与脚本提取，不重做一套同义资产。
