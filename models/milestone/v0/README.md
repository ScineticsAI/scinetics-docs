# v0：既有五模态 2B / 9B 模型

v0 包含已有的 2B、9B 五模态 CPT/SFT 权重，覆盖 DNA、RNA、分子、蛋白/相互作用和文本。先在下表确认具体 checkpoint，再按相同模型 ID 查看[评测结果](results.md)。

机器可读身份、配置/tokenizer/源码 SHA-256 与路径核验见 [registry.json](registry.json)。

## 权重总表

|登记 ID|模型阶段|加载权重路径|训练 checkpoint|状态|
|---|---|---|---|---|
|`scinetics-v0-2b-cpt-step18000`|2B CPT|[NAS7 checkpoint](/nas/nas7/AI4AI/models/v0/checkpoints/scinetics-v0-2b-cpt-step18000)|[checkpoint-18000](/nas/nas7/AI4AI/models/v0/checkpoints/scinetics-v0-2b-cpt-step18000)|中途 CPT，非完整一轮；step 18000|
|`scinetics-v0-2b-sft-step5274`|2B SFT|[NAS7 checkpoint](/nas/nas7/AI4AI/models/v0/checkpoints/scinetics-v0-2b-sft-step5274)|[checkpoint-5274](/nas/nas7/AI4AI/models/v0/checkpoints/scinetics-v0-2b-sft-step5274)|有历史完成回执；step 5274|
|`scinetics-v0-9b-cpt-step21985`|9B CPT|[NAS7 checkpoint](/nas/nas7/AI4AI/models/v0/checkpoints/scinetics-v0-9b-cpt-step21985)|[checkpoint-21985](/nas/nas7/AI4AI/models/v0/checkpoints/scinetics-v0-9b-cpt-step21985)|有历史完成回执；step 21985|
|`scinetics-v0-9b-sft-step11688`|9B SFT|[NAS7 checkpoint](/nas/nas7/AI4AI/models/v0/checkpoints/scinetics-v0-9b-sft-step11688)|[checkpoint-11688](/nas/nas7/AI4AI/models/v0/checkpoints/scinetics-v0-9b-sft-step11688)|有历史完成回执；step 11688|

2B SFT 本次登记为已有 balanced-dnarna 最终产物 step5274；9B SFT 登记为已有历史评测基线 step11688。两者是按既有证据选定的登记对象；后续用户提供指标时必须同时绑定这一级具体身份，不能把某个更早 SFT 子版本的成绩直接挂到这两个权重。

2026-10-22 核对：上表是各自五模态 CPT / 已选 SFT 主线的最新已保存 checkpoint，不是两个项目全部实验的时间最新产物。项目还含 2B packed SFT step84858，以及 9B 分子 3D、QM9、DPO 等独立分支；步数不可跨分支比较或覆盖上表身份。四份主线 checkpoint 已迁至 NAS7，NAS8 旧路径和重复导出已删除；同一主线的早期 checkpoint 已清理。迁移校验和清理范围见 [存储回执](storage-migration-20261022.json)。

### 2026-10-22 NAS8 容量清理

此前所说的 9B 项目 3.1T 是整个项目的占用，包含多条实验分支和 `control` 工作产物，并非一份可整体删除的权重。完成主线迁移后，继续删除了 5 份 smoke/QA/早期恢复 checkpoint（每份约 138G）、12 条专项实验中的 49 份早期 checkpoint（合计约 876GiB），以及经核对的重复导出与旧 epoch 权重。最终 9B 项目约 997G；NAS8 可用空间从清理前约 145MB 增至约 2.3TiB。

清理明细：[早期 checkpoint 回执](older-checkpoint-cleanup-20261022.json)、[重复导出回执](duplicate-export-cleanup-20261022.json)。[专项产物现存索引](specialized-artifact-inventory-20261022.json)记录各分支目前最高保存步数及根目录最终模型；它是文件库存，不代表这些分支已通过统一模型验收。分子 3D 10 epoch 运行的根目录模型对应 step10180，内容不同于旧 step9162 checkpoint，因此保留了较新的根目录模型。原训练路径不再保留此次迁移创建的软链接。

## CPT 训练状态

以下补充 2026-10-16 Init/CPT 联合核验的 Trainer 状态；加载路径、checkpoint 和完成回执统一见上表及下方代码证据，不重复登记。旧登记 ID 与当前 v0 ID 对照如下。

| 当前 v0 ID | 旧登记 ID | 初始化父权重 | step / 计划总步数 | epoch | 状态 |
|---|---|---|---|---|---|
| `scinetics-v0-9b-cpt-step21985` | `qwen35-9b-cpt-21985` | `qwen35-9b-init-v1` | 21985 / 21985 | 1.0 | 历史验收 `accepted=true`，完成一个 corpus epoch |
| `scinetics-v0-2b-cpt-step18000` | `qwen35-2b-cpt-18000` | `qwen35-2b-init-v1` | 18000 / 21985 | 0.8187493603520622 | 中途 checkpoint，未完成一轮 |

2B 的 [NC 实验配置](/nas/nas8/users/wzc/code/AI4AI/configs/experiments/nc-d0-cpt18000-v1.json)绑定 checkpoint-18000。9B 历史启动说明记录 2B 停止前最后日志为 step18255；已保存的 step18000 不包含这些未保存更新。父 experiments 目录没有根级最终模型，加载时不能省略 checkpoint-18000。

初始化来源见 [init](../../init.md)，冻结联合记录见 [JSON](../../init/registry.json)。恢复训练的使用边界见 [training](training.md#权重加载与训练恢复)。

## 各模型代码与完成证据

历史代码从原只读目录定位；新的开发仍在 wzc/scinetics。当前开发分支 HEAD 不能充当这些旧权重的训练提交。

### 2B CPT / step18000

- 原训练控制目录：[/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/control/cpt2b-fa3-v1](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/control/cpt2b-fa3-v1)。
- 历史入口文件：[train_cluster_v2.py](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/control/cpt2b-fa3-v1/train_cluster_v2.py)。
- 入口 SHA-256：`5b3a9ef43fdb53af243d0297976f40482d4f9be8cc41416469055a33211b4c27`。
- 冻结代码副本：[/nas/nas8/users/wzc/code/scinetics/baselines/cpt/qwen35-2b/cpt2b-fa3-v1/train_cluster_v2.py](/nas/nas8/users/wzc/code/scinetics/baselines/cpt/qwen35-2b/cpt2b-fa3-v1/train_cluster_v2.py)；与来源归档 manifest 的哈希一致：`true`。这是归档身份，不是已核实的训练时 Git 提交。
- 状态依据为 checkpoint 中的 trainer_state.json；不登记为完成一轮。

### 2B SFT / step5274

- 原训练控制目录：[/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/control/sft-balanced-dnarna-v1](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/control/sft-balanced-dnarna-v1)。
- 历史入口文件：[train-full.py](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/control/sft-balanced-dnarna-v1/train-full.py)。
- 入口 SHA-256：`49ad5c357f2ded63cb445e51d9c2585b6b38458bc24d087a912b1b5c35a70051`。
- 冻结代码副本：[/nas/nas8/users/wzc/code/scinetics/baselines/sft/qwen35-2b/sft-balanced-dnarna-v1/train-full.py](/nas/nas8/users/wzc/code/scinetics/baselines/sft/qwen35-2b/sft-balanced-dnarna-v1/train-full.py)；与来源归档 manifest 的哈希一致：`true`。这是归档身份，不是已核实的训练时 Git 提交。
- 完成回执：[completion-acceptance.json](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/control/eval-qwen35-2b-balanced-sft-v1/completion-acceptance.json)。

### 9B CPT / step21985

- 原训练控制目录：[/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/cpt9b-fa3-v1](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/cpt9b-fa3-v1)。
- 历史入口文件：[train_cluster_v3.py](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/cpt9b-fa3-v1/train_cluster_v3.py)。
- 入口 SHA-256：`0bd37cc751143bc93bfef6e20b19b72d430980f5001f6f179b9a22129507c154`。
- 冻结代码副本：[/nas/nas8/users/wzc/code/scinetics/baselines/cpt/qwen35-9b/cpt9b-fa3-v1/train_cluster_v3.py](/nas/nas8/users/wzc/code/scinetics/baselines/cpt/qwen35-9b/cpt9b-fa3-v1/train_cluster_v3.py)；与来源归档 manifest 的哈希一致：`true`。这是归档身份，不是已核实的训练时 Git 提交。
- 完成回执：[cpt-completion-acceptance.json](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/sft-five-modality-v1/cpt-completion-acceptance.json)。

### 9B SFT / step11688

- 原训练控制目录：[/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/sft-gue-beacon-continuation-v2](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/sft-gue-beacon-continuation-v2)。
- 历史入口文件：[train.py](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/sft-gue-beacon-continuation-v2/code/train.py)。
- 入口 SHA-256：`9ef71214afaf389c2ba4dc5056512ee1450ec75cd0fc151826961e416fcfe888`。
- 训练前冻结记录：[prelaunch-acceptance.json](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/sft-gue-beacon-continuation-v2/prelaunch-acceptance.json)；入口与冻结哈希一致：`true`。其余冻结代码逐文件核对记录见 registry.json。
- 完成回执：[acceptance.json](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/sft-gue-beacon-continuation-v2/completion-v1/acceptance.json)。

## 共享依赖与代码版本边界

- LLaMA-Factory：[/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/LLaMA-Factory](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/LLaMA-Factory)；本次读取 `.git/HEAD` 为 `7af909522a951e3ad9f022ea6f88b6755257eaa5`。这是当前检出的提交，历史运行时提交与工作区补丁未完整绑定，不能宣称仅 checkout 此提交即可复现。
- Python 环境：`/nas/nas8/users/yjx/envs/biomatrix-qwen35-lf095-v1`；由历史启动脚本引用，本次未重新安装或导出环境。
- FA3/其他 kernel 的历史构建目录：[kernel-build-v3](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/kernel-build-v3)、[kernel-build-v4](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/kernel-build-v4)；[依赖路径 manifest](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/fa3-entry-v1/manifest.json)与[构建验收](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/kernel-build-v4/final-acceptance.json)。
- scinetics 来源归档：`d2a3415e7c0593e431b21bbae3b598af14abbf2c`，见[来源清单](/nas/nas8/users/wzc/code/scinetics/provenance/original-sources.json)。它记录原源码保存身份，不是 v0 模型训练时使用的新 scinetics 实现提交。
- 尚未取得的训练时 Git commit 保持 null，以实际入口文件、冻结哈希、配置和回执保存可追踪证据；不使用当前仓库版本代填。

## SFT 历史链路与相邻权重

- 2B balanced SFT 的直接起点是历史 [sft-packed-fa3-v1](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/experiments/sft-packed-fa3-v1)，由[训练说明](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-2B-v1/control/sft-balanced-dnarna-v1/README.md)记录。不要画成 CPT18000 直接进行一次 SFT 就得到 step5274。
- 9B step11688 的原始父权重是 `/nas/nas3/jiaxianyan/RSI-BioMatrix-Qwen35-9B-sft-storage-v5/experiments/sft-token-budget-v5/checkpoint-87951`；之后有 continuation step500 恢复节点。具体链路以 [run-plan.json](/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/sft-gue-beacon-continuation-v2/run-plan.json)为准。
- `sft-five-modality-v1` 只是历史首阶段实验目录，本次未发现其根级最终模型文件，不能用它替代上表的 9B SFT 加载路径。父权重与中间产物作为来源保留，不自动获得最终模型成绩。

## 历史指标登记：等待用户提供

|模型|科学 benchmark|通用 / Agent benchmark|状态|
|---|---|---|---|
|`scinetics-v0-2b-cpt-step18000`|待提供|待提供|未填写数值；不是 0 分|
|`scinetics-v0-2b-sft-step5274`|待提供|待提供|未填写数值；不是 0 分|
|`scinetics-v0-9b-cpt-step21985`|待提供|待提供|未填写数值；不是 0 分|
|`scinetics-v0-9b-sft-step11688`|待提供|待提供|未填写数值；不是 0 分|

以下占位对应待用户补充的历史成绩；新授权重评的实际结果统一见 [results.md](results.md)，不以此表的“待提供”覆盖新结果。

后续每项指标绑定：具体 model_id / checkpoint、benchmark 与数据版本、评测协议/评分代码、样本分母、指标名称和结果来源。现有训练 loss 或内部 validation loss 不作为用户待提供的 benchmark 成绩。

9B 历史结果路径沿用 [step11688 证据索引](README.md#step11688-历史资料)；2B 历史测评目录位于 `control/eval-qwen35-2b-balanced-sft-v1` 等路径。这里只导航，不从不同轮次汇总分数或替用户确认发布成绩。

## 本次核验范围

读取配置、tokenizer、Trainer 状态、历史脚本及回执；检查权重文件存在性与字节数，并记录小文件哈希。未加载模型、重新哈希 tensor、运行推理或搬迁权重。文件存在性不替代完整数值验收或可恢复训练验证。

## 配方与预处理

| 文档 | 内容 |
|---|---|
| [CPT 预处理](cpt-preprocessing.md) | 来源路由、质量过滤、去重、预算、发布及[正文模板与样例](cpt-preprocessing.md#正文模板与样例) |
| [SFT 预处理](sft-preprocessing.md) | 对话模板、监督编码、采样及回放 |
| [训练协议](training.md) | 训练恢复与 step11688 受控迭代流程 |

以上材料保留原核验日期；具体权重的使用范围以配置、catalog 和回执为准。来源与统计见 [data](../../../archive/data/training-history/README.md)。

## 评测结果与阶段说明

[results.md](results.md)是本代际 2B step5274、9B step11688 的 SGLang 重评正本，保留授权、模型绑定、协议、结果、覆盖和运行证据；不与待用户提供的历史成绩混写。本页不复制实时运行状态。

- [架构与 tokenizer](architecture.md)：当前核验对象为 9B SFT step11688，配置不外推到所有 v0 权重。
- [初始化来源](../../init.md)：独立于已训练权重的初始化身份与评测。

## step11688 历史资料

目标模型 `Qwen3.5-9B_step11688`，测评 revision 为 `gue-beacon-continuation-v2-step11688`。权重与验收沿用本页登记；以下索引只对应 H100 9B 历史基线，不替代新实验的 input_model、提交或回执。当前开发入口见 [项目地图](../../../development/projects.md)，环境见 [环境说明](../../../development/environment.md)。来源用户的训练目录只作为证据引用。

### 资料路径

| 资料 | 完整路径 |
|---|---|
| 历史续训配置（证据） | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/sft-gue-beacon-continuation-v2/run-plan.json` |
| loss 日志 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/sft-gue-beacon-continuation-v2/full-loss.jsonl` |
| 性能日志 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/sft-gue-beacon-continuation-v2/full-metrics.jsonl` |
| packing 日志 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/sft-gue-beacon-continuation-v2/packing-metrics.jsonl` |
| 混合训练数据清单 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/gue-beacon-continuation-data-v1/dataset-manifest.json` |
| 回放来源索引 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/gue-beacon-continuation-data-v1/source-catalog.json` |
| 新数据来源清单 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/gue-beacon-continuation-data-v1/new-data-manifest.json` |
| 混合顺序 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/gue-beacon-continuation-data-v1/mixture-order.npy` |
| 回放行号 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/gue-beacon-continuation-data-v1/replay-source-rows.npy` |
| 已编码新数据 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/gue-beacon-continuation-encode-v1/shards/` |
| 编码后实际行索引 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/gue-beacon-continuation-encode-v1/mixed-physical-rows.npy` |
| 测评准备与模型绑定 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/preparation.json` |
| 测评运行配置 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/run/14family-infer-v1/run-config.json` |
| 分子、蛋白输入 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/source/evaluation/data/` |
| 综合任务结果 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/run/14family-infer-v1/evaluation/results/` |
| GUE/BEACON 输入清单 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/standard/cases-prepared.json` |
| GUE/BEACON 结果 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/standard/results/` |
| PDBBind 363 专项 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/pdbbind-timesplit363-v1/` |
| 蛋白专项 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/protein-overnight-v1/` |
| 蛋白序列优先后续评分 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/protein-seqfirst-scoring-v1/` |
| PDB forward 后续评分 | `/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/pdb-forward-scoring-v2/` |

源数据与冻结 benchmark 的实际位置以清单为准。
复用其他目录的数据或代码，不代表可以改用其他模型的结果。
核验时读取 manifest、config、summary 和逐条预测。
不要只读取汇总表。

### 2026-10-10 历史核验

以下内容来自用户提供的原规范。本次仅整理，未重新执行这些检查。

- node3 只读核验记录称：目标 checkpoint 与完成验收存在。
- 测评 preparation 绑定 step11688。
- 已进行文件元数据与读取权限核验。
- 未加载模型，未重新哈希权重 tensor。
- 原记录称：复查 36,827 个文件和 4,844 个目录，无剩余权限差异。
- nobody 账号打开两份权重及五个关键配置/清单均通过。

原记录中的相对证据路径：

| 记录 | 原引用 |
|---|---|
| 权限调整回执 | `path-checks/9b-permission-applied.json` |
| 权限复查 | `path-checks/9b-permission-verified.json` |
| 匿名读取核验 | `path-checks/9b-anonymous-read.json` |

原粘贴内容未指定这些相对路径的根目录。
在找到真实记录前，不补造绝对路径。
路径存在不能证明 tensor 完整。
沿用已有权重验收，不要求协作者反复读取或哈希权重 tensor。

### 权限边界

历史规则要求共享资料文件可读，目录可读取与进入。
发布新共享产物前同样核验读取权限。
不增加来源目录写权限。
不改变来源属主或文件内容。
本规则不授权修改个人 `docs` 的私有权限。
