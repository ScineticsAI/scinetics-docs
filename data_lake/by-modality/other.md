# 其他模态与混合来源档案

细胞与组学、混合来源、材料、结构与复合物、模态待核来源五类的档案。各节结构同其他模态页，共用说明见[README](README.md#各页共用说明)。

## 细胞与组学数据档案

细胞、组学、实验与 run 相关来源及摘要视图，服务跨研究类型、状态与表达证据理解。

### 对象与内容

混合来源的总记录数不是细胞数；L3 已列资产是摘要，未提供逐细胞正文，p3 未导出细胞矩阵。训练用途见[能力目标](../design/design.md#科学理解目标与数据映射)，实际使用以版本绑定的条目准入与交付合同为准。

### L1 来源记录

独立模态 L1 条目数：未核。nas4-supplemental 是混合来源，不能把整组数量当作细胞数。

### L2 科学语义与证据

来源内声明、跨源候选和查询副本分别使用；最新全量证据数与覆盖未核。[证据资产与读取边界](../l2.md#现状)说明当前可作出的判断；历史数量见[盘点记录](../../archive/data/data-lake-20261115/reports/20261115-asset-inventory.md#cell)及[覆盖附件](../../archive/data/data-lake-20261115/l2-coverage.csv)。旧 COVERED 状态不证明当前全量完成。

### L3 训练条目

| 包/视图 | 条目或段数 | 训练准入 | 边界 |
|---|---|---|---|
| 细胞/实验/run 摘要 | 71,974 | 未核 | 506 run-QC未进默认混合；无逐细胞正文 |

### L4 训练交付

p3 用于稳定性与基础设施测试；所引覆盖范围只属于该冻结交付，不能与 p2 相加为独立库存。读取入口与版本文件见[交付档案](../l4.md)。

无该模态独立 coverage 行；独立交付条目数未核。明确未导出的表示见下方限制，不把来源缺行推成全库为零。

### 限制与验收边界

跨研究类型、状态与表达证据；L3 仅摘要，p3 细胞矩阵未导出。尚无同一分母的目标条目数与逐层缺口量，数量差距未核。

具体逐次观察、历史集合差异与未闭合任务见[盘点记录](../../archive/data/data-lake-20261115/reports/20261115-asset-inventory.md#cell)。资产数据合同、模型绑定、实际训练和能力收益分别验收。

## 混合来源数据档案

nas4-supplemental、w1-nonprotein 等聚合来源；具体表示与用途依各子来源和视图识别。

### 对象与内容

聚合来源可与其他模态重复引用；不能把整组记录量分配给某一模态，也不能跨行求和。训练用途见[能力目标](../design/design.md#科学理解目标与数据映射)，实际使用以版本绑定的条目准入与交付合同为准。

### L1 来源记录

| 来源 | 条目数（沿用原单位） | 登记状态 |
|---|---|---|
| nas4-supplemental | 来源目录逻辑总数 54,676,100,523<br>已登记 52,207,043,781<br>尾部2 248,250,337<br>FASTQ5已登记 candidate5-core46 1,742,295,424 | Y（candidate5-core46 已上线所列 FASTQ5；MTX 尾部2 已随 slot3 上线） |
| w1-nonprotein | 来源目录逻辑总数 391,908,165 | 部分子来源已登记（l1.csv 有 97 行旧登记 w1-nonprotein，active；聚合总量未核） |

### L2 科学语义与证据

来源内声明、跨源候选和查询副本分别使用；最新全量证据数与覆盖未核。[证据资产与读取边界](../l2.md#现状)说明当前可作出的判断；历史数量见[盘点记录](../../archive/data/data-lake-20261115/reports/20261115-asset-inventory.md#mixed)及[覆盖附件](../../archive/data/data-lake-20261115/l2-coverage.csv)。旧 COVERED 状态不证明当前全量完成。

### L3 训练条目

独立模态包的条目数及准入数：未核；混合来源需按视图区分，不能把来源表整组数当作条目数。

### L4 训练交付

p3 用于稳定性与基础设施测试；所引覆盖范围只属于该冻结交付，不能与 p2 相加为独立库存。读取入口与版本文件见[交付档案](../l4.md)。

无该模态独立 coverage 行；独立交付条目数未核。明确未导出的表示见下方限制，不把来源缺行推成全库为零。

### 限制与验收边界

逐来源拆清表示、条件及模态配对；聚合组物理重叠，不能跨行求和。尚无同一分母的目标条目数与逐层缺口量，数量差距未核。

具体逐次观察、历史集合差异与未闭合任务见[盘点记录](../../archive/data/data-lake-20261115/reports/20261115-asset-inventory.md#mixed)。资产数据合同、模型绑定、实际训练和能力收益分别验收。

## 材料数据档案

Matbench 来源中的组成、结构与性质视图，服务能量、成相及电子、光学、力学和热学理解。

### 对象与内容

L3 按来源 fold 组织替换视图；p3 提供文本化结构/组成 JSON，未表示为 ADT 张量。训练用途见[能力目标](../design/design.md#科学理解目标与数据映射)，实际使用以版本绑定的条目准入与交付合同为准。

### L1 来源记录

| 来源 | 条目数（沿用原单位） | 登记状态 |
|---|---|---|
| matbench_dielectric | 底座 4,764 | Y |
| matbench_expt_gap | 底座 4,604 | Y |
| matbench_expt_is_metal | 底座 4,921 | Y |
| matbench_glass | 底座 5,680 | Y |
| matbench_jdft2d | 底座 636 | Y |
| matbench_log_gvrh | 底座 10,987 | Y |
| matbench_log_kvrh | 底座 10,987 | Y |
| matbench_mp_e_form | 底座 132,752 | Y |
| matbench_mp_gap | 底座 106,113 | Y |
| matbench_mp_is_metal | 底座 106,113 | Y |
| matbench_perovskites | 底座 18,928 | Y |
| matbench_phonons | 底座 1,265 | Y |
| matbench_steels | 底座 312 | Y |

### L2 科学语义与证据

来源内声明、跨源候选和查询副本分别使用；最新全量证据数与覆盖未核。[证据资产与读取边界](../l2.md#现状)说明当前可作出的判断；历史数量见[盘点记录](../../archive/data/data-lake-20261115/reports/20261115-asset-inventory.md#material)及[覆盖附件](../../archive/data/data-lake-20261115/l2-coverage.csv)。旧 COVERED 状态不证明当前全量完成。

### L3 训练条目

| 包/视图 | 条目或段数 | 训练准入 | 边界 |
|---|---|---|---|
| Matbench 默认 fold0 | 未核（构建量） | 217,284 | 各 fold 为替换视图，不取 train 并集；数量来自该文件正文 |

### L4 训练交付

p3 用于稳定性与基础设施测试；下列数量只属于该冻结交付，不能与 p2 相加为独立库存。读取入口与版本文件见[交付档案](../l4.md)。

| 交付模态 | 来源 | 文档行数 | 含 EOS token |
|---|---|---|---|
| material | matbench_dielectric | 1766 | 3935007 |
| material | matbench_expt_gap | 2916 | 114855 |
| material | matbench_expt_is_metal | 3182 | 120803 |
| material | matbench_glass | 4544 | 162981 |
| material | matbench_jdft2d | 508 | 662120 |
| material | matbench_log_gvrh | 4326 | 4969498 |
| material | matbench_log_kvrh | 4326 | 4969839 |
| material | matbench_mp_e_form | 74090 | 266831092 |
| material | matbench_mp_gap | 52692 | 197630959 |
| material | matbench_mp_is_metal | 52692 | 197294295 |
| material | matbench_perovskites | 15142 | 12590252 |
| material | matbench_phonons | 851 | 886001 |
| material | matbench_steels | 249 | 31670 |

### 限制与验收边界

能量与成相、电子与光学、力学与热学；p3 材料是文本化结构/组成 JSON，非 ADT 张量。尚无同一分母的目标条目数与逐层缺口量，数量差距未核。

具体逐次观察、历史集合差异与未闭合任务见[盘点记录](../../archive/data/data-lake-20261115/reports/20261115-asset-inventory.md#material)。资产数据合同、模型绑定、实际训练和能力收益分别验收。

## 结构与复合物数据档案

结构与复合物来源及其文本正文、注释和关系视图；结构作为科学理解的输入。

### 对象与内容

结构记录、结构正文和追加段分开登记；p3 未导出蛋白/分子 3D 坐标，C 类附加段未独立导出。训练用途见[能力目标](../design/design.md#科学理解目标与数据映射)，实际使用以版本绑定的条目准入与交付合同为准。

### L1 来源记录

| 来源 | 条目数（沿用原单位） | 登记状态 |
|---|---|---|
| biolip3 | 来源目录逻辑总数 2,764,989<br>已登记 2,852,810<br>docblock 520,167 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| crossdocked2020-v1-3 | 来源目录逻辑总数 379,871,366<br>已登记 97,169,633<br>docblock 331,058,164 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| crossdocked2020-v1-3--ppiref | 来源目录逻辑总数 447,299<br>已登记 157,316<br>docblock 289,983 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| pdbbind | 来源目录逻辑总数 339,572<br>已登记 147,541<br>docblock 256,080 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| ppiref | 来源目录逻辑总数 4,543,865<br>已登记 4,763,030 | Y |
| wwpdb-mmcif | 来源目录逻辑总数 268,332<br>已登记 268,332 | Y |

### L2 科学语义与证据

来源内声明、跨源候选和查询副本分别使用；最新全量证据数与覆盖未核。[证据资产与读取边界](../l2.md#现状)说明当前可作出的判断；历史数量见[盘点记录](../../archive/data/data-lake-20261115/reports/20261115-asset-inventory.md#structure)及[覆盖附件](../../archive/data/data-lake-20261115/l2-coverage.csv)。旧 COVERED 状态不证明当前全量完成。

### L3 训练条目

| 包/视图 | 条目或段数 | 训练准入 | 边界 |
|---|---|---|---|
| wwPDB 结构 B | 257,681 | 未核 | 后续结构C段附着本包 |
| 结构/复合物/坐标 C 主带 | 62,579,913 | 未核 | 六来源账本口径；附着蛋白/化合物/结构 |
| 额外坐标 hash bands C | 103,939,389 | 未核 | 共享基础实体，来源分母不得重加 |
| PDBbind 原文注释 C追加 | 157,597 | 157,597 | 仅三硬排除；余0；T41旧HOLD全保留；追加既有结构B；不得当157597新结构加到旧包 |


关联来源包与附着视图：

| 包/视图 | 条目或段数 | 训练准入 | 边界 |
|---|---:|---:|---|
| [T44-sifts C-bound](../../archive/experiments/maps/T9-item-card/tickets/44-verified-eight-source-intake/report.md) | 242,723 | 242,723 | 附着既有PDB基础条目，原生链/区间映射，不产生新坐标或基础实体 |

### L4 训练交付

p3 用于稳定性与基础设施测试；所引覆盖范围只属于该冻结交付，不能与 p2 相加为独立库存。读取入口与版本文件见[交付档案](../l4.md)。

无该模态独立 coverage 行；独立交付条目数未核。明确未导出的表示见下方限制，不把来源缺行推成全库为零。

### 限制与验收边界

结构作为理解输入；p3 未导出蛋白/分子3D坐标，C追加段未独立导出。尚无同一分母的目标条目数与逐层缺口量，数量差距未核。

具体逐次观察、历史集合差异与未闭合任务见[盘点记录](../../archive/data/data-lake-20261115/reports/20261115-asset-inventory.md#structure)。资产数据合同、模型绑定、实际训练和能力收益分别验收。

## 模态待核来源档案

名称底表尚未核定主模态的来源集合；归入本页只表示分类未闭合。

### 对象与内容

先按来源身份和原生表示查询，再关联能力目标；未分类不等于没有数据，也不应据此推断模态。训练用途见[能力目标](../design/design.md#科学理解目标与数据映射)，实际使用以版本绑定的条目准入与交付合同为准。

### L1 来源记录

| 来源 | 条目数（沿用原单位） | 登记状态 |
|---|---|---|
| bern2 | 来源目录逻辑总数 666,999,507<br>typed/packed 51,772,324 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| bindingdb | 来源目录逻辑总数 3,237,052<br>表格底座 3,237,052 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| chebi20 | 底座 33,008 | Y |
| jglaser-binding-affinity | 来源目录逻辑总数 3,673,458<br>表格底座 3,673,458 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| lbdd | 来源目录逻辑总数 3,522,714<br>typed/packed 3,522,714 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| moltextnet | 来源目录逻辑总数 2,474,584<br>docblock 2,474,584 | Y |
| open-alphaseq | 来源目录逻辑总数 3,411,816<br>表格底座 3,411,816 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| protein-epistasis | 来源目录逻辑总数 3,971,074<br>typed/packed 3,971,074 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| proteina-training-index | 来源目录逻辑总数 67,401,532<br>表格底座 67,401,532 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| pubchem-cid | 来源目录逻辑总数 667,549,382<br>表格底座 667,549,382 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| pubchemqc-jcim2017-b3lyp | 来源目录逻辑总数 3,982,423<br>typed/packed 3,982,423 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| rna-ensembles | 来源目录逻辑总数 37,887,040<br>typed/packed 37,887,040 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-0975d15c28a0 | 来源目录逻辑总数 129,443,437<br>表格底座 129,443,437 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-10e11a844d41 | 来源目录逻辑总数 2,950,299<br>表格底座 2,950,299 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-1b5a15586ce7 | 来源目录逻辑总数 904,963,773<br>表格底座 904,963,773 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-1fd0ec1af2eb | 来源目录逻辑总数 2,962,608<br>表格底座 2,962,608 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-3361f6950cf1 | 来源目录逻辑总数 1,238,576,187<br>表格底座 1,238,576,187 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-42887feb0c12 | 来源目录逻辑总数 763,520<br>CSV底座 763,520 | Y |
| source-541cbb704438 | 来源目录逻辑总数 76,360,296<br>表格底座 76,360,296 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-545bc49813eb | 来源目录逻辑总数 1,259,666,838<br>表格底座 699,282,991<br>GO补充 560,383,847 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-88504af8f2ce | 来源目录逻辑总数 261,412<br>CSV底座 4,363  <br>新尾项257,049 | Y（既有CSV4）；新尾项12为N |
| source-995e05b92c35 | 来源目录逻辑总数 113,986<br>typed/packed 113,986 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-d5915ab673d7 | 来源目录逻辑总数 18,269,023<br>typed/packed 18,269,023 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| stitch | 来源目录逻辑总数 7,378,462,798<br>表格底座 7,378,462,798 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| uspto-rxn-interleaved | 来源目录逻辑总数 1,588,709<br>表格底座 1,588,709 | Y（l1.csv 已登记 active） |
| zinc20-2d | 来源目录逻辑总数 3,860,620,052<br>typed/packed 3,860,620,052 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| deepsol_original | 62,478 | Y（l1.csv 已登记 active） |
| rhea_reactions_20261113 | 76,020 | Y（l1.csv 已登记 active） |
| chebi_ontology_257 | 219,130 | Y（l1.csv 已登记 active） |
| sifts_chain_uniprot_20261108 | 1,045,046 | Y（l1.csv 已登记 active） |
| uniprot_idmapping_20261113 | 154,222,205 | Y（l1.csv 已登记 active） |

### L2 科学语义与证据

来源内声明、跨源候选和查询副本分别使用；最新全量证据数与覆盖未核。[证据资产与读取边界](../l2.md#现状)说明当前可作出的判断；历史数量见[盘点记录](../../archive/data/data-lake-20261115/reports/20261115-asset-inventory.md#unclassified)及[覆盖附件](../../archive/data/data-lake-20261115/l2-coverage.csv)。旧 COVERED 状态不证明当前全量完成。

### L3 训练条目

独立模态包的条目数及准入数：未核；混合来源需按视图区分，不能把来源表整组数当作条目数。

### L4 训练交付

p3 用于稳定性与基础设施测试；所引覆盖范围只属于该冻结交付，不能与 p2 相加为独立库存。读取入口与版本文件见[交付档案](../l4.md)。

无该模态独立 coverage 行；独立交付条目数未核。明确未导出的表示见下方限制，不把来源缺行推成全库为零。

### 限制与验收边界

先核实来源身份与原生表示，再归入能力目标；未核不表示没有数据。尚无同一分母的目标条目数与逐层缺口量，数量差距未核。

具体逐次观察、历史集合差异与未闭合任务见[盘点记录](../../archive/data/data-lake-20261115/reports/20261115-asset-inventory.md#unclassified)。资产数据合同、模型绑定、实际训练和能力收益分别验收。

## 文本、对话与代码数据档案

文献、科学说明、对话、代码及通用能力保留来源，服务文献证据问答、推理与通用能力保留。

### 对象与内容

L3 原生文本以引用块组织；p3 包含文献与通用回放文本。来源记录、文本块和交付文档的单位不同。训练用途见[能力目标](../design/design.md#科学理解目标与数据映射)，实际使用以版本绑定的条目准入与交付合同为准。

### L1 来源记录

| 来源 | 条目数（沿用原单位） | 登记状态 |
|---|---|---|
| HuggingFaceH4--no_robots | 已登记 9,500 | Y |
| SWE-bench--SWE-smith-py | 已登记 50,928 | Y |
| SWE-bench--SWE-smith-trajectories | 已登记 24,120 | Y |
| allenai--Dolci-Instruct-SFT | 已登记 2,152,352 | Y |
| allenai--tulu-3-sft-mixture | 已登记 939,583 | Y |
| biorxiv-abstracts-api-partial | 来源目录逻辑总数 480,700<br>已登记 480,700 | Y |
| biorxiv-europe-pmc | 来源目录逻辑总数 349,422<br>已登记 349,422 | Y |
| biorxiv-europepmc-benchmark-probe | 来源目录逻辑总数 10,082<br>已登记 10,082 | Y |
| finefineweb | 来源目录逻辑总数 521,777,947<br>已登记 521,777,947 | Y |
| fineweb-edu-sample-10bt | 来源目录逻辑总数 9,672,101<br>已登记 9,672,101 | Y |
| google-research-datasets--mbpp | 已登记 494 | Y |
| nvidia--Nemotron-Agentic-v1 | 已登记 335,142 | Y |
| open-r1--OpenR1-Math-220k | 已登记 20 | Y |
| open-thoughts--OpenThoughts-Agent-RL-5K | 已登记 10 | Y |
| open-thoughts--OpenThoughts-Agent-SFT-100K | 已登记 20 | Y |
| open-thoughts--OpenThoughts-Agent-SFT-ColdStartForRL-10K | 已登记 20 | Y |
| open-thoughts--OpenThoughts3-1.2M | 已登记 200 | Y |
| openai--grade-school-math | 已登记 7,473 | Y |
| pes2o-v3 | 来源目录逻辑总数 45,200,821<br>已登记 45,200,821 | Y |
| pmc-common-pile | 来源目录逻辑总数 4,068,867<br>已登记 4,068,867 | Y |
| pmc-oa-xml-txt-partial | 来源目录逻辑总数 318,669<br>已登记 318,669 | Y |
| pubchem-description-text | 来源目录逻辑总数 430,202<br>已登记 430,202 | Y |
| pubmed | 来源目录逻辑总数 63,797,280<br>已登记 45,369,494<br>docblock 18,427,786 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| pubmedqa_pqal | 底座 1,000 | Y |
| source-2057c99a8d47 | 来源目录逻辑总数 23,592,042<br>表格底座 23,592,042 | Y（所列标准底座已上线；非全历史目录覆盖声明） |
| source-ccf889fe6089 | 来源目录逻辑总数 1,253,230 | Y（l1.csv text/megascience，active） |
| pubmedqa_pqaa | 211,269 | N |

### L2 科学语义与证据

来源内声明、跨源候选和查询副本分别使用；最新全量证据数与覆盖未核。[证据资产与读取边界](../l2.md#现状)说明当前可作出的判断；历史数量见[盘点记录](../../archive/data/data-lake-20261115/reports/20261115-asset-inventory.md#text)及[覆盖附件](../../archive/data/data-lake-20261115/l2-coverage.csv)。旧 COVERED 状态不证明当前全量完成。

### L3 训练条目

| 包/视图 | 条目或段数 | 训练准入 | 边界 |
|---|---|---|---|
| 原生文本 A | 673,544,601 | 未核 | 块不是独立文献；含MolTextNet，不能再加迁移批次 |
| PMC-OA 文本子线 | 159,195 | 未核 | 与A来源域交叉，引用账本不可盲加 |
| T44-pubmedqa_pqaa B | 211,269 | 210,135 | a=0; b=1134; c=0；Native labels; PQA-A artificial supervision, not human-reviewed gold. Row identities distinct from native-name/sequence/body uniqueness. B/C非独立实体并集；NTacceptor定位30000及IDmapping查找154222205不计新增正文 |

### L4 训练交付

p3 用于稳定性与基础设施测试；下列数量只属于该冻结交付，不能与 p2 相加为独立库存。读取入口与版本文件见[交付档案](../l4.md)。

| 交付模态 | 来源 | 文档行数 | 含 EOS token |
|---|---|---|---|
| general_retention | fineweb-edu-sample-10bt | 9052091 | 8878081830 |
| literature | pes2o-v3 | 35799777 | 49600103458 |
| literature | pmc-common-pile | 9374297 | 33061785157 |
| literature | pubmedqa_pqal | 1438 | 137500 |

<a id="与目标的差距"></a>
<a id="未核项"></a>
### 限制与验收边界

文献证据问答、可验证推理与通用能力保留；p3 临时配比不能证明能力覆盖或均衡。尚无同一分母的目标条目数与逐层缺口量，数量差距未核。

具体逐次观察、历史集合差异与未闭合任务见[盘点记录](../../archive/data/data-lake-20261115/reports/20261115-asset-inventory.md#text)。资产数据合同、模型绑定、实际训练和能力收益分别验收。
