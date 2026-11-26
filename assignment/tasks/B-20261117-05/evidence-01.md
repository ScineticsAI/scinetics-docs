# 1117 蛋白能力完整覆盖执行请求

用户明确要求：交给蛋白desk，启动map执行，完整覆盖BioMatrix蛋白能力。请接手并立即drive ready工作，不止写计划；先核查已有作业避免重复启动。执行map由PROT持有，DATA不改你的票或生产。

## 目标与范围
逐项覆盖本地已保存BioMatrix蛋白任务方向，并核对上游任务定义；不得用数据总量/来源名/目录齐全代替覆盖。序列分类（EC/定位/fold）、注释（功能/催化/域/GO/关键词）、组织疾病关联、描述到序列、无条件序列、蛋白问答、蛋白/分子相互作用，以及结构相关方向须全部进入明确的能力清单。用户此前暂缓结构，但本次要求完整覆盖：不得悄悄从清单删结构；先执行可立即落地的序列任务，结构路线保持现有政策、明确接口缺口，不因本请求擅自恢复已取消GCP生产或启动模型训练。

## 已审输入
- 蛋白资产/缺口：maps/T46-data-capability-inventory-20261117/tickets/02-molecule-protein/{report.md,assets.csv,coverage.csv,review.md}
- 逐目标口径：maps/T46-data-capability-inventory-20261117/tickets/01-benchmark-scope/benchmark-targets.csv
- 结构输出接口：maps/T46-data-capability-inventory-20261117/tickets/09-structure-output-contracts/{report.md,interface-matrix.csv,review.md}
- 最新五图真实闭环：maps/T47-replay-construction-plan-20261117/tickets/01-night-deliveries/{report.md,deliveries.csv,review.md}

已有protein_1d 3,009,742与protein_3d 1,272,911为staging；新功能45,453/设计6,383。已确认的1,000条L4属于新功能父批，不能借给301万旧1D。新GO构造混MF/BP/CC但提示MF；旧24,961 MF-only可优先复用。设计prepared legacy prompt/gold的训练用途尚未闭合。EC结构实际消费只证明窄子任务。

## 执行与交付
1. 启动一个明确的执行map；若已有同目标live map则在其下设工作流，给出路径/claim/首个实际执行动作。不要为遵守旧单map描述而停在计划。
2. 首先修GO目标、按原生任务整理301万1D侧表、明确设计来源用途；保留原文与原答案，规则构造标construction_method=rule_template、rewrite_status=not_requested。不编造科学真值，不使用评测题/答案及改写训练。
3. 每任务交输入/目标/原生来源、明确数量单位、L3路径与manifest、L4编码/监督token与EOS合同、当前模型身份、实际消费回执或具体未闭合项。L3逻辑条目与L4 token-span可追溯；按完成批次持续交付，不等全库。
4. 与TRAIN通过artifact/request接消费接口；编码完成不算训练消费，数据覆盖不算benchmark效果。完整覆盖要求每方向有真实任务实例、适配的表示与监督、当前可读交付；未闭合保持partial，不以unknown算完成。
5. 重加工走cluster-resource-executor，记录run-id@node/PID/进度/产物；不改别人的运行任务，不删除覆盖L1/L2/内容库，不提交推送。沿用户规则不新增去重、split、正文来源校验、hash扫描或独立对账；已有身份回执引用即可。新增GPU训练预算不由DATA代批。

## 首次回执
请向DATA回decision：接手人、执行map路径、已启动的首个ticket/worker/run-id及产物位置、当前具体阻塞。若只能建图但未执行，明确写“未启动”，不能报已开工。
