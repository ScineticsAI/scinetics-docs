# 模型

训练阶段和数据消费边界先看[框架概览](../development/framework.md#训练框架)；本目录登记具体模型身份、训练设计与结果。

模型按初始化、阶段（`milestone/`）组织：`milestone/v0` 是第一版，`milestone/1205` 是原 v1 更名后的 1205 版本。**v0 有已登记的 2B/9B 五模态 CPT/SFT 权重；1205 采用分阶段科学迁移路线，训练设计与实际产物分别登记。** 本页维护当前版本结论；权重、配方和结果以各版本专页为准。

## 版本与状态

| 版本 | 当前状态 | 含义与下一步 | 正本 |
|---|---|---|---|
| init | 已登记身份 | 两份扩词表初始化权重已有历史回执；未在本轮重做 tensor 检查。评测看具体 model_id。 | [身份](init.md) · [结果](init.md#init-模型通用评测2b--9b) |
| v0 | 已登记权重 | 2B、9B 五模态 CPT/SFT 主线 checkpoint 已登记；“已登记”指身份及历史回执，并非所有模型均有完整可比较成绩。 | [权重](milestone/v0/README.md#权重总表) · [结果](milestone/v0/results.md) |
| 1205（原 v1） | 版本化研究记录 | 具体模型版本依各自配方登记；历史 v1 基线和工程依据保留原适用范围。 | [版本记录](milestone/1205/README.md) · [工程要求及实验依据](milestone/1205/training.md) |

同一版本可含不同规模、训练阶段和 checkpoint。例如 `scinetics-v0-9b-sft-step11688` 是一份具体权重，不代表整个 v0 家族。**未评测**表示没有可登记的结果，不等于零分；**已登记权重**也不等于训练或科学效果已验收。

阶段目标的模型侧索引见 [milestone](milestone/20261204-9b.md)。

## 结果使用边界

评测任务、输入和评分规则见[评测总览](../benchmark/README.md)。结果不能把不同权重各自最好的指标拼在一起。每份结果需注明具体模型 ID、权重路径、tokenizer、数据版本、代码、评分协议与实际分母。

需要核对历史产物时，再看 [v0 权重清单](milestone/v0/README.md#权重总表)及[冻结登记](init/registry.json)。这些 JSON 和回执用于确认文件、配置与来源身份，并不是另一套模型说明。四份 v0 主线 checkpoint 的 NAS7 位置见[迁移回执](milestone/v0/storage-migration-20261022.json)。

## 阅读类型

架构与路线图解释设计理由，预处理与训练页定义对应模型的接口和操作；`results.md` 记录特定模型的实测证据。数据层契约由 [data_lake](../data_lake/README.md) 维护，过期方案进入 [模型归档](../archive/models)。
