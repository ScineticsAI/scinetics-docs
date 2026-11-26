# 1124-01 附件:权重、harness 与已有结论

## 1. 权重(1121 SFT,minus-five 正式训练 epoch 1 终点)

- HF 格式路径(H 池,h05 上核对过,owner wzc,目录 775、组 wzc,你在 wzc 组内可读):
  `/mnt/h100t-30t/users/wzc/runs/m92-1121-epoch-eval/export/packed-epoch-000001-step-000012824-attempt-0005`
- 约 19 GB,4 个 safetensors 分片,含 tokenizer、chat_template、config。`EXPORT_COMPLETE.json` 记录来源存点和导出状态。
- 来源 run:`t80-minus-five-formal-20261122-r1`,epoch 1 完整(`epoch_complete: true`,step 12,824)。
- 基座:`/mnt/h100t-30t/users/wzc/models/t65-01-qwen3.5-9b-c2022362-1118-v260384-mean-jitter-pad16-r3`。
- 对比基线:1009 版 9B SFT(v0 step11688),身份见 `models/v0/README.md#权重总表`。
- 另有 partial epoch 2(step 15482,`epoch_complete: false`)同目录导出。它不是完整第二个 epoch,不要称"两个 epoch"。

### tokenizer 注意
这份权重**不是 Qwen 原版词表**。1121 合同用 Qwen3.5 v260376 编码,模型词表 pad 到 260384(尾部 8 个保留行,原 ID 不变),官方基座是 248320,二者不可互换。
用权重目录里自带的 `tokenizer.json`、`chat_template.jinja` 起服务,并把它们的 sha256 填进 identity JSON。不要换成官方 Qwen tokenizer。

### 运行位置
N 池可以直接读取上面的 H 池路径,不需要复制。GPU 须先走 `resource_request.py submit`。

### 这套 harness 与 EvalScope 的关系
harness(T72-19,M92 里是逐字拷贝)**不是 EvalScope 的替代品,它把 EvalScope 作为通用 4 集的评分器,外面包了一层**:

| 层 | 文件 | 作用 |
|---|---|---|
| 服务 | `run_node.py` | 每节点起 N 个 SGLang TP1 副本,再起 proxy 和评测客户端 |
| 统一解码 | `proxy.py` | 所有请求(不论来自 EvalScope 还是科学端点脚本)都被强制成同一协议:温度 0、top_p 1、seed 42、关 thinking、`<|im_end|>` 停止、保留 ID 260376–260383 的 logit 偏置 -100 |
| 通用 4 集 | `general.py` + `bounded_math.py` | **用 EvalScope 1.13.0** 跑 MMLU-Pro、GPQA-Diamond、MATH-500、IFEval,经 proxy 访问模型;`bounded_math.py` 约束数学评分器 |
| 科学端点 | `science.py` | **不用 EvalScope。** 自写异步客户端,跑 GUE 28 端点和 BEACON ncRNA,取输出里的首个整数评分 |
| 对比 | `compare.py` | 通用集读 EvalScope 的逐样本 reviews,科学读 `science/scored.json`,做配对比较 |

所以和你的 `scinetics.benchmark` 的关系是:

- 你的 `run` 与 harness 的 `general.py` 走的是同一个 EvalScope 1.13.0,可以对齐。
- **差别在服务和解码。** 你的 `run` 只连一个已起好的服务,api_key 写死 `EMPTY`,解码由服务默认决定;harness 里解码由 proxy 强制。接入时需要让你的 `run` 也经 proxy 或使用相同的固定解码字段,否则结果和 T72-19 / M92 的数字不可比。
- **科学端点目前 harness 只覆盖 GUE 28 + BEACON ncRNA,而且是自写评分。** 你要接的阶段一其余科学项,需要决定是做成 EvalScope adapter,还是沿用 harness 的 `science.py` 方式。这个决定请你先写出来再做,避免两套评分口径并存。

可复用的评测 harness:`maps/T72-1119-9b-sft-experiment/tickets/19-epoch-r1-evaluation/code/` 和 `maps/M92-1121-epoch-eval/code/`(两处逐字相同)。
通用 4 集、29 个科学端点都用它跑过。你的接入应与它的分母和解码设置对齐(温度 0、seed 42)。关系见上一节。

## 1.5 已有结论(供你决策,不是指令)

[T80-07](../../../maps/T80-1121-sft-training-version/tickets/07-discriminative-endpoints/ticket.md)(2026-11-21)按四条事前规则评估了 29 个科学端点(基线非常数且 ≥10%、标签最大类 ≤90%、两模型解析率 ≥0.9、n ≥200):

- 只有 4 个端点入选。24/28 个 GUE 端点测不出任何模型,基线自己塌成常数(14 个基线 100% 答 `0`)。
- 入选的 4 个基线也几乎等于随机(tf/2 0.489 对随机 0.5;mouse/2 0.579;prom_core_notata 0.581;ncRNA 0.152 对 0.077)。
- 结论:现有科学 benchmark 在这套协议下无法证明模型有真实生物学能力。
- 另见 M92:epoch1 与 partial-epoch2 在通用 4 集上都显著低于起点(8/8 对);科学端点多为输出分布变化。

**以下由你(xux)自行决策,不需要等我确认:**
- 哪些阶段一端点接入 EvalScope adapter,哪些沿用 `science.py` 方式。
- GUE 等已知区分度差的端点,是全接还是接入后标注"不可作能力证据"。
- `run` 如何套用 proxy 的固定解码。

把每个决策和理由写进你的回执。

## 2. 要求

1. **先跑通链路。** 用上述权重起 OpenAI 兼容服务,写出 identity JSON(7 个必填字段),跑 `run --task math_500 --suite quick`。回执给出命令、输出目录、服务日志。
2. **阶段一全部 benchmark 都要接入。** 范围以 `benchmark/phase1-benchmarks.md` 的全表为准。目标是 2026-12-04 新 9B 对比 1009 版 9B SFT。
   - 你 README 里的 36 个"未绑定"候选和 16 个"未定位快照"候选,要逐项补协议到数据视图的绑定、评分器和本地快照。
   - 通用和代码/agent 类(HumanEval+、MBPP+、BigCodeBench、BFCL-v4、Terminal-Bench 2.1)补隔离执行或工具评分运行器。
   - FoldBench 缺参考结构,VDP 缺测试真值,BrowseComp 等缺本地输入。这几项要么补齐,要么逐项写明阻塞和需要谁提供什么。
3. **逐项给出状态。** 每个 benchmark 一行,用三档:`run 已跑通(附样本数和日志)` / `仅能 load` / `阻塞(原因)`。不要把"可读取"写成"已支持"。
4. **口径。** 同一模型 ID、同一解码、同一分母。基线用 1009 版 9B SFT 同口径重跑。不要把不同来源的数字拼成基线。
5. 不做额外去重、split 创建、哈希扫描。不改训练 run 的任何文件。
6. 资源走全局资源调度接口(`resource_request.py submit/status`),遵守 DATA 节点 CPU 保留策略。单次超过 5 GPUh 先问。
