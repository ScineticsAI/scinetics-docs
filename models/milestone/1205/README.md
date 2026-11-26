# 模型 1205（原 v1）

[Scinetics 框架](../../../development/framework.md#训练框架)定义 CPT 对齐与全量训练、SFT 和 Agentic RL 的阶段关系。每次运行绑定起始 checkpoint、训练配方、L4 发布和评测协议，采用哪些阶段由该运行的协议确定。

## 研究目标

建立小分子、蛋白质、DNA、RNA 的表征、性质、功能与相互作用能力。Chain of Structure 以直接结构预测为基础，分别验证结构推理和多轮交互的增益。BioMatrix 和 FoldBench 分项验收，GUE 和 BEACON 补充核酸序列与功能评测，Terminal-Bench 检查通用执行能力。见[能力路线图](roadmap.md)和[评测入口](../../../benchmark/README.md)。

## 配方与成绩

- [训练工程要求](training.md)记录数据绑定、packing、环境、恢复与定点评测，以及有明确适用范围的实验结论。
- [L3 任务](../../../data_lake/l3.md#l3--训练条目档案入口)定义输入、答案和监督目标，[L4 交付](../../../data_lake/l4.md#l4--训练交付档案入口)固定模型可消费的版本。
- [正式产物与结果](#1205-评测结果)按具体模型 ID 登记 checkpoint 和分项成绩。

旧版 4B 两阶段方案见[科学迁移实验设计](../../../archive/experiments/records/20261109-science-transfer.md)。原[训练拓扑](../../../archive/models/v1/topology.md)、[架构](../../../archive/models/v1/architecture.md)、[CPT 处理](../../../archive/models/v1/cpt-preprocessing.md)、[SFT 处理](../../../archive/models/v1/sft-preprocessing.md)与 [Agentic RL](../../../archive/models/v1/agentic-rl.md)设计可在模型归档查阅。

## 1205 评测结果

2026-10-21 的记录（原 v1 时期）：尚未开始训练，当时没有登记的 checkpoint 或评测成绩；之后的具体模型在[迭代表](../../iterations.md)登记。未测不记为零分。

历史设计依据见 [历史训练依据](training.md#结论索引)和 [跨实验结论汇总](/nas/nas8/users/wzc/code/AI4AI/memory/slow/cpt/20261019_recent-experiment-conclusions.md)。其中的词表预热、Full/LoRA、NTP 或异常回放结果属于各自实验身份，不作为 v1 成绩。

首次登记时必须绑定实际 model_id、checkpoint/revision、训练数据与代码版本、benchmark/split、评分协议、样本分母和运行证据。协议入口见 [benchmark](../../../benchmark/README.md)。具体结果与覆盖状态以验收后的运行记录为准。
