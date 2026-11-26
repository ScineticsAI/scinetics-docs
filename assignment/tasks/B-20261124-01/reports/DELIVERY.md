# Scinetics Benchmark 数据与评测总交付

涵盖 B-20261123-01 全库目录与 B-20261124-01 阶段一接入。阶段一评测比较 **1121 SFT epoch 1（step 12,824）** 与 **1009 版 9B SFT（step 11,688）**。

## 交付结论

- **全库目录**覆盖 149 条任务指标记录。统一接口已实读 123 个科学源端点、8 个通用 benchmark 和 9 份 FoldBench 目标清单。记录、端点和视图各自计量。[全库目录 CSV](../../catalog.csv)
- **阶段一 53 个候选视图**中，17 个已验证加载，20 个有相关数据待绑定正式协议，16 个待定位准确快照。四项通用评测和 ncRNA 已接入各自的评分路线，其余已加载项保留其原协议待验收。
- **模型实测**尚无本任务的双模型分数。MATH-500 quick 的 100 题已完成 CPU 模拟联调，贯通本地 EvalScope、M92 proxy 和数学评分器，并通过配对覆盖校验。联调使用固定测试回复。[联调与加载回执](local-evalscope-smoke.json)

## 数据与评测结构

D1 训练数据的四层是 **L1 来源记录、L2 科学语义与证据、L3 训练条目、L4 训练交付**。原生数据足够构建训练条目时可以从 L1 直达 L3。本交付管理冻结的 benchmark 输入、标签及评分协议，评测样本按各自的测试划分使用。

通用快照位于 `/nas/nas7/AI4AI/benchmarks/general-v1/prepared/`，科学快照位于 `/nas/nas7/AI4AI/benchmarks/scientific-v1/prepared/`。FoldBench 目标清单位于 `/nas/nas8/users/wzc/benchmarks/FoldBench/targets/`。目录 CSV 逐项登记具体路径、来源、分割和计数口径。

## 已验证的接入

| EvalScope adapter | quick | full 或固定端点 | 已验范围 |
|---|---:|---:|---|
| MMLU-Pro | 280 | 12,032 | 加载 |
| IFEval | 128 | 541 | 加载 |
| MATH-500 | 100 | 500 | 加载及 quick 模拟联调 |
| GPQA Diamond | 198 | 198 | 加载 |
| GUE EMP/H3 | — | 1,497 | 独立源端点加载 |

通用四项 quick 共 **706 题**，full 共 **13,271 题**，quick 包含于 full。GUE EMP/H3 是独立源端点，阶段候选 `GUE-EMP` 的端点映射和聚合仍待绑定。

| M92 `science.py` 入口 | 实读与标签对齐 |
|---|---:|
| `core:R-NCRNA` | 2,600 |
| `input:GUE/prom/prom_core_notata` | 5,307 |
| `input:GUE/mouse/2` | 328 |
| `input:GUE/tf/2` | 1,000 |

四个科学端点沿用原版 M92 解析和全分母 Accuracy，保留解析数。T80-07 将其中三个 GUE 源端点列为诊断候选。阶段 GUE 任务仍需明确端点映射、聚合指标和分母。

## 使用统一入口

本地 EvalScope fork 位于 `/nas/nas8/users/xux/code/evalscope-scinetics`，分支 `scinetics-local` 基于 `2da294fb035f12f57f94e3f4cd841203dea13c68`。下列命令使用对应的 EvalScope 1.13.0 环境。

```bash
cd /nas/nas8/users/xux/code/benchmark-catalog-20261123
export PYTHONPATH="$PWD/src"
export PYTHONDONTWRITEBYTECODE=1
eval_python=/nas/nas8/users/xux/envs/evalscope-scinetics-1.13.0/bin/python
out="$(mktemp -d /tmp/scinetics-benchmark.XXXXXX)"

"$eval_python" -m scinetics.benchmark list --phase
"$eval_python" -m scinetics.benchmark plan --task core:R-NCRNA
"$eval_python" -m scinetics.benchmark check --task core:R-NCRNA --labels
"$eval_python" -m scinetics.benchmark inspect \
  --task math_500 --suite quick --output "$out/inspect"
```

正式评分时，两份模型各使用权重自带的 tokenizer 和 chat template。通用四项用 EvalScope，科学端点用 M92 `science.py`，请求经 M92 proxy 固定温度 0、seed 42 和关闭 thinking。基线与 epoch 1 使用同一冻结题集、评分器和逻辑模型 ID，分别保存实际权重身份。两侧词表的保留位屏蔽规则在正式比较前确认。

```bash
"$eval_python" -m scinetics.benchmark run --m92 \
  --task math_500 --suite quick \
  --api-url http://127.0.0.1:34600/v1 --proxy-port 34700 \
  --identity /path/to/epoch1-identity.json --output "$out/epoch1"

# 用同一题集生成 step11688 运行产物后，再做配对。
"$eval_python" -m scinetics.benchmark compare \
  --new-run "$out/epoch1" --baseline-run "$out/step11688" \
  --output "$out/paired"
```

`--api-url` 填本地模型服务地址。身份 JSON 包含 `served_model_id`、`checkpoint`、`weights_sha256`、`tokenizer_sha256`、`chat_template_sha256`、`thinking_mode` 和 `serving_version`。科学端点用上表的任务 ID 调用 `run --m92`，省略 `--suite`。配对前核对两侧样本 ID、预测和评分覆盖，通用题同时核对实际提示和参考答案。[统一入口代码](../../src/scinetics/benchmark.py)

## 阶段一逐项状态

**已验证加载**记录冻结输入的实读结果。**相关数据待绑定**表示已定位相关版本或历史端点，正式划分、成员或评分协议仍待确认。**快照待定位**表示尚无可绑定的确切数据位置。通用项的计数使用 full。

| ID | Benchmark | 状态 | 已验证加载数 |
|---|---|---|---:|
| `P-EC-SEQ` | DeepFRI EC / SaProt-filtered | 快照待定位 | — |
| `P-EC-STRUCT` | DeepFRI EC / SaProt-filtered | 快照待定位 | — |
| `P-GO-SEQ` | DeepFRI GO / SaProt-filtered | 快照待定位 | — |
| `P-GO-STRUCT` | DeepFRI GO / SaProt-filtered | 快照待定位 | — |
| `P-LOC-SEQ` | DeepLoc / SaProt subset | 快照待定位 | — |
| `D-PROMOTER` | GenomicBenchmarks human_nontata_promoters | 快照待定位 | — |
| `D-SPLICE` | NT downstream revised splice_sites_acceptors | 快照待定位 | — |
| `R-NCRNA` | BEACON NoncodingRNAFamily | 已验证加载 | 2,600 |
| `R-MRL` | BEACON MeanRibosomeLoading | 已验证加载 | 7,600 |
| `M-ESOL` | SMolInstruct-ESOL | 已验证加载 | 112 |
| `M-LIPO` | SMolInstruct-Lipo | 已验证加载 | 420 |
| `R-BH` | ChemLLMBench-Buchwald-Hartwig | 快照待定位 | — |
| `R-SM` | ChemLLMBench-Suzuki-Miyaura | 快照待定位 | — |
| `X-CAPTION` | ChEBI-20 molecule captioning / MolT5 | 相关数据待绑定 | — |
| `X-DDB` | DrugDiscoveryBench | 快照待定位 | — |
| `GUE-PD` | GUE PD | 相关数据待绑定 | — |
| `GUE-CPD` | GUE CPD | 相关数据待绑定 | — |
| `GUE-SS` | GUE SS | 相关数据待绑定 | — |
| `GUE-TF_H` | GUE TF_H | 相关数据待绑定 | — |
| `GUE-TF_M` | GUE TF_M | 相关数据待绑定 | — |
| `GUE-EMP` | GUE EMP | 相关数据待绑定 | — |
| `GUE-CV` | GUE CV | 相关数据待绑定 | — |
| `RNA-Modif` | Modif | 已验证加载 | 1,200 |
| `RNA-APA` | APA | 已验证加载 | 49,755 |
| `M-BBBP` | Property Prediction-BBBP | 已验证加载 | 197 |
| `M-ClinTox` | Property Prediction-ClinTox | 已验证加载 | 144 |
| `M-HIV` | Property Prediction-HIV | 已验证加载 | 4,107 |
| `X-MOLECULEQA` | MoleculeQA | 相关数据待绑定 | — |
| `RXN-FORWARD` | Forward Synthesis | 已验证加载 | 4,062 |
| `RXN-RETRO` | Retrosynthesis | 已验证加载 | 4,156 |
| `P-CLEAN-New` | Sequence Understanding-CLEAN EC Number New | 相关数据待绑定 | — |
| `P-CLEAN-Price` | Sequence Understanding-CLEAN EC Number Price | 相关数据待绑定 | — |
| `P-FOLD` | Sequence Understanding-Fold Type Prediction | 相关数据待绑定 | — |
| `MP-2019` | 1D Molecule–protein interaction-PDBBindv2019 | 相关数据待绑定 | — |
| `MP-BDB` | 1D Molecule–protein interaction-BindingDB | 相关数据待绑定 | — |
| `PPI-Yeast` | 1D Protein–protein Interaction-Yeast | 相关数据待绑定 | — |
| `PPI-Human` | 1D Protein–protein Interaction-Human | 相关数据待绑定 | — |
| `PPI-PPI-Affinity` | 1D Protein–protein Interaction-PPI Affinity | 相关数据待绑定 | — |
| `P-STRUCTURE-PRED` | Structure Prediction | 相关数据待绑定 | — |
| `P-INVERSE` | Inverse Folding | 相关数据待绑定 | — |
| `P-STRUCTURE-QA` | Structure Understanding / PFUD (ProtTex) | 快照待定位 | — |
| `MP-2020-3D` | 3D Molecule–protein Interaction-PDBBindv2020 | 相关数据待绑定 | — |
| `G-GPQA` | GPQA Diamond | 已验证加载 | 198 |
| `G-MMLU` | MMLU-Pro | 已验证加载 | 12,032 |
| `G-IFEVAL` | IFEval | 已验证加载 | 541 |
| `G-MATH` | MATH-500 | 已验证加载 | 500 |
| `X-UNIPROTQA` | UniProtQA（BioMedGPT/OpenBioMed） | 快照待定位 | — |
| `X-PROTEINLMBENCH` | ProteinLMBench | 快照待定位 | — |
| `M3D-SMP` | QM9 / ATOM3D-SMP v0.1（Zenodo 4911142） | 快照待定位 | — |
| `M3D-RMD17` | revised MD17 / Figshare v4（12672038） | 快照待定位 | — |
| `M3D-LBA` | ATOM3D-LBA v0.1 / PDBbind 2019 refined（seq-id 30） | 快照待定位 | — |
| `OPI/UniProtSeq_function` | OPI/UniProtSeq_function | 已验证加载 | 4,562 |
| `OPI/UniProtSeq_go` | OPI/UniProtSeq_go | 已验证加载 | 4,562 |

## 阶段表之外的补充项

- **HumanEval+、MBPP+、BigCodeBench、BFCL-v4**已读到冻结输入，评分运行器待接。**FoldBench**可读 9 份目标清单，完整参考结构待补。**BEACON VDP**已读 629 条，测试真值待补。
- **Terminal-Bench 2.1**已有版本化任务仓库，运行入口待接。**BrowseComp、Terminal-Bench 4.0/2.0、WebWalkerQA**保留目录登记，正式输入和评分环境待确认。
