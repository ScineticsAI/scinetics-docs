# 结构 RL / DPO 代码整合与 h100-test 迁移方案（2026-11-05，已迁移并验收；本地冗余目录待单链 M0 结束后删除）

用户：“这个 RL 和 DPO 的训练代码和权重和环境，我需要你迁移到 h100-test 上，训练代码本地删除冗余，整理结论，合并分支，版本管理之后，再 git 到 h100-test 上面。h100-test 主要用来做 GRPO 的实验，所以只需要迁移 PPI GRPO 所需要的数据即可。”

## 1. PPI 训练数据与难题（yjx `repro-adt-fold-v1`）

| 模型 | 复合物数据 | 说明 |
|---|---|---|
| an2 u120488（当前 RL 起点） | `data/anchor/iface`（PDB 界面）、`afdb`、`teddymer`，比例 0.55 / 0.25 / 0.20 | 每次更新 1,024 个复合物 |
| ep1 u108000（yjx 最新，FoldBench 非堆叠 DockQ .058、成功 7.2%，与 an2 的 .051 在同一波动范围内） | `iface-f`（PDB，已去掉与 FoldBench/cxval 同源，163,292 条、20,861 个链聚类对）+ `iface-x`（其旋转增广版本）+ `afdbx2`（AFDB，622,646 条）+ `afdbx2-x` + `ted-m`，按 20 个 epoch 的聚类计划抽样 | 每次更新 1,152 个 |

我们的 PDB 难题池（M0）就是从 `iface-f` 每个聚类对取一个代表（15,480 题）。前 14,280 题，an2 每题 T=1 采 16 个，按训练集里该聚类对的条目数分层：

| 聚类对大小 | 题数 | 同源二聚体 0 命中 | 异源 0 命中 | 异源 1–4 命中 | 异源 ≥5 命中 |
|---|---|---|---|---|---|
| 1 | 5,782 | 52.7% | 17.3% | 22.6% | 60.0% |
| 2–5 | 5,286 | 48.6% | 28.4% | 31.2% | 40.5% |
| 6–30 | 2,644 | 51.9% | 41.2% | 36.7% | 22.1% |
| ≥31 | 568 | 52.7% | 48.6% | 35.3% | 16.1% |

- 同源二聚体（35.5%）不论家族大小，约一半一个都采不中；这与 yjx 报告的“朝向错误是主因”一致（对称界面的朝向更难）。
- 异源复合物里，**训练集里的大家族反而更难**（≥31：0 命中 48.6%），单例最容易（60% 题 ≥5 命中）。这与 yjx 在 ep1 上的探针（大家族成功率 51%、单例 12%）方向相反；差别可能来自模型（an2 vs ep1）、取样（我们每对只取 1 个代表、T=1 采样 vs 其 DockQ 波形）。**待核实，单次结果。**
- 补采（M1）：16 个全 0 的题，补到 128 个后约 38–40% 能采到命中；16 个里 1 命中的题，补采后 98% 仍有命中。

**难题选取建议（用于 RFT / GRPO）**：以异源复合物为主，取 0 < 命中率 ≤ 25% 的题，按聚类对大小分层抽样，保证 6–30 与 ≥31 两档足量；同源二聚体单列一臂（它的难点是对称朝向，可能需要不同奖励）。是否改用 ep1 作为 RL 起点，等 yjx 的 Plan-1/2 上限测试结论后再定，本轮仍用 an2。

## 2. 代码整合（本地，H100 NAS）

新建一个 git 仓库 `/nas/nas8/users/wzc/code/adt-rl`（分支 main），按用途分目录：

| 目录 | 来源 | 内容 |
|---|---|---|
| `ppi/` | `ppi-grpo-20261104` | PPI GRPO 训练、采样、评测、pass@k、PDB 池构建、配置 |
| `single/dpo/` | `adt-dpo-d0d1-20261103`（主线）+ `adt-dpo-opt-20261103`（含分支 `physical-batch-buckets`，合并入 main） | DPO 训练、目标函数、验证与 benchmark、各数据臂的构建脚本 |
| `single/grpo/` | `adt-grpo`（`adt_grpo` 包）+ `adt-grpo-native-20261103` | 单链 GRPO（G0–G3） |
| `single/mining/` | `adt-dpo-native-20261103`、`sc-rft-20261105` | PDB/AFDB 候选采样、难题挖掘 |
| `ops/` | 各目录里的 `pro_queue.py`、`submit*.py`、`monitor*`、`sync_*` | 集群调度脚本，标注只适用于旧池 |
| `RESULTS.md` | 本页与两份实验页 | 结论总表、实验登记表（新旧名字对照） |

已有 git 历史的两个仓库（`adt-grpo`、`adt-dpo-opt`）用 subtree 合并保留历史；其余目录作为首个导入提交。

**冗余（导入后直接删除本地目录，不存档，见 §4）**：`adt-dpo-train`、`adt-dpo-scale-20261031`、`adt-dpo-million`、`adt-dpo-family-20261102`、`adt-dpo-data`、`adt-family-sampling-20261031`、`adt-decode-pipeline-20261101`、`adt-medoid-batch-side`、`adt-inference-acceleration-20261101`（173M）、`tm-reward`、`esmfold-dpo`、`esmfold-dpo-runs`，以及导入后的原目录。删除只做在代码目录；实验产物（`experiments/`）一律不动。

**约束**：node-16 上正在跑的单链 M0 引用 `adt-grpo`、`adt-dpo-native-20261103`、`adt-dpo-family-20261102`；Pro 侧 PPI 任务用 Pro NAS 上的副本。因此删除要等单链 M0 跑完（约 4 小时后），在此之前只做复制、导入和提交。

## 3. h100-test 迁移（只迁 PPI GRPO 所需）

| 内容 | 大小 | 来源 |
|---|---|---|
| 策略权重 `rl-an2-u120488.pt` + SHA256 | 2.1G | Pro `$D/ckpt` |
| AtlasLM-3B、Qwen3.5-0.8B-Base、tokenizer、ADT codec（`stage/third_party`）、stage code | 约 8G | Pro `$D/stage` |
| 评测集 cxval2 / fbppi / rlval400 | 64M | Pro `$D/data` |
| PDB 难题池 `pdbpool.npz` + id 批次 | 918M | Pro `$D/data/pdbpool` |
| M0/M1 样本（RFT 的正样本来源） | 约 0.3G，持续增长 | Pro `$D/runs/M0、M1` |
| P2/P3 adapter 快照（对照） | 0.15G | Pro `$D/runs/P2、P3/snapshots` |
| 不迁 | — | `pool-40000.npz`（旧 AFDB 池，1.4G）、`rcsb_multimer` LMDB（12G，只在重建题池时需要）、单链 DPO/GRPO 的数据和权重 |

- **传输**：Pro 直连 h100-test 公网 SSH 实测只有约 0.6 MB/s（12G 用了约 1.5 小时）；node-16 → h100-test 约 25 MB/s。**以后大批量传输走 node-16**（`ssh -i /nas/nas8/users/wzc/.ssh/id_ed25519_wzc_20261103 -p 10099 wzc@221.237.209.176`，不经 node-3）。数据根是 `/mnt/1102-5t/users/wzc/adt-rl-data/ppi`（与 Pro 的 `$D` 同构）。
- **代码**：h100-test 上建裸仓库 `~/git/adt-rl.git`，本地 `git push h100-test main`，再 clone 到 `~/code/adt-rl`。路径通过一个 `paths.json`（或环境变量 `ADT_RL_ROOT`）切换，不在代码里写死 `/nas/nas4/...`。
- **环境**：在 h100-test 上用 uv 建 `~/envs/adt-rl`（Python 3.11、torch 2.8.0+cu128，其余按现环境 `pip freeze` 锁定）。下载走 `cluster-proxy-on`，大流量按申请规则。
- **验收**（原定“逐题差 < 1e-3”，实测不成立，改为下述标准，见 §5 16:40）：h100 自身重跑逐位一致；cxval2 全量贪心均值与 Pro 的配对差在噪声内；GRPO 10 步冒烟 parity 与 Pro 同量级。

## 4. 用户决定（14:00 UTC）

1. 冗余目录**直接删除，不存档**（git 仓库只保留整合后的代码）；等 node-16 单链 M0 跑完再删。
2. 单链 DPO/GRPO 代码一起放进 `adt-rl`；h100-test 上不放单链数据。

## 5. 执行记录（UTC）

- 14:05 `adt-rl` 建成：`adt-grpo`（先提交未提交的 README/audits）与 `adt-dpo-opt`（`physical-batch-buckets` 快进合并入 main）用 git subtree 保留历史；其余目录导入为一个提交。跨目录的 `sys.path` 改为相对仓库根；PPI 配置在加载时按 `ADT_RL_DATA` 替换 Pro 根目录；删掉被取代的 `mine_m0.sh`、`s0_start.sh`、`watch3.sh`、`watch23.sh`（合并为 `watch.sh PY ARM...`）；`tm-reward/vendor` 并入 `single/dpo-study/vendor`。提交 `96cc60a`，工作树 12M。
- 14:10 h100-test：裸仓库 `~/git/adt-rl.git`，`git push h100-test main`，clone 到 `~/code/adt-rl`。Pro → h100-test 的 rsync（Pro 本机密钥直连公网 SSH，不经 node-3）在后台进行；环境 `~/envs/adt-rl` 用 uv 按 Pro 原环境的 148 个包锁定版本安装。
- 15:41 数据同步完成（12G）：权重、AtlasLM、Qwen、tokenizer、`pdbpool.npz`、cxval2 / fbppi / rlval400 共 8 个关键文件 SHA256 与 Pro 一致；`stage` + `ckpt` 文件数 121 = 121；`part-*` 中间文件按计划不传。
- 16:10 环境 `~/envs/adt-rl`：`uv` 从 download.pytorch.org 拉 torch 卡住（代理下 24 分钟无进展），改为从 node-16 上 lsz 的同版本环境（Python 3.11.16、torch 2.8.0+cu128、triton 3.4.0、nvidia-* 与 Pro 锁定版本相同）rsync `torch/torchgen/functorch/torchvision/torchaudio/triton/nvidia` 过去；其余 129 个包按 `requirements-lock-pro.txt` 从 PyPI（代理 14 MB/s）`--no-deps` 安装。8 卡 CUDA 可用，numpy 2.4.6、transformers 5.6.0 与 Pro 一致。
- 16:20 跑通前修了三处：
  1. `stage/code/cameo_io.py` 写死了 yjx 的 `/nas/nas8/users/yjx/repro-adt-fold-v1-eval/tools/residue_constants.py`。h100 上把该文件（sha256 `e73d2ab3…`，只被 `ast` 读取）拷到 `stage/tools/`，并把 h100 这份 `cameo_io.py` 改成相对路径（原文件留作 `cameo_io.py.orig`）。Pro 侧不动。
  2. Pro 的 `submit_ppi.py` 通过 `PYTHONPATH` 带上 `stage/code`，DockQ 进程池才能 import `fast_dockq`；仓库里改为 `load_config()` 自动把 `stage/code` 加进 `sys.path`（`b06f95f`）。
  3. `train.sh` 读 `out` 时没走 `ADT_RL_DATA` 替换，且仓库里 `.sh` 没有可执行位（`d6b72d4`、`ec51a0b`）。
- 16:40 验收一（P2 最终 adapter，cxval2 贪心）：
  - 前 20 题逐题比，8 题差 < 1e-5，其余有差，最大 DockQ 差 0.065，方向不一。原因是 H100 与 Pro 的 GPU 架构不同，bf16 kernel 数值有差，贪心解码在接近平局的 token 上翻转后，整条序列随之改变。
  - h100 自身重跑同 20 题逐位一致。
  - 全量 166 题：h100 均值 .0583，Pro .0563，配对差 +.0019 ± .0028（不显著）；成功率 4.2% vs 3.0%，clash 率 24.7% vs 24.1%；86/166 题逐位相同。**判定：等价，通过。**跨机器的结果不能逐题混用，同一实验的各臂要在同一机器上评测。
- 17:00 验收二（GRPO 10 步冒烟，`configs/smoke-pdbpool.json`：P2 设置、PDB 难题池、4 卡 × 2 rank = world 8，与 Pro P2 相同）：
  - 10 次更新完成。parity mean .0035–.0058、p99 .016–.033；Pro P2 前 10 步分别为 .0029–.0037、.013–.019。略高但同量级，远低于门限 .025 / .15。sampled KL 增长到 8.5e-5，clip 0。**通过。**
  - 速度：h100 首次遇到新序列长度时，flash-linear-attention 的 triton kernel 要自动调优，每个新长度多花约 30 s；已调优的长度一步 13 s，与 Pro（8–16 s）相当。缓存在 `~/.triton`（持久盘），会随训练逐步预热。Pro 上 3.3G 的缓存是另一种 GPU 架构的，不能复用。
- 仓库当前 `ec51a0b`（本地与 h100-test 一致）。h100-test 用法：`cd ~/code/adt-rl/ppi && ADT_RL_DATA=/mnt/1102-5t/users/wzc/adt-rl-data/ppi CUDA_VISIBLE_DEVICES=… ./train.sh ~/envs/adt-rl/bin/python configs/<arm>.json`。
- 待做：单链 M0（node-16）结束后删除本地冗余代码目录；M1 结束后把新样本增量同步到 h100-test（走 node-16）。
