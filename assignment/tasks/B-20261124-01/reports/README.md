# B-20261124-01｜1121 SFT 阶段一评测首版

阶段一 53 项中，**0 项完成本任务的双模型实跑、17 项仅能 load、36 项阻塞**。另登记附件中的 11 个补充项，以及 3 个 T80-07 GUE 源端点诊断项。两份模型的新增分数与运行样本数留空。历史结果只用于确定路由和诊断边界。逐项输入、样本数、缺项及负责角色见 [phase1-status.csv](phase1-status.csv)。

## 数据部署与访问范围（2026-11-25，N 池 n01）

阶段一 53 项均已更新目录和评测状态。通用和科学快照通过 NFS 挂载的 `/nas/nas7` 访问，FoldBench 目标和 Terminal-Bench 2.1 任务仓库位于 NAS8。这里的路径可读只表示从当前节点能打开登记文件或进入目录。

| 阶段一数据 | 候选数 | 本次复核 |
|---|---:|---|
| 已绑定的冻结输入 | 17 | 登记路径可读。此前已逐项加载并核对样本数 |
| 相关数据或历史目录 | 20 | 登记路径可读，包括 GUE 原端点、PEER、ChEBI-20、MoleculeQA、PDBBind timesplit 等。候选协议的版本、成员或 split 仍待绑定 |
| 具体快照未定位 | 16 | 本次未找到确切文件位置，实际所在节点或存储池待确认 |

从 `n01` 实查，任务书中的 H 池原路径和新 NAS 发布挂载在本节点未见。1121 epoch 1 权重单独位于 H 池，N 池桥接 `/mnt/h/wzc/...` 仍返回 `Permission denied`。本次更新的是路径与状态记录，数据原件继续留在既有存储。全库路径见 [catalog.csv](../../catalog.csv)，阶段路径复核见 [phase1-status.csv](phase1-status.csv)。

## 已验证

- EvalScope 1.13.0 在 N 池通过冻结快照加载 MATH-500 quick **100 题**。这是 adapter 加载计数。[加载日志](math-500-quick-load.log) · [回执](math-500-quick-load/inspection.json)
- 在同一节点实读阶段一已绑定的 **17 个**视图，检查登记行数。用原版 M92 `science.py` 额外核对 ncRNA 加载 **2,600 条**。[逐项实读](input-check.log) · [CPU 验证日志](cpu-preflight.log)
- 使用本地测试 HTTP 服务验证原版 M92 proxy 转发。实查它覆盖温度为 0、top_p 为 1、seed 为 42、关闭 thinking，追加 `<|im_end|>` 停止符，并对 epoch 1 的 8 个保留 ID 写入 -100 偏置。测试保持调用方的 token 上限。M92 `bounded_math.py` 可在同一环境安装。[CPU 验证日志](cpu-preflight.log)

## 入口与评测口径

代码位于同一入口 [benchmark.py](../../src/scinetics/benchmark.py) 和 [M92 接线](../../src/scinetics/m92.py)。复用共享目录中的 M92 `proxy.py` 和 `bounded_math.py`，两者与 T72-19 对应文件逐字一致。

1. **通用四项**沿用 EvalScope 原 adapter。MATH-500 先验证固定 quick 100 题，完整比较再选 full 500 题。MMLU-Pro 使用 5-shot，其他通用项 0-shot。请求经原版 M92 proxy，数学评分装载原版超时保护。两次模型调用使用相同的逻辑模型 ID，真实权重身份分别落盘。
2. **ncRNA**在同一 `run --m92` 入口选择 `core:R-NCRNA`，复用 M92 `science.py` 的冻结输入、首个整数解析和全分母 Accuracy。接口检查全部 2,600 条是否完成。其他科学项逐项沿原评分协议接线，评分器与输入的绑定状态见表。
3. **GUE**保留 28 个源端点和原协议的可追溯性。GUE EMP/H3 的 EvalScope adapter 仍可 inspect，其有效回答 Accuracy 与 M92 全分母 Accuracy、阶段 GUE 聚合分别登记。T80-07 对 29 个端点筛出 4 个区分度候选，24 个 GUE 端点因历史基线接近常数而未通过筛选，另一个因解析率落选。三个入选 GUE 源端点已接原版 `science.py` 运行入口。七个阶段显示任务仍缺端点映射、聚合和指标绑定。

## 首跑命令

取得资源租约和权重读取权限后，按 M92 `run_node.py` 的 SGLang 参数启动分配号上的单副本，保持 `--model-path` 和 `--tokenizer-path` 指向同一 HF 目录，`--chat-template` 指向该目录的 `chat_template.jinja`。用导出凭证、tokenizer 和模板 SHA 填写身份文件。下列模型评分命令尚未执行。

```bash
cd /nas/nas8/users/xux/code/benchmark-catalog-20261123
export PYTHONPATH="$PWD/src"
export PYTHONDONTWRITEBYTECODE=1
eval_python=/nas/nas8/users/xux/envs/evalscope-scinetics-1.13.0/bin/python

"$eval_python" -m scinetics.benchmark run --m92 \
  --task math_500 --suite quick \
  --api-url http://127.0.0.1:34600/v1 --proxy-port 34700 \
  --identity /path/to/epoch1-identity.json --output /path/to/new/epoch1-math500-quick
```

这里的 API URL 是本地 SGLang 服务地址。入口自行启动并回收 proxy。保留 `proxy.log`、`proxy-stats.json`、`inspection.json`、EvalScope 逐样本输出和独立 SGLang 服务日志。用实际预测、review 和样本 ID 覆盖复核后才把该项标为 run 已跑通。ncRNA 调用将任务改为 `core:R-NCRNA` 并省略 `--suite`，输出 `predictions.jsonl` 与 `scored.json`。

## 源端点与配对验收

除 `core:R-NCRNA` 外，下面三个 T80-07 源端点也可经同一 `run --m92` 调用。使用表中的 `--task`，省略 `--suite`。本次使用原版 loader 实读并按 `source_id` 核对全部标签。T80-07 四个候选用于观察解析率和输出分布，阶段聚合与历史中途门口径继续保留原证据。

| `--task` | 实读请求 | 有标签 | 本任务状态 |
|---|---:|---:|---|
| `core:R-NCRNA` | 2,600 | 2,600 | 仅能 load |
| `input:GUE/prom/prom_core_notata` | 5,307 | 5,307 | 仅能 load |
| `input:GUE/mouse/2` | 328 | 328 | 仅能 load |
| `input:GUE/tf/2` | 1,000 | 1,000 | 仅能 load |

epoch 1 与 1009 基线均产出真实运行回执后，用下面的子命令配对。它检查模型身份、两侧固定输入和协议、预测与 review 数量、样本 ID、通用题的 prompt 与参考答案，再调用原版 M92 `compare.py` 的配对统计。通用题按原版本记录未完成评分项对主指标的贡献，同时在输出单列两侧有分数条数。科学端点单列两侧解析数。缺行、重复、成员不一致或输入变化会拒绝出分。

```bash
"$eval_python" -m scinetics.benchmark compare \
  --new-run /path/to/epoch1-math500-quick \
  --baseline-run /path/to/step11688-math500-quick \
  --output /path/to/new/paired-math500-quick
```

本次用 CPU 模拟产物验证 MATH-500 的完整 100 对样本可比较，删除任意一条 review 后拒绝出分。模拟记录未进入模型状态表。[补充验证日志](handoff-check.log)

## 实跑阻塞

| 阻塞 | 证据 | 所需输入 |
|---|---|---|
| 1121 epoch 1 权重读取 | `n01` 上 `xux` 访问任务书给出的 `/mnt/h/wzc/users/wzc/runs/m92-1121-epoch-eval/export/packed-epoch-000001-step-000012824-attempt-0005` 在桥接入口 `/mnt/h/.access/wzc/view` 返回 `Permission denied` | wzc/Infra 提供此 HF 目录的可读桥接入口，或提供可在 H 池读取该权重并启动服务的已授权入口 |
| 1009 step11688 HF 权重 | 历史服务目录 `/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/serving-views/9b` 的 `model.safetensors` 符号链接目标不存在。NAS7 登记 checkpoint 目录可见，当前节点所见 `global_step11688` 为空 | wzc 提供可读取的 step11688 HF 导出或完整原始分片及身份凭证 |
| 基线保留位屏蔽 | 历史基线的 tokenizer 中 ID `260376–260383` 对应真实 token `<S 54>` 到 `<S 61>`。M92 对 1121 版本屏蔽这段 ID，直接用于 1009 会屏蔽真实 token | 保留各模型原 tokenizer。成对对比采用各词表的实际保留位规则，先确认 1009 的保留位与停止符语义，再冻结协议。严格使用旧 M92 数值 ID 的结果须标为独立诊断 |
| GPU 申请入口 | 已定位 `resource_request.py`。当前 `xux` 对默认队列的 `submissions/` 无写权限，且权重预检未通过 | Infra 提供 `xux` 可用的申请入口。首跑拟用 1 GPU、最多 1 小时，单次超过 5 GPUh 先确认 |

本次无 GPU 租约、模型服务或实测原始预测目录。正式 reports 目录当前对 `xux` 无写权限，首版在个人工作区保留。本次会话没有可用的飞书发送入口。


## N 池复核与本地 EvalScope

源码工作树位于 `/nas/nas8/users/xux/code/evalscope-scinetics`，分支 `scinetics-local` 固定在已验收的 Scinetics fork 提交 `2da294fb035f12f57f94e3f4cd841203dea13c68`。可在该分支维护本地改动。远端 `scinetics-shared` 指向团队 fork，`upstream` 指向 ModelScope，升级时先在独立分支验证加载与评分回归。

上面命令使用个人 Python 3.10.12 环境。当前节点连不上 PyPI，环境通过 `.pth` 优先加载个人 fork，依赖复用 NAS7 的 EvalScope 1.13.0 只读运行环境。已确认实际导入位置是个人 fork。通用 quick 四集 **706 题**、GUE H3 **1,497 条**通过本地 fork 加载。MATH-500 quick 的 **100 条**还通过了本地测试服务、原版 M92 proxy 和数学评分器的 CPU 联调。修复了同时设置 `NO_PROXY` 与 `no_proxy` 时的 loopback 转发问题。CPU 联调用固定测试回复，没有产生 SFT 成绩。[本地 fork 验证回执](local-evalscope-smoke.json)

这次在 `n02`、`n03`、`n04` 用 `xux` 再查，epoch 1 桥接仍拒绝访问，默认队列仍不可写。N 池可见历史 SGLang 环境 `/nas/nas8/users/wzc/envs/sglang-d2-b4822bae-20261013`，Python 3.11.16，SGLang `b4822bae`。这是候选运行时，M92 记录的 H 池环境和 overlay 实测尚未完成。N 池 GPU 使用授权已收到，本次仍未开启模型服务或消耗 GPU 配额。

## 移交摘要

[逐项状态](phase1-status.csv)、[补充验证日志](handoff-check.log)、统一入口源代码和本地 fork 均可复核。向 wzc 交付时，须点明本版已完成数据复核、运行接线和 CPU 联调，真实双模型结果、GPU 日志和原始预测待权限解除后补交。飞书连接搜索未找到可用入口，正式归档目录当前也无写权限，报告保留在个人工作区。

2026-11-25 已收到直接使用 GPU 的确认。随后在 `n01`、`n02`、`n03` 和 `n04` 重新探测指定 epoch 1 导出的 `config.json`，四个节点均返回 `Permission denied`。当前首跑阻塞为 HF 目录读取，尚未启动 GPU 作业。
