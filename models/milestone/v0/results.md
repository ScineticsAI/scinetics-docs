# v0 SFT 评测结果：2B / 9B

实验 ID：`20261020-v0-sft-sglang`。本页是本轮评测的单一结果与进度记录。

**状态：推理已完成；通用任务、GUE/BEACON、分子/蛋白 CPU 分项、无条件分子生成及 QM9 条件/无条件生成 GPU 评分已完成。蛋白结构评分正在 8 张 H100 上运行；BigCodeBench 完整官方分数受本地评分环境阻塞。**

观察时间：2026-10-20T15:35:00+00:00

[实时分项进度与产物索引](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt05-node3/live-results.md)和[结构折叠进度](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt07-node3-pytorch-sampling/structure-live.md)由后台每 60 秒更新；本页为人工核验后的正式记录。

## 目标与模型

使用 SGLang 在 node3 的 8 张 H100 上评测 v0 2B、9B SFT，覆盖已登记的科学模态及通用/Agent benchmark。结果作为具体 v0 SFT checkpoint 的基线；不是 CPT 成绩，也不混入历史预测。

|模型 ID|权重路径|本轮结果|
|---|---|---|
|`scinetics-v0-2b-sft-step5274`|[NAS7 checkpoint](/nas/nas7/AI4AI/models/v0/checkpoints/scinetics-v0-2b-sft-step5274)|推理完成；结构评分运行中|
|`scinetics-v0-9b-sft-step11688`|[NAS7 checkpoint](/nas/nas7/AI4AI/models/v0/checkpoints/scinetics-v0-9b-sft-step11688)|推理完成；结构评分运行中|

权重、tokenizer、历史代码身份见 [v0 登记](README.md)。原“指标待用户提供”的占位仍可保存历史来源；本页记录用户新授权的实际重评，二者必须分别绑定结果来源。

## 资源与实际运行

node7 初检发现 8 卡均由 yjx 训练占用，未停止。用户随后指定 **node3**。核对 node3 原 GPU 训练属主为 wzc 后，对 packmix-v22 的 torchrun 发送 SIGTERM，保留 checkpoint8000 及全部日志；[停止回执](/nas/nas7/AI4AI/experiments/cpt_training/20261019T041500Z_node3-packmix-v22/STOP_FOR_V0_EVAL_20261020.json)。强制停止造成的原训练退出状态不解释为训练数值失稳。

SFT 推理阶段布局：GPU0–3 各一个 2B TP1 副本，GPU4–7 各一个 9B TP1 副本。8 卡均分配给本评测；不代表瞬时利用率始终 100%。推理完成后，GPU0–3 已改跑 2B init，GPU4–7 的 9B SFT 副本暂保留以完成最后的 PDB 日期续跑；该推理现已完成。原始 SFT [attempt](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt05-node3)保存预测和评分。

## 实际协议与范围

- SGLang `0.0.0.dev1+gb4822bae0`，Torch `2.14.1`、Transformers `5.19.0`；BF16，context 16,384。稳定续跑使用 PyTorch sampling、静态显存比例 0.8、每卡最多 256 个同时请求和 full decode CUDA graph；服务源码与启动参数保存在 attempt07。最初 attempt05 使用不同的服务设置，两阶段证据分别保留。
- 源权重/config/tokenizer 未修改。独立 serving view 补入原基座的 processor 配置。2B 原权重只允许属主读取，另建 wzc 可读副本，源权限未变；SHA256 `82554ef96c4eb834b3631578849665d617a1e4ba0c7dcd55a80c353f549d67df`，详见 serving-views/2b/READABLE_COPY.json。
- 通用四项：MMLU-Pro 12,032、IFEval 541、MATH-500 500、GPQA Diamond 198；每模型 13,271 题。EvalScope 1.13.0，temperature=0，seed=42，max_output=8,192，关闭 thinking。MMLU-Pro/IFEval 初始完整结果在 `general-attempt2/`；MATH-500/GPQA 在 `general-attempt4-math-gpqa/`；9B IFEval 541 题完整补评在 `general-attempt5-ifeval/`。初次代理依赖失败目录保留。
- 科学：GUE 28、BEACON 保留 11 个端点，以及历史分子/蛋白/跨实体任务族。按冻结适配器逐项保留生成预算及采样设置；生成任务并非全用 temperature=0。输出在 `scientific/`。
- GUE/BEACON 采用 `frozen-generative-train-exemplar-v1`：生成式标签预测与冻结示例协议，**不是官方有监督训练复现**。必须结合解析覆盖、完整分母和评分器说明解释。
- 代码：HumanEval+164、MBPP+378、BigCodeBench Instruct1,140；各题一次生成、temperature=0、seed=42、max_output=8,192。HumanEval+/MBPP+ 已完成隔离评分；BigCodeBench 的隔离执行环境仍在完成金标准覆盖核验。生成成功不等于测试通过。
- BFCL：选定 9 类共2,040 个案例/对话，独立环境安装后自动启动 runner。预定使用官方 QwenFCHandler 的 JSON tool-call 提示协议，加空 thinking 后缀；**不是 Qwen3.5 原生 XML 工具模板**，需单列协议，不能当作原生工具模板成绩。不得将所选子集成绩写成 BFCL 全榜总分。
- 结构任务需要独立折叠/结构评分阶段。已使用可读 Python 与结构依赖成功加载 ESMFold，在推理服务退出后启动折叠；后续分项仍须以各自 summary 和覆盖核验为准。PDBBind3D 等未完全绑定的任务继续标明缺口。不能将已启动任务族等同于任务表全部完成。

本轮使用相同输入和逐任务协议比较两种模型，不与旧预测混算。原[任务表](../../../benchmark/tasks.md)的127条科学任务—指标登记不等于127个独立任务。指标全部完成前，当前结果只能作分项观察。

## 指标结果

|范围|2B SFT|9B SFT|分母/就绪说明|
|---|---|---|---|
|科学模态：DNA、RNA、分子、蛋白、跨实体|推理完成；结构评分运行中|推理完成；结构评分运行中|原 127 条任务—指标登记；逐项分母见任务表，不等于 127 个独立任务|
|MMLU-Pro accuracy|11.70%（12,032/12,032）|52.44%（12,032/12,032）|EvalScope 1.13.0；14 学科分项见原报告|
|IFEval prompt strict|14.60%（541/541）|37.89%（541/541，补评）|四种 strict/loose、prompt/inst 指标见原报告|
|MATH-500 accuracy|26.20%（500/500）|74.80%（500/500）|500 题；难度分项见原报告|
|GPQA Diamond accuracy|20.71%（198/198）|42.93%（198/198）|198 题|
|HumanEval+ / MBPP+ pass@1|7/164（4.27%）／18/378（4.76%）|66/164（40.24%）／169/378（44.71%）|隔离执行，需同时通过基础与附加测试；生成和评分均完整|
|BigCodeBench Instruct|生成 1,140/1,140；官方 pass@1=null|生成 1,140/1,140；官方 pass@1=null|隔离金标准预检发现网络和库版本依赖，未把基础设施失败计作模型失败|
|BFCL-v4 已选 9 类|5.00%（2,040/2,040）|4.81%（2,040/2,040）|官方 QwenFCHandler JSON 协议的选定子集分数，不是全榜或原生 XML 工具调用分数|

“未开始/阻塞”不是 0 分。后续每条有效结果记录具体 model_id、任务/数据/协议版本、指标及单位、expected/completed/parsed/scored、覆盖、结果文件和评分代码。当前不写入任何历史分数来填满本表。

## 已完成的科学分项（本次新预测）

两模型的 GUE/BEACON 各 39 个标准端点均完成生成和评分。以下仅列 GUE 示例；MCC 为 [-1,1]，accuracy 为 [0,1]，不做百分比换算。各端点 summary.json 含协议、分母、解析覆盖和所有指标。

|GUE 端点|样本数/模型|2B MCC|9B MCC|2B accuracy|9B accuracy|解析覆盖（两组）|
|---|---:|---:|---:|---:|---:|---:|
|EMP/H3|1497|-0.016910|0.512428|0.496994|0.750835|100%|
|EMP/H3K14ac|3305|0.034173|0.035631|0.511346|0.574281|100%|
|EMP/H3K36me3|3488|0.022876|0.332929|0.557626|0.672305|100%|

证据：[2B 端点输出](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt05-node3/scinetics-v0-2b-sft-step5274/scientific/nucleic/standard/results/GUE/EMP)、[9B 端点输出](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt05-node3/scinetics-v0-9b-sft-step11688/scientific/nucleic/standard/results/GUE/EMP)。暂不对未完成任务作总体能力结论。

BEACON 解析覆盖需要单独看：2B 的 SSP、SPL、VDP 为 0，指标为 null；SSI 约 43.46%，Modif 约 0.67%。9B 的 SSP 约 0.08%、SSI 约 49.69%、VDP 为 0%；SPL 完整解析 16,505/16,505，冻结评分器的平均 top-k accuracy 为 0.001818。0 解析覆盖不是模型 accuracy 0。

9B PDB 日期推理的 898 个样本均有唯一结果，17,001 次采样尝试无 API 错误；45 个样本在固定上限内未生成精确长度输出。两模型的无条件分子生成 GPU 评分均已成功完成，[评分回执](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt07-node3-pytorch-sampling/UNCONDITIONAL_GPU_SCORING.json)链接各自 summary。QM9 条件生成的两模型各 60,000 例已完成 12 组 raw/MMFF 评分；QM9 无条件生成的两模型各 10,000 例也完成评分。[四项 QM9 GPU 评分回执](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt07-node3-pytorch-sampling/PRESTRUCTURE_SCORE_RECEIPT.json)附原始 summary 路径和哈希。蛋白结构任务已在 SGLang 退出后启动：两模型各分配 4 张 H100，ESMFold 按每模型 4 个互斥分片折叠，原始分母和无效序列都保留。[结构运行入口](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt07-node3-pytorch-sampling/run-structure-both-resume.py)与[断点续跑监督回执](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt07-node3-pytorch-sampling/STRUCTURE_SUPERVISOR.json)保留运行证据。

蛋白设计折叠输入已按 6,383 个原测试样本准备：2B 有 1,572 个输出未解析出可折叠氨基酸序列，9B 有 29 个。该缺口保留在全量分母中，不把“折叠任务跳过无效序列”解释为预测成功。ESMFold 折叠正在运行；结构指标仍待评分和覆盖核验。

## 运行记录

- attempt01：node7 资源阻塞，未停止 yjx 训练。
- attempt02-node3：停止已授权的 wzc 训练；服务发现 processor 配置缺失。
- attempt03-node3：现有 SGLang 的 language-model-only 参数不支持该模型架构，失败保留。
- attempt04-node3：补 processor 后发现 2B 源权重读取权限问题；服务退出清理。
- attempt05-node3：使用独立 serving view/可读副本，8 服务启动并通过实际生成检查；两组评测开始。
- 客户端初次 general 因 socksio/代理环境失败，families 因结构解释器权限预检失败。原日志保留；去除本地请求代理、仅推理阶段改用可读 CPU 解释器后，从独立重试输出/尚未生成的科学目录执行。该改动没有改变模型或数据协议。

完整完成标准：逐任务核对 expected/completed/parsed/scored、API 错误、截断与评分依赖；缺失结果保持 null。后台进程退出或汇总文件存在不自动构成验收。

## 续跑记录（2026-10-20）

- 上次 `attempt05-node3` 服务退出后，保留原始预测和评分。MMLU-Pro 两模型均已评分 12,032/12,032；IFEval 2B 为 541/541，9B 为 540/541，后者已另起完整重评。MATH-500、GPQA Diamond 已另起评测。
- `attempt06-node3-resume` 在首批高并发请求触发 FlashInfer CUDA 编译器与头文件不匹配；客户端已停止，错误输出和成功预测保留。
- `attempt07-node3-pytorch-sampling` 将 SGLang 采样后端设为 PyTorch，仍为每模型 4 个 TP1 副本、8 张 H100、BF16、16,384 上下文、静态显存比例 0.8。两模型真实 API 请求通过；科学推理每模型设 4×128 在途请求，标准端点和 EvalScope 客户端并行运行。不同采样后端的尝试分别保留服务记录。
- 原始科学任务只续传缺失或 API 错误的案例；已评分端点不重算。BEACON 的 VDP 官方金标准缺失时保留 null，不视为零分。

续跑服务证据：[attempt07](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt07-node3-pytorch-sampling)。预测及评分仍归档在 [attempt05](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt05-node3)。本节记录运行状态，不将生成完成当作有效成绩。

通用四项完整报告：2B [MMLU-Pro/IFEval](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt05-node3/scinetics-v0-2b-sft-step5274/general-attempt2)、[MATH-500/GPQA](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt05-node3/scinetics-v0-2b-sft-step5274/general-attempt4-math-gpqa)；9B [MMLU-Pro](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt05-node3/scinetics-v0-9b-sft-step11688/general-attempt2)、[IFEval 完整补评](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt05-node3/scinetics-v0-9b-sft-step11688/general-attempt5-ifeval)、[MATH-500/GPQA](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt05-node3/scinetics-v0-9b-sft-step11688/general-attempt4-math-gpqa)。代码评分证据位于各模型 `code/humaneval_plus/scoring` 与 `code/mbpp_plus/scoring`。

BigCodeBench 已完成两模型各 1,140 题代码生成，但[2B 评分阻塞回执](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt05-node3/scinetics-v0-2b-sft-step5274/code/bigcodebench/SCORING_BLOCKED.json)与[9B 回执](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt05-node3/scinetics-v0-9b-sft-step11688/code/bigcodebench/SCORING_BLOCKED.json)记录了官方本地金标准在隔离环境内的外网及依赖失败；因此没有可用的完整 pass@1。BFCL 证据：[2B](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt05-node3/scinetics-v0-2b-sft-step5274/bfcl-attempt2)、[9B](/nas/nas7/AI4AI/experiments/benchmark/20261020-v0-sft-sglang/attempt05-node3/scinetics-v0-9b-sft-step11688/bfcl-attempt2)；两者 9 类结果文件合计各 2,040 行。
