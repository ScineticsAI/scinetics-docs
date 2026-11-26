# B-20261124-01｜阶段一 benchmark 接入汇报

本阶段评测对象为 **1121 SFT epoch 1（step 12,824）**，对照为 **1009 版 9B SFT（step 11,688）**。阶段一 **53 个候选视图**均已逐项整理。**17 个已验证数据加载，36 个待接入。本版未产生双模型实测分数。**

## 已完成

| 内容 | 验证结果 |
|---|---|
| 统一入口 | `python -m scinetics.benchmark` 支持查看任务、加载数据、运行已接线任务和配对核验。 |
| 本地 EvalScope | 本地 fork 固定在 `2da294f`，通用四项 quick 共 706 题通过 EvalScope 1.13.0 加载。 |
| MATH-500 quick | 100 题已完成 CPU 模拟联调，覆盖 EvalScope、M92 proxy 和数学评分器。模型侧使用固定测试回复，未产生 SFT 成绩。 |
| 科学端点 | ncRNA、GUE prom_core_notata、GUE mouse/2、GUE tf/2 沿用原版 `science.py`，共 9,235 条输入，标签覆盖已核对。三个 GUE 源端点单独作为诊断项。 |
| 双模型配对 | 已验证 100 对模拟结果的覆盖与成员匹配。缺少 review 或样本不一致时拒绝出分。 |

## 评测口径

通用四项使用 EvalScope 1.13.0，科学端点复用原版 `science.py`。请求经 M92 proxy 固定温度 0、seed 42、关闭 thinking。两份模型各用权重自带的 tokenizer 与模板，在同一冻结题集和指标口径下重新评测。GUE 源端点单独记录解析率和分数。阶段 GUE 的端点映射、聚合与指标仍待确认。

下一批真实实测从 MATH-500 quick 的 100 题开始，核对两侧逐题预测与评分覆盖后再出配对结果。其余项目按下表继续接入。

## 阶段一逐项状态

样本数沿各数据视图的冻结口径。通用项填全量评测题数。

| ID | Benchmark | 状态 | 已验证加载数 |
|---|---|---|---:|
| `P-EC-SEQ` | DeepFRI EC / SaProt-filtered | 待接入 | — |
| `P-EC-STRUCT` | DeepFRI EC / SaProt-filtered | 待接入 | — |
| `P-GO-SEQ` | DeepFRI GO / SaProt-filtered | 待接入 | — |
| `P-GO-STRUCT` | DeepFRI GO / SaProt-filtered | 待接入 | — |
| `P-LOC-SEQ` | DeepLoc / SaProt subset | 待接入 | — |
| `D-PROMOTER` | GenomicBenchmarks human_nontata_promoters | 待接入 | — |
| `D-SPLICE` | NT downstream revised splice_sites_acceptors | 待接入 | — |
| `R-NCRNA` | BEACON NoncodingRNAFamily | 已验证加载 | 2,600 |
| `R-MRL` | BEACON MeanRibosomeLoading | 已验证加载 | 7,600 |
| `M-ESOL` | SMolInstruct-ESOL | 已验证加载 | 112 |
| `M-LIPO` | SMolInstruct-Lipo | 已验证加载 | 420 |
| `R-BH` | ChemLLMBench-Buchwald-Hartwig | 待接入 | — |
| `R-SM` | ChemLLMBench-Suzuki-Miyaura | 待接入 | — |
| `X-CAPTION` | ChEBI-20 molecule captioning / MolT5 | 待接入 | — |
| `X-DDB` | DrugDiscoveryBench | 待接入 | — |
| `GUE-PD` | GUE PD | 待接入 | — |
| `GUE-CPD` | GUE CPD | 待接入 | — |
| `GUE-SS` | GUE SS | 待接入 | — |
| `GUE-TF_H` | GUE TF_H | 待接入 | — |
| `GUE-TF_M` | GUE TF_M | 待接入 | — |
| `GUE-EMP` | GUE EMP | 待接入 | — |
| `GUE-CV` | GUE CV | 待接入 | — |
| `RNA-Modif` | Modif | 已验证加载 | 1,200 |
| `RNA-APA` | APA | 已验证加载 | 49,755 |
| `M-BBBP` | Property Prediction-BBBP | 已验证加载 | 197 |
| `M-ClinTox` | Property Prediction-ClinTox | 已验证加载 | 144 |
| `M-HIV` | Property Prediction-HIV | 已验证加载 | 4,107 |
| `X-MOLECULEQA` | MoleculeQA | 待接入 | — |
| `RXN-FORWARD` | Forward Synthesis | 已验证加载 | 4,062 |
| `RXN-RETRO` | Retrosynthesis | 已验证加载 | 4,156 |
| `P-CLEAN-New` | Sequence Understanding-CLEAN EC Number New | 待接入 | — |
| `P-CLEAN-Price` | Sequence Understanding-CLEAN EC Number Price | 待接入 | — |
| `P-FOLD` | Sequence Understanding-Fold Type Prediction | 待接入 | — |
| `MP-2019` | 1D Molecule–protein interaction-PDBBindv2019 | 待接入 | — |
| `MP-BDB` | 1D Molecule–protein interaction-BindingDB | 待接入 | — |
| `PPI-Yeast` | 1D Protein–protein Interaction-Yeast | 待接入 | — |
| `PPI-Human` | 1D Protein–protein Interaction-Human | 待接入 | — |
| `PPI-PPI-Affinity` | 1D Protein–protein Interaction-PPI Affinity | 待接入 | — |
| `P-STRUCTURE-PRED` | Structure Prediction | 待接入 | — |
| `P-INVERSE` | Inverse Folding | 待接入 | — |
| `P-STRUCTURE-QA` | Structure Understanding / PFUD (ProtTex) | 待接入 | — |
| `MP-2020-3D` | 3D Molecule–protein Interaction-PDBBindv2020 | 待接入 | — |
| `G-GPQA` | GPQA Diamond | 已验证加载 | 198 |
| `G-MMLU` | MMLU-Pro | 已验证加载 | 12,032 |
| `G-IFEVAL` | IFEval | 已验证加载 | 541 |
| `G-MATH` | MATH-500 | 已验证加载 | 500 |
| `X-UNIPROTQA` | UniProtQA（BioMedGPT/OpenBioMed） | 待接入 | — |
| `X-PROTEINLMBENCH` | ProteinLMBench | 待接入 | — |
| `M3D-SMP` | QM9 / ATOM3D-SMP v0.1（Zenodo 4911142） | 待接入 | — |
| `M3D-RMD17` | revised MD17 / Figshare v4（12672038） | 待接入 | — |
| `M3D-LBA` | ATOM3D-LBA v0.1 / PDBbind 2019 refined（seq-id 30） | 待接入 | — |
| `OPI/UniProtSeq_function` | OPI/UniProtSeq_function | 已验证加载 | 4,562 |
| `OPI/UniProtSeq_go` | OPI/UniProtSeq_go | 已验证加载 | 4,562 |
