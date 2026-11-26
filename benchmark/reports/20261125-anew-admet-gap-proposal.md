# 围绕现有 benchmark 补充 task 的方案（v1，待 review）

标记：[读]=本会话读到的文件/数据；[记]=凭记忆，未核实，须 reviewer 或后续查证；[估]=推算。

## 0. 现状（[读]）
- 阶段一表 `benchmark/phase1-benchmarks.md`：53 行（蛋白 EC/GO/定位/CLEAN/Fold/结构/PFUD/OPI，DNA GUE+GB+NT，RNA BEACON，分子 ESOL/Lipo/BBBP/ClinTox/HIV/MoleculeQA/Buchwald/Suzuki/FS/RS/ChEBI，相互作用 PDBBind/BindingDB/PPI，3D QM9/rMD17/LBA，4 个通用护栏）。
- 总目录 `benchmark/tasks.csv`：150 行，**已含**但阶段一未选的：Name Conversion×4（各 2,993）、SIDER（143）、Text-based Molecule Generation、Molecule Editing×3、Molecule Optimization×6、Customized Molecule Generation×3、蛋白 Annotation Prediction 系列、Knowledge Mining×3、Text-based Protein Design、3D 条件生成等。SMolInstruct 14 个 test 文件本地全有（`scientific-v1/prepared/SMolInstruct/raw/test`）。
- 新增 ADMET（M104 票 04）：TDC 22 + PharmaBench 11 + 已有 5（BBBP/ClinTox/HIV/ESOL/Lipo）= 38 个视图，转成 scinetics-std，协议均 `unchecked`；取分方式（Yes/No logprob vs 概率解析）待用户选。

## 1. 我的判断标准
1. 本地数据/一手来源能否直接拿到（体量小、许可明确）。
2. 官方指标和划分是否固定（不自拟）。
3. 与训练数据的关系：同源 seen / unseen / 未知（只做标注，不做去重审计）。
4. 区分度：测试集够大，两模型差异能超过噪声（见 §3）。
5. 取分方式：生成式 vs 需要连续分数（logprob）。

## 2. 候选清单

### A 档：几乎零成本（数据已在本地，只缺转换/协议）
| # | task | 理由 | 本地状态 | 指标 |
|---|---|---|---|---|
| A1 | CYP1A2_Veith、CYP2C19_Veith | AID 1851 同一张表还有这两个同工酶 [读：Panel Name 含 p450-cyp1a2 Active 6,000/Inactive 7,256；cyp2c19 5,913/7,532；`raw/molecule/pubchem-aid1851`]；TDC ADME 页有同名数据集 [记] | 已在 L1 | AUPRC/AUROC（TDC 口径 [记]） |
| A2 | Tox21（12 终点）、ToxCast、SIDER、BACE | MoleculeNet 原件已在 L1（tox21 7,831 / toxcast 8,597 / sider 1,427 / bace 1,513 [读 ticket]） | 在 L1 | AUROC（MoleculeNet 口径 [记]） |
| A3 | SMolInstruct 已有 6 项补进阶段一：Name Conversion×4、Text-based Molecule Generation、SIDER | 已指令化，已有 test，EM/规范化规则已写在 tasks.csv | 本地全有 | EM 等 |
| A4 | PharmaBench 随机划分版本（现只转了 scaffold） | 论文含 random+scaffold 两种 | 已下载 | MAE/AUROC |

### B 档：需要下小数据集（<1GB），与 ADMET 同族或同 pipeline
| # | task | 理由 | 来源（[记]，须核） | 指标 |
|---|---|---|---|---|
| B1 | 环肽膜通透性 | Anew 的四个 ADMET 汇总评测之一（环肽通透）；公开库 | CycPeptMPDB（Li 等 2023） | 回归，Pearson/Spearman |
| B2 | 抗体可开发性 | Anew 四评测之一 | TDC `TAP`/`SAbDab_Chen`；Ginkgo GDPa1（~246 抗体，多项 assay） | 分类 AUROC；回归 Spearman |
| B3 | 药物-靶标亲和力 | 我们已有 BindingDB（L1/L2、SFT 里 3.2M measurement），目前评测只有 PEER BindingDB | TDC DTI：DAVIS、KIBA、BindingDB_Kd | MSE/CI/Pearson |
| B4 | DDI / 药物协同 | ADMET 之后的药物开发链：DrugBank DDI、DrugComb | TDC | 多分类 Macro-F1 / 回归 |
| B5 | PEER 剩余任务：Fluorescence、Stability、β-lactamase、Solubility、Binary localization | 阶段一已用 PEER v2 包装，同 harness | PEER | Spearman/ACC |
| B6 | DeepSTARR 增强子活性 | M95 缺口表把 DeepSTARR 序列列为必须新建的 CPT 来源，但评测里没有对应项 | DeepSTARR（de Almeida 2022） | Pearson |
| B7 | 酶动力学 kcat/Km | Rhea/EC 已在资产里；连接 EC 与分子 | DLKcat/CatPred 等 | Spearman/R² |

### C 档：新评测形态（需要 logprob / 似然打分，或改 harness）
| # | task | 说明 |
|---|---|---|
| C1 | ProteinGym 子集（DMS 适应度） | Spearman；需要序列似然或 logprob 打分，不是问答 |
| C2 | 变异致病性（ClinVar 错义；DNA 非编码变异） | AUROC；logprob |
| C3 | ADMET 全套的 AUROC/AUPRC 本身 | 同样依赖 logprob（用户待选）；一次实现，A1/A2/B2/B3 都受益 |

### D 档：领域知识 MC（现在只有 GPQA/MMLU-Pro/ProteinLMBench 一项）
- ChemBench、SciKnowEval（化学/生物）、LAB-Bench（SeqQA、CloningScenarios、ProtocolQA、DbQA）、BioASQ/PubMedQA [均记]。用 EvalScope 原生选择题，成本低，但与分子/蛋白专用 token 关系弱；要回答的是“专用模型有没有丢通用科学知识”。

### 不建议
- GUE 再加端点（T80-07：24 个 GUE 端点测不出区分度）。
- 大规模虚拟筛选（DUD-E/LIT-PCBA 的富集因子）：需对成千上万分子逐一打分，不适合生成式 LLM。
- 用我们自己的 L1/L2/L3 来源现造 benchmark（身份映射、STITCH 关系判别等）：与训练同源，只能当记忆探针，不能当能力证据。
- PharmaBench 与 TDC 在上游重叠（AZ、Xu-AMES、Martins-BBB、Delaney）：两榜分开，别合并。

## 3. 区分度估算（[估]，TDC 固定测试集大小为 [读]，独立 AUROC 差的 95% 区间半宽用 Hanley-McNeil，AUC 取 0.75；Spearman 用 ρ≈0.5 的 Fisher 近似；两模型在同一测试集上误差相关，实际更小）
| 档 | 任务 | n_test | 两模型需差多少才算显著 |
|---|---|---|---|
| 大 | CYP2C9/2D6/3A4_Veith、AMES | 1,457–2,626 | AUROC ≈ 0.03–0.04 |
| 中 | Lipophilicity、PPBR、Solubility_AqSolDB、LD50 | 559–1,997 | Spearman ≈ 0.05–0.09 |
| 小 | DILI 96、HIA 117、hERG 132、Bioavailability 128、Half_Life 135、CarbonMangels×3 135 | 96–135 | AUROC/Spearman ≈ 0.12–0.18 |
结论：约 1/3 的 TDC 任务在两个 9B 模型之间只有大差距才测得出；合并成家族分数（ELO 或宏平均）前须带 CI。

## 4. 横向问题
1. **训练同源**：SFT 含 BBBP/ClinTox/HIV（M90 l3-expanded）、AqSolDB 26,856、MoleculeNet property 36.6M（任务分布未统计）、BindingDB 3.2M。凡 seen 的任务在榜上标注，不拿它当泛化证据。
2. **家族权重**：38 个 ADMET 视图加 53 行阶段表，分子性质会盖过其他模态；报告按“家族”聚合（ADMET 一族、DNA 一族…），不混分母（现有规则）。
3. **零样本可测性**：两个模型若都没学过 ADMET 终点，AUROC 会贴近 0.5，差异是噪声。是否用 few-shot（TDC 的 train_val 抽示例）、或只在 SFT 含 ADMET 数据的权重间比较，需用户定。
4. **取分方式一次决定**：Yes/No logprob vs 概率解析，决定 A1/A2/B2/B3/C1/C2/C3 能不能做。

## 5. 我的推荐顺序
1. 先定取分方式（C3），否则 A/B 档分类题没法算 AUROC。
2. A3（SMolInstruct 补 6 项，零成本）+ A1（+2 CYP）+ A2（Tox21/SIDER/BACE）。
3. B1/B2（对齐 Anew 四评测）→ B3（DTI）→ B5（PEER 剩余）→ B6（DeepSTARR）。
4. D 档单独挂“通用科学知识”护栏。
5. C1/C2 等 logprob 通路稳定后再说。

## 6. 我自己不确定的点（请 reviewer 重点打）
- 是否该继续加 ADMET 同族，还是该把预算转向“暂时没有任何评测的模态/能力”（酶动力学、变异效应、抗体、蛋白-蛋白设计）。
- A2 的 Tox21/ToxCast 与 SFT 中 36.6M property_moleculenet 很可能同源，价值是否被高估。
- B1/B2 的来源与许可我没核；GDPa1 样本太少（~246）是否值得。
- D 档是否越界（不属于“围绕现在 benchmark 补充”）。
- 区分度估算的方法是否过于粗糙。
