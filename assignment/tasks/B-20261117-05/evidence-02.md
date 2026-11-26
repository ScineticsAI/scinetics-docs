---
id: T48
title: Protein capability coverage execution
status: claimed (PROT/w5:p8, 2026-11-17T07:54:00Z)
outcome:
updated: 2026-11-17T07:54:00Z
---

# Destination

把已审的 BioMatrix 蛋白能力清单推进到可执行覆盖资产：先整理已有 protein_1d/3d staging 的任务与监督接口，再按明确目标生成 L3/L4 handoff；不把 T31 的来源/L1 或 T9 的最终编码端点复制成第二主线。

# Contract

- PROT 持有覆盖编排、任务侧表和对 TRAIN 的 artifact/request handoff。
- T31 继续负责来源、下载、L1 与结构源；T9/训练 desk 继续负责最终消费端。
- 优先执行序列任务；结构任务保留接口缺口，不假称已完成。
- 不改 L1/L2、训练作业或他人 map；不重启已完成/取消任务。
- 结果必须带输入、target/source/count、L3/L4 路径与 manifest、实际 run evidence；编码不等于已消费。

# Decisions-so-far

- 首票从 T36 已有 3,009,742 条 protein_1d staging 建立任务/监督覆盖侧表，不重建正文。
- T48-01 已完成：15 个 shard、3,009,742 条均有 user/assistant，task=`biomatrix:protein_1d`，source=`BioMatrix`；输出仍是 staging 侧表，不是 L4 READY。

# Fog

- protein_1d 的 per-task/per-supervision 路由未形成正式 handoff。
- GO 新规则目标 MF 与 MF/BP/CC 混合构造存在冲突；旧 24,961 条 MF-only 候选优先复用。
- protein_3d 仍是旧结构码 staging，ADT/SaProt 消费接口未闭合。
- 6,383 条 design staging 的训练来源绑定未闭合。

# Out of scope

- 不重启 T43 历史作业，不改其他 desk 的 map，不启动模型训练。

## Log

- 2026-11-17T07:54:00Z PROT 接手 T48；已核对 T43 无 live worker；T48-01 executor 完成，等待下票将任务路由细分为正式 benchmark 视图。
