# 科学理解核心 benchmark 清单

本清单定义科学理解主项、生成/结构诊断与通用护栏。完整范围是既有15行能力，加所选BioMatrix相关端点、跨模态问答及分子3D候选的并集；不是官方BioMatrix全部80任务的复刻，也不是模型成绩或训练任务授权。

## 计量与协议口径

- [BioMatrix官方论文](https://arxiv.org/html/2606.22138v1)报告80任务、6类；本地[tasks.csv](tasks.csv)有128行科学“任务×指标”及21行通用记录（当前149行；旧127＋21为历史口径）。GUE/BEACON等是本地扩展，不能全部归入官方80。不同表示、指标或视图不增加独立样本数。
- 评测量分别注明原生test、历史输入请求、合并集合或作者报告；只有与本行版本、split及scorer匹配的分母才能用于评分。未知不填0，数据集总量不冒充test量。
- “理解类”指给定实体/序列/结构后做功能、性质、关系或事实判断；生成项和工作流另列。文字重叠只作诊断；仅有文字结构知识不等于使用3D坐标。
- “3D”区分输入与输出。结构预测是3D输出，逆折叠是3D输入，二者不能合并为同一种理解任务；入表不改变训练范围。
- “已核”要求版本、任务身份、split与分母、评分定义/实现及必要依赖均有固定依据；任何一项未闭合写“未核”，不否定其中已确认的字段。scorer运行与模型成绩单独记录，不能由清单推定。各任务分别报完整分母、有效数与失败数，不跨指标平均总分。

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

## 表2：按来源区分

来源取五类：**BioMatrix**（官方80任务与本地tasks.csv逐项对应，扩展项明确标出）、**T18–T23 自研能力 map**（项目能力组织，沿用外部benchmark）、**外部公开 benchmark**、**通用护栏**、**待补**（缺少专属输入或协议绑定）。同一任务可有多个来源标签，表内按ID去重，不把同名版本自动合并。MoleculeQA合并BioMatrix和跨模态map的入口；PDBBind不同年份、1D/3D与ATOM3D协议分别保留。

| ID / benchmark | 来源 | 来源链接 | 未核项 |
|---|---|---|---|
| P-EC-SEQ / DeepFRI EC / SaProt-filtered | T18–T23 自研能力 map；外部公开 benchmark | [maps/T18-protein-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv](../archive/experiments/maps/T18-protein-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv) | commit behind published numbers; full primary reread; official labels; entity holdout membership; structure representation; SaProt LMDB release/hash and split membership unverified; torchmetrics environment unpinned；统一运行协议/依赖与评测隔离需绑定。 |
| P-EC-STRUCT / DeepFRI EC / SaProt-filtered | T18–T23 自研能力 map；外部公开 benchmark | [maps/T18-protein-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv](../archive/experiments/maps/T18-protein-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv) | commit behind published numbers; full primary reread; official labels; entity holdout membership; structure representation; SaProt LMDB release/hash and split membership unverified; torchmetrics environment unpinned；统一运行协议/依赖与评测隔离需绑定。 |
| P-GO-SEQ / DeepFRI GO / SaProt-filtered | T18–T23 自研能力 map；外部公开 benchmark | [maps/T18-protein-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv](../archive/experiments/maps/T18-protein-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv) | commit behind published numbers; full primary reread; official labels; entity holdout membership; structure representation; SaProt LMDB release/hash and split membership unverified; torchmetrics environment unpinned；统一运行协议/依赖与评测隔离需绑定。 |
| P-GO-STRUCT / DeepFRI GO / SaProt-filtered | T18–T23 自研能力 map；外部公开 benchmark | [maps/T18-protein-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv](../archive/experiments/maps/T18-protein-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv) | commit behind published numbers; full primary reread; official labels; entity holdout membership; structure representation; SaProt LMDB release/hash and split membership unverified; torchmetrics environment unpinned；统一运行协议/依赖与评测隔离需绑定。 |
| P-LOC-SEQ / DeepLoc / SaProt subset | T18–T23 自研能力 map；外部公开 benchmark | [maps/T18-protein-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv](../archive/experiments/maps/T18-protein-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv) | commit behind published numbers; DeepLoc label version; macro-F1 absent from official code (Accuracy only); native training labels; SaProt LMDB release/hash and split membership unverified; torchmetrics environment unpinned；统一运行协议/依赖与评测隔离需绑定。 |
| D-PROMOTER / GenomicBenchmarks human_nontata_promoters | T18–T23 自研能力 map；外部公开 benchmark | [maps/T19-dna-rna-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv](../archive/experiments/maps/T19-dna-rna-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv) | exact scorer commit/content; source-window extraction; overlap/RC isolation; release97 third-party licence constraints；统一运行协议/依赖与评测隔离需绑定。 |
| D-SPLICE / NT downstream revised splice_sites_acceptors | T18–T23 自研能力 map；外部公开 benchmark | [maps/T19-dna-rna-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv](../archive/experiments/maps/T19-dna-rna-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv) | 0/1 meaning; scorer; gene/RC leakage; licence；统一运行协议/依赖与评测隔离需绑定。 |
| R-NCRNA / BEACON NoncodingRNAFamily | T18–T23 自研能力 map；外部公开 benchmark | [maps/T19-dna-rna-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv](../archive/experiments/maps/T19-dna-rna-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv)；[tasks.csv](tasks.csv) | official family split/scorer content; train labels; data release/licence; cross-source mapping；统一运行协议/依赖与评测隔离需绑定。 |
| R-MRL / BEACON MeanRibosomeLoading | T18–T23 自研能力 map；外部公开 benchmark | [maps/T19-dna-rna-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv](../archive/experiments/maps/T19-dna-rna-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv)；[tasks.csv](tasks.csv) | official train data; units/conditions; split/scorer/version；统一运行协议/依赖与评测隔离需绑定。 |
| M-ESOL / SMolInstruct-ESOL | T18–T23 自研能力 map；外部公开 benchmark；BioMatrix（官方任务） | [maps/T20-molecule-reaction-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv](../archive/experiments/maps/T20-molecule-reaction-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | train/validation membership；原CSV旧路径缺失；跨其他benchmark未知；三段join_key为待落实契约，现有小样未补content_sha256/完整结构键/官方split凭证；未知版本或split不得晋级train；统一运行协议/依赖与评测隔离需绑定。 |
| M-LIPO / SMolInstruct-Lipo | T18–T23 自研能力 map；外部公开 benchmark；BioMatrix（官方任务） | [maps/T20-molecule-reaction-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv](../archive/experiments/maps/T20-molecule-reaction-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | train/validation membership；原CSV旧路径缺失；跨其他benchmark未知；三段join_key为待落实契约，现有小样未补content_sha256/完整结构键/官方split凭证；未知版本或split不得晋级train；统一运行协议/依赖与评测隔离需绑定。 |
| R-BH / ChemLLMBench-Buchwald-Hartwig | T18–T23 自研能力 map；外部公开 benchmark | [maps/T20-molecule-reaction-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv](../archive/experiments/maps/T20-molecule-reaction-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv) | high-yield threshold；原生train/test IDs；条件字段；本地训练源；三段join_key为待落实契约，现有小样未补content_sha256/完整结构键/官方split凭证；未知版本或split不得晋级train；统一运行协议/依赖与评测隔离需绑定。 |
| R-SM / ChemLLMBench-Suzuki-Miyaura | T18–T23 自研能力 map；外部公开 benchmark | [maps/T20-molecule-reaction-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv](../archive/experiments/maps/T20-molecule-reaction-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv) | high-yield threshold；原生train/test IDs；条件字段；本地训练源；三段join_key为待落实契约，现有小样未补content_sha256/完整结构键/官方split凭证；未知版本或split不得晋级train；统一运行协议/依赖与评测隔离需绑定。 |
| X-CAPTION / ChEBI-20 molecule captioning / MolT5 | T18–T23 自研能力 map；外部公开 benchmark；BioMatrix（官方任务） | [maps/T23-crossmodal-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv](../archive/experiments/maps/T23-crossmodal-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv)；[maps/T23-crossmodal-understanding-brief/tickets/02-capability-items/brief-draft.md](../archive/experiments/maps/T23-crossmodal-understanding-brief/tickets/02-capability-items/brief-draft.md)；[官方论文](https://arxiv.org/html/2606.22138v1) | paper/local total differs by2; exact scorer version and global contamination not verified; three-part key is target contract only, legacy examples retain prior item_id+hash verification；统一运行协议/依赖与评测隔离需绑定。 |
| X-DDB / DrugDiscoveryBench | T18–T23 自研能力 map；外部公开 benchmark；待补（专属输入或任务版本） | [maps/T23-crossmodal-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv](../archive/experiments/maps/T23-crossmodal-understanding-brief/tickets/01-benchmark-contract/benchmark-contract.csv) | task payload hash, scorer source/dependencies, judge model, rubric revision, image digest and aggregation unverified; record-level overlap unverified; access approval required separately; no task-level read；统一运行协议/依赖与评测隔离需绑定。 |
| GUE-PD / GUE PD | BioMatrix（本地tasks.csv扩展；非官方80）；外部公开 benchmark | [tasks.csv](tasks.csv)；[README.md](README.md#科学评测)；[公开来源](https://github.com/MAGICS-LAB/DNABERT_2) | 7个本地显示组与28个源端点的映射、重叠/聚合、scorer及split未核；不计入官方80。 |
| GUE-CPD / GUE CPD | BioMatrix（本地tasks.csv扩展；非官方80）；外部公开 benchmark | [tasks.csv](tasks.csv)；[README.md](README.md#科学评测)；[公开来源](https://github.com/MAGICS-LAB/DNABERT_2) | 7个本地显示组与28个源端点的映射、重叠/聚合、scorer及split未核；不计入官方80。 |
| GUE-SS / GUE SS | BioMatrix（本地tasks.csv扩展；非官方80）；外部公开 benchmark | [tasks.csv](tasks.csv)；[README.md](README.md#科学评测)；[公开来源](https://github.com/MAGICS-LAB/DNABERT_2) | 7个本地显示组与28个源端点的映射、重叠/聚合、scorer及split未核；不计入官方80。 |
| GUE-TF_H / GUE TF_H | BioMatrix（本地tasks.csv扩展；非官方80）；外部公开 benchmark | [tasks.csv](tasks.csv)；[README.md](README.md#科学评测)；[公开来源](https://github.com/MAGICS-LAB/DNABERT_2) | 7个本地显示组与28个源端点的映射、重叠/聚合、scorer及split未核；不计入官方80。 |
| GUE-TF_M / GUE TF_M | BioMatrix（本地tasks.csv扩展；非官方80）；外部公开 benchmark | [tasks.csv](tasks.csv)；[README.md](README.md#科学评测)；[公开来源](https://github.com/MAGICS-LAB/DNABERT_2) | 7个本地显示组与28个源端点的映射、重叠/聚合、scorer及split未核；不计入官方80。 |
| GUE-EMP / GUE EMP | BioMatrix（本地tasks.csv扩展；非官方80）；外部公开 benchmark | [tasks.csv](tasks.csv)；[README.md](README.md#科学评测)；[公开来源](https://github.com/MAGICS-LAB/DNABERT_2) | 7个本地显示组与28个源端点的映射、重叠/聚合、scorer及split未核；不计入官方80。 |
| GUE-CV / GUE CV | BioMatrix（本地tasks.csv扩展；非官方80）；外部公开 benchmark | [tasks.csv](tasks.csv)；[README.md](README.md#科学评测)；[公开来源](https://github.com/MAGICS-LAB/DNABERT_2) | 7个本地显示组与28个源端点的映射、重叠/聚合、scorer及split未核；不计入官方80。 |
| RNA-Modif / Modif | BioMatrix（本地tasks.csv扩展；非官方80）；外部公开 benchmark | [tasks.csv](tasks.csv)；[BEACON](tasks.md#rna--beacon-评测) | 本地BEACON历史请求量；标签完整性、split、scorer/变换边界和任务对应未核；非官方80。 |
| RNA-APA / APA | BioMatrix（本地tasks.csv扩展；非官方80）；外部公开 benchmark | [tasks.csv](tasks.csv)；[BEACON](tasks.md#rna--beacon-评测) | 本地BEACON历史请求量；标签完整性、split、scorer/变换边界和任务对应未核；非官方80。 |
| M-BBBP / Property Prediction-BBBP | BioMatrix（官方80任务；本地tasks.csv须逐项对应） | [tasks.csv](tasks.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | 官方论文分母与本地成员/过滤规则尚未核同；官方任务ID、版本/split、输入/金标与scorer实现尚未闭合；本地请求量不是已评分数量。 |
| M-ClinTox / Property Prediction-ClinTox | BioMatrix（官方80任务；本地tasks.csv须逐项对应） | [tasks.csv](tasks.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | 官方论文分母与本地成员/过滤规则尚未核同；官方任务ID、版本/split、输入/金标与scorer实现尚未闭合；本地请求量不是已评分数量。 |
| M-HIV / Property Prediction-HIV | BioMatrix（官方80任务；本地tasks.csv须逐项对应） | [tasks.csv](tasks.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | 官方论文分母与本地成员/过滤规则尚未核同；官方任务ID、版本/split、输入/金标与scorer实现尚未闭合；本地请求量不是已评分数量。 |
| X-MOLECULEQA / MoleculeQA | BioMatrix（官方80任务；本地tasks.csv须逐项对应）；T18–T23 自研能力 map；外部公开 benchmark | [tasks.csv](tasks.csv)；[官方论文](https://arxiv.org/html/2606.22138v1)；[maps/T23-crossmodal-understanding-brief/tickets/01-benchmark-contract/deliverable.md](../archive/experiments/maps/T23-crossmodal-understanding-brief/tickets/01-benchmark-contract/deliverable.md)；[公开来源](https://huggingface.co/datasets/hcaoaf/MoleculeQA) | 官方四类分母已报；本地Application与Usage映射、SMILES/SELFIES去重、数据revision、scorer/prompt固定及许可未闭合。 |
| RXN-FORWARD / Forward Synthesis | BioMatrix（官方80任务；本地tasks.csv须逐项对应） | [tasks.csv](tasks.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | 规范化/多答案/立体化学与精确匹配实现、split/版本需固定；不得混入另一来源同名任务。 |
| RXN-RETRO / Retrosynthesis | BioMatrix（官方80任务；本地tasks.csv须逐项对应） | [tasks.csv](tasks.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | 规范化/多答案/立体化学与精确匹配实现、split/版本需固定；不得混入另一来源同名任务。 |
| P-CLEAN-New / Sequence Understanding-CLEAN EC Number New | BioMatrix（官方80任务；本地tasks.csv须逐项对应） | [tasks.csv](tasks.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | OPI/CLEAN子集原始身份、标签层级与聚合、来源版本/scorer、同源隔离未核。 |
| P-CLEAN-Price / Sequence Understanding-CLEAN EC Number Price | BioMatrix（官方80任务；本地tasks.csv须逐项对应） | [tasks.csv](tasks.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | OPI/CLEAN子集原始身份、标签层级与聚合、来源版本/scorer、同源隔离未核。 |
| P-FOLD / Sequence Understanding-Fold Type Prediction | BioMatrix（官方80任务；本地tasks.csv须逐项对应） | [tasks.csv](tasks.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | 官方论文分母与本地成员/过滤规则尚未核同；官方论文§7.1.1明确Accuracy；Family/Superfamily/Fold是划分，不是指标；各划分分母、scorer与同源隔离未核。 |
| MP-2019 / 1D Molecule–protein interaction-PDBBindv2019 | BioMatrix（官方80任务；本地tasks.csv须逐项对应） | [tasks.csv](tasks.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | 数据库release与PEER版本、测量类型/单位、random/cold split及scorer未核；不能直接迁用3D协议。 |
| MP-BDB / 1D Molecule–protein interaction-BindingDB | BioMatrix（官方80任务；本地tasks.csv须逐项对应） | [tasks.csv](tasks.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | 数据库release与PEER版本、测量类型/单位、random/cold split及scorer未核；不能直接迁用3D协议。 |
| PPI-Yeast / 1D Protein–protein Interaction-Yeast | BioMatrix（官方80任务；本地tasks.csv须逐项对应） | [tasks.csv](tasks.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | 双方实体重叠/冷启动split、负例或亲和单位、版本与scorer未核。 |
| PPI-Human / 1D Protein–protein Interaction-Human | BioMatrix（官方80任务；本地tasks.csv须逐项对应） | [tasks.csv](tasks.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | 双方实体重叠/冷启动split、负例或亲和单位、版本与scorer未核。 |
| PPI-PPI-Affinity / 1D Protein–protein Interaction-PPI Affinity | BioMatrix（官方80任务；本地tasks.csv须逐项对应） | [tasks.csv](tasks.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | 双方实体重叠/冷启动split、负例或亲和单位、版本与scorer未核。 |
| P-STRUCTURE-PRED / Structure Prediction | BioMatrix（官方80任务；本地tasks.csv须逐项对应） | [tasks.csv](tasks.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | 官方论文分母与本地成员/过滤规则尚未核同；pdb-date版本、链映射/结构参考、TM-score归一化/对齐及scorer未核；不据入表恢复训练范围。 |
| P-INVERSE / Inverse Folding | BioMatrix（官方80任务；本地tasks.csv须逐项对应） | [tasks.csv](tasks.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | 官方论文分母与本地成员/过滤规则尚未核同；序列恢复掩码/链处理、split、外部折叠器与scorer未核；AAR不等于功能正确。 |
| P-STRUCTURE-QA / Structure Understanding / PFUD (ProtTex) | BioMatrix（官方80任务；本地tasks.csv须逐项对应）；待补（专属输入或任务版本） | [tasks.csv](tasks.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | 官方PFUD输入为序列+骨架+问题；本地专属输入/成员/模板尚未对应；scorer版本及语义正确性评价未核。 |
| MP-2020-3D / 3D Molecule–protein Interaction-PDBBindv2020 | BioMatrix（官方80任务；本地tasks.csv须逐项对应） | [tasks.csv](tasks.csv)；[官方论文](https://arxiv.org/html/2606.22138v1) | 官方359与本地timesplit363的版本/成员/过滤未核同；scorer/几何预处理/划分实现及许可待核。 |
| G-GPQA / GPQA Diamond | 通用护栏 | [catalog.csv](general-catalog.csv)；[protocol.md](protocol.md) | 本地输入/数量与EvalScope 1.13.0候选设置已登记；最终预算、prompt/解析器/scorer锁定与基线执行未核。 |
| G-MMLU / MMLU-Pro | 通用护栏 | [catalog.csv](general-catalog.csv)；[protocol.md](protocol.md) | 本地输入/数量与EvalScope 1.13.0候选设置已登记；最终预算、prompt/解析器/scorer锁定与基线执行未核。 |
| G-IFEVAL / IFEval | 通用护栏 | [catalog.csv](general-catalog.csv)；[protocol.md](protocol.md) | 本地输入/数量与EvalScope 1.13.0候选设置已登记；最终预算、prompt/解析器/scorer锁定与基线执行未核。 |
| G-MATH / MATH-500 | 通用护栏 | [catalog.csv](general-catalog.csv)；[protocol.md](protocol.md) | 本地输入/数量与EvalScope 1.13.0候选设置已登记；最终预算、prompt/解析器/scorer锁定与基线执行未核。 |
| X-UNIPROTQA / UniProtQA（BioMedGPT/OpenBioMed） | T18–T23 自研能力 map；外部公开 benchmark | [maps/T23-crossmodal-understanding-brief/tickets/02-capability-items/brief-draft.md](../archive/experiments/maps/T23-crossmodal-understanding-brief/tickets/02-capability-items/brief-draft.md) | 数据/scorer版本、准确test身份、随机划分的同源隔离未核；BLEU不证明事实。 |
| X-PROTEINLMBENCH / ProteinLMBench | T18–T23 自研能力 map；外部公开 benchmark | [maps/T23-crossmodal-understanding-brief/tickets/02-capability-items/brief-draft.md](../archive/experiments/maps/T23-crossmodal-understanding-brief/tickets/02-capability-items/brief-draft.md) | 数据/release/scorer、去污染、题目是否实际含序列/坐标及相应分母未核。 |
| M3D-SMP / QM9 / ATOM3D-SMP v0.1（Zenodo 4911142） | T18–T23 自研能力 map；外部公开 benchmark | [maps/T20-molecule-reaction-understanding-brief/tickets/03-molecule-3d-benchmarks/report.md](../archive/experiments/maps/T20-molecule-reaction-understanding-brief/tickets/03-molecule-3d-benchmarks/report.md)；[公开来源](https://www.atom3d.ai/smp.html)；[公开来源](https://zenodo.org/records/4911142) | scorer物理尺度逆标准化未闭合；master文件仅内容hash、无commit/环境；完整LMDB索引→实体映射未核；12目标选择非官方唯一协议；L3同源暴露未扫描。 |
| M3D-RMD17 / revised MD17 / Figshare v4（12672038） | T18–T23 自研能力 map；外部公开 benchmark | [maps/T20-molecule-reaction-understanding-brief/tickets/03-molecule-3d-benchmarks/report.md](../archive/experiments/maps/T20-molecule-reaction-understanding-brief/tickets/03-molecule-3d-benchmarks/report.md)；[公开来源](https://api.figshare.com/v2/articles/12672038/versions/4)；[公开来源](https://archive.materialscloud.org/record/2020.82) | 独立官方scorer入口未核；内部validation、能量零点与重复汇总待定；五对并非互斥测试集；未读NPZ核实体/帧；旧MD17及L3重叠未知。 |
| M3D-LBA / ATOM3D-LBA v0.1 / PDBbind 2019 refined（seq-id 30） | T18–T23 自研能力 map；外部公开 benchmark | [maps/T20-molecule-reaction-understanding-brief/tickets/03-molecule-3d-benchmarks/report.md](../archive/experiments/maps/T20-molecule-reaction-understanding-brief/tickets/03-molecule-3d-benchmarks/report.md)；[公开来源](https://www.atom3d.ai/lba.html)；[公开来源](https://zenodo.org/records/4914718) | scorer静读未运行、无commit/环境；30%聚类未重算；6Å pocket/full protein与bonds设置待定；PDBbind上游条款继承及实际L3交集未核；不等于PEER 2019或v2020。 |

## 需登记 held-out hash 的 benchmark（供T9使用）

以下所有族及其入选版本均需登记，已有某个家族的exact-hash保护不能替代新版本、同源簇或新任务映射。登记清单是要求，不表示hash已计算或全库隔离已完成；分母不明时先冻结待定集合，不能默认放行。机器逐行要求与核验记录保存在对应研究票，不在这里复制测试题或答案。

- **蛋白功能/定位**：DeepFRI/SaProt EC和GO的序列/结构视图、DeepLoc、CLEAN EC New/Price、Fold Type。登记accession/isoform、原序列hash、release/sequence version、同源cluster及native split；结构视图加PDB/chain/model、residue map和坐标hash。
- **DNA**：GenomicBenchmarks启动子、NT revised剪接受体、GUE PD/CPD/SS/TF_H/TF_M/EMP/CV及各自子端点。登记task/row/native split、原序列hash、规范化版本/hash、反向互补hash；坐标任务另登记assembly/interval/strand及重叠簇。
- **RNA**：BEACON ncRNA、MRL、Modif、APA。登记原序列及明确U/T转换规则后的hash、实验/上下文、家族或父转录本和split；相同序列跨源连接传播保护，不能据此推断同一功能标签。
- **分子性质**：SMolInstruct ESOL/Lipo/BBBP/ClinTox/HIV。登记完整立体化学/电荷结构键、表示规范化版本、原载荷hash、endpoint与scaffold组；不能只按字符串区分SMILES和SELFIES。
- **反应**：ChemLLMBench Buchwald–Hartwig/Suzuki–Miyaura、Forward Synthesis、Retrosynthesis。登记反应物/产物与角色、reaction hash、实验条件/batch及split；正逆方向、反应近重复和产物相关簇共享保护边界。
- **分子文本/QA**：ChEBI-20 captioning、MoleculeQA（所有四类）。登记实体键、文本/题目/选项hash、原生split与问答上下文；同实体不同表示/改写继承保护，Application/Usage未绑定前不把缺口当空集。
- **蛋白文本/QA**：UniProtQA、ProteinLMBench、Structure Understanding。登记题目与上下文hash、涉及的蛋白序列/结构及注释release；按实有模态区分知识题和坐标题，禁止把测试问答改写为训练数据。
- **结构生成诊断**：Structure Prediction、Inverse Folding。登记pdb-date对象/链/模型、序列和坐标hash、正逆向共用实体组；不同方向不形成独立held-out对象。
- **亲和与相互作用**：PDBBind v2019 1D、BindingDB、PPI Yeast/Human/Affinity、PDBBind v2020 3D及ATOM3D LBA候选。登记配对双方完整实体键/hash、复合物结构与链/pose、测量类型/单位/条件和split；random、cold、序列同一性划分与年份严格分开。
- **分子3D性质/动力学候选**：QM9/ATOM3D SMP与rMD17及其入选子任务。登记原子类型/顺序、坐标/构象hash、分子身份、trajectory/frame或原始索引映射、source release与split；同一分子的不同构象须按协议处理，不能只对坐标文件做exact去重。
- **工具工作流**：DrugDiscoveryBench。82任务及所涉实体只按授权方式登记task ID、任务载荷hash、实体依赖和版本；prompt/答案/rubric/canary不得进入训练。未获可用任务映射时保留评测隔离缺口，不因底层数据库重叠就宣称无污染。
- **通用护栏**：GPQA Diamond、MMLU-Pro、IFEval、MATH-500。登记数据revision、逐题ID、题目/选项/上下文hash、quick/milestone membership；MMLU-Pro的5-shot示例另记用途。开发快检与最终评测不能因名字不同就视为独立集合。

登记记录至少包含`benchmark_id, version, split, source_id, entity_key, content_sha256, normalization_rule_version, normalized_hash, parent_or_cluster, evidence_ref`；3D增加`structure_hash`和原子/残基映射。答案/金标hash按受限评测资产管理，不复制到训练正文。T9已有保护命中继续保留；未知、冲突和候选依赖按保护并集处理，核验失败不自动降为train。

训练资产的CPT/SFT逐行判定见[覆盖矩阵与验证方法](../archive/experiments/maps/T24-l2-bridge-item-contract/tickets/04-coverage-matrix/method.md)。
