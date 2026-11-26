# 1125-01 文献标签定义（供执行，不需要生物背景）

本页把文献标签写成“看到什么就标什么”的判断规则。**领域表述由 AI 起草，尚未经生物背景人员核对**，wzc 复核前视为草案；遇到规则判不了的文章，不要自己发明规则，记下编号和原因交给 wzc。

## 1. 要标哪些标签，各用来做什么

| 标签 | 是否需要重新打标 | 用来做什么 |
| --- | --- | --- |
| `focus`（研究对象，多值） | 不需要，沿用已有结果；新来源或小模型预测时按本页规则 | 选文献时按研究对象分层，避免某一类被淹没 |
| `layer`（层，单值：M/C/P/O） | 不需要打标，由 `focus` 按第 3 节规则**机械换算** | 每个来源内按层定抽样比例 |
| `goal`（目标能力，多值，15 项） | 已有结果保留 15 项，**删掉另 7 个扩展值**（第 4 节） | 在来源预算不变时，让带能力编号的文献更可能被选入，使选文偏向评测方向（倍数由 wzc 定） |
| `text_depth` | 不扩量 | 只在核对截断和装包时用，不参与选文 |
| 实体提及加规范编号 | **本轮不做**，等 wzc 决定 | 做“文献加实体”交错文档 |

## 2. `focus`：这篇文章在研究什么对象

判断方法：只看标题和摘要（输入若有正文，先看开头段落），问“这篇文章的实验或分析，**主要在研究什么**”。每个取值都要在文中能指出一句依据；只在背景里提一句的不算。可以多选，`unknown` 不与其他取值并存。

| 取值 | 什么时候标 | 常见线索词 |
| --- | --- | --- |
| `protein` | 研究蛋白质、酶、抗体、受体的序列、结构、功能或突变 | protein, enzyme, kinase, receptor, antibody, mutant, 氨基酸 |
| `small_molecule` | 把化合物、药物、代谢物、配体本身当对象：合成、性质、活性、反应 | compound, drug, inhibitor, ligand, synthesis, IC50 |
| `dna` | 基因组、基因、基因变异、调控序列、测序 | genome, gene, variant, SNP, promoter, GWAS, sequencing |
| `rna` | 转录本、mRNA、miRNA、lncRNA、剪接、翻译 | RNA, transcript, splicing, miRNA, translation |
| `omics_cell` | 单细胞或大规模测量：表达谱、蛋白组、代谢组、空间组学 | single-cell, RNA-seq, proteomics, atlas |
| `materials` | 材料的结构与性质（金属、聚合物、半导体、催化剂） | alloy, polymer, thin film, semiconductor |
| `cell_organism` | 细胞、组织、动物、植物、微生物水平的生物学 | cell line, mouse, tumor, bacteria, plant |
| `clinical_population` | 患者、人群、临床试验、流行病学 | patients, cohort, trial, prevalence |
| `computational_method` | 文章的主体是新的计算工具、算法或模型 | we propose, algorithm, deep learning, software |
| `non_life` | 与生命科学无关 | 数学、物理、社会科学等 |
| `unknown` | 输入太短，或只有参考文献、版权声明等，看不出对象 | — |

边界约定：
- 研究一个蛋白在小鼠里的作用：`protein` 与 `cell_organism` 都标。
- 临床研究提到药物但研究的是患者疗效：只标 `clinical_population`；只有把药物的化学性质、活性本身当对象才加 `small_molecule`。
- 综述按其综述的对象标，不因为“综述”本身标 `computational_method`。
- 输入是参考文献列表的切片：标 `unknown`，不要从引用的题名猜。

## 3. `layer`：由 `focus` 机械换算（不需要判断）

按下面顺序取第一条命中的：
1. `focus` 含 `protein`、`small_molecule`、`dna`、`rna` 任一 → **M**（分子层）
2. 含 `omics_cell` 或 `cell_organism` → **C**（细胞与生物体层）
3. 含 `clinical_population` → **P**（临床与人群层）
4. 其余（只有 `materials`、`computational_method`、`non_life`、`unknown`）→ **O**（其他）

M 优先，所以一篇既研究蛋白又属于临床的文章归 M。这是有意的设定，请不要按个人理解改顺序。

已有一个数：把审核稿附录 A 的 48 条盲标 `focus` 与模型 `focus` 各按此规则换算后，`layer` 一致 43/48（89.6%）。2 条无可用回执计为不一致，3 条层不同（L03899、L05011、L09142）。盲标参考尚未经人工裁决，n 很小。

## 4. `goal`：这篇文章为哪项评测能力提供了依据

只保留 15 项能力编号，没有匹配就留空。能力含义见 [1113-01 技术参考](../B-20261113-01/technical-reference.md)。判断规则：文中必须有**明确的结果或数据**直接对应该能力，只是泛泛提到该主题不算。

| 编号 | 要看到什么 | 常见线索词 |
| --- | --- | --- |
| `D1` | 找出或验证启动子、增强子等调控元件 | promoter, enhancer, regulatory element |
| `D2` | 剪接位点、序列功能边界 | splice site, exon, boundary |
| `D3` | RNA 结合蛋白、翻译调控 | RNA-binding, translation efficiency |
| `P1` | 某蛋白或酶的功能、催化活性、功能注释 | enzyme activity, EC number, GO term |
| `P2` | 蛋白的亚细胞定位、溶解性 | localization, solubility |
| `P3` | 突变对蛋白功能或适应度的影响 | mutation effect, fitness, deep mutational scanning |
| `C1` | 化合物的物理化学性质（溶解度、亲脂性等） | solubility, logP, property prediction |
| `C2` | 化合物的毒性或生物活性 | toxicity, bioactivity, IC50, inhibition |
| `C3` | 反应条件与产率 | reaction yield, conditions |
| `S1` | 跨研究或跨样本识别细胞类型 | cell type annotation, atlas |
| `S2` | 区分疾病或刺激状态 | disease state, perturbation response |
| `S3` | 以表达数据为证据回答细胞问题 | expression-based, marker genes |
| `M1` | 材料的能量、相稳定性 | formation energy, phase stability |
| `M2` | 材料的电子、光学性质 | band gap, optical |
| `M3` | 材料的力学、热学响应 | strength, thermal conductivity |

**删掉 7 个扩展值**（`clinical_outcomes`、`diagnostic_performance`、`molecular_mechanism`、`research_methods`、`physiology_behavior`、`clinical_process`、`other`）。理由：它们不对应任何评测方向，选文献时没有用途；审核稿里 L05864、L03899 的分歧恰恰来自 `molecular_mechanism` 与 `C2` 的重叠。已有结果里的扩展值直接去掉，不用重跑；去掉后文章没有 15 项里的值就是空。

## 5. 做事顺序与停止条件

主线是训练小模型打标，DeepSeek 只提供训练标签和作对照。

1. 用第 3、4 节把已有的万条试跑和十万条台账转成新口径（只做删除与换算，不重新调用模型），报告各来源 `layer` 和 `goal` 分布。
2. 调研现有的小型文本分类或打标模型（参数量一般在几亿以内），选一到两个候选，连同依据和 GPU 预算先报 wzc 确认。
3. 在已有标签上训练，输入用与大模型相同的文本片段；只预测 `focus`（再换算 `layer`）和 `goal` 的 15 项。
4. 补盲评：按 `layer` 分层抽样，样本量由 why 先估算再与 wzc 商定；参考标签由与模型隔离的人工独立标出，规则判不了的条目单列给 wzc。
5. 用盲评样本评小分类器，同时评 DeepSeek 作对照，不用两者互相一致当准确率。

**采用条件（草案，运行前由 wzc 确认或改，运行后不得改）**：小分类器的 `layer` 准确率置信区间下界不低于 0.80，且不比 DeepSeek 低超过 3 个百分点。条件不满足就保留“只标优先子集”或“不扩”的结论，如实写入报告。以上两个数是我的设定，没有实测依据。
