# 一阶段 Benchmark 来源与指标完整表

目标：2026-12-04的新9B对比1009版9B SFT（v0 step11688）。本表汇总现有候选、通用护栏与扩展项，不将全部条目冒称已锁定必过或已具备运行条件。
↑越高越好，↓越低越好；“未核”沿原核心清单表示该精确版本的协议未完全闭合，不代表数据不存在或过去完全未运行。OPI两项来自较新的首批匹配协议。

| 层级 | 领域 | 任务 / benchmark | 数据来源 | 指标与方向 | 样本口径 | 协议状态 |
|---|---|---|---|---|---|---|
| 领域候选 | 蛋白 | 序列→EC多标签 / DeepFRI EC / SaProt-filtered | [DeepFRI或DeepLoc原集；本地采用SaProt筛选版](https://github.com/westlake-repl/SaProt) | Fmax ↑ | test 1,604；序列/结构视图共用分母 | 未核 |
| 3D/结构候选 | 蛋白 | 序列+结构→EC多标签 / DeepFRI EC / SaProt-filtered | [DeepFRI或DeepLoc原集；本地采用SaProt筛选版](https://github.com/westlake-repl/SaProt) | Fmax ↑ | test 1,604；与序列视图同集 | 未核 |
| 领域候选 | 蛋白 | 序列→GO-MF多标签 / DeepFRI GO / SaProt-filtered | [DeepFRI或DeepLoc原集；本地采用SaProt筛选版](https://github.com/westlake-repl/SaProt) | Fmax ↑ | test 3,350；GO-MF；序列/结构视图同集 | 未核 |
| 3D/结构候选 | 蛋白 | 序列+结构→GO-MF多标签 / DeepFRI GO / SaProt-filtered | [DeepFRI或DeepLoc原集；本地采用SaProt筛选版](https://github.com/westlake-repl/SaProt) | Fmax ↑ | test 3,350；与序列视图同集 | 未核 |
| 领域候选 | 蛋白 | 序列→亚细胞定位 / DeepLoc / SaProt subset | [DeepFRI或DeepLoc原集；本地采用SaProt筛选版](https://github.com/westlake-repl/SaProt) | accuracy (official code; macro-F1 not implemented) ↑ | test 2,747 | 未核 |
| 领域候选 | DNA | 识别启动子窗口 / GenomicBenchmarks human_nontata_promoters | GenomicBenchmarks human_nontata_promoters | accuracy; official examples also report F1 ↑ | test 9,034（v0） | 未核 |
| 领域候选 | DNA | 识别剪接受体上下文 / NT downstream revised splice_sites_acceptors | NT downstream revised splice_sites_acceptors | MCC/F1 family from T14; exact task scorer pending 待固定具体scorer（候选指标↑） | test 3,000（上游报告） | 未核 |
| 领域候选 | RNA | 识别非编码RNA家族 / BEACON NoncodingRNAFamily | [BEACON / RNABenchmark](https://github.com/terry-r123/RNABenchmark) | Accuracy（本地登记）；正式实现未核 ↑ | 本地BEACON历史请求2,600；正式split分母未核 | 未核 |
| 领域候选 | RNA | 理解UTR及翻译调控 / BEACON MeanRibosomeLoading | [BEACON / RNABenchmark](https://github.com/terry-r123/RNABenchmark) | Pearson r²（本地登记）；不是决定系数R² ↑ | 本地BEACON历史请求7,600；正式split分母未核 | 未核 |
| 领域候选 | 分子/反应 | 预测实验水溶性 / SMolInstruct-ESOL | [原分子/反应数据的SMolInstruct/BioMatrix指令化版本](https://github.com/OSU-NLP-Group/LLM4Chem) | RMSE + num_all/num_no_answer/num_invalid ↓ | 本地test 112 | 未核 |
| 领域候选 | 分子/反应 | 预测实验脂溶性 / SMolInstruct-Lipo | [原分子/反应数据的SMolInstruct/BioMatrix指令化版本](https://github.com/OSU-NLP-Group/LLM4Chem) | RMSE + num_all/num_no_answer/num_invalid ↓ | 本地test 420 | 未核 |
| 领域候选 | 分子/反应 | 反应及条件→高产率类别 / ChemLLMBench-Buchwald-Hartwig | ChemLLMBench-Buchwald-Hartwig | classification accuracy; five runs mean/std ↑ | test 100；validation 30（各数据集） | 未核 |
| 领域候选 | 分子/反应 | 反应及条件→高产率类别 / ChemLLMBench-Suzuki-Miyaura | ChemLLMBench-Suzuki-Miyaura | classification accuracy; five runs mean/std ↑ | test 100；validation 30（各数据集） | 未核 |
| 领域候选 | 跨模态 | 分子→功能描述 / ChEBI-20 molecule captioning / MolT5 | [ChEBI-20 / MolT5；BioMatrix相关端点](https://github.com/QizhiPei/BioMatrix) | BLEU-2/4、ROUGE-1/2/L、METEOR、Text2Mol ↑ | 本地test 3,300；本地总33,008/论文总33,010须区分 | 未核 |
| 扩展/诊断，非已锁必过项 | 跨模态 | 工具与独立证据约束工作流 / DrugDiscoveryBench | DrugDiscoveryBench | reward 0–100；criterion明细；聚合未核 ↑ | README 82个eval-only任务；实际评分分母未核 | 未核 |
| 领域候选 | DNA | 启动子检测 / GUE PD | [GUE / DNABERT-2](https://github.com/MAGICS-LAB/DNABERT_2) | MCC×100 ↑ | 单显示项未知；28个源端点共81,156请求，禁止除以7 | 未核 |
| 领域候选 | DNA | 核心启动子检测 / GUE CPD | [GUE / DNABERT-2](https://github.com/MAGICS-LAB/DNABERT_2) | MCC×100 ↑ | 单显示项未知；28个源端点共81,156请求，禁止除以7 | 未核 |
| 领域候选 | DNA | 剪接位点分类 / GUE SS | [GUE / DNABERT-2](https://github.com/MAGICS-LAB/DNABERT_2) | MCC×100 ↑ | 单显示项未知；28个源端点共81,156请求，禁止除以7 | 未核 |
| 领域候选 | DNA | 人转录因子结合预测 / GUE TF_H | [GUE / DNABERT-2](https://github.com/MAGICS-LAB/DNABERT_2) | MCC×100 ↑ | 单显示项未知；28个源端点共81,156请求，禁止除以7 | 未核 |
| 领域候选 | DNA | 小鼠转录因子结合预测 / GUE TF_M | [GUE / DNABERT-2](https://github.com/MAGICS-LAB/DNABERT_2) | MCC×100 ↑ | 单显示项未知；28个源端点共81,156请求，禁止除以7 | 未核 |
| 领域候选 | DNA | 表观遗传标记预测 / GUE EMP | [GUE / DNABERT-2](https://github.com/MAGICS-LAB/DNABERT_2) | MCC×100 ↑ | 单显示项未知；28个源端点共81,156请求，禁止除以7 | 未核 |
| 领域候选 | DNA | 病毒序列/Covid变异分类 / GUE CV | [GUE / DNABERT-2](https://github.com/MAGICS-LAB/DNABERT_2) | Macro-F1×100 ↑ | 单显示项未知；28个源端点共81,156请求，禁止除以7 | 未核 |
| 领域候选 | RNA | RNA修饰多标签预测 / Modif | [BEACON / RNABenchmark](https://github.com/terry-r123/RNABenchmark) | Mean AUROC across 12 labels ↑ | 1200 条本地输入/请求 | 未核 |
| 领域候选 | RNA | 可变多聚腺苷酸化比例预测 / APA | [BEACON / RNABenchmark](https://github.com/terry-r123/RNABenchmark) | Pearson r squared after logit ↑ | 49755 条本地输入/请求 | 未核 |
| 领域候选 | 分子 | 血脑屏障通透类别 / Property Prediction-BBBP | [原分子/反应数据的SMolInstruct/BioMatrix指令化版本](https://github.com/OSU-NLP-Group/LLM4Chem) | ACC；Precision；Recall ↑ | 官方论文test 185；本地请求197；版本/过滤差异未核 | 未核 |
| 领域候选 | 分子 | 临床毒性类别 / Property Prediction-ClinTox | [原分子/反应数据的SMolInstruct/BioMatrix指令化版本](https://github.com/OSU-NLP-Group/LLM4Chem) | ACC；Precision；Recall ↑ | 官方论文test 143；本地请求144；版本/过滤差异未核 | 未核 |
| 领域候选 | 分子 | 抗HIV活性类别 / Property Prediction-HIV | [原分子/反应数据的SMolInstruct/BioMatrix指令化版本](https://github.com/OSU-NLP-Group/LLM4Chem) | ACC；Precision；Recall ↑ | 官方论文test 3,813；本地请求4,107；版本/过滤差异未核 | 未核 |
| 领域候选 | 分子/语言 | 分子结构/来源/性质/用途事实判别 / MoleculeQA | [MoleculeQA；本地含SMILES/SELFIES视图](https://huggingface.co/datasets/hcaoaf/MoleculeQA) | Total Accuracy；四类分项Accuracy ↑ | 官方Structure/Source/Property/Usage test 3,113/1,343/731/599；本地双表示请求6,226/2,686/1,462/1,198；Application映射未核 | 未核 |
| 生成类补充，范围待定 | 反应 | 反应物→产物 / Forward Synthesis | [原分子/反应数据的SMolInstruct/BioMatrix指令化版本](https://github.com/OSU-NLP-Group/LLM4Chem) | EM ↑ | 4062 条SMolInstruct本地test；USPTO-50K同名任务另计 | 未核 |
| 生成类补充，范围待定 | 反应 | 产物→反应物 / Retrosynthesis | [原分子/反应数据的SMolInstruct/BioMatrix指令化版本](https://github.com/OSU-NLP-Group/LLM4Chem) | EM ↑ | 4156 条SMolInstruct本地test；USPTO-50K同名任务另计 | 未核 |
| 领域候选 | 蛋白序列 | EC功能标签识别 / Sequence Understanding-CLEAN EC Number New | [BioMatrix对应端点；原集和本地成员须逐项绑定](https://github.com/QizhiPei/BioMatrix) | F1；Precision；Recall ↑ | 392 条本地输入/请求 | 未核 |
| 领域候选 | 蛋白序列 | EC功能标签识别 / Sequence Understanding-CLEAN EC Number Price | [BioMatrix对应端点；原集和本地成员须逐项绑定](https://github.com/QizhiPei/BioMatrix) | F1；Precision；Recall ↑ | 149 条本地输入/请求 | 未核 |
| 领域候选 | 蛋白序列 | 折叠家族/超家族/fold类别识别 / Sequence Understanding-Fold Type Prediction | [BioMatrix对应端点；原集和本地成员须逐项绑定](https://github.com/QizhiPei/BioMatrix) | Accuracy（按Family/Superfamily/Fold三种划分） ↑ | 官方fold/superfamily/family test 718/1,254/1,272；本地合并请求3,243；差异未核 | 未核 |
| 领域候选 | 分子–蛋白 | 序列/分子表示→亲和力 / 1D Molecule–protein interaction-PDBBindv2019 | [PEER包装的对应数据集；BioMatrix本地评测协议](https://github.com/DeepGraphLearning/PEER_Benchmark) | RMSE ↓ | 285 条PEER v2本地输入；数据库年份须绑定 | 未核 |
| 领域候选 | 分子–蛋白 | 序列/分子表示→亲和力 / 1D Molecule–protein interaction-BindingDB | [PEER包装的对应数据集；BioMatrix本地评测协议](https://github.com/DeepGraphLearning/PEER_Benchmark) | RMSE ↓ | 5,230 条PEER v2本地输入；数据库年份须绑定 | 未核 |
| 领域候选 | 蛋白–蛋白 | 相互作用判别 / 1D Protein–protein Interaction-Yeast | [PEER包装的对应数据集；BioMatrix本地评测协议](https://github.com/DeepGraphLearning/PEER_Benchmark) | ACC ↑ | 394 条PEER v2本地输入 | 未核 |
| 领域候选 | 蛋白–蛋白 | 相互作用判别 / 1D Protein–protein Interaction-Human | [PEER包装的对应数据集；BioMatrix本地评测协议](https://github.com/DeepGraphLearning/PEER_Benchmark) | ACC ↑ | 237 条PEER v2本地输入 | 未核 |
| 领域候选 | 蛋白–蛋白 | 亲和力预测 / 1D Protein–protein Interaction-PPI Affinity | [PEER包装的对应数据集；BioMatrix本地评测协议](https://github.com/DeepGraphLearning/PEER_Benchmark) | RMSE ↓ | 326 条PEER v2本地输入 | 未核 |
| 3D/结构候选 | 蛋白结构 | 序列→三维折叠 / Structure Prediction | [BioMatrix对应端点；原集和本地成员须逐项绑定](https://github.com/QizhiPei/BioMatrix) | TM-score；RMSD诊断 TM-score↑；RMSD↓ | 官方test 447；本地pdb-date请求449；成员差异未核 | 未核 |
| 3D/结构候选 | 蛋白结构 | 结构→氨基酸序列 / Inverse Folding | [BioMatrix对应端点；原集和本地成员须逐项绑定](https://github.com/QizhiPei/BioMatrix) | AAR；scTM诊断 ↑ | 官方test 447；本地pdb-date请求449；成员差异未核 | 未核 |
| 3D/结构候选 | 蛋白结构/语言 | 序列+骨架+问题→结构功能问答 / Structure Understanding / PFUD (ProtTex) | [BioMatrix对应端点；原集和本地成员须逐项绑定](https://github.com/QizhiPei/BioMatrix) | BLEU-2、ROUGE-1/2/L（文本诊断） ↑ | 官方PFUD test 7,702；本地专属输入未对应 | 未核 |
| 3D/结构候选 | 分子–蛋白3D | 复合物结构→亲和力 / 3D Molecule–protein Interaction-PDBBindv2020 | [BioMatrix对应端点；原集和本地成员须逐项绑定](https://github.com/QizhiPei/BioMatrix) | RMSE；Pearson；Spearman ↓；相关系数辅助指标↑ | 官方test 359；本地timesplit363与本协议未核同 | 未核 |
| 通用护栏 | 通用护栏 | 科学知识与推理 / GPQA Diamond | [GPQA Diamond，经EvalScope加载](protocol.md) | Accuracy ↑ | 198题 | 未核 |
| 通用护栏 | 通用护栏 | 跨学科知识与推理 / MMLU-Pro | [MMLU-Pro，经EvalScope加载](protocol.md) | Accuracy ↑ | 12,032题；70条示例不计测试 | 未核 |
| 通用护栏 | 通用护栏 | 指令遵循 / IFEval | [IFEval官方指令检查，经EvalScope加载](protocol.md) | prompt strict（主）；instruction strict/loose、prompt loose ↑ | 541提示；不是指令数 | 未核 |
| 通用护栏 | 通用护栏 | 数学推理 / MATH-500 | [MATH-500，经EvalScope加载](protocol.md) | Answer accuracy（等价判定） ↑ | 500题 | 未核 |
| 扩展/诊断，非已锁必过项 | 蛋白/语言 | 序列→功能/名称/家族/定位文本 / UniProtQA（BioMedGPT/OpenBioMed） | UniProtQA（BioMedGPT/OpenBioMed） | BLEU-4（作者口径；词面诊断） ↑ | 精确test N未知；1,891,506 QA/569,516蛋白为全数据，不能按8:1:1推整数 | 未核 |
| 扩展/诊断，非已锁必过项 | 蛋白知识/语言 | 序列/功能/结构知识判别 / ProteinLMBench | ProteinLMBench | Accuracy ↑ | 944题（T14作者摘录）；实际模态子集N未知 | 未核 |
| 3D/结构候选 | 分子3D | 静态构象→量子化学性质 / QM9 / ATOM3D-SMP v0.1（Zenodo 4911142） | [QM9 / ATOM3D-SMP v0.1](https://zenodo.org/records/4911142) | 逐性质MAE；首轮12目标为项目选择，原发布20标签 ↓ | test 12,943；train 103,547 / val 12,943；seed=42发布索引 | 未核 |
| 3D/结构候选 | 分子3D | 构象→能量；力为扩展端点 / revised MD17 / Figshare v4（12672038） | [revised MD17 / Figshare v4](https://doi.org/10.6084/m9.figshare.12672038.v4) | 能量MAE (kcal/mol)；力笛卡尔分量MAE (kcal/mol/Å) ↓ | 10分子；每分子每对test 1,000 / train 1,000，共5对索引；无独立val；总999,988帧为README推导 | 未核 |
| 3D/结构候选 | 分子–蛋白3D | 共晶空间相互作用→亲和力 / ATOM3D-LBA v0.1 / PDBbind 2019 refined（seq-id 30） | [ATOM3D-LBA / PDBbind2019 refined / seq-id30](https://zenodo.org/records/4914718) | RMSE主指标；Pearson/Spearman辅助；pK=-log10(Ki [M]) 或 -log10(Kd [M]) ↓；相关系数辅助指标↑ | test 490；train 3,507 / val 466；过滤后4,463复合物；不混60%协议 | 未核 |
| 首批固定领域端点 | 蛋白/语言 | 蛋白功能描述 / OPI/UniProtSeq_function | [本地OPI/UniProtSeq固定用例；确切上游发布版本待补](../scratch/agents/sft-domain-eval-20261122/matched-protocol-r1.json) | ROUGE-L ↑ | 本地固定请求4562；不是宣称独立实体数 | 首批配对协议已登记；runtime接线/本轮结果仍需原件 |
| 首批固定领域端点 | 蛋白/语言 | 蛋白GO标签预测 / OPI/UniProtSeq_go | [本地OPI/UniProtSeq固定用例；确切上游发布版本待补](../scratch/agents/sft-domain-eval-20261122/matched-protocol-r1.json) | F1 ↑ | 本地固定请求4562；不是宣称独立实体数 | 首批配对协议已登记；runtime接线/本轮结果仍需原件 |

## 口径说明

- 数据来源、评测包装与指标版本分开：BBBP/ClinTox/HIV这里沿指令化ACC口径，不自动替换成MoleculeNet其他协议的ROC-AUC。
- DeepFRI的Fmax与OPI标签F1不是同一指标。BEACON回归当前登记为Pearson相关系数平方，不能与决定系数R²混用；变换与scorer仍须绑定。
- GUE为7类/28个源端点，本地请求数不能平均分给7类；MoleculeQA的双表示请求不能直接当双倍独立题目。
- PDBBind2019、2020-3D和ATOM3D-LBA保留独立协议；不得合并分母或混用划分。
- ChEBI/PFUD等文本相似度仅为描述/问答诊断，不能单独证明事实正确或3D能力。
- 结构预测、逆折叠及分子3D候选是否列为阶段必过须按最终合同锁定；FoldBench/Terminal-Bench属于更广路线，未在此追加为已批准硬门。

完整机器字段：[CSV](reference/phase1-benchmarks.csv) / [JSON](reference/phase1-benchmarks.json)。本表共53行，含多视图、候选及补充，不是53个独立官方任务。
本地正本：/nas/nas8/users/wzc/docs/benchmark/scientific/core-benchmark-v1.md；首批协议：/nas/nas8/users/wzc/docs/scratch/agents/sft-domain-eval-20261122/matched-protocol-r1.json。
