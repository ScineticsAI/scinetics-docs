# 科学核心表：运行器兼容输入

人读正本见[科学核心候选](../../../benchmark/core-benchmark-v1.md)。此路径由 scinetics.benchmark_catalog 硬编码读取，仅保留同一表的解析字段；不是另一个人读目录入口。修改表行时同步正本并用原解析器核对。

## 表1：完整 benchmark 表

| ID | 模态 | 能力 | benchmark | 任务类型 | 指标 | 评测量 | 是否理解类 | 是否3D | 协议状态 |
|---|---|---|---|---|---|---|---|---|---|
| P-EC-SEQ | 蛋白 | 序列→EC多标签 | DeepFRI EC / SaProt-filtered | 多标签分类 | Fmax | test 1,604；序列/结构视图共用分母 | 是 | 否 | 未核 |
| P-EC-STRUCT | 蛋白 | 序列+结构→EC多标签 | DeepFRI EC / SaProt-filtered | 多标签分类 | Fmax | test 1,604；与序列视图同集 | 是 | 是（结构输入） | 未核 |
| P-GO-SEQ | 蛋白 | 序列→GO-MF多标签 | DeepFRI GO / SaProt-filtered | 多标签分类 | Fmax | test 3,350；GO-MF；序列/结构视图同集 | 是 | 否 | 未核 |
| P-GO-STRUCT | 蛋白 | 序列+结构→GO-MF多标签 | DeepFRI GO / SaProt-filtered | 多标签分类 | Fmax | test 3,350；与序列视图同集 | 是 | 是（结构输入） | 未核 |
| P-LOC-SEQ | 蛋白 | 序列→亚细胞定位 | DeepLoc / SaProt subset | 分类 | accuracy (official code; macro-F1 not implemented) | test 2,747 | 是 | 否 | 未核 |
| D-PROMOTER | DNA | 识别启动子窗口 | GenomicBenchmarks human_nontata_promoters | 分类 | accuracy; official examples also report F1 | test 9,034（v0） | 是 | 否 | 未核 |
| D-SPLICE | DNA | 识别剪接受体上下文 | NT downstream revised splice_sites_acceptors | 分类 | MCC/F1 family from T14; exact task scorer pending | test 3,000（上游报告） | 是 | 否 | 未核 |
| R-NCRNA | RNA | 识别非编码RNA家族 | BEACON NoncodingRNAFamily | 分类 | Accuracy（本地登记）；正式实现未核 | 本地BEACON历史请求2,600；正式split分母未核 | 是 | 否 | 未核 |
| R-MRL | RNA | 理解UTR及翻译调控 | BEACON MeanRibosomeLoading | 回归 | Pearson r²（本地登记）；不是决定系数R² | 本地BEACON历史请求7,600；正式split分母未核 | 是 | 否 | 未核 |
| M-ESOL | 分子/反应 | 预测实验水溶性 | SMolInstruct-ESOL | 回归 | RMSE + num_all/num_no_answer/num_invalid | 本地test 112 | 是 | 否 | 未核 |
| M-LIPO | 分子/反应 | 预测实验脂溶性 | SMolInstruct-Lipo | 回归 | RMSE + num_all/num_no_answer/num_invalid | 本地test 420 | 是 | 否 | 未核 |
| R-BH | 分子/反应 | 反应及条件→高产率类别 | ChemLLMBench-Buchwald-Hartwig | 分类 | classification accuracy; five runs mean/std | test 100；validation 30（各数据集） | 是 | 否 | 未核 |
| R-SM | 分子/反应 | 反应及条件→高产率类别 | ChemLLMBench-Suzuki-Miyaura | 分类 | classification accuracy; five runs mean/std | test 100；validation 30（各数据集） | 是 | 否 | 未核 |
| X-CAPTION | 跨模态 | 分子→功能描述 | ChEBI-20 molecule captioning / MolT5 | 描述生成/理解诊断 | BLEU-2/4、ROUGE-1/2/L、METEOR、Text2Mol | 本地test 3,300；本地总33,008/论文总33,010须区分 | 部分：文本相似度只作诊断 | 否 | 未核 |
| X-DDB | 跨模态 | 工具与独立证据约束工作流 | DrugDiscoveryBench | 工具执行/工作流 | reward 0–100；criterion明细；聚合未核 | README 82个eval-only任务；实际评分分母未核 | 工作流，非纯理解 | 依任务，未核 | 未核 |
| GUE-PD | DNA | 启动子检测 | GUE PD | 分类 | MCC×100 | 单显示项未知；28个源端点共81,156请求，禁止除以7 | 是 | 否 | 未核 |
| GUE-CPD | DNA | 核心启动子检测 | GUE CPD | 分类 | MCC×100 | 单显示项未知；28个源端点共81,156请求，禁止除以7 | 是 | 否 | 未核 |
| GUE-SS | DNA | 剪接位点分类 | GUE SS | 分类 | MCC×100 | 单显示项未知；28个源端点共81,156请求，禁止除以7 | 是 | 否 | 未核 |
| GUE-TF_H | DNA | 人转录因子结合预测 | GUE TF_H | 分类 | MCC×100 | 单显示项未知；28个源端点共81,156请求，禁止除以7 | 是 | 否 | 未核 |
| GUE-TF_M | DNA | 小鼠转录因子结合预测 | GUE TF_M | 分类 | MCC×100 | 单显示项未知；28个源端点共81,156请求，禁止除以7 | 是 | 否 | 未核 |
| GUE-EMP | DNA | 表观遗传标记预测 | GUE EMP | 分类 | MCC×100 | 单显示项未知；28个源端点共81,156请求，禁止除以7 | 是 | 否 | 未核 |
| GUE-CV | DNA | 病毒序列/Covid变异分类 | GUE CV | 分类 | Macro-F1×100 | 单显示项未知；28个源端点共81,156请求，禁止除以7 | 是 | 否 | 未核 |
| RNA-Modif | RNA | RNA修饰多标签预测 | Modif | 多标签分类 | Mean AUROC across 12 labels | 1200 条本地输入/请求 | 是 | 否 | 未核 |
| RNA-APA | RNA | 可变多聚腺苷酸化比例预测 | APA | 回归 | Pearson r squared after logit | 49755 条本地输入/请求 | 是 | 否 | 未核 |
| M-BBBP | 分子 | 血脑屏障通透类别 | Property Prediction-BBBP | 分类 | ACC；Precision；Recall | 官方论文test 185；本地请求197；版本/过滤差异未核 | 是 | 否 | 未核 |
| M-ClinTox | 分子 | 临床毒性类别 | Property Prediction-ClinTox | 分类 | ACC；Precision；Recall | 官方论文test 143；本地请求144；版本/过滤差异未核 | 是 | 否 | 未核 |
| M-HIV | 分子 | 抗HIV活性类别 | Property Prediction-HIV | 分类 | ACC；Precision；Recall | 官方论文test 3,813；本地请求4,107；版本/过滤差异未核 | 是 | 否 | 未核 |
| X-MOLECULEQA | 分子/语言 | 分子结构/来源/性质/用途事实判别 | MoleculeQA | 四选一QA | Total Accuracy；四类分项Accuracy | 官方Structure/Source/Property/Usage test 3,113/1,343/731/599；本地双表示请求6,226/2,686/1,462/1,198；Application映射未核 | 是 | 否 | 未核 |
| RXN-FORWARD | 反应 | 反应物→产物 | Forward Synthesis | 条件生成 | EM | 4062 条SMolInstruct本地test；USPTO-50K同名任务另计 | 否（生成） | 否 | 未核 |
| RXN-RETRO | 反应 | 产物→反应物 | Retrosynthesis | 条件生成 | EM | 4156 条SMolInstruct本地test；USPTO-50K同名任务另计 | 否（生成） | 否 | 未核 |
| P-CLEAN-New | 蛋白序列 | EC功能标签识别 | Sequence Understanding-CLEAN EC Number New | 多标签分类 | F1；Precision；Recall | 392 条本地输入/请求 | 是 | 否 | 未核 |
| P-CLEAN-Price | 蛋白序列 | EC功能标签识别 | Sequence Understanding-CLEAN EC Number Price | 多标签分类 | F1；Precision；Recall | 149 条本地输入/请求 | 是 | 否 | 未核 |
| P-FOLD | 蛋白序列 | 折叠家族/超家族/fold类别识别 | Sequence Understanding-Fold Type Prediction | 分层分类 | Accuracy（按Family/Superfamily/Fold三种划分） | 官方fold/superfamily/family test 718/1,254/1,272；本地合并请求3,243；差异未核 | 是 | 否 | 未核 |
| MP-2019 | 分子–蛋白 | 序列/分子表示→亲和力 | 1D Molecule–protein interaction-PDBBindv2019 | 回归 | RMSE | 285 条PEER v2本地输入；数据库年份须绑定 | 是 | 否 | 未核 |
| MP-BDB | 分子–蛋白 | 序列/分子表示→亲和力 | 1D Molecule–protein interaction-BindingDB | 回归 | RMSE | 5,230 条PEER v2本地输入；数据库年份须绑定 | 是 | 否 | 未核 |
| PPI-Yeast | 蛋白–蛋白 | 相互作用判别 | 1D Protein–protein Interaction-Yeast | 分类 | ACC | 394 条PEER v2本地输入 | 是 | 否 | 未核 |
| PPI-Human | 蛋白–蛋白 | 相互作用判别 | 1D Protein–protein Interaction-Human | 分类 | ACC | 237 条PEER v2本地输入 | 是 | 否 | 未核 |
| PPI-PPI-Affinity | 蛋白–蛋白 | 亲和力预测 | 1D Protein–protein Interaction-PPI Affinity | 回归 | RMSE | 326 条PEER v2本地输入 | 是 | 否 | 未核 |
| P-STRUCTURE-PRED | 蛋白结构 | 序列→三维折叠 | Structure Prediction | 结构生成 | TM-score；RMSD诊断 | 官方test 447；本地pdb-date请求449；成员差异未核 | 否（生成） | 是（输出） | 未核 |
| P-INVERSE | 蛋白结构 | 结构→氨基酸序列 | Inverse Folding | 条件序列生成 | AAR；scTM诊断 | 官方test 447；本地pdb-date请求449；成员差异未核 | 否（生成） | 是（输入） | 未核 |
| P-STRUCTURE-QA | 蛋白结构/语言 | 序列+骨架+问题→结构功能问答 | Structure Understanding / PFUD (ProtTex) | 开放问答 | BLEU-2、ROUGE-1/2/L（文本诊断） | 官方PFUD test 7,702；本地专属输入未对应 | 部分：结构理解诊断 | 是（输入要求） | 未核 |
| MP-2020-3D | 分子–蛋白3D | 复合物结构→亲和力 | 3D Molecule–protein Interaction-PDBBindv2020 | 回归 | RMSE；Pearson；Spearman | 官方test 359；本地timesplit363与本协议未核同 | 是 | 是（输入） | 未核 |
| G-GPQA | 通用护栏 | 科学知识与推理 | GPQA Diamond | 多选QA | Accuracy | 198题 | 是（通用） | 否 | 未核 |
| G-MMLU | 通用护栏 | 跨学科知识与推理 | MMLU-Pro | 多选QA | Accuracy | 12,032题；70条示例不计测试 | 是（通用） | 否 | 未核 |
| G-IFEVAL | 通用护栏 | 指令遵循 | IFEval | 指令核验 | prompt strict（主）；instruction strict/loose、prompt loose | 541提示；不是指令数 | 指令遵循，非科学理解 | 否 | 未核 |
| G-MATH | 通用护栏 | 数学推理 | MATH-500 | 数学问答 | Answer accuracy（等价判定） | 500题 | 是（通用） | 否 | 未核 |
| X-UNIPROTQA | 蛋白/语言 | 序列→功能/名称/家族/定位文本 | UniProtQA（BioMedGPT/OpenBioMed） | 序列→QA文本 | BLEU-4（作者口径；词面诊断） | 精确test N未知；1,891,506 QA/569,516蛋白为全数据，不能按8:1:1推整数 | 部分：需序列载荷与事实核验 | 否 | 未核 |
| X-PROTEINLMBENCH | 蛋白知识/语言 | 序列/功能/结构知识判别 | ProteinLMBench | 选择题QA | Accuracy | 944题（T14作者摘录）；实际模态子集N未知 | 是（知识）；跨模态子集另核 | 坐标输入未核；结构知识不等于3D | 未核 |
| M3D-SMP | 分子3D | 静态构象→量子化学性质 | QM9 / ATOM3D-SMP v0.1（Zenodo 4911142） | 回归 | 逐性质MAE；首轮12目标为项目选择，原发布20标签 | test 12,943；train 103,547 / val 12,943；seed=42发布索引 | 是 | 是（坐标输入） | 未核 |
| M3D-RMD17 | 分子3D | 构象→能量；力为扩展端点 | revised MD17 / Figshare v4（12672038） | 回归 | 能量MAE (kcal/mol)；力笛卡尔分量MAE (kcal/mol/Å) | 10分子；每分子每对test 1,000 / train 1,000，共5对索引；无独立val；总999,988帧为README推导 | 是 | 是（坐标输入） | 未核 |
| M3D-LBA | 分子–蛋白3D | 共晶空间相互作用→亲和力 | ATOM3D-LBA v0.1 / PDBbind 2019 refined（seq-id 30） | 回归 | RMSE主指标；Pearson/Spearman辅助；pK=-log10(Ki [M]) 或 -log10(Kd [M]) | test 490；train 3,507 / val 466；过滤后4,463复合物；不混60%协议 | 是 | 是（坐标输入） | 未核 |

## 表2：机器兼容边界

来源与协议说明在上方人读正本。
