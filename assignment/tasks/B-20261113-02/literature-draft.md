# AI4S 推理（reasoning）数据构造：文献调研

调研日：2026-11-13。为实习生任务书准备。只读论文/摘要/网页，未下载权重或数据，未复现任何数字。

**证据等级说明（全文统一）**
- `正文(部分)`：我用 WebFetch 打开了 arXiv HTML，但工具每次只返回前约 100k 字符的问答式提取，附录/后半可能没读到；表中数字均来自该提取。
- `摘要页`：只读了 arXiv 摘要页。
- `检索摘要`：只看到 WebSearch 返回的摘要/二手综述，**没有打开原文**；数字未核验，仅作线索。
- `T14已读`：T14 小组已读论文全文（见第 1 节），我没有重读。

## 1. T14 已收集的内容（只列指针）

| 已知事实 | 文件 |
|---|---|
| SciReasoner：SFT 后用 DeepSeek-R1-Distill-Qwen-32B 做 CoT 冷启动（只留答案正确的轨迹）→ DAPO；奖励为距离/匹配/工具验证归一到 [0,1]；Table1 列 570K CoT / 72K RL；token 与 SFT 总量论文内部矛盾 | `tickets/06-unified-reasoning/results/unified-reasoning.md`、`source-notes.md` |
| Intern-S1：BoN 奖励筛选 SFT（称 offline RL）→ online RL（MoR，>1000 任务，规则/环境/验证模型 + POLAR 偏好奖励）；InternBootcamp 可验证任务；完整去污染清单未公开 | 同上；`07-synthesis/results/synthesis.md` 第 68 行 |
| TxGemma：TDC 指令 SFT，有解释生成但无专门 CoT 蒸馏/RL；Agentic-Tx 的推理来自 Gemini 2.5 | 同上 |
| SciDFM：SFT 含 MetaMath/OrcaMath 类推理监督，无专门 CoT/RL | 同上 |
| BioMatrix：MegaScience 作科学推理监督；显式 CoT 增益/教师/RL 未公开 | 同上 |
| Carbon-X(DNA)：SFT + 两轮 GRPO 可验证奖励；做 DNA 跨度、文本 n-gram、同源检索去污染；评测时 thinking=False | `07-synthesis/results/synthesis.md` 第 30 行 |
| COS(酶设计)、Proteo-R1(抗体)：有语言/结构推理，但数据与奖励多未公开；Proteo-R1 按发布时间 + H3 50% 同一性聚类划分 | `synthesis.md` 第 31、33 行；`03-protein/results/notes.md` |
| C2S-Scale、TissueNarrator、CellTok：细胞问答/扰动；RL 细节在细胞笔记 | `05-other-modalities/results/other-modalities.md`、`source-notes.md` |
| 阶段判据：有轨迹监督才记 CoT 蒸馏；有策略奖励更新才记 RL；"生成解释"不等于推理正确 | `07-synthesis/results/synthesis.md` 第 18 行；`implications.md` |
| ESM3 所谓 CoT 是序列→结构迭代，不是语言推理 | `unified-reasoning.md` |
| 基准矩阵 18 个目标（D1-3, P1-3, C1-3, S1-3, M1-3, X1-3），含 leakage 字段 | `09-targets-benchmarks-datasets/matrix.csv` |

T14 的结论性空白：几乎所有模型都没公开去污染细节、轨迹验证方式或配比；"R1/迭代"类命名不能当作语言 CoT 证据。本文不重复这些内容。

## 2. 新检索到的工作（33 项，另加 T14 已读的 8 项）

表头：构造 = 题目来源 / 理据或轨迹来源 / 验证过滤 / 规模；可验证 = 答案可否程序判定；用途 = SFT/RL。

### 2.1 化学与分子

| # | 名称 / 年 | 域 | 构造（只写读到的） | 可验证 | 用途 | 证据 | URL |
|---|---|---|---|---|---|---|---|
| 1 | ether0（FutureHouse）2025 | 化学 | 640,730 题、18 类任务、375 子任务（Table1）。题目来自 ChEMBL、COCONUT、ORD、PubChem 等，作者称只用已合成分子。SFT 轨迹：DeepSeek-R1 在训练题子集上生成，8192 token 预算；过滤为"以 XML 标签结尾、答案是合法 SMILES/SMIRKS、LLM 检查有相关推理"，**不要求答案正确**（R1 在许多任务上成功率 <1%），得 14,021 条。之后 7 个专家 GRPO，每类任务有独立验证器（RDKit 规则；溶解度编辑用 KDESol 模型；逆合成用 Molecular Transformer + 可购买 Bloom filter；MCQ 精确匹配；剖析任务 ECFP4 Tanimoto ≥0.7）。专家的 186,010 条正确序列蒸馏回通用模型。Gemini 2.5 Flash 改写部分题面。奖励 = 格式 × 准确，均二值。去污染：提取文本里**未见**对预训练数据的去污染说明 | 大部分是（规则/模型验证器），MCQ 类是 | SFT + 专家 RL + 蒸馏 + 通用 RL | 正文(部分) | https://arxiv.org/html/2506.17238v2 |
| 2 | ChemCoTBench / ChemCoTDataset 2025（NeurIPS D&B） | 化学（分子修饰、反应） | 分子来自 PubChem/ChEMBL/ZINC/Deep-Mol-Opt，反应来自 USPTO/Pistachio/Reaxys；滤掉含金属、过复杂、事实不一致。CoT 由 DeepSeek-R1 生成（摘要称 "expert-annotated"，方法节是 LLM 蒸馏，二者冲突）；GPT-4o 验证模板一致性；13 名化学博士生检查化学实体，报告基准样本准确率约 89–90%，未明确说 22,000 条全部被审。22,000 条 CoT；基准 1,495 样本 22 任务；SFT Qwen2.5 1.5B–32B；未用 RL。提取文本中**无**显式去污染步骤 | 部分（修饰类需性质打分器） | SFT | 正文(部分) | https://arxiv.org/html/2505.21318v3 |
| 3 | MolReasoner 2025 | 分子描述/生成 | ChEBI-20 训练集分子-文本对，SELFIES；提示里加入环数、芳香性、分子量、EFG 官能团；GPT-4o 写逐步推理；描述样本经语义一致性检查，生成样本需结构合法且语义连贯；约 18k（描述）+24k（生成）CoT。Mol-SFT(Qwen2.5-7B-Instruct, 4 epoch)→GRPO。奖励 = 0.5+1.5×(语言指标均值 或 指纹/SELFIES/片段/官能团匹配均值)，格式错为 0。评测 ChEBI-20 test，三 seed，GPT-5 评审（与专家 30 例平均偏差约 0.38/5）；OOD：HellaSwag/ARC-e/OBQA/SciQ/TOMG | 描述类弱（BLEU/ROUGE 非真值）；生成类较强 | SFT + RL | 正文(部分) | https://arxiv.org/html/2508.02066v2 |
| 4 | Chem-R 2025 | 化学 | 题目来自 ChemLLMBench、ChEBI-20、TOMG-Bench、USPTO 的官方划分；OOD 用 ChemCoTBench 的 4 个优化任务。"协议蒸馏"：Llama-3.3-70B 教师对每任务采 k 个正例和 k 个负例，正例变成逐步协议、负例变成每步的警示；再把协议+官能团+正确答案给教师写 CoT。**拒绝采样**：去掉答案让模型仅凭推理重新给答案，与参考一致才保留。每主要任务约 100k 样本。GRPO 采样权重 ∝ (1−s_t)^α（s_t = 任务验证准确率）；无格式奖励。声明"测试集分子不进训练集"，其余去污染细节未读到 | 是（精确匹配/分类/产率） | 基础 SFT + 蒸馏 SFT + GRPO | 正文(部分) | https://arxiv.org/html/2510.16880v2 |
| 5 | ChemDFM-R 2025 | 化学 | ChemFG 预训练约 101B token（文献 79B / 分子 22B / 反应 0.6B）；用 SMARTS 官能团库（83→241 类）与 USPTO-FULL 原子映射做"原子化知识"标注，三位专家抽 100 条：分子 98%、反应 89% 准确。蒸馏集：约 70% 指令数据 + 约 22% 伪推理（官能团+关键中间步骤）+ 约 8% DeepSeek-R1/o3-mini 理据；教师被给定答案和官能团信息。仅可验证任务进 RL（纯文本任务排除）。去污染：按产物排除 USPTO 测试集；附录 E.1 未读到 | 部分 | CPT + 蒸馏 SFT + RL | 正文(部分) | https://arxiv.org/html/2507.21990v3 |
| 6 | DrugR 2026 | 分子优化 | 摘要级：GRPO，对输出的不同字段（特征定位准确率、推理多样性、设计有效性）分别给奖励 | 部分 | RL | 检索摘要 | https://arxiv.org/html/2602.08213 |
| 7 | RePO 2026 | 指令式分子优化 | 摘要级：RLVR 在相似度约束下反馈稀疏，加参考分子引导项 | 是 | RL | 检索摘要 | https://www.alphaxiv.org/overview/2603.05900 |
| 8 | RetroReasoner 2026 | 逆合成 | 摘要级：奖励 = 往返准确率（预测反应物经前向模型回到产物） | 是（模型型验证器） | RL | 检索摘要 | https://arxiv.org/pdf/2603.12666v1 |
| 9 | ReaSyn 2025 | 可合成分子生成 | 摘要级：结果型 RL 微调 | 是 | RL | 检索摘要 | https://arxiv.org/pdf/2509.16084v1 |
| 10 | TxGemma / Mol-Instructions 类 | 药物发现 | 已在 T14（TxGemma），Mol-Instructions 被 PFUA 当题源（见 #16） | | | T14已读 | 见第 1 节 |

### 2.2 生物：DNA、蛋白、细胞

| # | 名称 / 年 | 域 | 构造 | 可验证 | 用途 | 证据 | URL |
|---|---|---|---|---|---|---|---|
| 11 | BioReason 2025 | DNA+LLM | KEGG 派生推理集：1,449 条变异-疾病条目、37 种疾病，测试 290 条（Table1），训练数未给；序列对（参考/变异，均约 4,000 bp）；**Claude 3.7 Sonnet** 基于 KEGG 疾病上下文生成理据，均 303.8 词，未见独立验证/过滤步骤。VEP-Coding：ClinVar 致病 + gnomAD v3.1.2 良性（AN≥25,000, MAF>5%），按染色体划分（8 号染色体作测试），GPT-4o 为每条生成 50 个改写问题，50,083 条核心、测试约 1.23K；VEP-Non-SNV：ClinVar 2024-02-28，≥2 星，36,088 条，测试 873。SFT 只对 think+答案算 loss；GRPO 奖励 = 正确 +2.0（子串匹配）+ 简洁 0.5 + 格式 0.5（Dr. GRPO，无 critic）。**GPT-4o 改写是否与测试重叠、Claude 轨迹是否被验证，文中均未描述** | 答案标签可验证；轨迹不可验证 | SFT + RL | 正文(部分) | https://arxiv.org/html/2505.23579v2 |
| 12 | PFUA 2026 | 蛋白功能 | 冷启动：Mol-Instructions 的蛋白题 + **Kimi-k2-0905** 教师，模板里**给出金标答案**让教师"解释如何推出"；基线版 2,000 条 SFT；未描述过滤。RL 奖励 = 格式 + 准确（ROUGE-L / F1）。基准：Mol-Instructions、UniProtQA、PDB-QA、CAFA；**未说明训练-评测重叠与同源处理**；工具式智能体用 MMseqs2 对 Swiss-Prot 检索（573,661 条）。作者称：RL 只强化关键词模式而非生物知识 | 部分（ROUGE/F1 是代理指标） | SFT + RL | 正文(部分) | https://arxiv.org/html/2601.03604v2 |
| 13 | BioReason-Pro 2026 | 蛋白功能(GO) | 摘要级：Qwen3-4B，>130K 条合成推理轨迹，再 RL，GO 预测 Fmax 73.6%（二手摘要，未核验） | GO 标签可验证 | SFT + RL | 检索摘要 | https://bowangs-imac.tailc7313a.ts.net/BioReason-Pro-Paper.pdf |
| 14 | ProtRLSearch 2026 | 蛋白检索智能体 | 摘要级：多轮检索 RL，多维奖励（关键词/格式/工具/答案质量），ProtMCQs 3,000 题 | MCQ 可验证 | RL | 检索摘要 | https://www.alphaxiv.org/abs/2603.01464 |
| 15 | 蛋白 GRPO 项目日志（非论文） | 蛋白 | 个人博客，称发现训练/评测蛋白重叠抬高了早期结果；SFT 与 GRPO 之间不同变体排名反转 | 是 | RL | 检索摘要（博客，仅作警示线索） | https://jinyeop3110.github.io/protein-llm.html |
| 16 | C2S-Scale 2025 | 单细胞 | 基于 Gemma，>50M 转录组，GRPO + 生物奖励（问答、扰动预测）；细节见 T14 | 部分 | CPT+SFT+RL | T14已读；原文未重读 | https://www.biorxiv.org/content/10.1101/2025.04.14.648850.full.pdf |
| 17 | CellVerse 2025（NeurIPS） | 单细胞评测 | 摘要级：四类单细胞多组学转语言 QA，三层任务（细胞类型注释/药物响应/扰动），14 个 LLM；药物响应上无模型明显优于随机；部分模型输出完整推理路径 | 是（标签） | 评测 | 检索摘要 | https://arxiv.org/pdf/2505.07865 |
| 18 | NatureLM 2025 | 多模态序列 | 摘要级：143B token 预训练 + 指令微调，1B/8B/46.7B；无明确推理轨迹构造 | | SFT | 检索摘要 | https://arxiv.org/abs/2502.07527 |

### 2.3 材料

| # | 名称 / 年 | 构造 | 可验证 | 用途 | 证据 | URL |
|---|---|---|---|---|---|---|
| 19 | 稳定材料 LLM 推理 + RL（NeurIPS 2025） | 摘要级：以能量相关的可验证奖励做 RL，对比 SFT | 是（能量） | RL | 检索摘要 | https://nips.cc/virtual/2025/125960 |
| 20 | CrystalReasoner 2026 | 摘要级：多目标稠密奖励（物理有效、化学一致、热力学稳定） | 是 | SFT+RL | 检索摘要 | https://www.alphaxiv.org/abs/2605.14344 |
| 21 | MatMind 2026 | 摘要级：物理信息 RL；二手页含 TODO 占位，疑为草稿 | 是 | RL | 检索摘要 | https://arxiv.org/html/2606.07712 |
| 22 | MatBrain / Mat-252K-SFT 2026 | 摘要级：252K 指令对，Mat-T1 用 DAPO 做多步工作流 RL | 部分 | SFT+RL | 检索摘要 | https://arxiv.org/pdf/2604.11540 |
| 23 | 材料 RLVR 是否迁移的基准 2026 | 摘要级：Materials Project，E_hull ≤0.1 eV/atom，研究 RLVR 收益是结构迁移/性质迁移还是记忆 | 是 | 评测 | 检索摘要 | https://www.alphaxiv.org/abs/2606.21830 |
| 24 | CrystalGym 2025 | 摘要级：材料发现 RL 环境，带宽优化困难 | 是 | RL 环境 | 检索摘要 | https://arxiv.org/pdf/2509.23156 |

### 2.4 多学科文本科学与知识图谱合成

| # | 名称 / 年 | 构造 | 可验证 | 用途 | 证据 | URL |
|---|---|---|---|---|---|---|
| 25 | MegaScience / TextbookReasoning 2025 | 约 12k 本大学教材、7 学科，650k 推理题，参考答案取自教材；MegaScience 为 1.25M 条开源数据的消融式混合；15 个评测；发布 7 个模型 | 参考答案（部分） | SFT | 摘要页 | https://arxiv.org/abs/2507.16812 |
| 26 | WildSci 2026 | Nature Communications 论文（2024-04 前），9 学科，约 56K 题（每篇 3 题）；Qwen2.5-32B/Qwen3-32B 出题+理据；规则/关键词滤掉依赖图表/具体数字的题；对 GPQA/SuperGPQA/MMLU-Pro 做 13-gram 去重，重叠 0.0%；选项 4→10；8 票模型投票（含"不可回答"选项，多数选它的丢弃）；分 4 档一致度；All Aligned 经 Gemini 抽验 95–96% 一致；GRPO 二值奖励，Qwen2.5-1.5B 在 WildSci-Val 46.70→80.48，三个外部集均值 24.52→31.78 | 弱：标签是模型投票，非真值 | RL | 正文(部分) | https://arxiv.org/html/2601.05567v1 |
| 27 | 神经科学 KG 课程 RL（Stephen & Jha）2026 | 教材 → KG（种子 6,157 三元组，双 LLM 一致才留；扩展后 19,755 三元组）；DFS 取 1–5 跳路径，剪枝高度数节点；Gemini 2.5 Flash 生成选择题+CoT；1 跳 13,919、2 跳 30,000（5,000 留给 RL）；3–5 跳各 1,000 条为评测。奖励 = 正确 ±1 + 路径概念覆盖（≤0.8，且仅答对才给）。去污染：文中未描述，仅 RL 题与 SFT 隔离；另有 Sec.6.5 与 Sec.7 数字不一致 | 是（KG 可回溯） | SFT + RL | 正文(部分) | https://arxiv.org/html/2605.25183v1 |
| 28 | Kansal & Jha 2026（KG 路径作隐式奖励） | 摘要级：1–3 跳医学路径，LoRA SFT → GRPO；称 SFT 提供知识、RL 提供组合能力 | 是 | SFT+RL | 检索摘要 | https://arxiv.org/pdf/2601.15160v3 |
| 29 | Dedhia et al. 2025（自底向上领域超智能） | 摘要级：KG 基元生成任务，QwQ-Med-3，ICD-Bench | 是 | SFT+RL | 检索摘要 | https://arxiv.deeppaper.ai/papers/2507.13966v1 |
| 30 | Fleming-R1 2025 | 摘要级：维基衍生医学 KG（>100,000 实体）合成多跳题 + CoT 冷启动 + 两阶段 RLVR(GRPO) | 是 | SFT+RL | 检索摘要 | https://arxiv.org/html/2509.15279v1 |
| 31 | PrimeKG 推理轨迹集（HF 数据卡） | 摘要级：由 PrimeKG 通过程序合成/逻辑编程生成 CoT，无 LLM 教师 | 是（程序生成） | SFT | 检索摘要 | https://huggingface.co/datasets/extrasensory/reasoning-biochem |
| 32 | SciInstruct / SciGLM 2024 | 摘要级：LLM 对无标签科学题生成逐步推理→自我批判→修订；指令质量分类器过滤；物理/化学/数学/形式证明；ChatGLM3-6B 提升 4.87%、32B 提升 2.67%（二手摘要，版本间说法不一） | 弱 | SFT | 检索摘要 | https://arxiv.org/abs/2401.07950 |
| 33 | SCP-116K 2025 | 摘要级：高教材料中 116,756 条题-解对 | 弱 | SFT | 检索摘要 | https://arxiv.org/abs/2501.15587 |
| 34 | SciKnowEval 2024 | 摘要级：评测集，五层（记忆/理解/推理/辨别/应用），生物/化学/材料/物理 | 是 | 评测 | 检索摘要 | https://arxiv.org/html/2406.09098v4 |
| 35 | NaturalReasoning | 仅在 WildSci/MegaScience 比较中被提及（约 2.8M 条，取自预训练语料）；**原文未读** | | | 未读 | — |

另 T14 已读：SciReasoner、Intern-S1、TxGemma、SciDFM、BioMatrix、Carbon-X、Proteo-R1、COS（第 1 节）。

**计数**：新增条目 33 项（#10 与 #35 只是指针，实质新作 31 项）；其中我实际打开正文(部分) 9 项（#1,2,3,4,5,11,12,26,27）、摘要页 1 项（#25），其余仅检索摘要或未读。

## 3. 综合

### 3.1 构造配方分类（题源 × 理据来源 × 验证器 × 规模）

| 配方 | 题源 | 理据/轨迹来源 | 验证器 | 代表（规模取自上表） |
|---|---|---|---|---|
| A. 程序可验证题 + 专家 RL + 蒸馏回通用 | 已有数据库（ChEMBL、COCONUT、ORD 等）按任务模板生成 | R1 少量冷启动（不要求答对）；专家 RL 自己产生正确轨迹 | 任务专属程序/小模型验证器 | ether0：640,730 题 → 14,021 冷启动 + 186,010 蒸馏 |
| B. 带金标答案的"事后解释" | 现有指令集（Mol-Instructions、ChEBI-20、KEGG） | 强教师拿到答案后写理据 | 无，或仅格式/一致性检查 | BioReason(Claude 3.7)、PFUA(Kimi)、MolReasoner(GPT-4o ~42k)、ChemDFM-R(教师获知答案+官能团) |
| C. 拒绝采样回验 | 基准官方训练划分 | 教师先产协议再写 CoT | 去答案后重答，一致才留 | Chem-R |
| D. 结构化先验注入提示 | 分子库 | 教师 + RDKit 提取的官能团/原子映射 | 专家抽检（98% / 89%） | ChemDFM-R、MolReasoner、ChemCoTBench |
| E. 从文献出题 | 论文/教材 | LLM 出题+理据 | 多模型投票、关键词/规则过滤、n-gram 去污染 | WildSci(56K)、TextbookReasoning(650k)、SciInstruct |
| F. 知识图谱路径合成 | 受验证 KG | LLM 或程序把路径写成 CoT | 路径可回溯；路径概念覆盖作过程奖励 | Neuro-KG(1–5 跳)、Fleming-R1、PrimeKG 轨迹集 |
| G. 物理/模拟器奖励 | 生成任务 | 模型自采样 | 能量/稳定性/往返合成 | 稳定材料 RL、CrystalReasoner、RetroReasoner |
| H. 工具增强轨迹 | 蛋白功能题 | 智能体调用 MMseqs2 等 | 标签 | PFUA、ProtRLSearch（摘要级） |

过程 vs 结果验证：本次读到的工作基本全是**结果**奖励；唯一的过程性信号是 Neuro-KG 的路径概念覆盖（受正确性门控）、DrugR 的字段级奖励（摘要级）、Chem-R 的任务难度重采样（不是过程奖励）。没有找到化学/生物里真正的过程奖励模型比较（我只搜了一次，结论仅限"本次检索未发现"）。

### 3.2 各模态：已有配方与缺口

| 模态 | 已有 | 缺口 |
|---|---|---|
| DNA/RNA | BioReason(B+KEGG)、Carbon-X(SFT+GRPO，T14)、SciReasoner(CoT+DAPO，T14) | 变异效应之外的任务（启动子/剪接/RBP，对应矩阵 D1–D3）几乎无推理数据；轨迹无验证；RNA 基本空白 |
| 蛋白 | PFUA、BioReason-Pro、ProtRLSearch（摘要级）、SciReasoner | 功能/GO 之外（定位、突变适应度，P2–P3）空白；同源泄漏处理几乎不报；ROUGE 类奖励不是真值 |
| 小分子 | ether0(A)、Chem-R(C)、ChemDFM-R(D)、MolReasoner(B)、ChemCoTBench | 数据最丰富；缺口是性质/毒性（C1–C2）的"可验证理据"（多数性质标签是实验值，轨迹只能事后解释）、反应条件/产率（C3）的推理数据 |
| 细胞/组学 | C2S-Scale(GRPO)、CellVerse(评测) | 疾病/刺激状态与细胞问答（S2–S3）几乎无公开轨迹构造细节；CellVerse 显示药物响应上 LLM 不优于随机（摘要级），说明可能无可学信号 |
| 材料 | 稳定性/能量奖励的生成 RL | 性质理解（M1–M3）上没有读到推理轨迹数据；现有多为生成不是理解 |
| 文本科学 | MegaScience、WildSci、SciInstruct、SCP-116K | 与序列/实体联动的文本推理（用实体包出题）没有 |

### 3.3 风险

1. **基准泄漏**：ChemCoTDataset 与 ChemCoTBench 同源，提取文本里无去污染步骤；Chem-R 只声明测试分子不入训练；BioReason 的 GPT-4o 改写题与测试重叠未说明；蛋白博客称训练/评测蛋白重叠抬高结果。化学里"分子级"去重不等于"任务/骨架级"去重。WildSci 的 13-gram 对 GPQA 等得 0.0%，但这只覆盖文本，不覆盖实体/同源。
2. **理据不可验证**：配方 B 给教师金标答案，理据是事后合理化，可能自洽但错误（ether0 明确不要求冷启动答案正确，是诚实做法；BioReason/PFUA 未见过滤）。PFUA 作者自己报告 RL 只强化关键词模式。
3. **模板坍缩**：ether0 用 Gemini 改写题面是为了防止模板过拟合；MolReasoner 的 SELFIES 模板、BioReason 的 50 条 GPT-4o 改写/样本都可能只在表面多样。WildSci 的推理类型分布（数值计算 40.00%、因果 37.59%、概念 22.41%）说明类型分布也需监控。
4. **标签是模型投票**：WildSci 的"真值"是 8 票模型多数，All Aligned 经 Gemini 抽验仅 95–96%，其余档位更低。
5. **蒸馏许可**：教师涉及 Claude 3.7 Sonnet、GPT-4o、Kimi、Gemini、DeepSeek-R1、o3-mini、Llama-3.3；这些的使用条款是否允许用其输出训练竞争模型**我没有逐份核对**，需单独审（与 AGENTS.md 的"仅内部非商用"一并看）。
6. **评测口径**：描述类用 BLEU/ROUGE（MolReasoner）、ROUGE-L/F1（PFUA）不是真值；评审模型（GPT-5）作裁判有自身偏差。
7. **数字不一致**：同一篇内部有矛盾的并不少（ChemCoTBench 摘要 vs 方法节；Neuro-KG Sec.6.5 vs Sec.7；T14 已记录的 SciReasoner）。引用数字前须回到原表。

### 3.4 两周内实习生可回答的研究问题（基于我们的资产）

资产：L1 来源记录、L3 实体包+facets 训练条目、T14 matrix.csv（18 个目标）。每题给出可检验输出。

1. **泄漏基线**：对 matrix.csv 中 18 个目标的评测实体（分子/蛋白/序列），统计我们 L3 条目与其在"实体 ID / scaffold / 同源簇"三级上的交集率，并对照 ether0、Chem-R 的"仅分子级排除"口径，给出哪一级交集最大。输出：一张按目标列的表。
2. **模板可验证化**：从 L3 里选 C1（ESOL/Lipophilicity）和 X3 类的实体包，写 3 个 ether0 式程序验证器（RDKit 规则即可）并统计"可由 facets 机器出题且可程序判定"的实体包占比。输出：占比与失败原因分类。
3. **事后解释 vs 事前推导**：同一批 200 个有金标的实体包题，分别让教师"带答案写理据"与"不带答案推导"，用 Chem-R 的去答案回验测一致率。输出：两种配方的回验通过率与成本。（教师选择受许可限制，先用开放权重教师。）
4. **facet 作 KG**：把 L3 facets 的实体-关系组成小图，复刻 Neuro-KG 的 1–3 跳出题与路径覆盖奖励，统计图中可出的跳数分布与高度数节点占比。输出：每跳可生成题数。
5. **轨迹验证率测量**：对公开可得的少量轨迹样例（ether0/ChemCoTDataset 的 README 或数据卡所列样例，不下载全量），用 RDKit 检查中间 SMILES 的合法性比例。输出：n 与比例。
6. **难度分布**：用一个小开放模型对 100 道 C/P/D 类题采样 8 次，算通过率分布，看多少题落在 ether0 式"非平凡"区间（既不全对也不全错）。输出：直方图，用来估算有效 RL 题比例。
7. **DNA/RNA 题型空白验证**：D1–D3 对应的 L3 条目里，有多少带可用于理据的 facets（物种、位置、调控标签）？对照 BioReason 只用 KEGG 变异的事实，列出可扩展的题型。
8. **同源泄漏小实验**：用 MMseqs2 对 P1–P3 的评测蛋白与 L3 蛋白做 30%/50%/90% 同一性比对，得到泄漏比例；检验蛋白博客提到的"训练/评测重叠"在我们库里有多大。（该比对属中等规模计算，走 executor，不在 n01 上跑。）
9. **多模型投票标签质量**：复刻 WildSci 的投票筛选，对 100 道 L1 来源文本出的题，用 3 个开放模型投票，再人工抽 50 道，测"All Aligned"档的真实正确率。输出：与 95–96% 的对照（口径不同要写明）。
10. **指标与真值**：对 X1（MoleculeQA/ChEBI-20 描述）这类 BLEU/ROUGE 评测，抽 50 个样例，人工判断 BLEU 最高与"事实正确"最高是否一致，量化代理指标偏差。
11. **许可清单**：整理 #1–#5、#11–#12 所用教师模型的输出使用条款，形成一张"可否用于训练、是否限非商用"表（只读条款页）。

### 3.5 先读哪几篇（≤8）

1. ether0（#1，https://arxiv.org/html/2506.17238v2）：最完整的"可验证题 + 专家 RL + 蒸馏"配方，且诚实地不要求冷启动轨迹答对。
2. Chem-R（#4）：拒绝采样回验 + 难度加权 GRPO，最适合直接借鉴的过滤方法。
3. BioReason（#11）：DNA 域唯一公开的轨迹构造，同时是"未验证的事后解释"的反面教材。
4. SciReasoner（T14 已读，https://arxiv.org/html/2509.21320v1）：与我们模态最接近，注意其 token 数矛盾。
5. ChemDFM-R（#5）：把官能团/原子映射作为结构化先验，且报告了标注准确率。
6. WildSci（#26）：文献出题 + 投票 + n-gram 去污染的完整流水线，规模和数字最清楚。
7. 神经科学 KG 课程（#27）：与我们"实体包+facets"最像的构造思路（图路径→题→路径奖励）。
8. PFUA（#12）：关于蛋白 RL 只强化关键词的负结果，建议先读以避免重复踩坑。

## 4. 未做 / 限制
- 没有打开：#6–#10 之外的摘要级条目（见证据列），其数字只是线索。
- WebFetch 只返回每页前约 100k 字符的提取，ether0 的 Sec.C.2（来源细节）、ChemDFM-R 的附录 D/E、Chem-R 的完整 Table 4 未读到。
- 没有核查任何教师模型许可条款，没有跑任何代码。
- 相关遗漏：ChemLLM、Mol-Instructions、Evo 系推理、SciDFM 之外的部分工作未单独检索。
