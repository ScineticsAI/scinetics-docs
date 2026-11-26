# EvalScope 使用与 Benchmark 数据接入交付

沿用 `python -m scinetics.benchmark`，通过同一个 ID 查找冻结输入、读取样本、核对分母，以及调用已有 EvalScope adapter 加载。目录基于 B-20261123-01 只读发布包，包含 149 条任务指标记录、123 个科学输入端点、53 个 12 月 4 日候选协议视图，以及 FoldBench 和 Agent 版本。多指标、表示变体、历史版本和阶段视图可能共享输入。[catalog.csv](catalog.csv) 保留各自的来源、split、计数口径、路径、指标、接线与缺项。

在 N 池 `n01` 已用 `xux` 账号验证。统一接口可读取 **123 个科学源端点、8 个通用 benchmark 和 9 份 FoldBench 目标清单**。其中 **5 项**经过 EvalScope adapter 加载验证。12 月 4 日的 **53 个候选视图**中，**4 个**已走通 EvalScope，**13 个**可按候选 ID 读取本地数据，**36 个**仍缺候选协议到具体数据视图的绑定。GUE EMP/H3 是独立源端点，计入 5 项 EvalScope 验证，阶段候选 `GUE-EMP` 仍待绑定。

## 查询与读取

在 N 池运行，普通目录和数据命令使用 Python 3.10 标准库。

```bash
cd /nas/nas8/users/xux/code/benchmark-catalog-20261123
export PYTHONPATH="$PWD/src"
export PYTHONDONTWRITEBYTECODE=1

python3 -m scinetics.benchmark list --phase
python3 -m scinetics.benchmark list --group RNA
python3 -m scinetics.benchmark show --task core:R-NCRNA --task mmlu_pro
python3 -m scinetics.benchmark plan --task core:G-GPQA --task core:MP-2020-3D

python3 -m scinetics.benchmark load --task core:M-ESOL --limit 2
python3 -m scinetics.benchmark load --task mmlu_pro --suite quick --split test --limit 2
python3 -m scinetics.benchmark check --task core:R-NCRNA --labels
```

- `load` 输出逐行 JSON，包含 `task`、`split`、`suite`、`id` 和 `input`，有原始 `source_id` 或 `notation` 时一并返回。仅在显式传入 `--labels` 时输出金标。引用型金标以 `target_file` 返回。缺失标签输出 `null`。通用题的 `load` 返回供数据侧消费的输入字段。正式格式化提示和评分走原 adapter。
- `check` 遍历所选视图，比较实读与登记数量。传入 `--labels` 时同时统计内嵌标签和引用型标签。引用文件内容、可评分分母及任务协议仍需各自确认。
- `--task` 可重复。通用项默认用 `quick`，`full` 对应文档里的 milestone。指定 `--split` 可选择某一原分割或类别。MMLU-Pro 的 `validation` 是 70 条提示样例，与 test 评测分母各自计量。科学项保留既有端点，拼在同一个 JSONL 的历史记录按原 `task` 精确取数。
- `core:<ID>` 选择候选协议，`input:<suite>/<source_task>` 选择具体输入视图。候选协议的 `data_selector` 表示已绑定的数据视图，`related` 表示需继续核对的相关来源。备选目录用 `--catalog` 指向只读包内同布局的 `inputs/benchmark`。可用 `--data-root` 和 `--scientific-root` 指向已确认的同一快照副本，通用根须包含原 `receipts/` 和 `prepared/`。

Python 代码可直接从同一目录选出惰性读取器。

```python
from scinetics.benchmark import DOCS_CATALOG, SUITES
from scinetics.benchmark_catalog import load_catalog
from scinetics.benchmark_data import iter_view, select_views

catalog = load_catalog(DOCS_CATALOG, SUITES["full"][1])
task = "math_500"
view, = select_views(catalog[task], suite="quick", split="test")
records = iter_view(task, view, limit=3)
```

## EvalScope 加载与现有评分入口

任务书曾登记 `evalscope-scinetics`。当前 N 池实查的工作树是 `/nas/nas8/users/wzc/code/scinetics-eval`，HEAD 与登记的 `2da294fb035f12f57f94e3f4cd841203dea13c68` 一致。复用 NAS7 上已有的 Python 3.10.12 和 EvalScope 1.13.0 环境，`PYTHONPATH` 指定 fork 源码。每次 `inspect` 用新目录保存计数回执及独立数据缓存。上游参数见 [EvalScope Dataset Parameters](https://evalscope.readthedocs.io/en/v1.13.0/get_started/parameters.html)。

```bash
export PYTHONPATH="$PWD/src:/nas/nas8/users/wzc/code/scinetics-eval"
eval_python=/nas/nas7/AI4AI/benchmarks/general-v1/environments/evalscope-1.13.0/bin/python
receipt_root="$(mktemp -d /tmp/scinetics-bench.XXXXXX)"

"$eval_python" -m scinetics.benchmark inspect --suite quick --output "$receipt_root/quick"
"$eval_python" -m scinetics.benchmark inspect --suite full --output "$receipt_root/full"
"$eval_python" -m scinetics.benchmark inspect --task input:GUE/EMP/H3 --output "$receipt_root/gue-h3"
```

前三条 `inspect` 均已执行。EvalScope 实际加载通用四项 quick **706** 题、full **13,271** 题，以及 GUE EMP/H3 **1,497** 条。通用四项的现有 `run` 接受 `--api-url`、`--identity` 和新 `--output`，使用已经配置的 OpenAI 兼容模型服务，本次未执行。GUE H3 的 fork adapter v1.1 报告有效回答的 Accuracy，阶段 GUE 显示任务的 MCC、端点映射和聚合仍待核。

### 跑通用模型评分

填入已有 OpenAI 兼容模型服务的 API base 地址和真实身份文件路径。现有入口固定使用 `api_key="EMPTY"`，服务需接受该键。下列评分命令本次未执行。

```bash
api_url='http://MODEL_HOST:PORT/v1'
identity_json='/path/to/model-identity.json'
run_root="$(mktemp -d /tmp/scinetics-score.XXXXXX)"

"$eval_python" -m scinetics.benchmark run \
  --task math_500 --suite quick \
  --api-url "$api_url" --identity "$identity_json" \
  --output "$run_root/math-500"
```

身份 JSON 必填字段为 `served_model_id`、`checkpoint`、`weights_sha256`、`tokenizer_sha256`、`chat_template_sha256`、`thinking_mode` 和 `serving_version`。`served_model_id` 使用服务实际暴露的模型名。省略 `--task` 会选择四项通用任务。用 `--suite full` 切到全量。输出目录会保存 `inspection.json` 和 EvalScope 报告。

| EvalScope 验证项 | quick | full / 冻结端点 | 入口 |
|---|---:|---:|---|
| MMLU-Pro | 280 | 12,032 | `inspect` / `run` |
| IFEval | 128 | 541 | `inspect` / `run` |
| MATH-500 | 100 | 500 | `inspect` / `run` |
| GPQA Diamond | 198 | 198 | `inspect` / `run` |
| GUE EMP/H3 | — | 1,497 | `inspect` |

五项全量加载合计 **14,768 条评测输入**。通用 quick 包含在 full 内。通用评分配置为 MMLU-Pro 5-shot，其余三项 0-shot。

## 未接入数据与位置

下表以原任务书的 53 个阶段候选视图为准。路径简写 `SCI` 指 `/nas/nas7/AI4AI/benchmarks/scientific-v1`，`GEN` 指 `/nas/nas7/AI4AI/benchmarks/general-v1`。未定位指本次在交付资料和已知路径中没有找到可确认的本地快照。

### 已绑定本地输入，待 EvalScope 接线（13 个候选）

| 数据 | 数量 | 可读位置 |
|---|---:|---|
| BEACON ncRNA、MRL、Modif、APA | 4 | `SCI/prepared/BEACON/{ncRNA,MRL,Modif,APA}/`，输入为 `cases.jsonl`，标签为 `scorer-labels.jsonl` |
| SMolInstruct ESOL、Lipo、BBBP、ClinTox、HIV、Forward Synthesis、Retrosynthesis | 7 | `SCI/prepared/SMolInstruct/raw/test/` 中的各任务 JSONL |
| OPI UniProtSeq Function、UniProtSeq GO | 2 | `SCI/prepared/legacy/extended-cases.jsonl`，按 `OPI/UniProtSeq_function` 和 `OPI/UniProtSeq_go` 过滤，各 4,562 条 |

### 缺候选协议绑定，但有相关本地资产（19 个候选）

| 数据 | 数量 | 相关路径 | 待确认 |
|---|---:|---|---|
| GUE PD、CPD、SS、TF_H、TF_M、EMP、CV | 7 | `SCI/prepared/GUE/` 下 28 个源端点 | 显示任务对应的端点、重叠、聚合与评分规则 |
| ChEBI-20 Captioning | 1 | `SCI/prepared/legacy/chebi20-cases.jsonl` | 本地 captioning 与阶段 test 成员及 MolT5 协议 |
| MoleculeQA | 1 | `SCI/prepared/legacy/extended-cases.jsonl` | 各子任务的表示、成员与 `Application` / `Usage` 对应 |
| CLEAN New、CLEAN Price、Fold Type | 3 | `SCI/prepared/legacy/extended-cases.jsonl`；Fold Type 另有 `opi-format-v2-cases.jsonl` | 数据版本、标签口径与拆分 |
| PDBBind v2019、BindingDB、Yeast PPI、Human PPI、PPI Affinity | 5 | `SCI/prepared/legacy/peer-v2-cases.jsonl`，历史视图另见 `peer-cases.jsonl` | PEER 版本、数据库 release 与阶段 split |
| Structure Prediction、Inverse Folding | 2 | `SCI/prepared/legacy/pdb-date-cases.jsonl` | 链映射、参考结构和对应 split |

此外，**PDBBind v2020 3D** 有可进入的相关目录 `SCI/external/historical-results/pdbbind-timesplit363-v1/`。该目录登记为 timesplit 363，阶段协议的版本、成员和过滤规则仍待核对。此项单列，计入 36 个未绑定候选。

### 未定位确切本地快照（16 个候选）

| 数据 | 数量 | 已知来源或缺项 |
|---|---:|---|
| DeepFRI EC/GO 的序列与结构视图、DeepLoc | 5 | 原目录登记 SaProt 筛选版，确切本地 LMDB、release 与测试成员未定位 |
| GenomicBenchmarks 启动子、NT 剪接位点 | 2 | 原目录登记 `human_nontata_promoters` 和 revised `splice_sites_acceptors`，本地快照未定位 |
| ChemLLMBench 两项反应 | 2 | Buchwald–Hartwig、Suzuki–Miyaura 的正式测试快照未定位 |
| DrugDiscoveryBench | 1 | 本地任务载荷与 scorer 未定位 |
| PFUD / ProtTex | 1 | 专属结构问答输入未定位 |
| UniProtQA、ProteinLMBench | 2 | 本地冻结题集未定位 |
| QM9/ATOM3D-SMP、revised MD17、ATOM3D-LBA | 3 | 原目录登记 Zenodo 4911142、Figshare 12672038 v4、Zenodo 4914718。对应阶段协议的本地快照未定位 |

### 全库其他待接项

| 数据 | 本地位置与当前状态 |
|---|---|
| HumanEval+、MBPP+、BigCodeBench、BFCL-v4 | `GEN/prepared/v1/{humaneval_plus,mbpp_plus,bigcodebench,bfcl-official}/`。冻结数据可读，隔离执行或工具评分运行器待接 |
| FoldBench | `/nas/nas8/users/wzc/benchmarks/FoldBench/targets/` 的 9 份目标清单可读。完整参考结构缺失 |
| Terminal-Bench 2.1 | 原任务仓库 `/nas/nas8/users/wzc/benchmarks/Terminal-Bench-2.1/` 可进入。Harbor 接线待补 |
| BrowseComp、Terminal-Bench 4.0 和 2.0、WebWalkerQA | 保留原登记版本。本次未定位可直接接入的完整本地输入路径 |
| 其余科学与历史端点 | 逐项位置见 [catalog.csv](catalog.csv)。VDP 的 629 条输入可读，测试真值缺失。SSP、历史 CMP/DMP 的 sidecar 含结构文件引用 |

`python3 -m scinetics.benchmark catalog --verify` 可按当前节点路径重新生成两文件交付中的 CSV，验证样本计数和已登记的 sidecar schema。输入与标签原件仍引用 NAS7/NAS8 现有位置。个人工作区在 N 池，当前节点无任务书所列 H 池个人工作目录。新 NAS 发布仍待确认可写入口和逐 benchmark 副本映射。本次未执行模型推理、评分、数据迁移或服务启动。
