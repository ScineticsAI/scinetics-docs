# 分子、蛋白与相互作用资产盘点

观察更新：2026-11-17T05:47:55Z。本文是现有证据的时点记录，持续补充至本轮窗口结束；数量不代表模型能力。

已有分子与相互作用 SFT 中，18,900,448 条完成当前 9B 文本编码；新增规则 SFT 的 20,000 条也已编码，通用 SFT loader 的实际消费仍未见完成回执。另有真正完成当前训练消费的窄任务：原 DeepFRI 结构 EC 的 15,443 条 train，以及 QM9 μ 的 45,970 条 train。分子 ADT 原生能量输入的 1,723 个特征分片也已组合并用于持续训练。它们不使整个蛋白、分子或 SMP 多性质目标自动完成覆盖。[资产明细](/nas/nas8/users/wzc/docs/maps/T46-data-capability-inventory-20261117/tickets/02-molecule-protein/assets.csv)有 202 行（增加四个历史名称转换任务视图），[逐目标覆盖](/nas/nas8/users/wzc/docs/maps/T46-data-capability-inventory-20261117/tickets/02-molecule-protein/coverage.csv)有 187 行；层级与视图不能相加为独立实体总数。

| 供给 | 当前可证数量 | 消费边界 |
|---|---:|---|
| 现有分子/交互 SFT 文本 | 18,900,448 条；2,187,751,651 input / 889,932,686 supervised tokens | 三配置编码完成；通用 loader 实际消费未知 |
| 新分子规则 SFT | 20,000 条；2,133,623 input / 509,738 supervised tokens | 不可变文本批次；无 ADT 特征 |
| 蛋白 BioMatrix staging | 1D 3,009,742；3D 1,272,911 | 1D 当前纯文本 L4 仅 1,000 条；3D 为旧表示 |
| 原 DeepFRI 当前结构 EC | train 15,443；valid 1,716；test 1,898 | SaProt1280/GCP 对照 SFT 实际消费；不能上升到所有 EC 版本或序列任务 |
| 当前 QM9 μ 配对 | train 45,970；valid 16,325 | ADT512/MolStructTok 当前 9B 实际消费；不代表 SMP 的 12 个性质 |
| 当前原生能量 ADT 缓存 | 1,723 个完成源分片 | 原分子数据的预投影 FP32 atom512 特征；混合训练完成 3,019 步、44,741,488 input / 25,331,480 supervised tokens 的实际曝光 |
| 抗体原件 | FLAb 179 对象、271,089,163 B；AIntibody 1 XLSX、12,633,679 B | 私有原生索引已建；科学测量/实体数量、L3/L4 和生产 reader 接入仍未闭合 |

原 DeepFRI 与 QM9 的实际消费证据见[蛋白配对训练](/nas/nas8/users/wzc/docs/maps/T41-protein-encoder-comparison/tickets/04-paired-9b-pilot/ticket.md)、[分子配对训练](/nas/nas8/users/wzc/docs/maps/T42-dna-molecule-9b-execution/tickets/08-matched-repeats/ticket.md)和[最终持续训练回执](/nas/nas8/users/wzc/docs/scratch/desk/dual3d-overnight-20261116/final-closure-probe.txt)。表中 test 是保留评测视图，未计入训练数量；重复编码、seed 和曝光不是新增样本。

## 已确认会改变旧快照解释的事实

- **分子旧 SFT 的大部分不能凭来源名算任务覆盖。** 9,573,178 条任务未归类，另 45,390 条 captioning/text-to-molecule 的方向保持未分类；权威侧表覆盖正文旧任务标签。SMILES 9,407,182 与 SELFIES 9,425,897 是表示视图。证据：[生产汇总](/nas/nas8/users/wzc/docs/maps/T39-existing-sft-task-intake/tickets/02-build/completed-batches.json)、[任务修正](/nas/nas8/users/wzc/docs/maps/T39-existing-sft-task-intake/tickets/02-build/delivery-overrides.json)。
- **历史名称／公式任务已经构造，不能因当前分项未映射就写成无实例。** `NC-pool-expanded-v2` 冻结 948,250 个方向任务视图：I2F 189,608（原 train 170,620）、S2F 253,037（train 227,617）、I2S 274,052（train 246,578）、S2I 231,553（train 208,393）。这些是原 meta 保存的 kept／train 口径，非新做划分。模板分别给出 IUPAC／SMILES→formula 等明确方向，故具名原生任务来源与构造为 yes；`OPSIN_not_run; source_pair_only`、`training_executed=false` 原边界保留。当前 264472 编码绑定及实际消费仍 unknown，不回填当前 T39 分项，也不与新规则 3,000 条相加当独立实体。证据：[meta](/nas/nas8/users/wzc/code/RSI/data_versions/name_conversion/pools/NC-pool-expanded-v2/meta.json)、[冻结 manifest](/nas/nas8/users/wzc/code/RSI/data_versions/name_conversion/pools/NC-pool-expanded-v2/manifest.json)。
- **蛋白新规则批次的 GO-MF 目标尚不能照标签认定。** 45,453 条功能与 6,383 条设计记录均为 staging，文本 L4 只发布 1,000 条且 `training_ready=false`。GO 构造器把原注释表 MF/BP/CC 三列拼接，提示却指定 MF；较早的 24,961 条 MF-only 候选只取 MF 列。设计构造器读 prepared legacy prompt/gold，未在代码中绑定 train 用途。下一版须显式绑定 namespace/训练来源用途，保留既有产物。证据：[新功能规则](/nas/nas8/users/wzc/docs/maps/T43-protein-benchmark-rule-sft/tickets/01-first-batch/build_rule_sft.py)、[设计规则](/nas/nas8/users/wzc/docs/maps/T43-protein-benchmark-rule-sft/tickets/02-expand-deliver/build_design_sft.py)、[较早MF配方](/nas/nas8/users/wzc/docs/maps/T29-benchmark-data-build/tickets/02-build-cpt-sft/build.py)；原 GO TSV 第13行头明确区分三列，本轮只读取表头。
- **分子与交互 3D 是固定行引用，尚非当前结构消费。** 390,928 条分子 3D 需要旧输出码的解码/监督合同，18,013 条交互 3D 需要逐 ID 配对的坐标、原子、蛋白特征与消费接口；当前 ADT 是输入编码器，不能替代输出解码器。证据：[交接](/nas/nas8/users/wzc/docs/maps/T39-existing-sft-task-intake/tickets/05-remaining-3d-intake/delivery.md)。
- **新分子规则批次的监督比宽任务名称更窄。** AQSOLDB 3,000 条为原生性质；Rhea 3,000 条为给定反应的组分/角色关系；BindingDB 4,000 条为分子与目标 ID/名称对应的原始测量。扩展含名称转换 3,000、MoleculeNet 性质 4,000、ORD 关系 3,000。不能把关系提取当正向合成、把蛋白 ID 当完整序列输入。两个 L4 batch 实际 2,133,623 input / 509,738 supervised tokens，替代旧文本计数 1,984,029 的 L4 解释。证据：[构造器](/nas/nas8/users/wzc/docs/maps/T44-molecule-benchmark-rule-sft/tickets/01-first-batch/construct_rule_sft.py)、[编码回执](/nas/nas8/users/wzc/docs/maps/T44-molecule-benchmark-rule-sft/tickets/03-streaming-l4/ticket.md)。
- **已有逆向反应监督仍缺目标角色维度。** 409,035 条原生实例实际是 product→all recorded input SMILES，包括 reagents；构造器明确不把它声明为仅真实反应底物的逆合成。相对 `product→reactants` 目标，来源与构造为 partial；保留已有 all-input-set recovery，不把它丢成零或完整 reactants 覆盖。证据：[实际配方](/nas/nas8/users/wzc/docs/maps/T29-benchmark-data-build/tickets/02-build-cpt-sft/uspto.py)。
- **蛋白结构监督已有较早候选，不能写成全体零。** 严格单体 r2 有 EC+CA 15,397、GO+CA 24,657、序列→CA 30,646、CA→序列 30,646；另有原创 CA 几何 QA 10,000。这些是源级候选和共享视图，非 SaProt 现行结构特征，也非 PFUD 官方 QA。证据：[端点汇总](/nas/nas8/users/wzc/docs/maps/T29-benchmark-data-build/endpoint-progress.csv)、[r2发布回执](/nas/nas8/users/wzc/docs/maps/T29-benchmark-data-build/tickets/02-build-cpt-sft/structure-r2/published-receipt.json)、[几何QA汇总](/nas/nas8/users/wzc/docs/maps/T29-benchmark-data-build/tickets/02-build-cpt-sft/structure-qa-r2/core-summary.json)。旧 r1 隔离不由新 r2 清除。
- **历史双 3D 交付与后继缓存分开。** 11月15日交付的分子 17,379,884 记录／1,043,372,466 输入 tokens 监督来源 MMFF94 能量；蛋白 407,160 对／187,339,845 输入 tokens 监督 Swiss-Prot 原生 FUNCTION，不能分别当结构输出或结构预测。旧全 10B 重构包撤回后，分子支线又完成 1,723/1,723 canonical 分片并实际训练；不能继续沿用早期“只有 pilot”结论。缓存保留 `source_SHA:row`、元素/坐标/原子位置与 FP32 `[atoms,512]`，投影仍在线。源记录总量不从分片数另算。证据：[3D来源交付](/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/46-balanced-100b-3d-plan/report.md)、[后继组合回执](/nas/nas8/users/wzc/docs/scratch/desk/dual3d-overnight-20261116/adt-compose-a1/execute.txt)、[缓存合同](/nas/nas8/users/wzc/docs/scratch/desk/dual3d-overnight-20261116/adt-compose-a1/README.md)、[实际接入](/nas/nas8/users/wzc/docs/maps/T42-dna-molecule-9b-execution/tickets/02-molecule-adt/ticket.md)。旧 p2/r2 删除授权仍未见最终执行回执；100B p3 仅保说明/覆盖表，见[生命周期登记](/nas/nas8/users/wzc/docs/data_lake/registry/l4.csv)与[发布档案](/nas/nas8/users/wzc/docs/data_lake/04-training-delivery/releases.md)。
- **抗体原件已有后继接入，尚非可训练 assay。** FLAb/AIntibody 的私有 native index 已交付，分别 4,627,886 / 217,877 个 locator；包含 CSV 表头、XLSX XML 行与附件定位，不能写成实验测量数。六个 executor 作业均已 COMPLETE/exit0，production catalog/reader dispatch 未接入。AbBiBench/mAbs 下载失败；SAbDab/OAS 有下载任务定义，约定输出根本轮未观察到，完成量 unknown。FoldBench 的 113 组装体/172 抗体–抗原界面仍是结构输出目标，不能用 assay 记录填其分母。证据：[最新交接](/nas/nas8/users/wzc/docs/scratch/antibody-desk/intake-20261116-r1/handoff.json)、[私有索引回执](/nas/nas8/users/wzc/docs/scratch/antibody-desk/intake-20261116-r1/registration-candidate.json)、[蛋白来源任务](/nas/nas8/users/wzc/docs/maps/T31-pdb-verifiable-spatial-tasks/tickets/09-antibody-sources/ticket.md)。首轮引用旧调查得出的“未见 AIntibody/FLAb 接入”已由本条替代。

## 第一轮可执行缺口

1. 消费现有不可变 SFT 编码的 `u32 input_ids / i32 labels / u64 offsets` 与逐行 L3 ID 映射，取得实际 trainer loader ACK；重新编码不能解决 loader 缺口。
2. 蛋白 1D 先补每任务/监督字段侧表和正式交接，复用已构造 3,009,742 条；BioMatrix 旧 3D 逐 ID 绑定当前表示。当前 EC 子任务已经有 SaProt 配对消费，优先复用这条接口，避免把它推广成所有旧结构码都已适配。
3. 结构 QA 分开复用原创 CA 几何候选与获取 PFUD 所需 sequence+backbone+question/answer；现有 wwPDB 质量结果只作结构来源，不算已完成任务答案。
4. 分子3D回归复用已有坐标与原生性质；结构生成须明确当前输出表示与解码合同。MMFF94 能量监督与 QM9/MD17 的性质/能量/力单位分别保持。
5. 抗体复用已下载 FLAb/AIntibody，接通原生 adapter 的生产 dispatch，再按 native assay 字段构造任务；同时获取 SAbDab/OAS 的真实完成回执以形成 VH/VL/抗原/编号/CDR 视图。未闭合的科学测量量不以 locator 总数代替。

## 统计边界

本轮只读 manifest、台账、既有小型回执和必要代码；未扫描正文、生产或修改流水线。当前 L1 入口 `_catalog/l1-v3` 实际解析至 `candidate5-core46-20261113`；本轮按其保存的 `records_in_units_with_members` 计数，另保留 `member_records`，不以原子/子表行当实体。`unknown` 表示缺具体回执，L2 关联候选不自动是科学真值。coverage 四个标准状态列为 `source_state / constructed_state / encoded_state / consumer_state`，各轴均指行中明确写出的具名原生数据任务；yes 不能解释为精确 benchmark 发布版／成员／scorer 已兼容，后者写在 `target_version_binding`。来源与构造按完整原生输入／输出字段及实际监督实例判断，不因正式准入或当前模型接口未闭合而降级；缺子端点或目标维度的 BH/SM、逆合成角色、PFUD、SMP12、CLEAN、MoleculeQA 仍 partial。format accepted/loader 待 ACK 的消费为 unknown。两个 `local_consumption` 行只说明实际窄任务，不进入核心 51 或目录 149 的分母。

## 复核修正

依据[定点复核 F1–F6](/nas/nas8/users/wzc/docs/maps/T46-data-capability-inventory-20261117/tickets/02-molecule-protein/review.md)修正标准状态，未重造数据。具名完整原生任务的来源／构造口径统一：结构 EC/GO 是 AA＋observed CA→标签；逆折叠是 observed CA→aligned observed_residue_sequence＋positions，不补未观测或完整 canonical AA；PDBbind1D 是 2020 observed ATOM-chain sequences＋ligand→typed pK，3D 是 ligand＋pocket geometry→typed pK；PPI affinity 目标为来源文档说明的 pKd。它们不等于精确 benchmark 协议已覆盖。逆合成角色缺口已改 partial，历史名称／公式池独立登记。独立无条件蛋白序列生成仍是 `none→AA`，只缺该方向实例、序列 tokenizer／监督／消费接口，不要求结构解码器。187 行身份与原有真实数字保留，历史池另增四个资产视图；其他结构输出、联合顺序及前缀诊断要求沿分母表保留。
