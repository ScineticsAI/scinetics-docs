# 训练条目与任务用途

L3 以训练条目组织内容：一个锚点与一份刻面清单，按版本化配方渲染正文。任务用途描述条目可怎样使用，不另建任务池。条目身份、类型与字段以[训练条目](../../../../../data_lake/03-tasks-samples/training-item.md)为准。

具体构造目标按[能力覆盖](../../../../../data_lake/03-tasks-samples/capabilities.md)组织：BioMatrix 六类能力作为基线，DNA/RNA 等作为扩展；每项分清基础 CPT、关联 CPT 和任务 SFT，明确输入表示与输出目标。已有来源包保持原位，能力导航不替代内容库、选择表或 L4 阶段池。

## 来源与组织

L1 保留原生内容及定位；L2 提供适用的语义与证据。原生内容可直接构建条目，不必补造 L2 推断。条目保留来源引用、哈希与渲染配方，正文可由 L1/L2 重放；内容库和选择表分别管理正文与可变属性，见[内容库与选择表](../../../../../data_lake/03-tasks-samples/content-store.md)。

## 用途与准入

任务需要的输入、监督和证据边界应分别核对。用途标签不等于训练准入；质量、划分、隔离与准入决定按条目关联，不复制内容形成任务池。标签含义见[标签体系](../../../../../data_lake/03-tasks-samples/label-system.md)，选择与分层见[分层契约](../../../../../data_lake/design/tiering-contract.md)。

## 交付到 L4

L4 按条目名片条件提供 CPT / SFT 阶段视图，引用 L3 冻结发布；训练配方确定目标配比。CPT 使用 NTP 文本并含通用回放，messages 留给 SFT。阶段选择、模型编码与训练消费分别核对，见[阶段视图与消费](../../../../../data_lake/04-training-delivery/pools.md)及[训练交付](../../../../../data_lake/04-training-delivery/README.md)。
