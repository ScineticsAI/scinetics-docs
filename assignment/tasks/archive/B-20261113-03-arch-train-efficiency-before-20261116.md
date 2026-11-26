---
id: B-20261113-03
title: Qwen3.5-4B midtraining 全流程效率优化：token 预计算 + H100 多节点训练
assignee: xux
reviewer: wzc
requester: wzc
status: assigned
source: ../../models/v1/training.md
created: 2026-11-13
due: 2026-11-17
access: 只读 docs 仓库与 experiments 结论；GPU 作业经 cluster-resource-executor，由 desk 分配节点
---

# Qwen3.5-4B midtraining 全流程效率优化：token 预计算 + H100 多节点训练

## 目标
- **场景**：midtraining 阶段（已确认：指 v1 的 stage-1 科学 CPT；生产目标规模 8 节点、每节点 8 卡，但不要求在 8 节点上测试）的**完整流程**，分两段：(A) 数据预处理 = 把多源原始数据按目标 tokenizer 预计算成可训练的 packed token 样本，在 CPU 节点上跑；(B) 模型训练 = Qwen3.5 系列多规模：4B 为主（v1 起点），9B 与 27B 作规模对照；H100 多节点（4B：2–4 节点；9B：3–4 节点；27B：需要 ZeRO-3/FSDP，节点数由实测显存决定，最多 4 节点，每节点 8 卡，n01–n04）。
- **指标**：
  - (A) 预处理吞吐：tokens/s/核 与 MB/s/核，随核数和节点数的扩展效率，峰值内存，按 tokenizer × 数据源分别报告；
  - (B) 训练吞吐（每个规模分别报告）：tokens/s/GPU，多节点扩展效率 = N 节点总吞吐 ÷（1 节点吞吐 × N）；
  - 端到端：从原始数据到训练样本再到训练的瓶颈在哪一段，预处理是否拖慢训练（训练 GPU 空等数据的时间占比）。
  - “无显著误差”：(A) 优化后的预处理与参考实现逐样本 token id 完全一致（不一致数 = 0），输出可复现（同输入两次 hash 一致）；(B) 固定诊断集 NLL 相对差 ≤0.5%，配对 loss 差落在 3 个种子的分散度内，loss 与 grad_norm 全程有限。单项优化的采用门槛：吞吐中位数至少 +5%。
- **完成标志**：(1) 评审人批准的数据集面板（见交付物）；(2) 在该面板上每个 tokenizer 的预处理吞吐表与优化后相对基线的提升，token id 0 不一致；(3) 4B 在 2、4 节点上、9B 和 27B 在各自可行的节点数上跑完固定步数的 `recipe.yaml`（每个规模一份，注明哪些优化在哪个规模成立），tokens/s/GPU 与 NLL 差有实测；(4) 提速报告：先测出当前基准（未加优化的 4B 配置，同数据同种子），最终给出优化方案相对该基准的提速（tokens/s/GPU、扩展效率、NLL 差），不预设提速百分比；(5) 一页端到端瓶颈结论。8 节点的数字只能作外推，并明确标为外推。
- 为什么做：v1 的 stage-1 科学 CPT 要在同样的算力下训练尽量多的 token；不同数据源（文献、序列、分子、数据库记录、指令）和不同 tokenizer 的预计算成本差别很大，已有 H100 优化结论只覆盖 2B / 0.8B 单节点训练，预处理速度、4B 多节点、9B、27B 在 H100 上都没有实测。

## 背景与依据
### 已知结论
| 结论 | 数字与适用范围（含没覆盖的） | 出处（文件名） |
|---|---|---|
| 完整训练步优化组合 | v23 2B，8×H100，seq 2048，mb 8，GA 16，ZeRO-1：基线 11.44–11.57 s/step，优化后 7.13 s/step（第 6–100 步均值 7.20）；时间 −37–38%，吞吐 +59–61%。单节点，2B，不是 4B | models/v1/training.md（TR-007） |
| 组合内容 | 简化 DataLoader；Liger 0.8.5 fused linear CE；仅 MLP 重计算（峰值约 42.2 GiB/卡）；TE 2.8.0 原生 amax；ZeRO-1 关 overlap_comm 无收益 | models/v1/training.md（TR-007） |
| 简化 DataLoader 与 zero-amax 补丁 | 简化 DataLoader 7.2875 s/step，加 zero-amax 补丁 7.1780 s/step（约 1.5%，可选） | models/v1/training.md（TR-007） |
| 已否决 / 未采用 | 否决：cut-cross-entropy、关闭全部 checkpoint。未纳入：RMSNorm compile、CUDA Graph、新 GDN kernel | models/v1/training.md（TR-007） |
| FP8 采用门槛 | 同配置重复对照，FP8 吞吐中位数 ≥ BF16 的 105%，且同 token 预算 NLL 相对差 ≤0.5% | experiments/2026-10-22-fp8.md |
| FP8 收益与显存 | MLP 模块约 1.31×；H100 上 FP8 峰值显存约 77–78 GiB，不省显存。原生 Qwen3.5 四卡 | experiments/2026-10-22-fp8.md |
| 0.8B 的 BF16 / FP8 | 末 loss 2.926318 / 2.932088（+0.197%），66/66 个 FP8 区域生效。0.8B，单机 | experiments/20261025-qwen35-08b.md |
| RMSNorm 融合 | 吞吐 +12.11% / +11.39%（batch 8）。2B 共享 H100 | experiments/20261027-2b-shared.md |
| FP8 GEMM 对齐风险 | `pack()` 只限制长度，不保证 token 数满足 FP8 GEMM 对齐，需要显式处理 | experiments/20261026-adt-fp8-audit.md |
| packing 语义 | 现为连续 packing；隔离 packing 未实现 | models/v1/training.md（TR-002） |
| 环境 | Torch 2.8.0+cu128，Transformers 5.9.0 | models/v1/training.md（TR-003） |
| 词表 | 原生 248,320 = 8 × 31040；v1 初始化扩到 264,465 行，不是 8 的倍数。“词表须为 8 的倍数”没有找到专门的实验记录，只有间接证据，不要当作已验证结论 | models/init/README.md |
| tokenizer | 原生 Qwen3.5 词表 248,320 行；v1 初始化扩词表到 264,465 行；0.8B 记录里 tokenizer 实际 248,077 项，与 embedding 容量 248,320 不同 | models/init/README.md；experiments/20261025-qwen35-08b.md |
| 科学模态编码（v0 BioMatrix） | 两层：先按模态转成带边界的符号序列，再用同一个统一 tokenizer.json（264,465 行，BPE，基础 248,044 条，added_tokens 16,421）编成 id。DNA/RNA（`<|dna_seq_start|>`…，T→U）与蛋白 1D（`<A X>`，26 条）是专用符号映射，纯 CPU；分子 1D 为 SMILES 或 SELFIES，纯 CPU；分子 3D 理解头：2026-11-13 wzc 决定改用 ADT encoder（yjx 联合训练，权重 /data0/shared/yjx-adt-research-v1/molecule-joint-v1/runs/molecule-joint-formal-v1-attempt1/checkpoint-295000.pt，1.5 GB；接入方案在 T17 设计，尚未实现，面板里分子 3D 待定；原 MolStructTok VQ-VAE 参考实现 512 码本不再作为目标），蛋白 3D 的 v0 做法是 GCP-VQVAE Large（4096 码本，`<S 0>`…`<S 4095>`；2026-11-13 wzc 决定改用 AtlasLM 的连续特征注入替换它，替换方案在 T17 中设计，尚未实现，面板里蛋白 3D 暂按“待定”处理，不为 GCP 码本做预计算），分子 3D 的 MolStructTok 是神经编码器，需要权重，可能需要 GPU 预计算。边界标记 id 与 SHA 见出处。未核实：历史训练分片是否都用现有码本文件；本仓库 `scinetics` 里没有这些编码器，只有词表一致性校验（`tokenizer_compatibility.py`，仅允许在末尾追加保留 token）。预处理要覆盖的是“编码器 + 统一 tokenizer”两层，不只是 BPE | models/v0/architecture.md §4、§4A；models/v0/evidence/step11688-20261016/modality-tokenizers.json |
| 其他平台的 4B / 27B 整机吞吐 | 有效训练 token/s，两次均值：4B 2K，PPU 16 卡 43,200，Pro5000 8 卡 29,675；4B 8K 38,492 / 28,557；27B 2K 7,890 / 3,156；27B 8K PPU 7,349，Pro5000 未取得合格成绩。卡数与批量不同，不能换算成单卡性能；不是 H100 | experiments/20261111-node-efficiency-summary.md |
| 融合算子对平台排序的影响 | 4B 标准对照（未加专项算子）Pro5000 整机吞吐约为 PPU 的 1.5–3.3 倍，PPU 加适配融合算子后才反超；Pro5000 上 FP8 部分配置能跑但慢于 BF16 | experiments/20261111-node-efficiency-summary.md |
| 27B 显存 | PPU 27B 训练窗口逐卡显存约 96.5%–97%（8K 最优配置仅约 72%，更大微批未测）；搜索过批量与 ZeRO-2/ZeRO-3 | experiments/20261111-node-efficiency-summary.md |
| 推荐运行组合（训练仓库） | reader cache64 / 整文复制、workers2 / prefetch8、Liger64、MLP 重计算、TE 原生 amax；0.8B / 2B 共用 `train.py`，BF16 默认，TE FP8 显式开启 | 训练仓库 docs/MODEL_TRAINING.md（origin/main） |
| 恢复契约 | 普通恢复要求配置、布局、数据和全部训练源码哈希一致，换代码就不能直接恢复旧 checkpoint；跨布局迁移走独立入口（2B 已有 8→24 卡实例，改 batch 后优化轨迹不等价） | 训练仓库 docs/MODEL_TRAINING.md |
| 9B 现状 | 训练仓库有 9B 的 3 节点 runtime 与 recipe（`pt_9b_3nodes.yaml`）；AR 项目里 9B 用 FSDP、64 张 H100 跑过，没有训练效率数字 | 训练仓库 configs/；AtlasFold 方案汇总 |
| 27B 在 H100 | 没有记录；27B 的词表是否与 4B 相同未核对 | — |
| 预处理吞吐 | 本任务书作者没有找到记录在案的 token 预计算吞吐（tokens/s/核）；视为未测，不引用任何数字 | — |

已知缺口：预处理吞吐没有任何实测；9B 与 27B 在 H100 上没有效率实测，27B 的结构配置与权重路径未核对；没有 4B 的整机吞吐实测；没有 H100 多节点（跨节点）训练实测；以上增益均来自 2B / 0.8B 单节点，不能直接搬到 4B 多节点；“词表 8 的倍数”的收益与阈值未测。

### 代码版本
- 训练代码（encoder 版本，本地只读副本，无需 GitHub 账号）：`/nas/nas8/users/wzc/code/scinetics-worktrees/t16-pr5-98e5310`，分支 `feat/encoder-features-20261113`（PR #5），固定提交 `98e5310`（比先前的 `2d32423` 只多一个空行，代码相同；在稳定基线 `35f9646fb5ca3fd95ca47e862b124bc940c97117` 上加一个默认关闭的 encoder 特征注入接口；`35f9646` 已含 PR #3 与 PR #4）。该分支仍在开发，开始前以 requester 在决定记录里写下的提交为准。稳定基线的只读副本：`/nas/nas8/users/wzc/code/scinetics-worktrees/t16-stable-35f9646`。
- 要改代码时先复制到自己目录（`cp -r` 后在副本上 `git switch -c <分支名>`），不要在只读副本上改；读副本里的 git 历史需先执行 `git config --global --add safe.directory <副本路径>`。
- 依赖：Torch 2.8.0+cu128、Transformers 5.9.0、Liger 0.8.5、TransformerEngine 2.8.0；环境 `/nas/nas8/users/wzc/envs/scinetics-cpt-tf590`。

## 输入
| 路径 | 内容 | 读/写 | 版本 |
|---|---|---|---|
| `/nas/nas8/users/wzc/share-tasks/xux/`（含 `experiments/`、`models/`、`data_lake/`、`maps/` 下本任务书用到的文件） | 上表出处文件的只读副本，需要核对原始数字时才打开；副本里指向未复制文件的相对链接会失效，见该目录 `README.md` | 只读 | 2026-11-13 快照 |
| 多源原始数据 | 数据集面板的来源：从 L3 训练条目与 L1 里按“模态 × 形态”选定（由你提议、wzc 批准）；每个来源取固定字节数的样本并记录路径、哈希 | 只读 | 面板冻结后不改 |
| Qwen3.5-4B、9B、27B 权重 | 4B 为对照起点（revision 待冻结）；9B 和 27B 的路径与 revision 由 desk 在 assigned 时补写，缺权重的规模先不测 | 只读 | 官方冻结版 |
| 训练数据 | 一份固定的预编码 packed 样本（同 block、同 hash），由 desk 指定 | 只读 | 待指定 |

## 交付物
| 文件 | 格式与列 | 说明 |
|---|---|---|
| `panel.md` + `panel.csv` | 列：`source_id, path, modality, form, n_docs, bytes, avg_doc_len, sha256, why` | **第一个交付，先交审批**：10–15 个有代表性的来源，至少覆盖科学文献、序列-文本交错、纯蛋白序列、SMILES/分子、DNA/RNA、数据库记录、通用指令/对话，并说明每个为什么代表一类；每个来源固定样本（建议 1–5 GB，按来源总量定）；同时列出要测的 tokenizer（至少原生 Qwen3.5 与 v1 扩词表版，其他由 wzc 指定） |
| `prep_bench.csv` | `source_id, tokenizer, impl, cores, nodes, tokens, seconds, tokens_per_s_per_core, mb_per_s_per_core, peak_mem_gb, mismatch_vs_ref, run_id` | 每个 source × tokenizer × 实现（基线 / 优化）≥3 次重复，报中位数与分散度；`mismatch_vs_ref` 必须为 0 |
| `conclusions.csv` | `item, claim, number, scope, source, status` | 对上面“已知结论”逐条核对；status 取 `verified / unverified / contradicted / missing`；“词表 8 的倍数”必须出现 |
| `ablation.csv` | `item, model(4B/9B/27B), arm(on/off), platform, nodes, gpus, n_updates, tokens_per_s_per_gpu_median, tokens_per_s_spread, scaling_eff, loss_final, nll_rel_diff, run_id` | 每项优化 on/off 各至少 3 次重复、每次至少 20 次真实更新；多节点臂至少 2 节点和 4 节点各一组 |
| `recipe.yaml`（每个规模一份） | 训练配置 | 只含通过门槛的优化；每个键旁注明依据行；规模间不成立的优化单独列出 |
| `report.md` | ≤2 页 | 先给结论：端到端瓶颈在哪一段；预处理按 tokenizer × 数据源的提升；训练组合配置相对基线的 tokens/s/GPU、扩展效率与 NLL 差；再列没有证据的项和下一步 |
| `runs/` | 每个 run 的配置、日志指针、`COMPLETE.json` | 大日志和权重不放入文档仓库，只写路径 |

## 验收标准
- 面板先审批后测量：`panel.md` 经 wzc 批准前不开始 `prep_bench.csv` 的正式测量；批准后面板和 tokenizer 版本冻结。
- 预处理对照公平：同一份样本、同一 tokenizer 版本（先核对 9B、27B 与 4B 是否同词表，不同则各算一套）、同一核数；优化与基线只差一项；token id 与参考实现逐样本比较，不一致数为 0。
- 规模：4B 必须完成；9B、27B 视权重与节点余量，没测的规模在 `report.md` 里明说“未测”，不外推。
- 训练对照公平：on 与 off 只差一项优化；同一份数据、同一全局 token batch、同一种子、同一节点数。
- 吞吐用中位数和分散度，不用单次最好值；质量用固定诊断集 NLL 相对差，门槛 ≤0.5%。
- FP8 项同时报告实际覆盖区域数和对齐处理方式。
- 组合配置在 2 和 4 节点上完整跑完固定步数，loss 与 grad_norm 全部有限，并能从中间检查点恢复。
- 预处理通过例：`prep_bench.csv` 里 protein-seq × 原生 tokenizer 两行（基线 / 优化），各 3 次重复，tokens/s/核 中位数与分散度，`mismatch_vs_ref`=0。预处理反例：只测一个数据源就外推所有来源；或只比较吞吐不核对 token id。
- 通过例：`ablation.csv` 中 fp8 一行写明 on/off 各 3 次，吞吐中位数 +X%，`nll_rel_diff` ≤ 0.005，附 run_id，且每个 run_id 在 `runs/` 有 `COMPLETE.json`。
- 反例：只写“FP8 约快 10%”而无重复次数、分散度、对照臂；或把 2B / 0.8B、单节点的数字当作 4B 多节点的基线。

## 不做与约束
- 不做：改变 token 化语义（词表、特殊 token、截断与 packing 规则）来换速度，除非 token id 对照仍为 0 不一致；修改 v0 权重、tokenizer 或既有实验代码；换基座模型；做科学任务评测；把短程速度外推成最终模型质量。
- 10B 训练集的配比是临时的（`credential.json` 的 `mix_status`：稳定性与基础设施测试配方，不是最终科学训练配比）：只用于速度与稳定性测试，不据此下关于模型质量的结论。
- 需要批准（wzc）：单个实验超过 5 GPU 小时；一次提交或扫描超过 50 GPU 小时；任何提交或推送代码。
- 需要批准（desk）：节点分配、数据指定、读取权限之外的任何访问。
- 不得在任务书、日志或代码里写入任何密钥。

## 资源与权限
- 账号与目录：`/nas/nas8/users/xux`；产出写在该目录下的新目录，不覆盖旧运行；文档只读副本在 `/nas/nas8/users/xux` 之外的 `/nas/nas8/users/wzc/share-tasks/xux/`，原 docs 目录不开放。
- 计算与额度：GPU 作业经 `cluster-resource-executor`，run-id 与节点由 desk 记录；GPU 只用 H100 池 n01–n04（执行器节点 id node-3 / node-7 / node-12 / node-16，每节点 8 卡），不使用 Pro5000；节点与时段向 desk 申请，作业经执行器，n01 是 shell 主机，只做轻量检查，不在其上直接跑重活。权限变更不由本任务书承诺，向 desk 申请。

## 汇报
- 位置：`report.md` 同目录下的 `progress.md`。
- 频率：每个工作日一行进展加一行阻塞。
- 格式：做了什么 / 看到什么（指向文件）/ 卡在哪里。

## 时间点
| 日期 | 里程碑 |
|---|---|
| 2026-11-15（周日） | `panel.md` 数据集面板与 tokenizer 清单（交 wzc 审批）；`conclusions.csv` 初稿（含词表 8 的倍数有无出处） |
| 2026-11-16（周一） | `prep_bench.csv` 预处理基线与优化（面板批准后）；9B / 27B 权重路径与 H100 显存可行性确认 |
| 2026-11-17（周二，due） | 4B 单节点基线与逐项 `ablation.csv`；池内 2 / 4 节点扩展测试（尽力，未完成的明说“未测”）；`recipe.yaml` 与 `report.md` 交付 |

## 问题与决定记录
- 2026-11-13：wzc 指示：本任务还需要 10B 冒烟子集，须等对应 map 产出该子集；分子 3D 须等 ADT 并入。两项到位前，预处理基线、4B 单节点基线等不依赖它们的部分可先做，面板里分子 3D 与 10B 上的吞吐测试等待。
- 2026-11-13：创建草稿；wzc 指定 assignee xux，reviewer wzc；status assigned。
- 2026-11-13：wzc 要求加入 9B 与 27B，并吸收训练仓库的架构与优化结论：已加入模型规模维度、27B / 4B 其他平台整机数字、训练仓库推荐组合与恢复契约；AtlasFold 编码器特征注入属于 T16-04，不在本任务书范围。
- 2026-11-13：核对发现 v0 的科学模态编码（DNA/RNA、蛋白 1D/3D、分子 1D/3D）有各自的编码器，已写入已知结论；预处理面板与 tokenizer 清单按“编码器 + 统一 tokenizer”两层覆盖。
- 2026-11-13：wzc 要求覆盖完整流程：加入 token 预计算（多 tokenizer、多源数据面板）段，面板先审批；改标题与目标。预处理吞吐没有已知基线，写为缺口。
- 2026-11-13：按 wzc 意见重写：目标改为 midtraining 阶段 H100 多节点效率、无显著精度误差；关键结论写入正文，外链只留代码版本。待确认：midtraining 是否指 stage-1 科学 CPT、节点数、总体提速目标、due。
- 2026-11-13：wzc 决定用 AtlasLM 特征注入替换原先的蛋白 3D 理解（GCP-VQVAE `<S n>` 路线）；代码版本固定为 PR #5 头 `98e5310`（与本地 `2d32423` 逐文件比对，仅差测试文件末尾一个空行）；文档只读副本改放 `share-tasks/xux/`。
- 2026-11-13：wzc 确认预处理面板包含 3D 神经编码器（分子 3D 的 MolStructTok 等），CPU 与 GPU 两条路径分开计量；蛋白 3D 因改用 AtlasLM 仍待 T17 方案。midtraining 含义、节点数、提速目标、截止日期仍待确认。
- 2026-11-13：wzc 确认：midtraining = stage-1 科学 CPT；目标规模 8 节点，但测试不需要 8 节点（实测仍为 2–4 节点，8 节点只作标注的外推）；提速目标不设百分比，先测当前基准，最后交付优化方案的提速报告。仍待确认：截止日期。
- 2026-11-13：wzc 决定分子 3D 理解改用 ADT encoder（权重 checkpoint-295000.pt 与代码目录见已知结论；分子 1D 与 DNA/RNA 不变）；合入代码仓未获 commit 授权，代码版本仍为 PR #5 头 `98e5310`；接入方案由 T17 设计，面板分子 3D 待定；蛋白路线不变（AtlasLM）。
- 2026-11-14：wzc 决定：本任务一律使用 ADT 接入版代码：分支 `feat/adt-molecule-3d-20261114`（已 push 到 ScineticsAI/scinetics，基于 PR #5 `98e5310`），提交 `483800408803e2a057ed7d9ab3f047c22c807487`，只读本地副本 `/nas/nas8/users/wzc/code/scinetics-worktrees/t17-adt-4838004`；取代上面 `98e5310` 的代码版本。
- 2026-11-14：10B 训练集已交付：`/nas/nas6/users/wzc/datasets/l4-stage1-t10-08-20261113-r1/export-10b-p2`（28,474,020 文档、10,028,476,964 含 EOS token、41 分片 85 文件，约 42.75 GB），验收报告 `.../delivery-10b-p2/`（manifest.json、checks.json）；只读。
- 2026-11-14：wzc 决定 xux 只使用 H100 池 n01–n04（2/4 节点扩展测试可在池内做，节点与时段向 desk 申请）；due 定为 2026-11-17（周二），里程碑按日填入，来不及的项在 report.md 明说“未测”，不外推。
