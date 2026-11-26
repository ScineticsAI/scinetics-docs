# 当前 L3 清单交接快照

观察时间：2026-11-17T03:09:43.023450+00:00。本附件是任务B-20261117-01的输入快照，不代替各生产manifest；只汇总现成台账和回执，没有重扫正文。

## 数量口径

- 基础台账的统计时点为2026-11-13；本轮任务回执主要为2026-11-16，接收截至2026-11-17。
- 基础package行中有token_count的项目账面相加约1.2375T；混合估算、精确值、替换/附加视图，另有未计数项目。它不是独立样本并集，也不是已编码/可训练总量，不能以它作为过滤保留率的精确分母。
- T39三类1D全量L4为18,900,448条/2,187,751,651 input tokens/889,932,686 supervised tokens；DNA SFT为2,061,943条/592,208,919 input/35,797,608 supervised；T44为20,000条/2,133,623 input/509,738 supervised。三者输入token合计2,782,094,193，监督926,240,032；不包含RNA及历史L4。
- RNA五个资产行合计863,467条；MRL和CRI-Off已有L4报告，不能说全部RNA已编码。蛋白规则51,836条仅staging且复核合同失败。
- T39按权威delivery-overrides.json选择任务；9,618,568条属于未分类或方向待定，不计明确能力覆盖。不要改写现有L4正文。
- SMILES/SELFIES、实体多视图、原文与交错文献、CPT/SFT重复曝光、构象与独立分子分别记账。下表不提供全表总和。

## 基础包

| 包 | 条目数 | 台账tokens | token精度 |
|---|---:|---:|---|
| 原生文本 A | 673544601 | 618431563997 | 估计 |
| PMC-OA 文本子线 | 159195 | 未知 | 未测 |
| 蛋白 B（含T10替换） | 150006383 | 147519553080 | 估计；分项相加 |
| 化合物 B（含T15替换） | 124637872 | 59932804628 | 估计；旧基础+扩展近似 |
| 基因/RNA B（合并后） | 38845693 | 16955849639.851234 | RNA估计+gene/Rfam精确；子集偏差未定 |
| wwPDB 结构 B | 257681 | 3945845288 | 精确 |
| ZINC20 B | 1884016434 | 295600000000 | 估计；原报告四舍五入 |
| 小分子/数值刻面 T11 | 398296 | 未知 | 未测 |
| 细胞/实验/run 摘要 | 71974 | 75525251 | 精确 |
| 结构/复合物/坐标 C 主带 | 62579913 | 31483753553 | 估计 |
| 额外坐标 hash bands C | 103939389 | 59561685137 | 估计 |
| 关系/测量 B+C | 498764 | 3374929014 | 估计；组件统计非去重并集 |
| QM 构象 C | 1211861 | 474718346 | 估计 |
| Reactome BioPAX/图扩展 | 0 | 0 | 精确 |
| 定义 B / 注释 C | 132942 | 未知 | B精确30379551；B+C原报告精确计数约71.4M（取整） |

完整基础台账及附加/子项见 l3-base-ledger.csv，保留原有overlap、evidence、as_of_utc等字段；旧台账Txx是旧票标签，不等同于当前map同号任务。

## 近期任务资产

| 资产 | 记录数 | 状态 | 计量边界 |
|---|---:|---|---|
| T39-molecule-smiles | 9,407,182 | L3_CANDIDATE_L4_ENCODED | SMILES/SELFIES平行表示，不计独立实体增量 |
| T39-molecule-selfies | 9,425,897 | L3_CANDIDATE_L4_ENCODED | 同上 |
| T39-interaction-1d | 67,369 | L3_CANDIDATE_L4_ENCODED | 以上三项合计18900448条，2187751651 input/889932686 supervised tokens，不能将合计再加一遍 |
| T36-protein-1d | 3,009,742 | STAGING | 来自现成生产manifest汇总，待任务/监督接口 |
| T36-protein-3d | 1,272,911 | STAGING_LEGACY_3D | 旧结构码不当ADT |
| T39-molecule-3d | 390,928 | FIXED_ROW_REFERENCE | 缺旧码输出decoder与9B监督合同 |
| T39-interaction-3d | 18,013 | FIXED_ROW_REFERENCE | 缺逐ID配对的ADT/蛋白特征 |
| T45-DNA-SFT | 2,061,943 | L3_CANDIDATE_L4_ENCODED | 替代早期117097子集；L4 592208919 input/35797608 supervised |
| T45-RNA-MRL | 76,319 | L3_CANDIDATE_L4_REPORTED | T45报告全量L4；按既有batch manifest消费 |
| T45-RNA-structure | 81,854 | L3_CANDIDATE | 无当前全量L4完成回执 |
| T45-RNA-degradation | 1,920 | L3_CANDIDATE | 五通道目标不能乘五冒充实体量 |
| T45-RNA-seven-endpoints | 689,151 | L3_CANDIDATE | SSI/SPL/APA/ncRNA/Modif/PRS/CRI-On；无当前全量L4完成回执 |
| T45-CRI-Off | 14,223 | L3_CANDIDATE_L4_REPORTED | L4 1267691 input/569181 supervised，bus1477 |
| T44-molecule-rule | 20,000 | L3_CANDIDATE_L4_ENCODED | L4 2133623 input/509738 supervised；旧文本基线不是生产token数 |
| T43-protein-rule | 51,836 | STAGING_REVIEW_FAIL | 45453功能+6383设计；Spec/Code指出L1绑定合同未满足；不能列正式READY |
| T46-molecule-3d-MMFF94 | 17,379,884 | EXISTING_TASK_DELIVERY | 1043372466 input tokens；构象→来源计算能量，不等于结构生成，可能与基础实体重叠 |

逐项绝对路径或仓库相对证据路径见 l3-task-inventory.csv；相对路径基准为 /nas/nas8/users/wzc/docs。文件中未知值保留未知，不能补零。

## 必须保留的能力

BioMatrix能力基线：分子名称/性质/描述双向/反应正逆/编辑优化/约束生成/问答/3D生成；蛋白功能注释/序列设计/结构理解/逆折叠与结构输出；1D/3D相互作用。另列DNA、RNA、定量化学、细胞组学、材料、科学推理与通用能力扩展。结构输出缺口不能靠多算输入构象掩盖。

## yjx既有预算参考

原四类53.978843793B，经Qwen3.5转换并取train为54.008122805B，加核酸15.141396178B，最终69.149518983B。不是已证实同一300B集合直接删到70B。旧配额：文本15B（PMC9B/Edu2B/四网页领域各1B）；蛋白15B（A6B/C3B/D2B/E约0.013B/余量B）；分子15B（严格键融合、描述/DFT优先、骨架分层）；跨实体约9B，另加DNA/RNA。完整规则在yjx自己的CPT_CORPUS_PROCESSING_GUIDE.md第3节。

当前缺口：旧结构输出decoder、交互ADT/蛋白特征配对、TRAIN新SFT loader适配回执。DNA CPT另有TRAIN报全N训练窗口问题，不能把旧片段级non_n过滤当作最终窗口排除；设计新配方时显式处理，不修改在跑训练。
