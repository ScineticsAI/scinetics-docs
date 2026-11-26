# ESMFold 偏好优化：调研与固定 benchmark 实验

状态：本轮执行与分析完成，未达到预设有效性门槛。固定 60 条真实蛋白 benchmark（训练 32 / 验证 12 / 测试 16），两轮共 108 次 DPO 与 18 次对照训练，最终选定 K4。独立测试中 DPO 平均 TM-score 0.929499，pLDDT 0.931164，差值 −0.001665，目标配对 95% CI [−0.004249, +0.000047]。这只检验冻结 ESMFold 上的 161 参数候选排序器，不是 ESMFold 坐标模型的 DPO 微调。记录截止：2026-10-26 11:08:36 UTC。

后续扩充见[跨领域规模调研与数据扩充](20261026-esmfold-scaling.md)，本页保留首轮固定 benchmark 的结果。

## 独立测试结果与本轮决定

16 个测试目标在候选池、超参数和 checkpoint 选择结束后才评分，共 64/64 个候选，全部请求的工具评分成功。模型方法按三个训练种子的逐目标均值报告；置信区间按目标配对重采样 10,000 次，条件于这三个已选模型，不涵盖更广泛的训练随机性。

| 方法 | 测试平均 TM-score | 相对 pLDDT |
|---|---:|---:|
| pLDDT 排序 | 0.931164 | +0.000000 |
| pTM 排序 | 0.931332 | +0.000168 |
| 固定 r3 | 0.928831 | -0.002333 |
| 固定 r7 | 0.931206 | +0.000043 |
| DPO（三种子均值） | 0.929499 | -0.001665 |
| 正例 SFT（三种子均值） | 0.931063 | -0.000100 |
| 打乱偏好（三种子均值） | 0.930322 | -0.000842 |
| Oracle 上限 | 0.931855 | +0.000691 |

DPO 对 16 个目标为 2 改善、4 下降、10 基本持平（差值绝对值 ≤10⁻⁶）。主要下降来自 9JW8_1（−0.01710）与 9LS8_1（−0.00981）；保留全部目标，不剔除负例。CI 包含 0，因此不把小样本结果称为显著恶化，但没有证据支持提升。

| 测试指标 | pLDDT | DPO | 方向 |
|---|---:|---:|---|
| Cα lDDT | 0.902973 | 0.900891 | 高优 |
| 全原子 lDDT | 0.851474 | 0.847972 | 高优 |
| CAD | 0.800538 | 0.797189 | 高优 |
| GDT-TS | 0.916761 | 0.916261 | 高优 |
| clashscore2 | 21.257935 | 21.190127 | 低优 |
| Ramachandran 异常 % | 2.477496 | 2.761217 | 低优 |
| DSSP Q3 | 0.926848 | 0.925945 | 高优 |

**解释与决定。** 本轮训练数值稳定，但验证集的小幅收益未泛化到测试集，多数准确性指标也下降。测试 K4 oracle 相对 pLDDT 仅 +0.000691，低于预设 +0.01 门槛，说明这一候选池在该测试分布下无法达到目标收益；不能据此否定直接优化结构生成模型的 DPO。K8 虽扩展开发集 oracle 空间，学习到的策略未达到采用门槛；遵守预设规则，没有再打开 K8 测试分数择优。保留 pLDDT 为本轮默认方案，不部署学到的排序器。

**稳定性与核验。** 两轮 126 次训练、10,080 个 epoch 的 loss/梯度均为有限值；108 次 DPO 共 8,640 个 epoch，最大裁剪前梯度范数 8.75273。独立脚本重算全部 11 种方法的逐目标和平均指标、检查 16 个测试 ID、全部训练 checkpoint 哈希与冻结 benchmark 哈希，结果 PASS。代码 `787063864f0a4d382bd28ab1222ccc53e3f803c9`，工作树干净，10 项实现测试通过。DPO、SFT 与打乱对照采用相同 epoch 上限，但搜索次数不同（每池 54/6/3），不能把它们的差异解释为严格等搜索预算下的算法优劣。GPU 推理任务均结束；本轮没有在 Pro5000-4 重复生成。

**下一轮最小有效检查。** 先在现有训练/验证目标上检验更强候选多样性和可学习信号；当前八个无参考结构特征可能不足以区分近似结构，这是待检验假设。若继续评估泛化，应新增独立测试集，当前 16 条保留作已公开历史 benchmark，不能在据其结果改方案后继续称盲测。若目标是 ESMFold 本体 DPO，需要另立可计算结构候选概率的随机生成/精修策略及坐标或适配器训练协议；本轮结果不能替代该实验。

证据：[最终结果](../../../../experiments/esmfold-dpo-benchmark-20261026/final-test/result.json)、[独立核验](../../../../experiments/esmfold-dpo-benchmark-20261026/audit.json)、[测试比较图](../../../../experiments/esmfold-dpo-benchmark-20261026/test-comparison.png)、[完整机器报告](../../../../experiments/esmfold-dpo-benchmark-20261026/final-report.json)、[代码哈希](../../../../experiments/esmfold-dpo-benchmark-20261026/code-manifest-final.json)。文中后续开发结果和初始计划均保留其当时口径，以本节为当前结论。

## 首轮开发结果与候选扩展（2026-10-26 UTC）

首轮 240/240 个候选已在 Pro5000-3 两卡生成完成；开发集 44 个目标、176 个候选的完整评分完成。首轮 54 次 DPO、6 次 SFT 与 3 次打乱偏好对照均完成，代码更新至 `7870638`，10 项测试通过。DPO 只训练 161 参数候选排序器，未更新 ESMFold 坐标或骨干参数。

验证集 12 个目标平均 TM-score：pLDDT 0.935970、pTM 0.936214、固定 r7 0.937308、DPO 0.937923、SFT 0.936419、打乱偏好 0.936800、oracle 0.938415。DPO 相对 pLDDT +0.001953，配置 beta=0.1、lr=0.003、TM margin=0.03，17 对偏好来自 6 个训练目标，三个种子选中 epoch 39/51/63。这是用于调参的验证结果，不是独立测试证据。

DPO 的验证集全原子 lDDT 为 0.854841（pLDDT 0.855461），CAD 为 0.799543（0.797464），clashscore2 为 25.0703（24.4092），Ramachandran 异常比例为 2.0797%（1.6110%）；多维度没有一致改善。证据：[开发分析](../../../../experiments/esmfold-dpo-benchmark-20261026/development-analysis.json)、[首轮选模](../../../../experiments/esmfold-dpo-benchmark-20261026/search/selection.json)。

评分首次遇到 6 份参考 PDB 的中性电荷字段不被 OpenStructure 接受。仅在临时评分输入中将该字段规范化为空白，不改坐标，补跑受影响的 24 次 OST；原始 PARTIAL 回执保留，开发集最终合并报告为 COMPLETE。后续评分使用同一修复。

候选协议 v4 保持 60 个目标及拆分不变，增加 5%/10% 输入遮盖、种子 17/29 的四个 r3 候选，真实氨基酸仍用于原子身份。每个推理 worker 的零遮盖与普通推理坐标差实测为 0。新增 240/240 候选已完成并校验哈希，其中开发集 176 个已完成全部评分。K8 采用相同搜索预算，仅当最优三种子验证 TM 比 K4 至少高 0.001 才使用 K8，否则保留 K4，随后一次性打开选定候选池的 16 个测试目标。协议见 [v4](../../../../experiments/esmfold-dpo-benchmark-20261026/protocol-candidates-v4.json)。

第二轮 54 次 DPO、6 次 SFT、3 次打乱偏好均完成。K8 最优 beta=1、lr=0.003、margin=0.02，99 对偏好来自 14 个训练目标；三种子平均验证 TM=0.937958，较 K4 仅 +0.000036，未达到 0.001 门槛。2026-10-26 11:03:52 UTC 选定 K4，冻结 checkpoint 清单后开始测试评分。证据：[候选池选择](../../../../experiments/esmfold-dpo-benchmark-20261026/candidate-selection.json)。未使用测试分数决定候选池或参数。

资源安排：Pro5000-3 曾暂时无空闲 GPU，排队后已在原授权节点完成新增候选推理。用户随后明确允许 Pro5000-4 两张空闲 GPU；本轮不重复生成，评分与排序训练继续使用 CPU。

## 真实候选 DPO 实验：协议 v3（2026-10-26 UTC）

状态：本协议已执行完成，当前结果见文首；下文保留设计与运行记录。用户已授权固定 benchmark 后迭代实验；本轮先回答有限候选选择策略的效果，ESMFold 坐标参数保持冻结。协议在推理与训练前保存于 H100-NAS `/nas/nas8/users/wzc/experiments/esmfold-dpo-benchmark-20261026/protocol.json`；实际名单在准入检查后写入 `frozen.json`，此后不因模型表现更换目标。

已冻结 60 条 50–320 aa、分辨率 ≤2.5 Å、单链且第一生物组装为单体的 X-ray 结构，要求完整序列与可观察残基一致、主链原子齐全。2023–2024 年发布结构用于训练 32 / 验证 12，2025 年结构用于封存测试 16。按固定哈希顺序选择，并排除与任何已选序列在全局 BLOSUM62 比对中 identity / 较短序列长度 ≥30% 的目标。该筛选不是折叠级去重，也未排除 ESM 预训练序列/同源暴露；仅为小规模真实数据试点。

固定 Hugging Face `facebook/esmfold_v1` revision `b76edc1c2b414f99056aff1e5d91d24a3ea8ba86`，transformers 5.6.0；每目标生成 num_recycles=0/1/3/7 四个候选。该实现额外执行一次初始 trunk pass，因此对应 1/2/4/8 次 pass。读取源码确认其 pLDDT 范围为 0–1；写入 PDB 时乘 100 以减少两位小数截断误差，清单显式指定 confidence_scale=100。Pro5000-3 负责推理，H100-NAS 既有工具环境负责全原子评分；跨池复制须核验哈希。

协议修订：初始 v1 的 50–160 aa 条件在检查 500 多个结构后仅取得约 21 条合格独立目标，因此在任何模型推理/评分之前将上限扩至 320 aa，重新按固定顺序选择；v1 协议、查询和筛选过程保存在实验目录 `protocol-v1/`。最初一次准备程序误将 PDB REMARK 内的 MODEL 文本计入多构象，被发现后改为仅统计行首 MODEL 记录并重跑；失败记录保留，未用于最终筛选。

v3 样本量修订：扫描完 5,670 个查询候选后，原选择顺序与配额下保留 44 条开发、16 条测试目标，未达到原定开发 48 条。在任何 benchmark 推理/评分前，将开发集按原顺序分为训练 32 / 验证 12，保留全部入选目标和原测试 16；质量与同源条件不变。v2 协议及尝试保存在 `protocol-v2/`。2026-10-26 10:22:17 UTC 冻结清单 SHA256 为 `26827eb6e8c4bbdbf15ff5af9e84fc7d7d7fa0ff680ecb9b72c04d4e63057dc1`；独立复核全部 1,770 个序列对，最大 identity/较短长度为 0.29932。推理目标数 60、候选数 240。准备阶段曾提高网络并发、增加断点续跑和先行同源排除；选择顺序和判定规则等价，失败/恢复记录保留。

主指标为同一候选池上每目标选中结构 TM-score 相对 pLDDT 排序的平均差。对照包括 pTM 排序、固定 r0/r1/r3/r7、均匀随机选择期望、仅优质候选 SFT、打乱偏好标签与 oracle。DPO 搜索 beta={0.1,1,10}、lr={0.0003,0.003}、TM margin={0.005,0.02,0.03}，每组合种子 11/22/33、最多 80 epoch；仅验证集选择配置和 checkpoint，保留未训练策略作为候选。沿用多指标偏好保护条件，观察 lDDT/CAD、构象异常与碰撞。选定全部配置后一次性评测封存测试，以目标为单位 bootstrap 10,000 次。预设有效性门槛：测试 TM 平均提升至少 0.01 且配对 95% CI 下界 >0；不达标如实报告无充分证据，不通过重选测试目标获得正结果。

运行进展：项目代码 `f8c6f7e` 已同步至 Pro5000-3；9 项测试通过，包括开发选模→封存评测端到端检查。两候选分片评分回归与历史全原子指标一致。Hugging Face 直连超时后经 hf-mirror 下载固定 revision，权重 8,442,062,570 bytes、SHA256 `2ee07356b125d1e3e57503c204111fd7323347fc4735d41d3caac57c2a78e116` 与 LFS 内容标识一致，完整文件清单见实验目录 `model-manifest.json`。权重仅在 Pro5000-NAS `/nas/nas8/users/wzc/models/esmfold_v1-b76edc1/`，H100-NAS 只保留清单。

本地冒烟 run `esmfold-local-smoke-a` 在 Pro5000-3 GPU 单卡使用 HF ESMFold，ESM stem FP16、折叠头 FP32，未开 autocast。1CRN / 1UBQ 的 r3 候选耗时 0.817 / 0.476 秒，峰值分配显存 8149.6 / 8165.8 MiB；本地 TM-score 为 0.36869 / 0.95786，与此前 API 结果接近，仅验证基座运行，不属于 benchmark 测试。加载器报告未提供 ESM contact regression head 两个参数；核对源码，折叠前向仅消费 ESM hidden states，不调用 contact prediction head，因此该缺项不影响本任务输出。两条预测及回执已复制回 H100-NAS `local-smoke/`。

270 aa 目标 8EJB 的独立 r7 显存冒烟 `esmfold-local-long-smoke-a` 完成，预测耗时 5.067 秒、前向峰值分配显存 8620.9 MiB。正式生成预定每卡一 worker、两卡按目标分片，并为加载瞬时占用与分配器缓存预留 30000 MiB/卡。实验目录 `run_pipeline.py` 在名单冻结后依次托管生成、开发评分、Pro5000-3 CPU 上的 DPO 搜索、封存测试评分和评测；阶段与失败见 `pipeline-status.json`。每段计算仍由资源执行器重新探测并持锁，脚本等待数据时不占 GPU。

参考论文 [Enhancing AlphaFold3 for Protein-Ligand Co-Folding via Reinforcement Learning](https://openreview.net/pdf?id=tJc4RUnenk) 的可检索正文描述的是条件扩散 AF3 风格模型的 KTO，以物理偏好作反馈，并包含仅正样本微调对照。检索正文的具体标签是配体 RMSD<2 Å 或通过 PoseBusters 物理检查即为正例；评估同时报告结构准确度与物理有效性。本轮借鉴其反馈与仅正样本对照思路，但对蛋白单链使用实验 TM/lDDT 标签，并把几何合理性作为保护条件，避免把物理可行直接等同于结构正确；不宣称复现 AF3-KTO。OpenReview 直接 PDF 下载被站点验证拦截，方法摘录由搜索索引读取，未取得可核验的全文 PDF。

## 当前判断

**不宜把文本 DPO 损失直接套在原版 ESMFold 的坐标输出上。** ESMFold 通常从序列给出一组确定性坐标；标准 DPO 需要可计算的条件策略概率 `log π(y|x)`。ESMFold 的 distogram 或 pLDDT 分布也不是整套三维坐标的归一化概率。若把任意坐标距离称作 `log π`，优化目标和 DPO 推导不一致。

建议分两步：先以冻结的 ESMFold 生成候选结构，训练**有限候选集上的 DPO 选择策略**，验证偏好数据与方法是否真有增益；只有当目标要求单次前向就改进坐标、且第一步显示足够增益时，再研究以 ESMFold 表征为条件的概率式结构生成/修正头及 Diffusion-DPO。第一步提高的是固定预算下最终选中结构的质量，不等于原版 ESMFold 坐标头本身变好。

## 相关论文与可迁移结论

| 工作 | 与本问题的关系 | 边界 |
|---|---|---|
| [Lin et al., *Science*, 2023：ESMFold](https://pubmed.ncbi.nlm.nih.gov/36927031/)；[官方实现](https://github.com/facebookresearch/esm) | 序列语言模型表征接折叠 trunk 和结构模块，无需 MSA；提供起点和可复现基线。 | 原版结构输出不能直接提供标准 DPO 所需的整结构似然。 |
| [Rafailov et al., DPO, 2023/2024](https://arxiv.org/abs/2305.18290) | 给出相对参考策略的成对偏好目标，可在可计算策略概率时直接训练。 | 论文实验是语言生成；其适用性不能自动外推到坐标预测。 |
| [Xu et al., *Protein Inverse Folding From Structure Feedback*, 2025](https://arxiv.org/abs/2506.03028) | 用折叠器反馈给候选**序列**标偏好，对逆折叠模型做 DPO；说明结构反馈可用于构建成对数据。 | 输入为目标结构、输出为序列，和本项目的序列→结构方向相反；文中 CATH 测试的 TM-score 增益不能视为 ESMFold 增益。 |
| [Xue et al., *Designability Preference Optimization*, 2025](https://arxiv.org/abs/2506.00297) | 用结构预测置信度作设计偏好，并尝试残基级偏好；提示局部标签可能有价值。 | 仍是序列设计；pLDDT 是模型置信度，不是实验结构准确度。 |
| [Wallace et al., Diffusion-DPO, 2023/2024](https://arxiv.org/abs/2311.12908)；[Jing et al., EigenFold, 2023](https://arxiv.org/abs/2304.02198) | 分别说明如何把 DPO 改写到扩散模型的训练目标、以及概率式蛋白结构预测的可行方向。 | 扩散 DPO 需要另建概率式坐标生成过程，不能直接替换原版 ESMFold 损失。 |
| [Abramson et al., AlphaFold 3, 2024](https://www.nature.com/articles/s41586-024-07487-w) | 扩散结构模块、多样本生成与排序提供架构参照。 | 复杂度高、任务覆盖更广；不是本试验的公平直接基线。 |
| [ProteinNet, 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6560865/)；[CAMEO 评分说明](https://cameo3d.org/help) | 为时间切分、同源性控制和 lDDT/TM-score 评估提供协议参照。 | 必须核对所选目标与 ESMFold 训练来源的重叠；数据集名称本身不能保证无泄漏。 |

本轮定向检索到的 DPO 蛋白论文集中于**逆折叠/序列设计**；尚未把其中任何结果认定为“DPO 已改善 ESMFold 正向结构预测”。这是一项检索结论，不是不存在相关论文的穷尽性证明。

## 可回答的问题与实验设计（第一阶段）

**问题。** 在相同 ESMFold 候选池和相同每目标推理次数下，利用实验结构构造的偏好对训练选择策略，是否比原版置信度排序更常选出准确结构？若候选池本身缺乏有意义的质量差，先停止 DPO 训练。

1. **冻结数据与身份。** 锁定 ESMFold checkpoint、代码版本、推理参数及目标清单。以单链、明确序列与可对齐实验坐标的目标为主；先选适中长度范围（建议 80–500 aa），按长度、二级结构和同源簇分层。PDB 发布日期、链、构象、缺失残基、实验方法、序列到坐标的映射逐条留痕。按同源簇拆训练/验证/盲测，优先再设时间晚于模型训练截止的测试集；模型训练截止与底层训练集可得性需先核实，不能仅凭“新 PDB”声称无泄漏。现有 [wwPDB 原始结构记录](../records/20261023-wwpdb-source-map.md)只可作为来源线索，尚不自动构成可用标签集。
2. **冻结候选池。** 每条序列用同一套预先确定的 K 种推理设置产生候选；建议先在小规模试点检验 `K=4/8`、不同 recycle 或合法输入扰动是否形成足够多样性。保留每个候选的来源参数和算力。扰动若改变有效序列或破坏氨基酸身份映射，直接排除。训练与评估的候选生成协议一致；同一目标的所有候选只落在同一拆分中。
3. **偏好标签。** 在共同可观测残基上，对每个候选与实验结构计算 lDDT-Cα 和 TM-score。先用 TM-score 差值大于预设阈值 `δ`、lDDT-Cα 不显著变差且几何检查通过的候选对标偏好；质量接近或指标冲突的对记为平局/冲突，不强行排序。阈值在验证集探索后冻结，盲测集不参与选阈值。pLDDT、pTM 只作特征或对照，不作真值标签。对多构象/无序、低覆盖、配体诱导构象单列或排除，避免奖励把实验状态差异误判为预测错误。
4. **选择策略与目标。** 冻结 ESMFold 主体，用其序列/结构表征、候选坐标几何特征和置信度训练轻量评分头 `sθ(x,y)`。在固定候选集 `C(x)` 定义 `πθ(y|x,C)=softmax(sθ(x,y))`；参考策略 `πref` 由冻结的基线打分给出。对优/劣候选 `(y+,y-)` 使用 `-log σ{β[(logπθ(y+)−logπθ(y-))−(logπref(y+)−logπref(y-))]}`。这样概率在有限候选集上有明确含义，训练属于**DPO 排序策略**。需防止仅记住候选生成设置或长度：设置平衡、按目标拆分并做特征消融。
5. **对照和读数。** 同一候选池分别比较：原版单次输出、K 次候选按平均 pLDDT/pTM 选择、无偏好监督的质量回归/成对排序头、DPO 头；另报告由实验标签选出的 oracle 上界（仅诊断，不用于部署）。主终点为盲测目标的平均 TM-score 和相对 pLDDT 排序的逐目标差；次终点为 lDDT-Cα、胜率、按长度/同源度分层的变化、物理几何异常率、推理 GPU 时间及 K 倍采样成本。以目标而非候选对为统计单位，对同一批目标做配对 bootstrap 置信区间；至少三次训练种子。候选集覆盖、失败/超时目标都进入分母和失败表。

**草案决策门槛。** 候选池先须有可见 oracle 与置信度排序差距，例如平均 TM-score ≥0.03；否则优先改善候选生成。随后 DPO 在盲测集对同预算最强非 DPO 对照的平均 TM-score 提升建议至少 0.02，配对 95% bootstrap 区间下界大于 0，同时 lDDT-Cα 和几何异常无实质恶化。这里的 0.03/0.02 是拟议工程门槛，不是文献结论；必须在看盲测结果前冻结，并报告实际样本量、缺失率与成本。若仅优于单次 ESMFold、却不优于同预算选择对照，不能归因于 DPO。

## 多维客观指标面板

有实验结构时，质量至少分成整体拓扑、局部精度和原子几何三轴；没有实验结构时只能做物理合理性与置信度检查，不能证明预测正确。所有参考结构指标须固定序列映射、缺失残基掩码、链和构象选择；同时报告分母/覆盖率，防止只在易预测残基上拿高分。

| 维度 | 指标与方向 | 用途及限制 |
|---|---|---|
| 整体折叠 | [TM-score](https://pubmed.ncbi.nlm.nih.gov/15476259/) ↑，可辅报 [GDT-TS](https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/prot.24399) ↑ | 与实验结构比对整体拓扑；主指标用 TM-score。结构域相对取向变化会影响全链分数，必要时另报逐域结果。 |
| 局部环境 | [lDDT](https://pmc.ncbi.nlm.nih.gov/articles/PMC3799472/) ↑，分别报 Cα 与可用时全原子版本；可按残基/区域分层 | 不需整体叠合，能定位局部问题；Cα 分数不能代替侧链精度。 |
| 原子几何 | [MolProbity](https://pmc.ncbi.nlm.nih.gov/articles/PMC2803126/) clashscore ↓、Ramachandran 异常率 ↓、rotamer 异常率 ↓；必要时补键长/键角异常 | 不依赖真值，可排除物理明显错误；几何合理的错误折叠仍可能得高分。全原子检查要求候选有完整且可比的原子。 |
| 置信度与代价 | pLDDT 对实测残基 lDDT 的误差/校准，按质量阈值的覆盖率；每目标耗时与 GPU 时间 | 用于判断模型能否可靠挑选候选和增益成本；pLDDT/pTM 是预测置信度，本身不是准确度。 |

决策采用预先冻结的**主指标 + 非劣门槛**：TM-score 判定整体质量提升；lDDT-Cα、几何异常率和失败率必须不明显变坏；其余指标完整报告，不事后挑选最有利的一项。若未来重点转向活性位点、蛋白复合物或构象集合，应另立协议和相应指标，不能用本单链平均分替代。

## 若需要直接改进坐标：第二阶段候选

在第一阶段证明偏好信号和候选选择有效之后，才考虑冻结 ESM-2 大部分参数，以 ESMFold trunk 表征及初始坐标为条件训练概率式结构修正头（例如在 SE(3) 处理一致的坐标/框架表示上做扩散）。先做标准结构监督训练，再按 [Diffusion-DPO](https://arxiv.org/abs/2311.12908) 的噪声预测代理目标作偏好微调，保留冻结参考模型和结构监督/几何约束。比较相同推理预算下的监督修正头与扩散 DPO；同时检验构象多样性和物理几何。该阶段是新的模型研发问题，计算与实现成本明显高于第一阶段，不能把有限候选集 DPO 的成功直接外推为单次坐标质量提升。

## 工程验证：Pro5000-3 合成 DPO 试验

**问题与状态。** 检查轻量 DPO 评分头在有可学习偏好信号的合成候选集上是否能稳定收敛、在独立目标上改善选择，以及同一冻结输入的种子差异。2026-10-26 04:24:40 UTC，attempt `esmfold-dpo-synth-20261026-a` 已正常退出且分析完成。此试验不使用真实蛋白序列、实验结构或 ESMFold 权重。

**协议与身份。** Pro5000 存储域的 `pro5000-3`，CPU 4 核、4 GiB 计划内存、GPU 不可见；项目代码 commit `c8c1b28e2f9255aeada577569cd30b09a0fa67f8`，复用该池既有 `/nas/nas8/users/wzc/envs/d2-pro5000-v9/bin/python`（PyTorch 2.8.0+cu128、NumPy 2.4.6）。数据生成种子 20261026：训练/验证/测试目标 256/64/64，每目标 4 个合成候选，共 1,536 个候选；每条模拟目标使用独立 ID，序列字段只是全 A 占位符，**不具备真实同源簇语义**。训练样本按预设 TM-score 差、lDDT-Cα 和 Cα 碰撞约束形成 1,179 个偏好对。三个训练种子 11/22/33，各 20 轮；最佳轮次只按验证集平均合成 TM-score 选择。偏好分数、几何特征和标签由明确的模拟生成过程产生，不代表真实结构分布。目标池输出位于 `/nas/nas8/users/wzc/experiments/esmfold-dpo-synthetic-20261026/run-a/`（**Pro5000-NAS**）；合成数据 SHA256 为 `9901ee605b8951d44af7317598d7e6e7180686d10df2a7b8d6393b90c9a5f6b4`。

| 种子 | 首轮→末轮 DPO loss | 最大梯度范数 | 最佳轮次 | 测试集平均合成 TM-score：pLDDT 基线→DPO |
|---|---:|---:|---:|---:|
| 11 | 0.3574→0.0311 | 1.5212 | 20 | 0.6712→0.6873 |
| 22 | 0.3631→0.0303 | 1.5556 | 18 | 0.6712→0.6873 |
| 33 | 0.3584→0.0303 | 1.4698 | 8 | 0.6712→0.6865 |

三个种子的逐轮 loss/梯度均有限，正常退出 3/3；测试集 64 个目标的 oracle 平均合成 TM-score 为 0.6900。DPO 选择的合成 lDDT-Cα 为 0.6848/0.6848/0.6837，基线为 0.6692。运行耗时 7.27 秒（全部三种子），监控回执的 `accepted=3, failed=0`；此处吞吐仅计合成候选训练等效量，不是结构预测吞吐。观测支持“这组小模型与合成信号下训练数值稳定”；合成特征和标签相关性由生成器设定，收益不可外推到真实 ESMFold 候选。

**证据与环境边界。** 上述 Pro5000-NAS 输出目录的 `summary.json`、`synthetic.jsonl`、`seed-*/train.json`、`seed-*/test.json` 和 checkpoint 为原始证据；执行器 run `~/.local/state/cluster-resource-executor/runs/esmfold-dpo-synth-20261026-a/` 留有资源、状态、日志与 `metrics.json`。跨池代码由 Git bundle 复制，最终 bundle SHA256 `a2173955e4983f87776e8e8833cdf0e82f6ef53a6af8117cd3dbc7342665edbe` 在两侧一致；目标池 Git HEAD 与上表 commit 一致。当前 Pro5000-3 **没有单独构建 ESMFold 环境、没有安装 `esm` 包或获取 ESMFold 权重**；本次仅复用已有 PyTorch/NumPy 环境验证轻量 DPO 训练。下一步应先建立和验证 ESMFold 推理依赖/权重，再构造真实候选池与实验结构标签。

## 工程验证：两小时持续训练检查

状态：**已完成**。Pro5000-3 的 attempt `esmfold-dpo-stress-20261026-a` 于 2026-10-26 04:33:48–06:33:50 UTC 连续运行 **7,201.45 秒**，超过设定的 7,200 秒；执行器状态 `COMPLETE`、退出码 0。该任务使用 Pro5000-NAS 上 commit `90cbaad709da48ceda2925b9591c1be98b649cf5`、既有 PyTorch/NumPy 环境、4 个 CPU 核、4 GiB 计划内存，不占 GPU。输出位于 Pro5000-NAS `/nas/nas8/users/wzc/experiments/esmfold-dpo-stress-20261026/run-a/`；执行器状态和日志位于同池 `~/.local/state/cluster-resource-executor/runs/esmfold-dpo-stress-20261026-a/`。

冻结协议：脚本以 `time.monotonic()` 计时连续至少 7,200 秒；每轮从新数据种子生成 256/64/64 个模拟训练/验证/测试目标、各 4 个候选，训练 20 epoch，按验证集选 checkpoint 并重新加载后评测。每轮将耗时、样本对数、首末损失、最大梯度范数及模拟测试分数追加到 `cycles.jsonl` 并 `fsync`，同步更新 `progress.json` 和执行器 `metrics.json`；首轮及每 100 轮保留 checkpoint/逐轮历史。任何非有限损失或梯度、首末损失不下降均停止并写 `failure.json`。终点写 `summary.json`，仅实际运行时长达到 7,200 秒且没有失败才标 `duration_met=true`。

最终结果：**3,197/3,197 轮完成，0 轮失败，`duration_met=true`**。逐行复核 `cycles.jsonl`：轮次连续且与汇总数量一致，各轮数据种子和训练种子均唯一；全部数值有限，每轮末次 DPO loss 低于首次，`failure.json` 不存在。平均末次/首次 loss 比值 0.0991，最大梯度范数 7.6095。每轮独立生成的 64 个模拟测试目标上，相对模拟置信度排序基线的 TM-score 平均增益为 0.02007，范围 0.00457–0.04208；所有轮次增益为正。原始证据为同目录 `summary.json`、`cycles.jsonl`、`progress.json`、checkpoint 快照及执行器回执。这只支持**合成信号下有限候选集 DPO 训练在两小时内数值和流程稳定**；候选分数与质量的相关性由模拟器设定，不能据此声称真实 ESMFold 结构精度提高。Pro5000-3 仍未安装 ESMFold 包或权重。

## 多维评分与偏好优先级：工具验证

用户要求尽可能完备地给候选结构打分。新增项目代码 commit `c395884` 的 `score-suite`：以实验参考结构为前提，逐候选输出整体相似度（TM-align TM-score、对齐长度/对齐区 RMSD、可选 US-align 交叉核对、固定全链拟合 Cα RMSD 与 GDT 类分数）、局部相似度（lDDT-Cα）、拓扑（中程和长程 Cα 接触的精确率/召回率/F1）及几何/置信度代理（Cα 步长异常率、Cα 碰撞比例、平均 pLDDT）。TM-score 按参考长度归一；固定拟合的 GDT 类分数**不是**经局部优化的 CASP GDT-TS/HA。各指标保留原值，不把高度相关的分数无校准加权。偏好对仍以目标内 TM-score 差至少 0.03 为主，并要求 lDDT 降幅至多 0.01、Cα 碰撞比例增幅至多 0.001；符合条件的对按 TM 差距排序。pLDDT 仅作参考策略特征，不能充当实验准确度标签。方法依据见 [TM-align 官方说明](https://www.zhanggroup.org/TM-align/help.html)、[US-align 官方仓库](https://github.com/pylelab/USalign)、[OpenStructure lDDT 说明](https://openstructure.org/docs/2.12/mol/alg/lddt/)和 [MolProbity 验证说明](https://molprobity.lbl.gov/help/)。

**实际工具验证，不是 ESMFold 结果。** 在 H100 存储域 `/nas/nas8/users/wzc/experiments/esmfold-dpo-scoring-20261026/`，取公开 [PDB 1CRN](https://www.rcsb.org/structure/1CRN) 链 A（下载文件 SHA256 `42199a30a0701864a2a5cc76cd7f35cc544cd0e65fbcf63e03c166543249b811`）作为参考，按固定随机种子 20261026 构造 4 个 Cα 坐标扰动样例。运行 TM-align 20220412（可执行文件哈希和全部输入哈希见 `score-suite/report.json`）及从官方仓库 commit `23f14ff` 编译的 US-align 20261019；4 个样例两工具的五位小数 TM-score 均一致。按 TM-score 的排序与 lDDT-Cα、长程接触 F1 如下：

| 优先级 | 样例 | TM-score（两工具一致） | lDDT-Cα | 长程接触 F1 |
|---:|---|---:|---:|---:|
| 1 | near | 0.97927 | 0.9879 | 0.946 |
| 2 | segment_shift | 0.69850 | 0.7947 | 0.829 |
| 3 | moderate | 0.63325 | 0.6302 | 0.788 |
| 4 | large | 0.25287 | 0.3040 | 0.384 |

该单目标样例产生 6 个合格偏好对，`scores.csv` 已经通过 `prepare` 严格合并到候选数据。原始证据为同目录 `make_demo.py`、`candidates.jsonl`、`references.csv`、`score-suite/` 和 `labeled.jsonl`。这批样例是人为扰动公开实验结构，仅用于测试评分和排序。

### 真实 API 预测与全原子评分（2026-10-26 UTC）

代码 commit `5e5e46f` 接入 OpenStructure、Voronota/CAD-score、DSSP 和 CCTBX/MolProbity 验证组件，已在 **H100 存储域 CPU** 实跑两条实际 ESMFold v1 API 预测：1CRN 链 A（46 aa）和 1UBQ 链 A（76 aa）。结构通过[官方仓库公布的 ESM Atlas API](https://github.com/facebookresearch/esm#esmfold-structure-prediction)取得，PDB 原文件和 `api-receipt.json` 保留响应哈希及保存时间。服务不暴露确切 checkpoint revision；本次没有在 Pro5000-3 本地运行 ESMFold，也没有完成其本地权重环境。这两个早已公开的目标仅为工具验证，不能据此宣称无训练重叠或盲测泛化能力。

| 指标 | 1CRN API 预测 | 1UBQ API 预测 | 方向 |
|---|---:|---:|---|
| TM-score（TM-align/US-align一致） | 0.36906 | 0.95812 | 高优 |
| OpenStructure 全原子 lDDT（含立体化学检查） | 0.29364 | 0.89808 | 高优 |
| OpenStructure GDT-TS | 0.45109 | 0.98355 | 高优 |
| OpenStructure GDT-HA | 0.28804 | 0.93750 | 高优 |
| CAD-score | 0.37830 | 0.84783 | 高优 |
| DSSP Q3 一致率 | 0.54348 | 1.00000 | 高优 |
| Reduce2/Probe2 clashscore（每千原子的严重碰撞） | 80.87092 | 12.18522 | 低优 |
| Ramachandran 异常比例 | 20.45%（9/44） | 1.35%（1/74） | 低优 |
| Rotamer 异常比例 | 8.11%（3/37） | 0% | 低优 |
| MolProbity 组合公式（使用新版 clashscore2） | 3.92426 | 1.59869 | 低优 |

**覆盖与定义。** 还记录全链 RMSD、骨架 lDDT、接触精确率/召回率/F1、键长和键角异常、Cβ 偏离、cis/twisted omega、CaBLAM、DSSP 溶剂可及面积差异及置信度。77 个输出字段包含标识、哈希、计数和指标，并非 77 个独立质量维度。OpenStructure 的骨架 lDDT 与原内置 lDDT-Cα 的邻接残基处理不同，绝对值不能混为同一实现。全原子评分按验证过的完整序列规范化残基编号；规范化 PDB 也保留。仍拒绝未经协议处理的多模型 PDB、缺失残基和复杂映射。二级结构一致率只作补充，低碰撞也不等于正确折叠。

**工具和验证。** OpenStructure 2.12.0、DSSP 4.6.1（固定 libmcfp 2.0.1 解决 ABI 冲突）、CCTBX 2026.7、chem_data 2025.11（官方发布 SHA256 校验通过）；Voronota 和其他依赖的精确 build/哈希见 `tool-environments.json`。工具位于 H100 存储域 `/nas/nas8/users/wzc/envs/esmfold-openstructure/` 和 `/nas/nas8/users/wzc/envs/esmfold-cctbx/`。最终 `real-fullatom-v2/report.json` 为 `COMPLETE`，2/2 候选所有请求组件成功、错误为空；`real-fullatom/` 保留首次 CAD 编号前提不满足的 `PARTIAL` 回执。1UBQ 与自身比较的 lDDT、GDT-TS/HA、TM-score 和 CAD-score 均为 1，RMSD 约 4×10⁻⁶ Å；6/6 单元测试覆盖刚体不变性、接触损失、显式 pLDDT 标度、指标冲突、外部偏好配对与测试泄漏拒绝。

**偏好与训练。** 完整评分按 TM-score、全原子 lDDT、CAD 和 DSSP Q3 给出目标内 Pareto 层级，允许同层并列；不把相关工具当作独立投票。训练对要求 TM 差≥0.03，Cα lDDT/全原子 lDDT/CAD 降幅≤0.01，Cα 碰撞代理增幅≤0.001、clashscore2 增幅≤5、Ramachandran 异常增幅≤2 个百分点。这些是需在开发集校准并冻结的初始阈值。只导出 `train` 目标；`train --pairs` 复核候选身份、基本标签与拆分，并保存配对文件 SHA256。API PDB 的 pLDDT 为 0–1，已通过 `confidence_scale=1` 显式索引；默认本地 ESMFold 仍用 0–100。禁止由数值大小猜测标度，也不把实验 B-factor 当 pLDDT。

**产物与结论。** 完整结果为同实验目录 `real-fullatom-v2/scores.csv`，每个候选的子目录含 OST/CCTBX/DSSP 原始 JSON、残基级异常、日志和规范化结构；其余输入为 `real-candidates.jsonl`、`real-references.csv`、`real-base/`。两条 API 预测分别属于不同目标，每目标仅一个候选，因此 `training_pairs.csv` 为 **0 对**，不拿跨蛋白分数差生成偏好。当前已证明多工具评分链能执行、能够识别这两个样例的明显质量差异；尚未训练真实候选 DPO，也没有 DPO 精度收益结论。下一步仍是固定本地 ESMFold 版本和同序列多候选池，再做真实偏好训练。

代码已快进同步到 Pro5000-3 的同名项目路径，双方 HEAD 均为 `5e5e46f`；最终评分产物复制到 Pro5000-NAS 的同名实验目录。跨池归档 SHA256 两侧均为 `9040676babdda83978436b2f02c2814f8f9f479ee55d391965062a3a93f9a635`。工具环境仍位于 H100-NAS，未把同名路径当作已在 Pro5000 安装的证据。

## 初始阶段计划（历史；当前执行见文首）

代码原型：`/nas/nas8/users/wzc/code/esmfold-dpo/`（H100 与 Pro5000 两个存储域中分别有对应 Git 工作树）。它实现冻结 ESMFold 候选生成、PDB 特征、有限候选集 DPO、严格标签合并和同候选池评估；内置结构评分仅支持参考链可观测 Cα 序列与目标完整一致的试点目标。CPU 上的合成数据验证只证明流程与目标函数在模拟信号下可执行，不能当作真实结构精度改进。该代码未变更 ESMFold 坐标头。

- 核实将使用的 ESMFold 权重/代码版本、训练截止与结构训练集范围；制定可审计的同源去重和时间切分。
- 先冻结 50–100 条不参与最终测试的开发目标，量化 K=4/8 候选的多样性、oracle 差距、生成成本与标签稳定性；据此决定是否进入第一阶段正式协议。
- 确定实验结构的质量/覆盖过滤、TM-score 与 lDDT 的具体实现及残基映射规则，再冻结训练/验证/盲测 ID 和主指标。核实本地 GPU/存储和代码入口后再估算运行时间与资源。
- 本记录已完成文献调研、设计、代码原型、合成工程验证及两条真实 API 预测的多工具评分；没有训练真实候选策略或获得 DPO 科学结果。正式科学实验启动前将实际模型版本、真实样本清单、预算、种子、运行路径与后续 attempt 补入本记录。

## 本轮最终机器回执

执行完成：固定 60 条 benchmark，最终选用 K4 候选池，测试 16 条。测试平均 TM-score：pLDDT 0.931164，DPO 0.929499，差值 -0.001665，目标配对 bootstrap 95% CI [-0.004248541666666599, 4.6875000000008715e-05]。预设成功门槛是否满足：False。这是候选排序试点，未更新 ESMFold 坐标参数。完整证据：`/nas/nas8/users/wzc/experiments/esmfold-dpo-benchmark-20261026/final-report.json`；原始最终测试：`/nas/nas8/users/wzc/experiments/esmfold-dpo-benchmark-20261026/final-test/result.json`。
