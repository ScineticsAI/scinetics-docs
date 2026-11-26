# 1205 训练要求与工程决策

组件清单、训练数据配方和训练配方的负责人及版本引用关系见[框架概览](../../../development/framework.md#训练框架)。

按[训练框架](../../../development/framework.md#训练框架)选择适用阶段。采用 CPT 时，先验收配方选定的对齐模块，再解冻并进入全量训练。每次运行预先固定下列输入和验收条件。

| 项目 | 运行协议须记录 |
|---|---|
| 模型与表示 | 起始 checkpoint 和 revision、代码与环境锁、该模型实际 tokenizer 与词表ID映射、ADT / SaProt 的 encoder 版本和投影或融合配置。1121合同以v260376编码，模型尾部pad至260384不改既有ID；官方248320、1009版v0和其他历史扩表权重各按自身合同读取，不能通用替换。 |
| L4 与配方 | [L4 发布](../../../data_lake/l4.md#l4--训练交付档案入口)、各任务和长度桶的目标配比、实际输入和监督 token、回放、packing、截断、loss mask、可训练参数、学习率和预算。 |
| 训练恢复 | 保存模型、优化器、调度器、混合精度状态、数据游标及采样随机状态；在目标环境验证保存、重载和再更新。 |
| 定点评测 | 固定评测节点和协议，报告各项完整分母、失败及有效结果。阶段晋级依据预设的科学能力目标与通用能力保留门槛。 |

下列工程决策分别绑定原模型、运行环境及验证范围。旧 4B 起点与两阶段配方参见[科学迁移实验设计](../../../archive/experiments/records/20261109-science-transfer.md)。旧 2B 的 Full / LoRA 对照观察到不同领域的取舍，设备和实现也有差异，后续配方需在固定起点、数据和预算下验证。见 [v17 对照](/nas/nas8/users/wzc/code/AI4AI/experiments/plans/20261018T134013Z_qwen-2b-node7-full-stage2-v17.md)。

## 结论索引

| 编号 | 结论与执行要求 | 当前状态 |
|---|---|---|
| TR-001 | 1205 Qwen3.5 SFT 使用 Transformers ≥5.9.0，并锁定经过兼容性检查的具体版本；本轮候选为 5.9.0 | 规则生效；现用栈已在 v23 八卡验证，1205 SFT 具体配方仍需准入 |
| TR-002 | 升级版本不等于完成样本隔离。每个 plan 必须明确连续文本 packing 或样本隔离 packing | 已核验当前 D1 为连续 packing；隔离模式未实现/未验收 |
| TR-003 | Python、训练引擎、CUDA 扩展、运行补丁和配置一起绑定；环境升级不能沿用旧验收 | 环境已有 v23 GPU 证据；新优化组合的恢复与 v1 配方另行准入 |
| TR-004 | 历史扩表权重的词表预热结果 | 已观察到全矩阵预热的部分领域收益。仅新增行方案未实施，旧 4B 基线未纳入独立预热。 |
| TR-005 | 记录 v22 的 loss spike 顺序对照；窗口混排需结合固定评测判断收益 | 早期观察完成；全程 spike 结论未完成 |
| TR-006 | 按训练阶段审查预裁切梯度范数和裁剪比例；不设通用“正常值”，回流另作采样假设验证 | v23 诊断完成；早期普遍裁剪的机制与回流收益未验证 |
| TR-007 | Qwen3.5 2B / H100 的历史 FP8 CPT 测试验证了数据预取、fused CE 与 MLP checkpoint 的完整 step 性能；用于 SFT 前须单独验证 | 历史性能组合已冻结；v1 SFT 适用性与正式训练未验证 |

这些是文档层面的运行要求，尚未在所有训练入口实现统一版本拦截。运行者必须先按本页核验；历史 YAML 不会因为环境安装完成而自动切换。

## TR-001：Qwen3.5 新训练使用修复后的 Transformers

### 观测与证据

[ms-swift issue #9618](https://github.com/modelscope/ms-swift/issues/9618)指出 Qwen3.5 在部分旧版 Transformers 中的 packing 边界问题。本地旧训练环境为 5.6.0。本轮检查安装后的 5.9.0 源码，确认三处关键传递：

1. decoder 向线性注意力层传递 `**kwargs`。
2. 因果卷积分支接收 `seq_idx`。
3. chunk gated delta rule 分支接收 `cu_seqlens=kwargs.get("cu_seq_lens_q")`。

上游实现：[Transformers v5.9.0 Qwen3.5](https://github.com/huggingface/transformers/blob/v5.9.0/src/transformers/models/qwen3_5/modeling_qwen3_5.py)。本地源码检查与 CPU 测试：[validation.json](/nas/nas8/users/wzc/envs/scinetics-cpt-tf590/upgrade/validation.json)。源码具备参数通道不代表某个 collator 已提供这些参数，也不代表所有执行后端都经过验证。

### 决策

- 1205 Qwen3.5 SFT 禁止继续把 Transformers 5.6.0 作为默认基线；最低版本要求为 5.9.0。
- 实际安装必须精确 pin。本轮选 `transformers==5.9.0`；这不是“当前最新版本”声明，也不是所有更高版本自动准入。
- 更高版本先检查模型实现、训练引擎和 kernel 兼容性，再更新环境锁及证据。不能仅执行不受控的 `pip install -U`。
- 历史实验保留原版本事实。旧版环境只用于明确登记的历史复现或版本对照，不直接成为新生产训练的默认环境。
- 不由这一 issue 推导“旧 CPT 权重已经损坏”或“升级必然提高分数”。旧训练影响需要结合真实 packing 语义与对照证据判断。

适用范围是本项目的 Qwen3.5 混合注意力训练栈。其他模型可以采用同样的环境审查流程，但不能直接套用这里的缺陷结论。

## TR-002：packing 的语义必须写入 plan

### 当前 D1 的实际行为

核验源码：[CurriculumDataset](/nas/nas8/users/wzc/code/scinetics/src/scinetics/data/curriculum.py)及 [LF 课程适配](/nas/nas8/users/wzc/code/scinetics/src/scinetics/train/pt/curriculum.py)。本轮检查的 scinetics 提交为 `25bed62`，源码后续变动须重新核验。

当前输出是 `input_ids / attention_mask / labels`；多张卡连续组成一个 pack。未输出用于逐卡隔离的重置位置、`cu_seq_lens_q` 或 `seq_idx`。因此它是连续语言建模上下文，不能称为每张科学卡片完全独立的训练。EOS 是可学习 token，不会自动清空线性注意力状态或卷积历史。

| 语义 | A 卡与 B 卡进入同一 pack 后 | 所需验证 |
|---|---|---|
| 连续文本 packing | B 可以利用前面的 A；跨卡预测属于声明的训练目标 | loss/mask、padding、有效 token 分母及恢复一致性 |
| 样本隔离 packing | B 的有效输出不应依赖 A 的内容 | full attention、GDN、因果卷积均遵循相同边界；对应位置与 loss 规则正确 |

如果目标是隔离，必须从数据边界经过 collator、模型 forward 一直传到各计算分支。仅重置 `position_ids`、仅添加 EOS、仅设置 attention mask 或仅升级 Transformers，都不能单独作为完整隔离证明。参见 [Transformers 边界参数讨论 #46093](https://github.com/huggingface/transformers/issues/46093)。

### 必须补齐的隔离验证

在实际 GPU/kernel/dtype/batch 布局上，固定 B，分别计算 B 单独运行、A|B 和 A′|B：对齐位置、有效 token 和随机性后，比较 B 的 logits、逐 token loss，必要时比较仅由 B loss 产生的梯度。容差按 dtype 与 kernel 预先固定。再覆盖多个长度、batch>1、padding、长卡截断及梯度累积。单纯“loss 有限”不能证明隔离。

本轮没有实现隔离模式，也没有改变 D1 正文、课程或 packing 目标。若未来改为隔离，需单列协议修订：首 token 的监督与位置定义可能变化，不能继续沿用旧监督 token 分母或宣称训练目标完全不变。8 卡 DDP 与 sequence parallel 不是同一概念，不能把 issue 中某一种并行结论直接套到所有 8 卡训练。

## TR-003：环境升级要覆盖完整依赖链

下述安装及首次验证状态保留 2026-10-22 的观察。2026-10-25 后续已在同一 Torch/Transformers 栈完成 v23 八卡训练与性能对照；新组合及其未完成准入见 TR-007，不能继续把这套环境整体标成“从未 GPU 验证”。

### 本轮环境与适配

新 Python：`/nas/nas8/users/wzc/envs/scinetics-cpt-tf590/bin/python`。

| 组件 | 本轮锁定值或处理 |
|---|---|
| Python | 3.11.16，wzc 自有解释器 |
| Transformers | 5.6.0 → **5.9.0** |
| Torch | 保持 **2.8.0+cu128** |
| tokenizers / accelerate | 保持 0.22.2 / 1.11.0 |
| LLaMA-Factory | 0.9.5 → 本地 `0.9.5+scinetics.tf590` 兼容分支 |
| LF 来源提交 | `7af909522a951e3ad9f022ea6f88b6755257eaa5` |
| LF 本地提交 | `0ca1d11ef3cee5d6ba62ac6990e916fb9b273bc8` |
| FA3 optional sink | 5.9.0 上游已修复；使用新兼容检查，不再运行旧 5.6 文本替换补丁 |

新环境从既有稳定环境复制包后升级，来源环境未修改。包版本变化仅为 Transformers 和本地 LF。LF 的旧依赖声明与运行检查限制 `<=5.6.0`，本地分支改为严格 `==5.9.0` 并使用本地版本后缀；没有关闭全局版本检查。这只是本地兼容候选，不代表上游 LF 宣布支持 5.9.0。

LF 副本位于新环境的 `src/LLaMA-Factory`，editable import 已改到 wzc 路径。FA3/DeepSpeed 编译扩展暂继续只读引用已绑定的共享 overlay；不能因此声称所有依赖都已迁入 wzc。

### 已验证与未验证

已完成：141 个安装包的依赖一致性检查；真实 Qwen3.5 和 LF PT 入口导入；上述三处边界参数源码检查；FA3 optional sink 的空值与 dtype 两个 CPU 用例；264472 tokenizer/PAD/EOS 检查；随机微型 GPT-2 经 LF CustomTrainer 完成两步 CPU 更新，仅验证 Trainer 接口兼容；FA3/DeepSpeed 编译扩展导入；候选配置 schema 与输入 hash 核验。

未完成：真实 Qwen3.5 GPU 前反向、FA3/GDN kernel 数值、八卡梯度累积、checkpoint 完整恢复、吞吐对比和模型质量评测。CPU 两步接口测试没有使用 D1 训练语料或 2B 模型权重，不能写成“2B CPT 已启动”或“GPU 准入完成”。

旧 `/nas/nas8/users/wzc/envs/llamafactory` 的 Python 链接指向不存在的 `/data/env/py/bin/python`，不能凭目录内包版本较新就把它当可运行环境。本轮未把推理、数据处理等其他用途环境统一升级。

### 产物与配置接入

- [安装与状态回执](/nas/nas8/users/wzc/envs/scinetics-cpt-tf590/upgrade/installation.json)、[CPU 验证](/nas/nas8/users/wzc/envs/scinetics-cpt-tf590/upgrade/validation.json)、[完整包版本与差异](/nas/nas8/users/wzc/envs/scinetics-cpt-tf590/upgrade/final-packages.json)。
- [候选 runtime](/nas/nas8/users/wzc/envs/scinetics-cpt-tf590/upgrade/candidate-runtime.yaml)与[候选 recipe](/nas/nas8/users/wzc/envs/scinetics-cpt-tf590/upgrade/candidate-recipe.yaml)：绑定新 Python、本地 LF commit、新兼容检查和独立输出路径。它们是后续验证的起点，不代表已获 GPU 准入。
- [配置与输入核验日志](/nas/nas8/users/wzc/envs/scinetics-cpt-tf590/upgrade/config-validation.log)、[编译扩展导入日志](/nas/nas8/users/wzc/envs/scinetics-cpt-tf590/upgrade/native-import.log)。以日志结尾的实际结果为准。
- [原 2B D1 CPT v8 plan，路径保留旧名](/nas/nas8/users/wzc/code/AI4AI/experiments/plans/20261017T170512Z_qwen-2b-d2-curriculum-v8.md)保留历史协议，追加本结论入口。冻结的旧配置没有被静默改写，旧命令仍会选择旧 Python。

新运行须绑定新的实际 Python、LF import 路径/commit、runtime 与 recipe、scinetics commit、CUDA 扩展、数据与 tokenizer，然后在本次指定 GPU 上做有界验证。环境变化若影响恢复契约，需登记新的运行/协议与恢复方式，不能把跨版本续训称为已验证的无损恢复。

## TR-004：词表预热与仅新增行训练

### 观测与证据

[v21 配对 NTP 评测](/nas/nas8/users/wzc/code/AI4AI/experiments/plans/20261019T023500Z_qwen-2b-v14-paired-ntp-v21.md)在相同 D1 第 3500 步、11 组各 256 张固定验证文档上比较了 A（先用约 2B tokens 预热共享 embedding/lm_head，再联合训练）与 B（直接联合训练）。A 的小分子 CE 低 6.92%，蛋白 A/B 低 2.76%/2.74%，跨模态 1D 低 2.30%；FineWebEdu、生物和化学文本 CE 分别高 0.32%/0.28%/0.29%。A 比 B 多消费约 2B tokens，且预热时更新的是**整张共享矩阵**。所以现有数据支持“预热有选择性的领域收益”，不能证明收益来自仅新增行、分阶段本身优于等预算训练，或旧行变化导致文本 CE 的小幅代价。

### 历史候选与适用边界

以下是旧双路线方案中使用扩表权重的词表预热候选。当时建议冻结非新增 embedding 权重，只调整物理新增的科学内容行。该提案要求保持输入 embedding 与 lm_head 的共享绑定，冻结原 Qwen 248,320 行、PAD 行及 7 个 reserved 占位行；在物理新增行中排除 PAD。旧 biological map 有 243 个领域 ID 落在原词表范围，它们也属于旧权重，不能仅按“领域 token”标签决定可训练行。边界要逐元素证明冻结行未改变，并核对 Adam 动量、weight decay、保存恢复及绑定关系；只清零旧行梯度不足以保证冻结。即使旧行不变，新行仍参与同一 softmax，普通文本 CE 不一定恢复。

旧提案的最小可比实验从同一初始化出发，使用相同 2B 预热文档、顺序、步数和优化设置，仅改变预热期可训练行：**全矩阵**对**仅新增内容行**，随后配对报告各领域 CE。该实验尚未实施，旧 4B 两阶段基线也未采用该候选。

## TR-005：v22 的 loss spike 观察

### 观测与边界

[v20 异常回放](/nas/nas8/users/wzc/code/AI4AI/experiments/plans/20261018T163107Z_d2-spike-investigation-pro5000-v20.md)和顺序对照回答不同的稳定性问题。

[v22 顺序对照](/nas/nas8/users/wzc/code/AI4AI/experiments/plans/20261019T041500Z_qwen-2b-node3-packmix-control-v22.md)在每 50 步保留相同 pack 集合、改变次序。前 500 步，顺序组与混排组的最大 loss 为 15.6568 / 4.3527，描述性 `loss>6` 为 28 / 0；按预设 MAD 规则分析第 101–500 步，主阈值下 spike 为 13 / 0。前 1050 步的 21 个完整窗口中，混排组平均 loss 均较低。但计划当时只有 27 个预热结束后可判定步，不能据此声称长期消除 spike。v22 后续到第 8000 步的 checkpoint 存在；正式长跑在第 8098 步因释放 node3 GPU 被主动停止，其退出状态不是数值失稳证据，且上述 plan 尚未给出全程 spike 判定。[停止回执](/nas/nas7/AI4AI/experiments/cpt_training/20261019T041500Z_node3-packmix-v22/STOP_FOR_V0_EVAL_20261020.json)。

窗口内确定性混排是当前值得继续验证的顺序干预；正式比较需固定 pack 集合、起点、训练预算和评测集，报告预设 spike 频率、超额负担及固定领域 CE。训练曲线变平本身不构成模型能力结论。梯度范数与裁剪另见 TR-006。

## TR-006：梯度范数与裁剪比例诊断

### 观测与口径

[v23 诊断](/nas/nas7/AI4AI/experiments/cpt_diagnostics/20261019T160000Z_node7_clip_v23/REPORT.md)中的 `grad_norm` 是优化器步裁剪前的全局 L2 范数，裁剪率指有限范数中 `norm>1` 的更新占比。对 v22 逐步日志重算：前 **3000** 步为 **2024/3000（67.47%）**；前 **5750** 步为 **2758/5750（47.97%）**。47.97% 不能标作前 3000 步的比例，也不是一个阶段内的“平均裁剪强度”。后期第 5501–5750 步只有 6/250（2.4%）触发，说明累计率受早期高频影响。

| 运行与窗口 | `norm>1` 裁剪率 | 范数中位数 | p90 | p99 |
|---|---:|---:|---:|---:|
| v17 顺序组 1–3000 | 86.67% | 5.137 | 41.219 | 143.511 |
| v22 混排组 1–3000 | 67.47% | 1.587 | 5.866 | 31.200 |

v17 前 3000 步有 1604 次更新由单一来源占至少 80%，v22 为 0；预裁切范数 `>50` 为 232 / 2 次。这支持同质 RNA/DNA 长块与极端范数长尾相关。但 v22 前 3000 步仍频繁触发裁剪，早期普遍 `norm>1` 尚未完成来源和参数组归因。**目前没有可以套用到所有模型、阈值和训练阶段的“正常梯度范数”或“正常裁剪率”**；裁剪率高也不能单独证明数据错误或模型退化。

### 决定与待验证项

保持 `max_grad_norm=1.0` 为当前对照基线。逐阶段记录范数 p50/p90/p99、裁剪触发率、实际缩放强度、更新级来源份额，并与 DNA、独立 RNA、普通文本、蛋白和小分子的固定验证 CE/预测分布一起判断。提高阈值的局部训练 loss 收益在既有对照中没有转化为双域固定 CE 收益，不能仅凭裁剪率部署阈值变更。

[D1 数据底座](../../../data_lake/README.md#采样与数据回流)中的跨领域回流是**独立采样假设**：回流会改变领域曝光，需与仅混排方案在同预算下比较。现有梯度范数诊断不能直接证明回流必要或有效。

## TR-007：FP8 完整训练步优化组合

### 采用决定与适用范围

2026-10-25 的[v23 性能优化报告](../../../archive/experiments/records/20261025-fp8-performance.md)冻结了 **Qwen3.5 2B / H100 文本 Full CPT 的历史工程组合**。当前两阶段设计尚未绑定运行配置；下述配置仅是可迁移的历史性能证据，**尚未在 D1-SFT 的样本、loss mask、packing 和恢复契约下验收**，不视为当前 SFT 训练配置。v23 正式训练已结束，最终保留 checkpoint-8000，见 [v23 闭环](../../../archive/experiments/records/20261023-v23-cpt.md)。

本轮参照为同一 node16 的原始 v23 FP8 配置：8×H100、seq 2048、每卡 microbatch 8、GA16、ZeRO-1，每更新 2,097,152 名义 token。原始配置为 11.44–11.57 s/step；初版组合（切片读取 + 零值 amax 补丁）短测为 7.13 s/step，100 步中 step 6–100 平均为 7.20 s/step，耗时减少约 37%–38%、吞吐提高约 59%–61%；不能将这两个百分数混用，也不能把原始 v23 FP8 作为 v22 BF16。8/8 rank 已完成这 100 步，loss/梯度均有限；逐项数据和误差边界以优化报告为准。

### 当前组合：简化 DataLoader

按用户 2026-10-25 的后续决定，关闭 token 切片读取，使用原来的整文复制，仅调节缓存与预取。初版的 100 步验收仍归原配置；简化版八卡 20 步已完成；当前采用 TE 原生 amax 同步，关闭零值省略补丁。对应 step 6–20 为 7.2875 s/step，开启补丁为 7.1780 s，单次平均收益 1.50%。按维护成本取舍，补丁保持可选。完整取舍在优化报告末尾登记。

| 部分 | 采用方案 | 保留的语义及适用限制 |
|---|---|---|
| 读取器 | 每 worker 分区缓存 64；原来的整文复制，关闭切片路径 | 保留原 SHA、overlay、EOS 检查、pack 顺序、labels/mask 与数据游标；缓存复用已打开分区 |
| DataLoader | 2 worker；每 worker 预取因子 8 | 预取不增加训练数据量，不改变 microbatch、GA 或采样；并发与缓存仍需按节点 CPU/RAM 复核 |
| 输出头和 CE | Liger 0.8.5 fused linear CE，chunk_memory=64 | causal pad-then-shift、ignore_index=-100、有效 token mean、共享 embedding/head；dW 用 FP32 累加，存在舍入差异；eval/无 labels 继续输出原 logits |
| 重计算 | 每个 decoder layer 只 checkpoint MLP | 去掉 GDN/attention 重复前向，保留每层一个 TE 非重入上下文；本配置峰值 allocated 约 42.2 GiB/卡 |
| FP8 同步 | TE 2.8.0 原生 amax MAX；`skip_zero_recompute_amax=false` | 所有正常与重计算归约、scale/history 更新沿用原生实现；省略补丁只作可选实验 |
| 通信 | 沿用 ZeRO-1，overlap_comm=false | true 的对照无可辨收益，未作为本版收益来源 |

可复用字段如下，分别写入本次冻结的 recipe、runtime 和 DeepSpeed 配置；这是配置片段，不能直接作为完整启动文件。其他数据/模型路径、SHA、环境、输出和训练预算仍须完整声明。

```yaml
# LF recipe
per_device_train_batch_size: 8
gradient_accumulation_steps: 16
cutoff_len: 2048
dataloader_num_workers: 2
dataloader_prefetch_factor: 8
disable_gradient_checkpointing: true  # 重计算由 TE 适配器管理

# runtime：统一 train.py 与显式 fp8_curriculum_runner 均支持；需声明 FP8 策略
curriculum:
  reader:
    max_open_partitions: 64
    read_document_slices: false
fp8:
  backend: transformer_engine
  version: 2.8.0
  scope: large
  scaling: delayed
  checkpoint: te_nonreentrant
fp8_performance:
  head: liger
  head_chunk_memory: 64
  checkpoint_scope: mlp
  skip_zero_recompute_amax: false
```

保留 Torch 2.8.0+cu128、Transformers 5.9.0、TE 2.8.0、固定 LF/FA3 依赖和源码身份；Liger 独立目录固定为 0.8.5，不能更新共享生产环境后沿用旧证据。实际完整配置与源码快照在 [组合验证目录](/nas/nas8/users/wzc/experiments/fp8-performance-node16-20261025/simple-reader-native-amax-a/)；代码提交身份由优化报告登记。

### 数值与正式使用边界

- 保留原 FP8 delayed scaling 的 recipe，包括 16 项 amax history；不关闭正常 reduce_amax，不将“全程 BF16 权重/优化器基础状态”误写成“所有运算 FP8”。Liger 输出头仍是 BF16 GEMM，loss 用 FP32，头部 dW 以 FP32 累加。
- 本轮只接受 text CPT、共享词表、全位置 loss；不支持多模态训练、部分 logits、外部 token 归一化分母或外部 shift_labels。SFT、LoRA、仅新增 embedding 行、其他词表/长度/卡数/模型规模必须重新验证，不能直接继承约 38% 的速度结论。
- reader 内容可宣称逐位一致；fused CE 与 checkpoint 组合只通过已列出的数值容差和有界训练检查，不能称作整条训练轨迹位级无损。原基线重复本身也有非确定性，仍须保留候选差异。
- 不采用 cut-cross-entropy 本轮候选：完整形状慢且 dHidden 超出预设门槛。不采用关闭全部 checkpoint：它改变 FP8 amax history 推进。RMSNorm 编译、CUDA Graph、新 GDN kernel 本版未纳入。
- 改动后的 runtime/源码会改变恢复合同，不能直接将旧 v23 checkpoint 当作新配置的完整 optimizer 恢复。1205 正式运行前仍需在其冻结数据与起点上完成组合的保存→恢复→再更新验证，并固定科学/通用评测与质量判据；本轮吞吐结果不证明科学能力非劣。

## TR-008：0.8B 支持与本地主线交付

2026-10-25，v23 优化代码和 Qwen3.5-0.8B 支持已合入本地 `scinetics/main`（`294215578a7e265ea5ef2e977a568fa8fcd33fdd`），按用户后续指令不创建 PR、不推送远端。统一 `train.py` 通过 runtime 显式选择 TE FP8；BF16 保持原路径。采用 TR-007 的简化 reader、Liger64、MLP checkpoint 和原生 amax 同步。

0.8B 在 node7 前四卡完成 BF16/FP8 各10步、66区域覆盖、step2→10完整恢复和473张量原生导出严格CUDA复读。两臂终点loss为2.926318/2.932088，差+0.197%；短测不代表长期科学质量或与2B相同的提速。96项CPU测试中94通过、2环境跳过，221个历史文件身份核验通过。详见[工程验收](../../../archive/experiments/records/20261025-qwen35-08b.md)。

代码中提供 `qwen35_0_8b_bf16_smoke.yaml` 与 `qwen35_0_8b_fp8_smoke.yaml` 配方及对应 runtime。它们使用74,224个原生文本token，供入口复现；正式 0.8B 运行须另行冻结数据 manifest 和训练预算。2B 扩表 token ID 的转换遵循本页开头的表示绑定要求。保存恢复与长期质量检查按 TR-007 另行验收。

## 后续如何维护

新增跨实验结论从 `TR-009` 起沿用稳定编号。每条保留：观测、解释、决定、适用范围、证据、未完成检查。结论被推翻时标注被哪条替代，保留历史证据。

一次性进度和参数搜索放在 experiment plan；具体环境清单放在 [environment](../../../development/environment.md)；本版本数据策略放在 [CPT 配方](../../../archive/models/v1/cpt-preprocessing.md)。本页只汇总会改变未来训练决策的结论，新 plan 必须引用适用编号并记录实际采用状态。

## 当前模型词表合同

1121 SFT 文本/氨基酸输入使用 Qwen3.5 v260376，尾部追加8个保留行后模型词表260384，原ID 0–260375不变。官方基础248320与此科学扩表不是同一编码；已发布r14不因尾部pad而重编码。3D由ADT/SaProt在线特征进入，不将这句话解释为把整套语言tokenizer改回原版。27B继承何份编码和权重须绑定其运行合同，计划继承不等于已验收。

依据：[1121数据/模型接口合同](../../../scratch/desk/20261121-sft-version-contract.md)与[11月19日词表决定](../../../development/internal/decisions.md)。这是纠正统一原版表述，保留原运行身份与策略，不启动训练。
