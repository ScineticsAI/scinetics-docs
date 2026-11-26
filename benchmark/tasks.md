# Benchmark 总任务、指标与数据规模

本页沿用历史显示任务分组；当前机器清单为 **149 条任务—指标记录**。旧正文的127＋21＝148是历史口径，不替代当前CSV计数。记录数不等于独立任务数或去重题目数。

本表与 [tasks.csv](tasks.csv) 同步。科学任务的权威 task_id 与源 manifest 的正式对应仍待确认（不表示本地文件缺失）；general 的 task_id 是本地 catalog ID，不是上游逐题 ID。当前是评测登记，不是模型成绩。

## 如何阅读

- **简介**说明测什么；**规模**优先使用本地固定版本的输入数。生成请求、表示变体、多轮对话与独立题目不能混算。
- **↑/↓**表示通常更高/更低更好；“待协议核对”表示原登记尚不足以定义一个可比较的分数。
- general 的 **quick** 为固定监控子集；完整集合包含 quick，两者不是独立 holdout。各指标定义、分母与方向见下表及 [指标解释](protocol.md#指标解释与比较边界)。
- 数据来源与规模口径见 [科学输入明细](inputs.csv)、[科学规模汇总](protocol.md#科学评测的本地数据规模)、[general catalog](general-catalog.csv)；未确认的任务分母写“样本量待确认”，不表示文件缺失，也不能当作 0；文件与对应关系分开见 [当前待确认事项](README.md#当前待确认事项)。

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

## FoldBench：全原子生物分子结构预测

FoldBench 是涵盖蛋白质、核酸、配体及六类相互作用的结构预测基准，共有 9 类任务和 1,522 个生物组装体。界面任务按 DockQ 等门槛统计成功率，单体任务报告 lDDT；它需要模型为每个目标产生可评分的结构文件，不能用文本问答分数代替。[论文](https://doi.org/10.1038/s41467-025-67127-3) · [官方代码与任务清单](https://github.com/BEAM-Labs/FoldBench)

### 当前下载状态

截至 2026-10-29 05:31 UTC，重新核验官方 GitHub 仓库位于 `/nas/nas8/users/wzc/benchmarks/FoldBench`，HEAD 为 `4273f6877d82bd0b2fa476d1b2f34d121cbccc70`，工作树无修改。仓库包含 9 份目标 CSV、评分代码和示例；`examples/ground_truths` 只有示例参考结构，不是完整评测参考集。该产物现纳入 AgentBench+FoldBench 统一方案，下载状态和后续适配继续在本页维护。

官方全量参考结构包 `ground_truth_1522.tar` 为 1,064,704,000 bytes，位于论文关联的 Google Drive 下载页。当前服务器直连该文件超时，已连接 Drive 工具限制单文件 256 MiB，因此完整参考 CIF 尚未落盘；现有下载不能标记为完整 benchmark 数据包。源码仓库 MIT 许可证；运行时仍应遵循论文和数据源的使用条款。

### 2B 适配与成绩

当前 `scinetics-v0-2b-init` 的登记信息没有 FoldBench 结构预测入口，也没有由该模型输出、可交给官方 scorer 的结构文件。FoldBench 的接口与指标不适用于现有 Terminal-Bench Agent 结果；因此目前没有 2B FoldBench 分数，也不能用示例集或其他 folding 模型的结果冒充。取得完整参考集后，仍需先实现并验证 2B 的结构输出适配，再运行官方评分。

### 官方评分流程

官方仓库建议先用示例预测复现 `evaluate.py` 的逐目标评分，再以 `task_score_summary.py` 聚合成功率/LDDT。正式评测前应冻结仓库提交、全量参考结构、目标 CSV、预测文件、评分依赖和训练截止日期；FoldBench 针对 2023-01-13 前 PDB 数据构造低同源范围，训练数据晚于该日期的模型可能存在测试目标或近同源泄漏，结果需单独说明。

### 下一步

1. 通过可用的直连来源取得并校验官方 1,522 结构包。
2. 明确 2B 结构生成格式、输入映射和可复现的推理入口；若模型没有结构输出能力，则不进行 FoldBench 打分。
3. 在固定样例上核对官方 scorer，再冻结全量协议并运行。

## RNA · BEACON 评测

BEACON 是当前 RNA 评测输入的来源集合。NAS7 的 `scientific-v1/prepared/BEACON/` 保存历史输入快照；当前登记保留 11 个端点，共 **96,323 条输入请求**。另外两个历史端点 CMP、DMP 各 7,527 条，只保留溯源，不计入当前评测范围。12月4日阶段候选只选 ncRNA、MRL、Modif、APA 四项；不能把四项当作全RNA库。SSP等暂缓端点仍在下表可见，具体是否运行由阶段协议决定。输入数不是去重 RNA 数、有效输出数或已评分数。[输入清单](inputs.csv)与[规模汇总](protocol.md#科学评测的本地数据规模)记录每个端点的来源路径和口径。

### 输入和评分怎样连接

每个端点目录包含 `cases.jsonl`、`scorer-labels.jsonl` 和 `train-exemplars.json`。例如 `BEACON/SSP/test/1` 的 case 有 `id/source_id`、`prompt`、`spec.kind=dot_bracket`、`spec.shape=[124]` 和 `prompt_sha256`；对应的 scorer-labels 用同一 `source_id` 指向评分所需标签/源文件。这是**实际快照中的字段示例**，不是模型输出，也不表示标签已重新科学审计。SSI 的 case 使用 `spec.kind=real` 与待补位置；有些请求的位置集合为空，评测时需按原协议处理，不能凭记录数假定全部可评分。

运行时应固定输入快照、任务/提示版本、模型 checkpoint、解码设置和评分器；逐项报告请求数、成功生成数、可解析数、有金标数及实际评分数。任一样本输出无效时，当前 GUE/BEACON 全量主指标记为 `null`；有效子集得分单列，不把 `null` 写成 0。[通用评分规则](README.md#测量规则)和[指标说明](protocol.md#指标解释与比较边界)适用于本页。

### 当前保留的端点

| 端点 | 测量目标 | 历史输入请求 | 指标与检查重点 |
|---|---|---:|---|
| SSP | RNA 二级结构 | 1,305 | F1；输出长度、点括号语法和解析覆盖 |
| SSI | 缺失位置的结构分数 | 3,095 | Pearson r²；仅对待补位置与有效标签评分 |
| SPL | 剪接受体/供体位点 | 16,505 | mean top-k accuracy；位置与 k 的定义 |
| APA | 近端 poly(A) 异构体比例 | 49,755 | logit 后 Pearson r²；边界值处理 |
| ncRNA | 非编码 RNA 类别 | 2,600 | Accuracy；标签集合与类别映射 |
| Modif | RNA 修饰多标签 | 1,200 | 12 标签 AUROC 平均；缺类/无效分数 |
| MRL | 平均核糖体负载 | 7,600 | Pearson r²；数值输出与单位 |
| VDP | RNA 稳定性/降解多目标 | 629 | MCRMSE；公开 test 金标可得性 |
| PRS | RNA 开关 ON/OFF/ON_OFF | 9,154 | 三目标 Pearson r² 平均；目标顺序 |
| CRI-On | CRISPR 在靶效率 | 416 | Global Spearman；并列预测值 |
| CRI-Off | CRISPR 脱靶效应 | 4,064 | Global Spearman；常数输出时指标未定义 |

这些数字来自 2026-10-20 的[输入快照](inputs.csv)，不是本轮新增推理结果。原始任务名称、金标与评分协议仍要和具体模型结果绑定；RNA 端点之间不合成一个总分。

### 现有诊断与下一步

[历史初始核验](#历史诊断)整理 SSP、SSI、VDP、CRI-Off 和 SPL 的解析/指标线索，**没有重新读取预测或重评**。优先核对 case 与标签的 `source_id`、任务分母、输出格式和金标可得性；再用冻结预测与评分代码复现异常。若修复评分规则，先在同一原始预测上统一重评，不以个别模型答案修改参考标签。

存储快照与哈希范围见[科学评测库](README.md#科学评测)。模型成绩仍在具体[模型结果](../models/milestone/v0/results.md)登记，本页只维护输入、协议、状态和诊断入口。

### 历史诊断

来源：用户提供的 v0.12 规范，原记录日期 2026-10-10。
以下是历史证据摘要。本次没有重新读取预测或评分。
附件 `Benchmark测评表现 - RNA.csv` 提供 11 个任务—指标项。
CSV 仅作展示。诊断依据是原始 summary、预测和评分代码。

| 任务 | 原记录中的现象 | 首项检查 |
|---|---|---|
| SSP | 仅 1/1305 条解析有效；全量 F1 未得到 | 区分 JSON 格式、输出类型和结构长度问题 |
| SSI | 1542/3095 条解析有效；需补全的 1780 条中仅 227 条有效 | 单独统计有待补全位置的样本；检查截断与数组长度 |
| VDP | 公开 test 缺真值；0/629 条解析有效 | 分别登记标签阻塞和输出问题；不给科学 test 得分 |
| CRI-Off | CSV 写 0；原始 summary 的 Spearman 为 null；附件称预测全为 0.0 | 核验常数输出；保留未定义指标 |
| SPL | 展示值 0.181818… 对应原始比例 0.00181818… | 注明百分数与比例尺度后再比较 |

### 原始证据入口

- SSP：`/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/standard/results/BEACON/SSP/`
- SSI：`/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/standard/results/BEACON/SSI/`
- VDP：`/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/standard/results/BEACON/VDP/`
- CRI-Off：`/nas/nas8/users/yjx/code/RSI-BioMatrix-Qwen35-9B-v1/control/eval-qwen35-9b-continuation-v2-full-v1/standard/results/BEACON/CRI-Off/summary.json`

原规范将 SSP/SSI/VDP 记录在 CRI-Off 同级任务目录。
以上是展开后的来源路径，不代表本轮确认文件现状。

RNA CSV 的历史 SHA-256：
`4c597f034a96fa9386598c5f9d931739db536ce2dfa2dfa3e1ea547519fb0215`。
原粘贴内容没有提供该 CSV 的完整路径。

RNAGenesis、HybriDNA 等论文分数仍需逐项核验协议。

## EvalScope 实现覆盖

对照 `scinetics-std-v1.1`／`v1.2` 的 manifest（共 76 个视图）和 [tasks.csv](tasks.csv) 的 149 行，按组别与任务名判断，没有逐行核对数据。适配器 `/nas/nas8/users/wzc/code/scinetics-eval` 只支持 [协议页](protocol.md#标准评测格式scinetics-std)列出的文本指标。OPI 的 function 和 GO 两个视图可能对应蛋白序列组的 2 行，未确认，不计入。

| 组 | tasks.csv 行数 | 已有 std 视图的行数 | 视图 | 未实现 |
|---|---|---|---|---|
| DNA | 7 | 7 | GUE 28 个视图；显示名与视图的对应待确认 | — |
| RNA | 11 | 4 | BEACON：APA、MRL、Modif、ncRNA | SSP、SSI、SPL、VDP、PRS、CRI-On、CRI-Off |
| 分子 1D | 38 | 11 | SMol：ESOL、Lipo、BBBP、ClinTox、HIV | 名称转换、SIDER、分子描述、文本生成分子、正反向合成、分子编辑、定制生成等 |
| 通用与 Agent | 21 | 7 | MMLU-Pro、IFEval、MATH-500、GPQA-Diamond | HumanEval+、MBPP+、BigCodeBench、BFCL-v4；Agent（BrowseComp、Terminal-Bench）不在表内 |
| 蛋白序列 | 22 | 0 | — | CLEAN EC、折叠类型、亚细胞定位、各类注释预测 |
| 蛋白结构、蛋白结构/语言 | 16＋4 | 0 | — | 结构预测、逆折叠、序列结构联合生成、PFUD |
| 蛋白设计 | 14 | 0 | — | CAMEO、SwissProtCLAP |
| 分子 3D | 8 | 0 | — | QM9 无条件与条件 3D 生成 |
| 跨实体 | 8 | 0 | — | 分子–蛋白、蛋白–蛋白相互作用（含 3 行 3D） |
| 合计 | 149 | 29 | | 120 行无 std 视图 |

v1.1 中的 TDC 22 个和 PharmaBench 11 个 ADMET 视图不在 tasks.csv 内，另见 [ADMET 缺口提案](reports/20261125-anew-admet-gap-proposal.md)。
