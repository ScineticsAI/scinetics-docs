# Benchmark 总任务、指标与数据规模

本页沿用历史显示任务分组；当前机器清单为 **149 条任务—指标记录**。旧正文的127＋21＝148是历史口径，不替代当前CSV计数。记录数不等于独立任务数或去重题目数。

本表与 [tasks.csv](tasks.csv) 同步。科学任务的权威 task_id 与源 manifest 的正式对应仍待确认（不表示本地文件缺失）；general 的 task_id 是本地 catalog ID，不是上游逐题 ID。当前是评测登记，不是模型成绩。

## 如何阅读

- **简介**说明测什么；**规模**优先使用本地固定版本的输入数。生成请求、表示变体、多轮对话与独立题目不能混算。
- **↑/↓**表示通常更高/更低更好；“待协议核对”表示原登记尚不足以定义一个可比较的分数。
- general 的 **quick** 为固定监控子集；完整集合包含 quick，两者不是独立 holdout。各指标定义、分母与方向见下表及 [指标解释](metrics.md)。
- 数据来源与规模口径见 [科学输入明细](scientific/inputs.csv)、[科学规模汇总](sizes.md)、[general catalog](general/catalog.csv)；未确认的任务分母写“样本量待确认”，不表示文件缺失，也不能当作 0；文件与对应关系分开见 [当前待确认事项](README.md#当前待确认事项)。

## 通用与 Agent

| Benchmark / 简介 | 指标（↑） | 本地完整规模 / quick | 规模与协议说明 |
|---|---|---:|---|
| MMLU-Pro：跨 14 学科的知识与推理；含理化生、数学、工程及非 STEM | Accuracy | 12,032 / 280 | 另有 70 条 validation 供 5-shot 示例，不计测试。 |
| IFEval：可自动核验的指令遵循，例如长度、关键词和格式约束 | prompt_level_strict；inst_level_strict；prompt_level_loose；inst_level_loose | 541 / 128 | 主指标 prompt_level_strict；541 是提示数，不是指令总数。 |
| MATH-500：五级难度的数学问题，检查多步推理后的最终答案 | Answer accuracy | 500 / 100 | 另报难度分项；不是整个 MATH 原始数据集。 |
| GPQA Diamond：高难科学四选一问题，补充理化生推理保留监控 | Accuracy | 198 / 198 | 固定 Diamond 子集，不是 GPQA 所有版本之和。 |
| HumanEval+：根据函数说明/自然语言任务生成可执行 Python 代码 | base pass@1；plus pass@1 | 164 / 164 | 题目数量，不是测试用例数量；每题一候选时为通过题数/题数；base 与 plus 分开报告。 |
| MBPP+：根据函数说明/自然语言任务生成可执行 Python 代码 | base pass@1；plus pass@1 | 378 / 128 | 题目数量，不是测试用例数量；每题一候选时为通过题数/题数；base 与 plus 分开报告。 |
| BigCodeBench：涉及多库调用与组合操作的 Python 编程，接近复杂科研脚本需求 | pass@1 | 1,140 / 128 | v0.1.4 固定 Instruct 候选协议；执行环境待接通。 |
| BFCL-v4：工具选择、参数生成与多轮状态维护 | simple_python accuracy；multiple accuracy；parallel accuracy；parallel_multiple accuracy；irrelevance accuracy；multi_turn_base accuracy；multi_turn_miss_func accuracy；multi_turn_miss_param accuracy；multi_turn_long_context accuracy | 2,040 / 450（9 类合计） | 类别分母见下表；不含 web/memory，不等于完整 BFCL-v4。 |

### General 指标的具体含义

| Benchmark | 指标 | 含义 / 分母 | 完整 / quick |
|---|---|---|---:|
| MMLU-Pro | Accuracy | 选项正确的题目比例；总体按题目计分，另报 14 学科，不把学科等权均值混作总体。 | 12032 / 280 |
| IFEval | prompt_level_strict | 严格检查下，一条提示的所有指令均满足才计正确；分母是提示数。 | 541 / 128 |
| IFEval | inst_level_strict | 严格检查下满足的指令数/全部指令数；一题可含多条指令。 | 541 / 128 |
| IFEval | prompt_level_loose | 按官方宽松文本处理规则检查，一条提示的所有指令均满足才计正确。 | 541 / 128 |
| IFEval | inst_level_loose | 按官方宽松规则通过的指令比例；并非人工放宽要求。 | 541 / 128 |
| MATH-500 | Answer accuracy | 固定答案抽取与数学等价判定后的正确比例；不按推理过程文字相似度计分。 | 500 / 100 |
| GPQA Diamond | Accuracy | 四选一答案正确比例；随机选择期望 25%，小模型可能存在地板效应。 | 198 / 198 |
| HumanEval+ | base pass@1 | 原始测试集上的一次生成通过率；每题全部要求测试通过才成功，不是单元测试通过数占比。 | 164 / 164 |
| HumanEval+ | plus pass@1 | 包含增强测试的完整测试集上的一次生成通过率；每题全部要求测试通过才成功，不是单元测试通过数占比。 | 164 / 164 |
| MBPP+ | base pass@1 | 原始测试集上的一次生成通过率；每题全部要求测试通过才成功，不是单元测试通过数占比。 | 378 / 128 |
| MBPP+ | plus pass@1 | 包含增强测试的完整测试集上的一次生成通过率；每题全部要求测试通过才成功，不是单元测试通过数占比。 | 378 / 128 |
| BigCodeBench | pass@1 | 一次生成通过官方任务测试的比例；固定 Instruct、依赖、超时与执行隔离。 | 1140 / 128 |
| BFCL-v4 | simple_python accuracy | 按官方 AST/参数匹配规则正确完成该类别调用要求的样本比例；不是自由文本字符串 EM。 | 400 / 50 |
| BFCL-v4 | multiple accuracy | 按官方 AST/参数匹配规则正确完成该类别调用要求的样本比例；不是自由文本字符串 EM。 | 200 / 50 |
| BFCL-v4 | parallel accuracy | 按官方 AST/参数匹配规则正确完成该类别调用要求的样本比例；不是自由文本字符串 EM。 | 200 / 50 |
| BFCL-v4 | parallel_multiple accuracy | 按官方 AST/参数匹配规则正确完成该类别调用要求的样本比例；不是自由文本字符串 EM。 | 200 / 50 |
| BFCL-v4 | irrelevance accuracy | 在工具与请求无关时正确不调用工具的比例；遵循官方相关性评分规则。 | 240 / 50 |
| BFCL-v4 | multi_turn_base accuracy | 通过官方多轮状态与响应检查的对话比例；不能用单次调用参数正确率代替。 | 200 / 50 |
| BFCL-v4 | multi_turn_miss_func accuracy | 通过官方多轮状态与响应检查的对话比例；不能用单次调用参数正确率代替。 | 200 / 50 |
| BFCL-v4 | multi_turn_miss_param accuracy | 通过官方多轮状态与响应检查的对话比例；不能用单次调用参数正确率代替。 | 200 / 50 |
| BFCL-v4 | multi_turn_long_context accuracy | 通过官方多轮状态与响应检查的对话比例；不能用单次调用参数正确率代替。 | 200 / 50 |

## DNA

| 显示任务 / 简介 | 指标 | 本地规模 | 规模口径 |
|---|---|---:|---|
| PD：DNA 启动子识别 | MCC×100 | 样本量待确认 | 已定位 GUE 家族输入；显示名与 28 个源端点的对应、子集重叠及聚合规则待确认。 |
| CPD：DNA 核心启动子识别 | MCC×100 | 样本量待确认 | 已定位 GUE 家族输入；显示名与 28 个源端点的对应、子集重叠及聚合规则待确认。 |
| SS：DNA 剪接位点预测 | MCC×100 | 样本量待确认 | 已定位 GUE 家族输入；显示名与 28 个源端点的对应、子集重叠及聚合规则待确认。 |
| TF_H：人类转录因子结合预测 | MCC×100 | 样本量待确认 | 已定位 GUE 家族输入；显示名与 28 个源端点的对应、子集重叠及聚合规则待确认。 |
| TF_M：小鼠转录因子结合预测 | MCC×100 | 样本量待确认 | 已定位 GUE 家族输入；显示名与 28 个源端点的对应、子集重叠及聚合规则待确认。 |
| EMP：表观遗传标记预测 | MCC×100 | 样本量待确认 | 已定位 GUE 家族输入；显示名与 28 个源端点的对应、子集重叠及聚合规则待确认。 |
| CV：病毒序列分类 | Macro-F1×100 | 样本量待确认 | 已定位 GUE 家族输入；显示名与 28 个源端点的对应、子集重叠及聚合规则待确认。 |

## 分子 1D

| 显示任务 / 简介 | 指标 | 本地规模 | 规模口径 |
|---|---|---:|---|
| Name Conversion-I2F：IUPAC 名称转分子式 | EM | 2993 | SMolInstruct 原始 test 行数；其他来源同名任务另计。 |
| Name Conversion-I2S：IUPAC 名称转 SMILES | EM | 2993 | SMolInstruct 原始 test 行数；其他来源同名任务另计。 |
| Name Conversion-S2F：SMILES 转分子式 | EM | 2993 | SMolInstruct 原始 test 行数；其他来源同名任务另计。 |
| Name Conversion-S2I：SMILES 转 IUPAC 名称 | EM | 2993 | SMolInstruct 原始 test 行数；其他来源同名任务另计。 |
| Property Prediction-ESOL：预测水溶解度 | RMSE | 112 | SMolInstruct 原始 test 行数；其他来源同名任务另计。 |
| Property Prediction-Lipo：预测脂溶性 | RMSE | 420 | SMolInstruct 原始 test 行数；其他来源同名任务另计。 |
| Property Prediction-BBBP：预测血脑屏障通透性 | ACC、Precision、Recall | 197 | SMolInstruct 原始 test 行数；其他来源同名任务另计。 |
| Property Prediction-ClinTox：预测临床毒性相关标签 | ACC、Precision、Recall | 144 | SMolInstruct 原始 test 行数；其他来源同名任务另计。 |
| Property Prediction-HIV：预测抗 HIV 活性标签 | ACC、Precision、Recall | 4107 | SMolInstruct 原始 test 行数；其他来源同名任务另计。 |
| Property Prediction-SIDER：预测药物副作用相关标签 | ACC、Precision、Recall | 143 | SMolInstruct 原始 test 行数；其他来源同名任务另计。 |
| Molecule Captioning：根据分子生成文字描述 | METEOR | 2538 | SMolInstruct 原始 test 行数；其他来源同名任务另计。 |
| Text-based Molecule Generation：根据文字描述生成分子 | FTS | 2493 | SMolInstruct 原始 test 行数；其他来源同名任务另计。 |
| Forward Synthesis：根据反应物预测产物 | EM | 4062 | SMolInstruct 原始 test 行数；其他来源同名任务另计。 |
| Retrosynthesis：根据产物预测反应物 | EM | 4156 | SMolInstruct 原始 test 行数；其他来源同名任务另计。 |
| Molecule Editing-AddComp：按指令增加分子组分 | SR | 10000 | S2 对应任务的 SMILES/SELFIES 合计；每种表示 5,000 条。 |
| Molecule Editing-DelComp：按指令删除分子组分 | SR | 10000 | S2 对应任务的 SMILES/SELFIES 合计；每种表示 5,000 条。 |
| Molecule Editing-SubComp：按指令替换分子组分 | SR | 10000 | S2 对应任务的 SMILES/SELFIES 合计；每种表示 5,000 条。 |
| Customized Molecule Generation-AtomNum：按原子数约束生成分子 | SR | 10000 | S2 对应任务的 SMILES/SELFIES 合计；每种表示 5,000 条。 |
| Customized Molecule Generation-BondNum：按键数约束生成分子 | SR | 10000 | S2 对应任务的 SMILES/SELFIES 合计；每种表示 5,000 条。 |
| Customized Molecule Generation-FuncNum：按官能团数量约束生成分子 | SR | 10000 | S2 对应任务的 SMILES/SELFIES 合计；每种表示 5,000 条。 |
| Molecule Optimization-logP：优化分子分配系数 | SR | 10000 | S2 对应任务的 SMILES/SELFIES 合计；每种表示 5,000 条。 |
| Molecule Optimization-MR：优化分子摩尔折射率 | SR | 10000 | S2 对应任务的 SMILES/SELFIES 合计；每种表示 5,000 条。 |
| Molecule Optimization-QED：优化类药性 | SR | 10000 | S2 对应任务的 SMILES/SELFIES 合计；每种表示 5,000 条。 |
| Molecule Optimization-qed+：按约束提高类药性 | Correct (S) | 32488 | 历史 MolOpt 输入记录数；表示与重复候选需按源协议区分。 |
| Molecule Optimization-acceptor+：按约束增加氢键受体 | Correct (S) | 34332 | 历史 MolOpt 输入记录数；表示与重复候选需按源协议区分。 |
| Molecule Optimization-donor+：按约束增加氢键供体 | Correct (S) | 34332 | 历史 MolOpt 输入记录数；表示与重复候选需按源协议区分。 |
| Molecule Question Answering-Structure：分子结构问答 | Accuracy | 6226 | 包含 SMILES/SELFIES 两种表示；独立问题数为此数的一半。 |
| Molecule Question Answering-Source：分子来源问答 | Accuracy | 2686 | 包含 SMILES/SELFIES 两种表示；独立问题数为此数的一半。 |
| Molecule Question Answering-Property：分子性质问答 | Accuracy | 1462 | 包含 SMILES/SELFIES 两种表示；独立问题数为此数的一半。 |
| Molecule Question Answering-Application：分子用途问答 | Accuracy | 样本量待确认 | 已定位 MoleculeQA/Usage 输入；原显示名 Application 是否对应 Usage 待确认；Usage 有 1,198 条双表示输入，不直接填为 Application 的分母。 |

## 分子 3D

| 显示任务 / 简介 | 指标 | 本地规模 | 规模口径 |
|---|---|---:|---|
| Unconditional 3D Structure Generation：无条件生成分子与三维构象 | 2D FCD、3D FCD | 10000 | QM9 无条件 3D 历史请求；2D/3D FCD 的具体输入集合仍需协议核对。 |
| Property-conditioned 3D Structure Generation-dipole moment μ：根据指定分子性质条件生成三维结构 | MAE | 10000 | QM9 每个性质条件的历史生成请求；六个性质共 60,000 请求，不是独立参考分子数。 |
| Property-conditioned 3D Structure Generation-polarizability α：根据指定分子性质条件生成三维结构 | MAE | 10000 | QM9 每个性质条件的历史生成请求；六个性质共 60,000 请求，不是独立参考分子数。 |
| Property-conditioned 3D Structure Generation-heat capacity Cv：根据指定分子性质条件生成三维结构 | MAE | 10000 | QM9 每个性质条件的历史生成请求；六个性质共 60,000 请求，不是独立参考分子数。 |
| Property-conditioned 3D Structure Generation-HOMO energy εHOMO：根据指定分子性质条件生成三维结构 | MAE | 10000 | QM9 每个性质条件的历史生成请求；六个性质共 60,000 请求，不是独立参考分子数。 |
| Property-conditioned 3D Structure Generation-LUMO energy εLUMO：根据指定分子性质条件生成三维结构 | MAE | 10000 | QM9 每个性质条件的历史生成请求；六个性质共 60,000 请求，不是独立参考分子数。 |
| Property-conditioned 3D Structure Generation-HOMO–LUMO gap Δε：根据指定分子性质条件生成三维结构 | MAE | 10000 | QM9 每个性质条件的历史生成请求；六个性质共 60,000 请求，不是独立参考分子数。 |

## 蛋白序列

| 显示任务 / 简介 | 指标 | 本地规模 | 规模口径 |
|---|---|---:|---|
| Sequence Understanding-CLEAN EC Number Price：预测酶的 EC 功能类别 | F1、Precision、Recall | 149 | 对应历史输入数；fold 的 3,243 为合并集合，不是每个划分的分母。 |
| Sequence Understanding-CLEAN EC Number New：预测酶的 EC 功能类别 | F1、Precision | 392 | 对应历史输入数；fold 的 3,243 为合并集合，不是每个划分的分母。 |
| Sequence Understanding-Fold Type Prediction：预测蛋白折叠类别，并按泛化划分评估 | Family Level、SuperFamily Level、Fold Level | 3243 | 对应历史输入数；fold 的 3,243 为合并集合，不是每个划分的分母。 |
| Sequence Understanding-Sub cellular Localization：预测蛋白亚细胞定位 | Hold-Out | 2772 | 对应历史输入数；fold 的 3,243 为合并集合，不是每个划分的分母。 |
| Annotation Prediction-Keywords CASPSimilarSeq：根据蛋白序列预测注释或功能 | Precision、Recall | 184 | 对应历史输入数；fold 的 3,243 为合并集合，不是每个划分的分母。 |
| Annotation Prediction-GO terms CASPSimilarSeq：根据蛋白序列预测注释或功能 | Precision、Recall | 184 | 对应历史输入数；fold 的 3,243 为合并集合，不是每个划分的分母。 |
| Annotation Prediction-Function CASPSimilarSeq：根据蛋白序列预测注释或功能 | Rouge-L | 184 | 对应历史输入数；fold 的 3,243 为合并集合，不是每个划分的分母。 |
| Annotation Prediction-Protein Function：根据蛋白序列预测注释或功能 | Rouge-L | 3494 | 对应历史输入数；fold 的 3,243 为合并集合，不是每个划分的分母。 |
| Annotation Prediction-Catalytic Activity：根据蛋白序列预测注释或功能 | Rouge-L | 1601 | 对应历史输入数；fold 的 3,243 为合并集合，不是每个划分的分母。 |
| Annotation Prediction-Domain Motif：根据蛋白序列预测注释或功能 | Rouge-L | 1400 | 对应历史输入数；fold 的 3,243 为合并集合，不是每个划分的分母。 |
| Annotation Prediction-General Function：根据蛋白序列预测注释或功能 | Rouge-L | 2633 | 对应历史输入数；fold 的 3,243 为合并集合，不是每个划分的分母。 |
| Knowledge Mining-gSymbol2Tissue：由基因名称/符号预测关联组织或癌症 | Precision、Recall | 2181 | 对应历史输入数；fold 的 3,243 为合并集合，不是每个划分的分母。 |
| Knowledge Mining-gSymbol2Cancer：由基因名称/符号预测关联组织或癌症 | Precision、Recall | 148 | 对应历史输入数；fold 的 3,243 为合并集合，不是每个划分的分母。 |
| Knowledge Mining-gName2Cancer：由基因名称/符号预测关联组织或癌症 | Precision、Recall | 148 | 对应历史输入数；fold 的 3,243 为合并集合，不是每个划分的分母。 |

## 蛋白设计

| 显示任务 / 简介 | 指标 | 本地规模 | 规模口径 |
|---|---|---:|---|
| Text-based Protein Design-CAMEO：依据文本描述设计蛋白序列 | PPL、Rep、pLDDT、PAE、ProTrek、EvoLlama、Retr. Acc | 507 | 历史设计输入记录数；每种评分的有效覆盖须另报。 |
| Text-based Protein Design-Molinst-SwissProtCLAP dataset：依据文本描述设计蛋白序列 | PPL、Rep、pLDDT、PAE、ProTrek、EvoLlama、Retr. Acc | 5876 | 历史设计输入记录数；每种评分的有效覆盖须另报。 |

## 蛋白结构

| 显示任务 / 简介 | 指标 | 本地规模 | 规模口径 |
|---|---|---:|---|
| Structure Understanding：由蛋白结构生成文字解释 | Rouge-L | 样本量待确认 | 已定位相关蛋白生成家族；该任务专属输入未确认；已有相关蛋白结构/生成资源，但本次未确认结构→文字理解任务的专属输入文件；不能认为已具备该任务的数据。 |
| Structure Prediction：由蛋白序列预测三维结构 | RMSD、TMscore | 449 | pdb-date 每个方向的输入；不代表其他来源的同名任务。 |
| Inverse Folding：由三维骨架设计蛋白序列 | AAR、scTM | 449 | pdb-date 每个方向的输入；不代表其他来源的同名任务。 |
| Sequence–structure Co-generation (structure first)：按指定顺序或前缀生成蛋白序列/结构，并评估自一致性 | scTM、scRMSD、pLDDT | 样本量待确认 | 已定位相关蛋白生成家族；该任务专属输入未确认；seq_to_struct/struct_to_seq 的已有输入不能自动对应此显示任务；需要核对生成顺序、前缀和独立/联合协议。 |
| Unconditional Structure Generation (independent)：按指定顺序或前缀生成蛋白序列/结构，并评估自一致性 | scTM、scRMSD | 样本量待确认 | 已定位相关蛋白生成家族；该任务专属输入未确认；seq_to_struct/struct_to_seq 的已有输入不能自动对应此显示任务；需要核对生成顺序、前缀和独立/联合协议。 |
| Unconditional Sequence Generation (independent)：按指定顺序或前缀生成蛋白序列/结构，并评估自一致性 | pLDDT | 样本量待确认 | 已定位相关蛋白生成家族；该任务专属输入未确认；seq_to_struct/struct_to_seq 的已有输入不能自动对应此显示任务；需要核对生成顺序、前缀和独立/联合协议。 |
| Sequence–structure Co-generation (sequence first)：按指定顺序或前缀生成蛋白序列/结构，并评估自一致性 | scTM、scRMSD、pLDDT | 样本量待确认 | 已定位相关蛋白生成家族；该任务专属输入未确认；seq_to_struct/struct_to_seq 的已有输入不能自动对应此显示任务；需要核对生成顺序、前缀和独立/联合协议。 |
| Joint-generation sequence-prefix diagnostic：按指定顺序或前缀生成蛋白序列/结构，并评估自一致性 | pLDDT | 样本量待确认 | 已定位相关蛋白生成家族；该任务专属输入未确认；seq_to_struct/struct_to_seq 的已有输入不能自动对应此显示任务；需要核对生成顺序、前缀和独立/联合协议。 |
| Joint-generation structure-prefix diagnostic：按指定顺序或前缀生成蛋白序列/结构，并评估自一致性 | scTM、scRMSD | 样本量待确认 | 已定位相关蛋白生成家族；该任务专属输入未确认；seq_to_struct/struct_to_seq 的已有输入不能自动对应此显示任务；需要核对生成顺序、前缀和独立/联合协议。 |

## 跨实体

| 显示任务 / 简介 | 指标 | 本地规模 | 规模口径 |
|---|---|---:|---|
| 1D Molecule–protein interaction-PDBBindv2019：预测分子—蛋白或蛋白—蛋白相互作用/亲和力 | RMSE | 285 | PEER v2 对应输入数；数据库年份命名与原登记仍需正式绑定。 |
| 1D Molecule–protein interaction-BindingDB：预测分子—蛋白或蛋白—蛋白相互作用/亲和力 | RMSE | 5230 | PEER v2 对应输入数；数据库年份命名与原登记仍需正式绑定。 |
| 1D Protein–protein Interaction-Yeast：预测分子—蛋白或蛋白—蛋白相互作用/亲和力 | ACC | 394 | PEER v2 对应输入数；数据库年份命名与原登记仍需正式绑定。 |
| 1D Protein–protein Interaction-Human：预测分子—蛋白或蛋白—蛋白相互作用/亲和力 | ACC | 237 | PEER v2 对应输入数；数据库年份命名与原登记仍需正式绑定。 |
| 1D Protein–protein Interaction-PPI Affinity：预测分子—蛋白或蛋白—蛋白相互作用/亲和力 | RMSE | 326 | PEER v2 对应输入数；数据库年份命名与原登记仍需正式绑定。 |
| 3D Molecule–protein Interaction-PDBBindv2020：预测分子—蛋白或蛋白—蛋白相互作用/亲和力 | RMSE、Pearson、Spearman | 样本量待确认 | 已定位 PDBBind 363 专项目录（外部链接）；专项与原登记 v2020 的版本、划分及评分分母绑定待确认，不能只凭目录名填 363。 |

## RNA

| 显示任务 / 简介 | 指标 | 本地规模 | 规模口径 |
|---|---|---:|---|
| SSP：RNA 二级结构预测 | F1 | 1305 | BEACON 历史请求数；不是全部均有可用金标的保证，VDP 尤须核对。 |
| SSI：补全 RNA 序列上缺失的结构分数 | Pearson r squared | 3095 | BEACON 历史请求数；不是全部均有可用金标的保证，VDP 尤须核对。 |
| SPL：剪接位点预测 | Mean acceptor/donor top-k accuracy | 16505 | BEACON 历史请求数；不是全部均有可用金标的保证，VDP 尤须核对。 |
| APA：预测可变多聚腺苷酸化的近端异构体比例 | Pearson r squared after logit | 49755 | BEACON 历史请求数；不是全部均有可用金标的保证，VDP 尤须核对。 |
| ncRNA：非编码 RNA 类别识别 | Accuracy | 2600 | BEACON 历史请求数；不是全部均有可用金标的保证，VDP 尤须核对。 |
| Modif：RNA 修饰多标签预测 | Mean AUROC across 12 labels | 1200 | BEACON 历史请求数；不是全部均有可用金标的保证，VDP 尤须核对。 |
| MRL：平均核糖体负载预测 | Pearson r squared | 7600 | BEACON 历史请求数；不是全部均有可用金标的保证，VDP 尤须核对。 |
| VDP：RNA 稳定性/降解相关多目标预测 | MCRMSE | 629 | BEACON 历史请求数；不是全部均有可用金标的保证，VDP 尤须核对。 |
| PRS：预测 RNA 开关实验的 ON、OFF、ON_OFF 三个目标 | Mean Pearson r squared across 3 targets | 9154 | BEACON 历史请求数；不是全部均有可用金标的保证，VDP 尤须核对。 |
| CRI-On：CRISPR 在靶效率预测 | Global Spearman | 416 | BEACON 历史请求数；不是全部均有可用金标的保证，VDP 尤须核对。 |
| CRI-Off：CRISPR 脱靶效应预测 | Global Spearman | 4064 | BEACON 历史请求数；不是全部均有可用金标的保证，VDP 尤须核对。 |

## 来源与状态

指标说明参考固定本地评分协议；general 的方法入口包括 [IFEval 官方实现](https://github.com/google-research/google-research/tree/master/instruction_following_eval)、[EvalPlus](https://github.com/evalplus/evalplus)、[BFCL 官方项目](https://github.com/ShishirPatil/gorilla/tree/main/berkeley-function-call-leaderboard)。实际运行须固定本地版本，不能随上游变化替换评分口径。

当前 general 四项输入已加载，代码执行与 BFCL runner 尚待接通；没有在本次文档更新中产生新模型分数。科学任务中的解析覆盖、无效输出和标签缺失须遵循 [测量规则](README.md)。
