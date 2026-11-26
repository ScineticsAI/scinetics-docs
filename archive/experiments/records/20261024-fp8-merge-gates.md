# FP8 训练代码四卡合入验证

## 当前状态

2026-10-25 06:27 UTC：node7 GPU 0–3 的长程验证已按计划截止，实际运行 11.692 小时，到 step 4706；4,706 条逐步 loss/grad norm 记录均为有限值，90 个 FP8 区域保持覆盖。保存→四卡恢复、原生权重严格加载和 CUDA 前向均通过。已整理独立审阅提交 `ac4afba`（39 个变更文件，训练源码与原验证分支一致）；node16 正式八卡 step 8000 的只读恢复契约、8 份状态分片及原生导出严格加载均通过。**仍未完成八卡实际恢复更新和 v22 对齐科学评测，不宜合入为默认生产路径。**

这次验证针对 v23 FP8 训练代码能否安全地以显式开关合入主分支。四卡测试可验证 FP8 覆盖、有限值、保存与恢复路径、原生权重导出、长时间运行；它不能替代 node16 正式八卡配置的同配置恢复验收，也不能单凭稳定性证明与 v22 的科学质量相当。

## 问题与通过标准

- 训练入口允许显式四卡资源契约，同时保留现有八卡生产契约；错误 world size 或 token 数必须在启动前拒绝。
- node7 的 0–3 号 H100 完成 2 步保存、从该检查点恢复到 4 步，再持续运行至硬截止或数据训练自然结束。每阶段核对模型、优化器、4 个 rank 的 RNG、trainer/curriculum/FP8 状态，观察 loss/grad norm 有限、90 个 FP8 区域实际执行、无内存溢出。
- TE 检查点导出为原生 Qwen BF16 权重，名称和形状与 v22 warmup 原生参考完全一致；随后需要独立加载和固定样本评测，才能宣称导出可用。
- 合入前运行项目上下文检查、格式基线和单元测试；记录失败原因及环境。长时间运行结束后再判定是否满足合入条件，不以启动成功代替通过。

## 冻结协议与资源

- 代码：独立 worktree `/nas/nas8/users/wzc/code/scinetics/.worktrees/fp8-merge-gates-20261024`，基于 `af753d4`；node16 正在运行的代码目录保持不动。
- 数据：与 [v23 正式实验](20261023-v23-cpt.md)相同的 D1 manifest；四卡重新生成 pack 顺序。配置在 `/nas/nas8/users/wzc/experiments/fp8-merge-gates-20261024/config-micro6/`。
- 配置：4 rank，microbatch 6，梯度累积 16，序列 2048，名义每步 786,432 token；同一优化器、精度策略和源模型。与八卡 v23 的每步 token 数不同，因此 loss 不直接按 step 与 v22/v23 生产曲线比较。
- 输出：node7 本地 `/data0/wzc-fp8-merge-gates-20261024/attempt01/`，其 NAS 视图为 `/nas/nas3/wzc-fp8-merge-gates-20261024/attempt01/`。保留至少 200 GiB 空间；只使用 GPU 0–3；控制器与资源执行器均设置硬时限。
- 原始证据：`/nas/nas8/users/wzc/experiments/fp8-merge-gates-20261024/` 下的 task/probe/plan/controller 状态和 node7 `~/.local/state/cluster-resource-executor/runs/` 下的状态与日志。

## Attempt 01：2026-10-24 晚间

17:13 UTC，项目格式基线 221 文件通过、上下文检查通过，新增资源契约和 TE 导出映射的 2 个单元测试通过。兼容环境下全量 85 项单元测试通过，2 项跳过。node7 的 CPU 历史负载与当前空闲度一度不一致，首次资源计划拒绝放置；控制器在后续即时探测通过后启动。

首次作业 `fp8-merge-smoke2-20261024` 在训练进程启动前被资源执行器拒绝：`TOKENIZERS_PARALLELISM` 被其环境变量名称检查误判为密钥字段。移除该非必需变量后，新运行 ID `fp8-merge-smoke2-20261024-r2` 于约 17:13 UTC 通过准入并进入 RUNNING。首次失败回执保留。

17:15 UTC，以 node16 正式 v23 的 `checkpoint-3500` 做独立导出试验：TE 权重被映射为 618 个原生张量，名称及形状与 v22 warmup 原生参考完全匹配。导出的 5.2 GiB `model.safetensors` 用 `AutoModelForCausalLM.from_pretrained` 在 CPU 上成功加载，缺失键、额外键和形状不匹配键均为 0；这证明结构可加载，固定输入的数值结果尚未验证。导出回执位于 `/nas/nas8/users/wzc/experiments/fp8-merge-gates-20261024/export-v23-3500/EXPORT.json`。

17:17 UTC，短程运行完成 2 个优化步，loss 分别为 4.0797、4.9782，grad norm 分别为 38.60、61.80，均为有限值；首步记录了 90 个 FP8 区域覆盖。`checkpoint-2` 包含模型、DeepSpeed 分片、4 个 rank 的 RNG、trainer/curriculum/FP8 状态，数据游标为 768 个 pack。该检查点另行导出成 618 个原生张量，名称与形状再次核对通过。此处两步 loss 仅作冒烟，不用于科学质量判断。

17:20 UTC，`fp8-merge-resume4-20261024-r2` 已从 `checkpoint-2` 载入优化器状态，Trainer 明确报告从 global step 2 恢复，并跳过此前 32 个数据批次。步骤 3–4 的 loss 为 4.4141、4.4229，grad norm 为 58.10、52.73，均为有限值。`checkpoint-4` 的 DeepSpeed 分片、4 个 rank RNG、trainer/curriculum/FP8 回执闭合，数据游标为 1,536 pack，覆盖记录为 90 个区域。运行结束时 Trainer 的汇总 `train_loss=2.2092` 是恢复段计数方式的结果，不用它代表步骤 3–4 的真实均值。

代码已在独立分支 `codex/fp8-merge-gates-20261024` 提交为 `0d41cc6`。提交后的全量 85 项单元测试通过（2 项跳过），格式基线与上下文检查通过。单卡原生模型前向运行 ID 为 `fp8-merge-native-eval-20261024-r2`：固定输入得到 `[1, 5, 264472]` 形状的有限 logits，严格加载的缺失、额外和形状不匹配键均为 0；回执为 `/nas/nas8/users/wzc/experiments/fp8-merge-gates-20261024/export-v23-3500/FORWARD.json`。

17:22:38 UTC，长程运行 `fp8-merge-sustain-20261024-r2` 在 node7 GPU 0–3 启动，继续从 `checkpoint-4` 恢复。资源执行器监视进程、磁盘余量和硬时限，独立监控每 30 秒写入步骤、loss、grad norm 与名义 token 吞吐；05:10 UTC 的自动终结任务会从原始状态和日志写入机器门槛判定。长程稳定、最后检查点和合入决定均待实际完成后核对。

另以 node7 本次训练的 `checkpoint-4` 使用提交后的导出脚本生成原生权重，618 个张量名和形状通过参考校验；`AutoProcessor.from_pretrained` 在离线环境成功加载文本 tokenizer、图像与视频处理器。该检查验证元数据可加载，图像/视频的模型前向尚未测量。


## 终结核验（2026-10-25）

自动判定回执为 `/nas/nas8/users/wzc/experiments/fp8-merge-gates-20261024/FINAL.json`：8 项机器门槛全部通过，长程执行 11.692 小时、step 4706，最近完整检查点 step 4500。2026-10-25 05:56 UTC 独立复核确认该检查点含 4 份 DeepSpeed 优化器分片、1 份模型状态、4 份 RNG，trainer step 与 FP8 step 均为 4500，数据游标为 1,728,000 pack；截至 step 4706 的 4,706 条逐步 loss/grad norm 均有限。结束日志中的 SIGTERM 栈来自预定截止，资源执行器状态为 `USER_STOP`，不是训练过程异常；0–3 号卡已释放。

**决定：**允许把提交 `0d41cc6` 作为显式开关控制的 FP8 代码合入候选。step 4501–4706 的训练进展尚未写入检查点，因此恢复只保证到 step 4500；正式八卡恢复、固定评测集上与 v22 对齐的质量结果、图像/视频模型前向不在本次四卡验收范围内。截至 05:56 UTC，该分支相对 `main` 有 65 个变更文件、5,861 行新增及 37 行删除，包含实验编排和历史报告；直接合并整个分支前还需审阅并收敛提交范围。

## 后续合入障碍处理（2026-10-25）

从 `main` 的 `edcead0` 建立独立审阅分支 `codex/fp8-merge-minimal-20261025`，提交 `ac4afba`。该提交相对主线改动 39 个文件，保留 `0d41cc6` 的全部 `src/scinetics` 文件字节身份，带入相关单测与原生权重导出/严格加载/复读工具，排除了历史实验报告和一次性启动编排。85 项单测通过、2 项跳过；221 个历史基线文件身份、上下文检查及 `git diff --check` 均通过。该提交是待审阅候选，尚未合并。

node16 正式八卡 `checkpoint-8000` 在原训练 worktree 的冻结 recipe/runtime 下通过 `check_resume()`，返回 step 8000；同目录含 8 份 RNG 和 8 份约 2.87 GB 的 DeepSpeed optimizer 分片。此为只读恢复前置核验，尚无八卡实际加载优化器并继续更新的回执。当前 node16 正在继续正式训练，未中断作业测试恢复。

使用候选分支的导出工具在 node7 对该八卡检查点生成 618 个原生 BF16 张量，形状与 v22 warmup 参考一致。导出权重 SHA-256 为 `b391b6487c8376576f7bfb2b8b2d56ac846a25b4293f851347dc93fed148e8e0`，路径 `/nas/nas3/wzc-fp8-merge-gates-20261024/v23-step8000-native-export/`。node7 GPU 0 严格加载后，缺失/额外/形状不匹配键均为 0；固定文本输入的 logits 形状为 `[1,5,264472]` 且全部有限。验证回执在同目录旁 `v23-step8000-native-export-verify.json`。这是原生权重可加载证据，不代表多模态前向或科学质量。

仍待：在空闲的八卡资源上以同一正式配置完成 step 8000→后续步的实际恢复，及 v22/v23 在同一冻结评测集、相近有效 token 曝光下的质量对照。两项完成前不应将 FP8 设为默认生产路径。
