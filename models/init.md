# 初始化模型：2B / 9B

登记核验：2026-10-16（UTC）。范围：H100 Qwen3.5 9B 主链与 2B 实验基线。
机器可读记录见 [registry.json](init/registry.json)。
权重按实际外部路径登记，不复制文件。开发代码仍以 wzc/scinetics 为准。

Init 指扩展 BioMatrix/DNA/RNA 词表后的初始化权重，不是原始 Base，也不是 CPT 或 SFT 成品。
两份初始化回执均记录词表从 248,320 行扩为 264,465 行，新增 16,145 行。
回执记录 seed 42、均值 0、标准差 0.02 的初始化，并保留原始行。
这些是历史回执结论，本轮未重做初始化或 tensor 检查。

## Qwen3.5 9B

- 登记 ID：`qwen35-9b-init-v1`。
- 权重目录：`/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/models/Qwen3.5-9B-BioMatrix-DNA-RNA-init-v1`。
- 初始化回执：`/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/models/Qwen3.5-9B-BioMatrix-DNA-RNA-init-v1/initialization-receipt.json`；`passed=true`。
- 绑定配置：[历史 CPT train.yaml](/nas/nas8/users/wzc/code/scinetics/legacy/training-snapshots/cpt/qwen35-9b/cpt9b-fa3-v1/train.yaml)。
- 回执登记的源 revision：`68c46c4b3498877f3ef123c856ecfde50c39f404`。
- 用途：作为相应尺寸的五模态 CPT 起点；不用于冒充已学过科学语料的模型。

## Qwen3.5 2B

- 登记 ID：`qwen35-2b-init-v1`。
- 权重目录：`/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/models/Qwen3.5-2B-BioMatrix-DNA-RNA-init-v1`。
- 初始化回执：`/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/models/Qwen3.5-2B-BioMatrix-DNA-RNA-init-v1/initialization-receipt.json`；`passed=true`。
- 绑定配置：[历史 CPT train.yaml](/nas/nas8/users/wzc/code/scinetics/legacy/training-snapshots/cpt/qwen35-2b/cpt2b-fa3-v1/train.yaml)。
- 本次读取的初始化回执未直接登记 source_revision，登记表保留 null，不推断。
- 用途：作为相应尺寸的五模态 CPT 起点；不用于冒充已学过科学语料的模型。

## 本轮核验范围

2026-10-16 的 Init/CPT 联合核验身份与证据路径见 [registry.json](init/registry.json)。

## 评测与身份对应

[初始化评测结果](#init-模型通用评测2b--9b)维护协议、覆盖、运行证据与成绩；本页只登记模型身份，不复制实时状态。评测记录沿用已有 model_id，源权重与上文初始化目录对应：

| 初始化登记 ID | 评测 model_id |
|---|---|
| `qwen35-2b-init-v1` | `scinetics-v0-2b-init` |
| `qwen35-9b-init-v1` | `scinetics-v0-9b-init` |

评测 ID 中的 v0 是既有运行命名，不表示初始化权重已经完成 v0 的 CPT/SFT。源码、回执和外部运行目录中的历史名称保持不变。

## init 模型通用评测：2B / 9B

实验 ID：`20261020-v0-init-sglang`。状态：**两模型的通用四项、HumanEval+、MBPP+ 和 BFCL 已完成并评分；BigCodeBench 完整官方评分受共享本地环境阻塞。** init 指扩词表后的初始化权重，尚未 CPT/SFT；不把其结果归入任何训练 checkpoint。

|模型 ID|源权重|服务视图|
|---|---|---|
|`scinetics-v0-2b-init`|[2B init](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/models/Qwen3.5-2B-BioMatrix-DNA-RNA-init-v1)|[只读服务副本](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-init-sglang/serving-views/2b)|
|`scinetics-v0-9b-init`|[9B init](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/models/Qwen3.5-9B-BioMatrix-DNA-RNA-init-v1)|[只读服务副本](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-init-sglang/serving-views/9b)|

原始权重读取权限受限，已在 `/nas/nas7` 建立 wzc 可读副本；[五个权重文件逐项 SHA256 校验](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-init-sglang/READABLE_COPY_VERIFIED.json)均与原始初始化回执一致。源文件未修改。2B 服务视图沿用对应 base 的 processor 元数据，模型 config、tokenizer 和权重仍取 init 版本。

沿用 v0 SFT 的通用协议：EvalScope 1.13.0 的 MMLU-Pro 12,032、IFEval 541、MATH-500 500、GPQA Diamond 198；temperature 0、seed 42、max output 8,192、关闭 thinking、context 16,384。2B 的四项各自以 64 并发同时执行；代码任务 HumanEval+164、MBPP+378、BigCodeBench Instruct1,140 以及 BFCL 选定 2,040 案例同时生成。初期混合服务以 GPU0–3 运行 2B init、GPU4–7 完成 9B SFT 的 PDB 日期续跑。随后 9B init 独占 8 张 H100，四项通用任务与代码/BFCL 同时运行。两阶段 SGLang 推理现已结束，GPU 已转用于 SFT 蛋白结构评分。SGLang 自动图像预热在 init 2B 上触发多模态处理器错误，因此仅跳过服务图像预热；9B 的 8 个副本均通过实际文本请求。结构化完整结果以实际输出回执核验。

[init 运行目录](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-init-sglang/attempt01-node3)保存预测、评分、错误与覆盖核验；[混合服务 attempt03](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-init-sglang/attempt03-mixed-skip-image-warmup)保存 2B 初期服务参数，[9B 全 8 卡 attempt04](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-init-sglang/attempt04-9b-all8)保存 8 个 TP1 副本参数和逐副本文本校验。BFCL 使用原 v0 JSON QwenFCHandler 提示协议，应与原生 XML 工具模板结果区分。

### 已完成的 2B init 分项

|任务|有效评分分母|结果|
|---|---:|---:|
|MATH-500|500|accuracy 0.5880|
|GPQA Diamond|198|accuracy 0.3384|
|IFEval|541|prompt strict accuracy 0.2458|
|MMLU-Pro|12,032|accuracy 0.4534|
|BFCL-v4 已选 9 类|2,040|overall accuracy 5.06%|
|HumanEval+|164|strict plus pass@1：68/164（41.46%）|
|MBPP+|378|strict plus pass@1：165/378（43.65%）|
|BigCodeBench Instruct|1,140|生成完成；官方完整 pass@1 尚无有效分数|

BFCL 已核对 2,040/2,040 个唯一结果，所列 5.06% 是官方 QwenFCHandler JSON 协议的选定子集成绩，不是全榜或原生 XML 工具调用成绩。HumanEval+、MBPP+、BigCodeBench Instruct 的代码生成已分别覆盖 164/164、378/378、1,140/1,140 个唯一题目，非空解答且 API 错误为 0。BigCodeBench 的本地官方金标准评分器与 SFT 阶段共用环境，仍受外网/依赖版本问题阻塞，不把环境失败计为模型错误；[2B init 阻塞回执](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-init-sglang/attempt01-node3/scinetics-v0-2b-init/code/bigcodebench/SCORING_BLOCKED.json)附证据。四项通用任务已核对逐题预测：分别为 500/500、198/198、541/541、12,032/12,032 个非空回复且无 API 错误；分数来自各自 EvalScope JSON 报告。

EvalPlus 原清洗器会在 init 模型的重复 XML `<code>` 长输出上超时。版本化评分 `scoring-xml-first-v2` 采用通用规则：先取第一个完整 `<code>` 块；若只有起始标签，取其后的文本；否则沿用生成解答。再运行官方 `sanitize`；超过 5 秒时只对前 4,000 字符重试，所有回退和错误均写入逐题审计。2B 有 1 个 HumanEval+、6 个 MBPP+ 使用该回退，均未留空代码；原始预测不变。两项隔离 EvalPlus 测试均成功退出并覆盖全分母。该后处理与 SFT 原版代码评分不同，跨模型比较时需注明。

### 9B init 已完成分项

|任务|有效评分分母|结果|
|---|---:|---:|
|MMLU-Pro|12,032|accuracy 0.5263|
|GPQA Diamond|198|accuracy 0.4293|
|MATH-500|500|accuracy 0.4320|
|IFEval|541|prompt strict accuracy 0.4677|
|HumanEval+|164|strict plus pass@1：132/164（80.49%）|
|MBPP+|378|strict plus pass@1：254/378（67.20%）|
|BFCL-v4 已选 9 类|2,040|overall accuracy 8.03%|
|BigCodeBench Instruct|1,140|生成完成；官方完整 pass@1 尚无有效分数|

四项通用任务已核对 12,032、198、500、541 个预测均非空、无 API 错误；三项代码生成已覆盖 164、378、1,140 个唯一题目，非空且无 API 错误。9B HumanEval+、MBPP+ 的官方隔离测试成功退出并覆盖全分母；统一的版本化清洗在 MBPP+ 的 2 个异常长输出上使用有审计记录的前缀回退，未留空代码。BigCodeBench 与 2B 共用评分器阻塞原因，[9B init 阻塞回执](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-init-sglang/attempt01-node3/scinetics-v0-9b-init/code/bigcodebench/SCORING_BLOCKED.json)保存证据。9B 使用 8 个 TP1 SGLang 副本，服务预热只跳过自动图像请求，8 个副本均通过文本生成校验。BFCL 首批 215 个唯一结果后，按与 2B 相同的官方断点机制把线程数调到 64；余下 1,825 个案例已全部完成，合并后核对 2,040 个唯一结果。[BFCL 评分表](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-init-sglang/attempt01-node3/scinetics-v0-9b-init/bfcl/score/data_overall.csv)记录 selected-subset overall accuracy；这不是全榜或原生 XML 工具调用成绩。

BFCL 初始 16 线程任务在 1,344 个已写入结果后切换到 64 线程；官方 runner 读取现存 ID，仅生成剩余 696 个案例。初始进程的终止和首次续跑的代理环境错误均留存日志；成功续跑的 2,040 行结果无重复 ID。[续跑评分证据](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-init-sglang/attempt01-node3/scinetics-v0-2b-init/bfcl/score/data_overall.csv)。
