# 抗体数据档案

本页说明抗体相关来源、科学任务、训练条目与评测输入的当前边界。抗体范围包括抗体–抗原复合物预测、抗体生成、亲和力优化与可开发性。先从[来源档案](../datasets.md)查通用 L1，再按本页的来源、任务和评测边界使用；实际蛋白来源接入由蛋白 desk 维护。

## 对象与内容

抗体数据至少分为三类原生记录：抗体序列及天然重轻链配对、抗体–抗原结构及链注释、带 assay 条件的实验测量。VH/VL、抗原身份、PDB 与链、突变、测量名称/值/单位/条件必须保留各自语义；Kd、enrichment、ΔΔG、Tm 及聚集或非特异性读数不能合并为一个泛化的“亲和力”标签。

2026-11-16 的抗体 intake 已保存 FLAb 与 AIntibody 原件，但登记仍是 private native candidate，生产 catalog 未改变；本页把 raw、登记、转换、训练准入和评测消费分别记录。未收到本次 intake 原件的 AbBiBench、mAbs 不写成来源不存在。

## L1 来源与登记状态

L1 包含原始文件、上游发布的原生数据表和已转换但仍作为来源保存的形态；raw/未转换/已转换与登记状态分开。以下数量来自[抗体 intake 回执](../../scratch/antibody-desk/intake-20261116-r1/handoff.json)，对象数和 locator 数不是同一单位。

| 来源完整名称 | 原始内容与用途 | 形态／转换状态 | 登记状态 | 位置与当前边界 |
|---|---|---|---|---|
| FLAb | heavy、可选 light、结合、表达、稳定性、聚集、多反应性等实验子集；用于候选性质任务 | raw；已建立 native index，未接生产 reader | private native candidate；live registration pending | `/nas/nas3/users/wzc/datasets/antibody-intake-20261116-r1/flab/`；179 个保存对象、271,089,163 bytes；4,627,886 个 native locators，不是实验测量数 |
| AIntibody supplementary XLSX | 序列与 SPR/KinExA、Tm、Tagg、HIC、BVP、AC-SINS 等实验结果 | raw XLSX；已建立 native index，未接生产 reader | private native candidate；live registration pending | `/nas/nas3/users/wzc/datasets/antibody-intake-20261116-r1/aintibody/41587_2026_3238_MOESM4_ESM.xlsx`；1 个保存对象、12,633,679 bytes；217,877 个 native locators，不是测量行数 |
| AbBiBench 实验主表 | 突变序列、实验结合值、抗原和模板结构；目标为亲和力/突变效应评测 | 本次 intake 未收到原件 | 本地未形成登记候选 | 当前回执为下载失败；不能用结构分数、locator 或其他来源替代其实验主表 |
| mAbs 作者评测输入 | SAbDab2-Bench 与 Ab-FoldBench 的固定复合物、链标注、参考结构和 scorer 输入 | 本次 intake 未收到原件 | 本地未形成登记候选 | 当前回执为下载失败；作者比较口径不等于本地评测包已闭合 |
| SAbDab2、OAS paired | 抗体结构注释、VH/VL/CDR、抗原身份及天然重轻链配对 | 计划中的蛋白来源 | 由 PROT/T31 维护；本页不代替其 L1 回执 | 用于结构/生成训练支持和配对建模；完成量与 L1 状态以蛋白 desk 回执为准 |

FLAb 子集的许可边界并不统一；AIntibody 附件当前仅按内部非商业实验评测使用，不能据此推导训练授权。上述 intake 保留原始字节；生产读取仍需 DATA 完成 catalog/dispatch，不能把 native index 直接当作现有 L1 reader。

## L2 科学语义与证据

抗体任务的语义按目标分开维护：

| 任务对象 | 必要原生字段 | 当前可支持的判断 | 尚未闭合 |
|---|---|---|---|
| 序列建模与 CDR 生成 | VH/VL、天然配对、编号、CDR、样本元信息 | FLAb 中可定位到原始子集；OAS paired/SAbDab2 是计划来源 | 配对视图、抗体编号与可消费的生产字段尚未统一登记 |
| 亲和力与突变效应 | 原生抗体序列、突变/编号、抗原、assay、原值、单位和条件 | FLAb 有相关原始文件；AIntibody保留实验评测输入 | 真实 assay 字段映射和 AbBiBench 实验主表未闭合；locator 不等于测量数 |
| 可开发性 | 候选序列与 Tm、Tagg、HIC、BVP、AC-SINS、表达/聚集等读数及条件 | FLAb/AIntibody 原件提供候选入口 | 子集字段、单位、方向和序列—实验映射尚未进入生产 dispatch |
| 复合物预测 | 双方序列、链身份、assembly、共同坐标系、原子/残基映射 | FoldBench 目标表可作为评测目标入口 | 参考坐标、目标映射、模型输出格式与 scorer 绑定未闭合 |

来源内字段足以支持限定任务时，保留原值与来源定位；跨源身份、测量方向或单位未明确时保持未知或候选，不借档案整理补造科学结论。

## L3 训练条目

训练支持与评测输入分开：

- 训练支持优先考虑 SAbDab2、OAS paired 和 FLAb。当前没有抗体专属的已发布 L3 交付可供本页宣称 ready。
- AIntibody、AbBiBench 和 mAbs 按现有边界作为实验或结构评测输入，不因已保存原件而自动进入训练。
- 亲和力或可开发性测量行不自动构成已验证优化前后对；没有原生变异对时不生成“改进”标签。
- 复合物评测需要可评分的 pose/坐标目标；亲和力标量、结构接口代码或 benchmark 目标清单不能填充 pose 训练监督。

条目若后续建立，必须保留 logical ID、原生来源定位、字段/单位、task、input、target、构造方式和来源划分；构建量、训练准入量与实际消费量分别报告。具体渲染和准入遵循[训练条目契约](../training-item.md)。

## L4 训练交付与评测

当前没有抗体专属 L4 训练交付或模型消费回执。生产 catalog/reader、L3 条目、L4 编码与模型绑定分别验收；原件保存或 native index smoke call 不等于训练交付 READY。

现有 benchmark 入口如下：

| benchmark/能力 | 已有记录 | 评测边界 |
|---|---|---|
| FoldBench-AB | 目标口径为 113 个 assemblies、172 个抗体–抗原 interfaces | 这是评测目标，不是训练数量；需要参考坐标、链映射、预测文件与 scorer 的固定绑定；[FoldBench 记录](../../benchmark/tasks.md#foldbench全原子生物分子结构预测)维护通用接口 |
| SAbDab2-Bench / Ab-FoldBench | mAbs 作者比较口径为 88 与 112 个复合物 | 作者口径不等于本地固定评测包；原件、版本、成员和 scorer 仍需回执 |
| AbBiBench | 当前分析记录其实验主表下载失败 | 不以结构分数、通用 PDBbind 或 locator 替代结合测量 |
| AIntibody | 1 个 XLSX 原件，12,633,679 bytes | 保留 SPR/KinExA 与可开发性 assay 的原生字段和条件；locator 不作为测量数量 |

## 使用方式与限制

从[抗体 benchmark 缺口与补料建议](#抗体-benchmark-数据缺口与补料建议)了解来源选择与任务关系；从[抗体 intake 回执](../../scratch/antibody-desk/intake-20261116-r1/handoff.json)和[登记候选](../../scratch/antibody-desk/intake-20261116-r1/registration-candidate.json)了解当前保存与登记边界。蛋白来源下载、保全、蛋白 L1 与结构生产由 PROT/T31 负责；非蛋白 catalog/reader 由 DATA 按既有边界接收。

本页仅记录内部非商业研究资产和当前可作出的限定判断，不授权下载、训练、推理、重构或修改其他 desk 的运行任务。所有数据层级、准入与交付状态都以对应 manifest、登记表和消费回执为准；本页未核验的全局覆盖不写成零。

## 抗体 benchmark 数据缺口与补料建议

观察时间：2026-11-16 UTC。针对 FoldBench-AB、SAbDab2-Bench/Ab-FoldBench、AbBiBench 和 AIntibody，建议优先补抗体专属结构注释、天然重轻链配对、实验结合测量和可开发性数据。现有 wwPDB、UniProt、BioLiP、PDBbind 可继续复用；具体补料如下，均为建议，尚未执行下载或接入。

### 现有供给与缺口

本地依据为[蛋白档案](protein.md)、[来源总表](../datasets.md)、[FoldBench 记录](../../benchmark/tasks.md#foldbench全原子生物分子结构预测)和[蛋白来源评估](../../archive/experiments/maps/T31-pdb-verifiable-spatial-tasks/tickets/06-source-assessment/assessment.md)。这些记录没有列出 SAbDab/OAS/AbBiBench/AIntibody/FLAb 的专项接入；这表示现有登记的缺口，不断言其他个人目录没有数据。

FoldBench 的 `/nas/nas3/users/wzc/datasets/foldbench/raw/20261105-4273f6877d82bd0b2fa476d1b2f34d121cbccc70/` 已有 README、SOURCE.json 和目标 CSV；SOURCE 明确记为目标 ID 清单，结构计划复用 wwPDB L1。现有目标表包括 113 个组装体、172 条抗体–抗原界面；不是 172 个独立抗原。2026-10-29 的 benchmark 文档另记官方完整参考包未落盘，不以这条旧记录推断所有 PDB 坐标都缺失。

| 对应任务 | 已有供给 | 具体缺口 | 补齐方向 |
|---|---|---|---|
| FoldBench-AB / 新复合物预测 | wwPDB、目标 ID 与界面链清单 | 可直接消费的抗体实例视图、VH/VL/抗原身份、作者实际参考结构和评测输入 | SAbDab2 注释与 ML 数据；mAbs 作者固定评测包 |
| 抗体序列建模与 CDR 生成 | 通用蛋白序列及注释 | 天然 VH–VL 配对、抗体编号/CDR 与构型信息 | OAS paired；SAbDab2 |
| AbBiBench / 亲和力排序 | 通用蛋白与相互作用来源 | WT/突变抗体对应的实验结合值、抗原身份和 assay 语义 | AbBiBench 实验表；SKEMPI2、AB-Bind |
| AIntibody / 生成抗体的功能与开发性 | 结构、通用蛋白性质来源 | 同批候选的实验结合、表达相关性质、稳定性、聚集及非特异性读数 | AIntibody 补充实验表；FLAb |
| 特异性与失败识别 | 结构评测可用错配抗原/突变 decoy | 跨抗原、实验确认的非结合及失败样本 | 保留 AIntibody 实验失败及检测条件；后续另选真实结合筛选数据，不能把合成 decoy 当实验阴性 |

现有蛋白档案还记录 p3 主要交付蛋白文本，未交付蛋白 3D 坐标；FoldBench 文档记录当前 2B 缺结构输出适配。结构表示、训练交付及模型输出接口是独立的工程缺口，补入来源数据后仍需分别处理。

### 可下载补入的来源

| 优先级与来源 | 具体下载入口及内容 | 补什么、怎样使用 |
|---|---|---|
| 优先：SAbDab2 | [官方下载](https://sabdab.opig.stats.ox.ac.uk/downloads)、[ML 数据发布](https://zenodo.org/records/20083994)：抗体实例、VH/VL/CDR、抗原身份、IMGT 编号、mmCIF 和配套 CSV。[字段说明](https://sabdab.opig.stats.ox.ac.uk/about) | 把已有通用结构转成抗体可用视图；作者已有训练部分可供结构/生成训练，测试部分保持评测用途。CC BY 4.0。优先注释和作者 ML 发布，不要求重下整个 PDB。 |
| 优先：OAS paired | [配对数据入口](https://opig.stats.ox.ac.uk/webapps/oas/oas_paired)、[官网](https://opig.stats.ox.ac.uk/webapps/oas/)：天然重轻链配对、序列、编号和样本元信息，CSV.gz | 供抗体序列 CPT、配对建模和 CDR 生成。CC BY 4.0；通常没有抗原和实验亲和力，不能直接生成特定抗原结合标签。unpaired 可作为后续扩大序列量的来源。 |
| 优先：AbBiBench 实验主表 | [作者 HF 数据仓库](https://huggingface.co/datasets/AbBibench/Antibody_Binding_Benchmark_Dataset)、[代码](https://github.com/MSBMI-SAFE/AbBiBench)：突变序列、实验结合值、抗原和模板结构 | 用于离线亲和力排序评测。[论文 v3](https://arxiv.org/abs/2506.04235v3)报告 216,560 条实验测量、13 个抗体、9 个抗原；直接 Kd 与 enrichment assay 分开表达。CC BY 4.0。部分复合物模板为预测结构。 |
| 优先：FLAb | [作者 data 目录](https://github.com/Graylab/FLAb/tree/main/data)：heavy、可选 light、fitness 和实验元信息，涵盖结合、表达、热稳定、聚集、多反应性、免疫原性、药代 | 补多目标性质监督；按具体实验数据集保留单位、方向及原有用途。合集按子集列许可，不统一假定一种许可。 |
| 优先：mAbs 固定评测输入 | [作者 GitLab](https://gitlab.doc.ic.ac.uk/sormanni-lab/cofolding-benchmarking)：SAbDab2-Bench 88 个、Ab-FoldBench 112 个复合物，参考 PDB、序列、链标注、错配抗原模板及各模型逐 seed/sample 指标 | 供新旧复合物上的统一评测和基线比较；[论文数据声明](https://doi.org/10.1080/19420862.2026.2760737)。完整预测 CIF 另在 [Zenodo](https://zenodo.org/records/22874923)，可后补。Ab-FoldBench 重建自 FoldBench，分别保存其原协议。 |
| 优先：AIntibody 实验表 | [Supplementary Data XLSX](https://static-content.springer.com/esm/art%3A10.1038%2Fs41587-026-03238-6/MediaObjects/41587_2026_3238_MOESM4_ESM.xlsx)：输入序列、SPR/KinExA、Tm、Tagg、HIC、BVP、AC-SINS 及序列–结果映射；作者附件响应头为 12,633,679 bytes | 供前瞻实验结果回顾和开发性评测；[论文](https://www.nature.com/articles/s41587-026-03238-6)。其挑战围绕特定 SARS-CoV-2 RBD，不能外推为跨抗原结果。实验失败按原检测条件表达。 |
| 后续：SKEMPI2 | [官方 CSV](https://life.bsc.es/pid/skempi2/database/download/skempi_v2.csv)、[官网](https://life.bsc.es/pid/skempi2/)：突变、WT/突变体结合常数、部分动力学/热力学数据和实验条件 | 补突变效应监督；不是抗体专属库。现有蛋白来源评估已列为第二批，T31 下载票尚未执行该项。优先小型 CSV，坐标复用已有 PDB；CC BY 4.0。 |
| 后续：AB-Bind | [作者实验 CSV](https://github.com/sarahsirin/AB-Bind-Database/blob/master/AB-Bind_experimental_data.csv)：抗体–伙伴、PDB/链、Mutation、实验 ΔΔG 和 assay 条件 | 抗体聚焦的小型突变效应来源；实验数据与计算评分分别保存。页面未见明确整体数据许可，保留原发布说明。 |

AbBiBench [突变体结构包](https://zenodo.org/records/17517689)由 FoldX buildModel 生成，是建模结构；应排在实验表之后。它与实验标签的新增价值不同，不能登记为新增实验结构。

### 首批建议与入库内容

建议并行准备两组：训练支持先接 SAbDab2、OAS paired、FLAb；评测支持先接 AbBiBench 实验表、mAbs 作者参考输入和 AIntibody XLSX。之后接 SKEMPI2、AB-Bind 小型实验表。先做可读的原生数据接入，沿用来源已有字段和既有划分，不将 benchmark 测试题与答案用作训练样本。

入库分别保留三种原生记录：序列/天然配对，抗体–抗原结构/链注释，以及 assay 测量。最低有用字段是 VH/VL、抗原身份/序列、PDB 与链、突变、实验量名/值/单位/条件。Kd、enrichment、ΔΔG、Tm 等保留各自语义，不汇成一个泛化的“亲和力”标签。

本报告为资料调查与补料建议，没有执行数据下载或修改运行任务。外部下载入口由研究子代理 `/root/antibody_data_sources` 查阅；主会话读了本地登记与 FoldBench SOURCE，并交叉读取部分官方网页。论文/仓库的规模数字按发布者口径引用，不是本地入库量。实际蛋白数据接入归蛋白 desk/T31，本页不替其建立下载票、修改 map 或生产数据。
