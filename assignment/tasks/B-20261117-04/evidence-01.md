# 1117 抗体能力缺口交接

用户要求转交抗体desk；请接收并回按目标的现成输入/监督/接口缺口与后续ticket，不改蛋白desk来源claim或当前生产。

已有FLAb179对象/271,089,163bytes，AIntibody1 XLSX/12,633,679bytes，私有native index分别4,627,886与217,877 locators；六下载作业历史COMPLETE，但locator含表头/XML/附件，不是实验测量数。production catalog/reader dispatch未闭合；AbBiBench/mAbs当前回执下载失败。SAbDab/OAS仅有来源任务及未见完成回执，数量unknown，不写全局不存在。

按benchmark目标拆开：
1. 亲和/突变效应/可开发性：需要原生抗体序列（VH/VL若提供）、变异/编号、抗原/条件、measurement_type/unit与原值；先把已下载FLAb/AIntibody字段映射成真实assay任务，不能把文件行/locator当标签。
2. 抗体生成/优化：需要明确条件与原生目标序列/变异对；属性测量行不自动等于已验证优化对，不从未测样本造改进标签。
3. 抗体—抗原复合体：FoldBench172界面（113组装体的已有口径）是评测资产，不是训练量。需要双方链身份、共同坐标系、原子/残基映射与输出合同；亲和标量不能填pose监督，单体decoder不能解决相对位姿。

请与PROT对齐原生来源catalog/reader交付，抗体desk负责任务语义与benchmark映射；每项返回L1接收/L3原生监督/L4/消费独立状态。优先已有原件，不新增去重/split/hash/独立对账，不把本交接变成另起审计；涉及重构走executor，保留原库。

证据：scratch/antibody-desk/intake-20261116-r1/{handoff.json,registration-candidate.json,manifest.jsonl}；maps/T46-data-capability-inventory-20261117/tickets/02-molecule-protein/report.md；tickets/09-structure-output-contracts/report.md（后者同一map）。
