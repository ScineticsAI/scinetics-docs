# dzh 的 DNA 数据操作步骤

> 本页是历史DNA构造与读取示例。当前阶段顺序和验收以[主任务书](../B-20261116-01-dna-training-data.md)与[分域技术参考](technical-reference.md)为准；已有四批L3/L4不重跑，下文旧首批安排及检查项不作为本轮新增任务。

当前只推进第一阶段：简单序列理解与分类。第二阶段再做变异效应/机制 reasoning，两阶段分别交付验收。目标是尽快交出能读取、能回源的训练数据。已有资产直接复用，新来源按需补 L1；只有标签/坐标等含义需要解释时才补 L2。任务书里的库存就是起点。

## 1. 先交一个小批次

在本人目录 `/nas/nas8/users/dzh/dna-training-data/B-20261116-01/` 工作。先读取一个现成 DNA 包，交 20 条样例和读取命令；权限问题逐路径报告，不先搭新框架。

现成入口（以下共同前缀为 `/nas/nas6/users/wzc/datasets/training-items-v1/`）：

- promoter、NT acceptors：`t9-43-new-source-items-20261113-r1/PASS.json`，取 DNA `intake` 分支。
- NT all/donors 与 acceptor 定位侧表：`t9-44-verified-eight-source-items-20261113-r1/PASS.json`。
- 参考片段：`t9-45-ensembl-fragments-20261113-r1/PASS.json`。

沿 PASS 所指文件读取并保留原身份、正文和选择结果。满足需求就引用原文件，不复制出一套新的条目表/选择表。需要改成 messages 时只写新版本，并保留来源 ID。第一阶段 assistant 返回原生类别/选项即可，不加解释生成步骤。

## 2. L1 收录与读取

L1 单元满足两项即可供 L3 使用：**记录数等于冻结来源分母；整文件 SHA 与 manifest 一致**。记录分片、index、manifest 与 verification 沿用现有结构；catalog 登记、专用 reader、随机回读和底座逐项验收都是可选项。缺这些时直接按单元 index/分片读取，不等待正式登记。随机采样回读仅在删除原件前需要，本任务不删除原件。

若现成 reader 方便可继续用；以下是可选接口示例，失败时不应阻塞其他读取路径。现有 reader 为 `/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3/reader.py`。`core` 提供定位，表格的序列/标签在 `payload`；NT 尚未 live，使用该 reader 时可指定来源私有 catalog。下面读三条作可选接口自检，不是 L1 收录门槛：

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

此可选命令需能读取代码、数据且环境有 pyarrow；缺依赖或权限报具体错误，也可直接读取可访问的原生表/单元。promoter 取窗口用 GRCh38 Ensembl97、0-based 半开区间、负链反向互补。NT 保留 task、行身份、sequence 和原 label，不猜 0/1 生物含义。无需解释时原生标签可直接作答案。

新增来源：先查现有原件，必要时再查别名登记；确实缺失才申请大下载。在个人新目录形成来源记录级只读单元、index、manifest（来源 URI/版本/文件 SHA/记录数）和 verification。核两项收录条件后即可直接构造 L3，不等 T2 登记，也不强制适配公共 reader；不以整文件压缩归档冒充记录级 L1。适配代码只补本来源需要的部分，沿用原生表时不再转存一份。

## 3. 构造并检查

直接沿用已有可靠格式/脚本；新代码放本人目录。旧 T43/T44 脚本含生产硬编码路径，不原样运行或 import。新数据用 JSONL 或 Parquet，至少让下面信息能读到：

`条目ID、来源记录定位、来源版本、任务、split、正文/messages、原标签或答案。`

- 来源序列和原标签原样保留；规则转换记清楚。CPT 与 SFT 可做不同视图，但不能重复计成新增来源。
- 现有包不变时复用其验证；L1 不新增全量逐字段检查。新 L3 构造脚本保留每行来源/原标签/必要字段，输出读取、成功、排除和失败数，合计对齐对应 L1 单元 manifest 的记录分母。失败有记录，不静默跳过。
- 每个新 L3 配方抽 20 条回源并复跑（不足则全给），仅验证配方；不把这项检查提升为 L1 收录条件，抽样也不声称全量已核。
- 不直接使用 benchmark 测试题、答案、rubric 及其改写；不另加同源、近重复或家族隔离流程。第一阶段无需解释或 CoT；第二阶段有依据的解释可保留，不为填齐 L2 造推断。
- 既有数据不覆盖；新产物固定版本/文件 SHA，写完再交。大扫描和加工走 executor，读写权限及预算按现有项目规则。

## 4. 有一批就交一批

交三样：数据文件或现成固定引用、实际构建/检查脚本与命令、一页结果说明。说明每来源的可用量、新增/复用量、失败与缺口；无需维护多套状态表或独立的校验平台。

第一阶段先交 promoter 27,097 行与 NT 三组各 30,000 行，再补 GUE 分类与 GenomeQA 对应简单特征识别的独立 train。有批次就交；reasoning 来源不进入第一阶段完成条件。L2 无需时不交空表，生产接入适配放到实际接入时处理。

第二阶段再构造 BioReason Coding/Non-SNV、FrontierVEP 对应的变异判断与解释数据，以及按需选定的机制推理数据；另交批次和一页结果。二分类输出也可能对应推理能力，按任务能力分阶段。已有解释保留来源，合成解释标明属性，不强制长 CoT。NextBase 是续写，留作后续可选方向，不归入 reasoning。

L3 的生产组织只按内容库、选择表、发布三个对象理解；条目和名片是内部组成/视图，不额外建物理对象。覆盖核对随该批结果/发布，逐条引用或排除复用已有定位与处置，分母是对应 L1 单元 manifest 记录数，不要求全局 catalog 或独立覆盖账。

数据可用与正式上线分别说明。满足两项条件的 L1 可直接供 L3 用；共享 catalog 的 T2 登记和 T9 发布在实际接入时处理，不作为构造前置。交接材料从该批数据与脚本提取，不重做同义资产。
