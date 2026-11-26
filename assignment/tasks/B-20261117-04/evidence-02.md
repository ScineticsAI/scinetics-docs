# 抗体能力缺口 → DATA 接收 decision

观察时点：2026-11-17；本文件只记录对 `scratch/desk/modality-gaps-20261117/antibody.md` 的一次分析交接，不启动下载、L1/L3/L4 生产、训练、推理或新 ticket。

## 接收结论

DATA 可接收本次抗体能力缺口判断。已有原件、结构目标和接口报告与“可训练/可消费”分开；不把 locator、文件行、结构接口代码或 benchmark 目标清单当成监督数量。蛋白来源下载、保全和蛋白 L1 继续归 PROT/T31；非蛋白来源的生产 catalog/reader 由 DATA 按既有边界决定。

## 按 benchmark 的输入—目标边界

| benchmark/能力 | 需要的输入 | 目标/测量 | 已有产物 | 未闭合项与接收判断 |
|---|---|---|---|---|
| FoldBench-AB；抗体–抗原复合物预测 | 双方序列与链身份、assembly/chain 映射、共同坐标系、固定目标与参考结构 | 可评分的复合物 pose/坐标及链级结构指标；不是亲和力标量 | FoldBench 目标口径为 113 assemblies/172 interfaces；已有目标清单和 wwPDB 复用入口；T46-09 已整理结构输入/输出接口边界 | 任务级 assembly/pose 目标、链/残基/原子映射、预测文件到 scorer 的输出合同和当前模型消费仍未闭合。172 interfaces 不是训练量，不用 FLAb/AIntibody 填 pose 监督。 |
| SAbDab2-Bench / Ab-FoldBench；结构复合物评测 | 固定 benchmark 复合物、双方链/序列、参考坐标、作者协议与 scorer 绑定 | 复合物结构/界面评测；重建的 mAbs 输入与原始 FoldBench 目标不能混作一个分母 | T46-09 可作为接口证据；mAbs 记录的 112 Ab-FoldBench + 88 SAbDab2-Bench = 200 complexes 只作为作者比较口径 | mAbs 作者参考输入当前下载失败；本地没有可消费的固定评测包回执。需先获得原件及版本/成员/scorer 绑定，不能由 200 complexes 推出本地已闭合。 |
| AbBiBench；亲和力/突变效应排序 | 原生 VH/VL（若提供）、抗体编号与变异、抗原身份、assay 条件、measurement type、原值与单位 | 实验结合值/突变效应排序；Kd、enrichment 等保持各自语义 | 当前分析记录 AbBiBench 下载失败；没有本地实验主表可消费 | 缺原生实验表和字段映射，不能用结构分数、locator 或通用 PDBbind 记录代替。当前不新增下载票；DATA 仅接收为未闭合评测输入。 |
| AIntibody；功能与可开发性 | 输入候选序列及序列—实验结果映射；保留 assay/条件 | 实验结合（如 SPR/KinExA）以及 Tm、Tagg、HIC、BVP、AC-SINS 等可开发性读数 | 已有 1 个 XLSX、12,633,679 bytes；native index 有 217,877 locators | locator 含表头/XML/附件定位，不是实验测量数；生产 catalog/reader dispatch、真实 assay 字段映射和任务消费仍未闭合。不能把文件行数或 locator 数写成标签数。 |
| 抗体生成/亲和力优化/可开发性训练支持 | 天然或设计 VH/VL、抗原/条件、原生目标序列或变异对，以及对应实验属性 | 生成目标、优化前后对、结合/表达/稳定性/聚集/非特异性等原生测量 | FLAb 已有 179 objects、271,089,163 bytes；native index 有 4,627,886 locators；AIntibody 原件可作评测输入 | FLAb/AIntibody 原件尚未按真实 assay 字段接入生产 dispatch；属性测量行不自动构成已验证优化对，未测样本不造改进标签。SAbDab2/OAS paired 仍缺完成回执，VH/VL 配对视图未闭合。 |

## 可推进的既有入口

- `maps/T31-pdb-verifiable-spatial-tasks/tickets/09-antibody-sources/ticket.md`（T31-09，RUNNING）：现有 SAbDab2/OAS paired 下载、原件保全、manifest/SHA 和蛋白 L1 原生容器契约。当前阻塞是没有观察到完成回执（run-id、实际字节、manifest/SHA、L1 receipt）；本次不重启、不修改该票。
- `maps/T46-data-capability-inventory-20261117/tickets/02-molecule-protein/report.md`（T46-02，resolved）：已有 FLAb/AIntibody 原件与 locator 的数量和边界；报告已明确生产 catalog/reader、科学测量字段和 L3/L4 未闭合。
- `maps/T46-data-capability-inventory-20261117/tickets/09-structure-output-contracts/report.md`（T46-09，resolved）：已有 FoldBench 目标口径、结构输入消费与结构输出/pose 合同缺口；可作为后续接口决策入口，不重开 T46。
- `scratch/antibody-desk/intake-20261116-r1/{handoff.json,registration-candidate.json,manifest.jsonl}`：FLAb/AIntibody 原件及 native index 的现有回执；只证明原件/索引交付，不证明 assay 归一化或生产消费。

## 具体阻塞

1. SAbDab2/OAS：T31-09 没有完成回执，因此天然配对、抗体编号/CDR/抗原视图和蛋白 L1 接入均不能写成已完成。
2. AbBiBench/mAbs：当前没有成功下载/固定输入回执，实验结合主表和作者评测包不可消费。
3. FLAb/AIntibody：原件存在，但 locator 不是测量数；需要生产 catalog/reader dispatch 和 assay 字段映射，之后才能分别判断 L1、原生监督和 benchmark 消费状态。
4. 复合物评测：FoldBench/SAbDab2-Bench/Ab-FoldBench 的目标清单、参考坐标、链映射、模型输出文件与 scorer 绑定未闭合；亲和力/可开发性表不能填 pose 监督。

本次 decision 只将上述状态和既有入口交给 DATA；没有授权 DATA 或本 desk 在本轮启动下载、接入、重构、训练、推理或额外审计。
