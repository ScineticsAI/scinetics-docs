# 模型开发与运行环境

## 这个入口解决什么

从这里进入代码开发：先用[项目地图](../../development/reference/projects.md)找到维护仓库，再按对应仓库的规则修改和验证。模型结果和数据发布各有自己的正本；本页只维护跨项目顺序，不复制仓库完整操作规范。

## 当前结论与缺口

scinetics-data 维护数据构造，scinetics 维护编码与训练，AI4AI 维护实验编排和评测。文档与代码边界已有入口，但旧训练脚本路径、部分环境兼容性、任务清单与实际消费回执仍有下列缺口；不能因项目地图完整就认定训练链路已验收。

先按 [项目地图](../../development/reference/projects.md)确定变更归属，运行依赖见[环境登记](../../development/reference/environment.md)。

运行环境清单、依赖版本与资源边界见 [environment.md](../../development/reference/environment.md)。部署步骤随对应项目维护，跨项目环境要求通过链接引用。

## 开发路径

1. 固定目标任务、模型、数据及评测协议。先核验 baseline 可比性。
2. 在 data 中定位原始来源与已有清单。需要新训练材料时发布独立版本。
3. 编码、packing、训练和保存行为在 scinetics 修改。数据策略、诊断和实验编排在 AI4AI 修改。
4. 在自己的分支/worktree 完成改动。读取对应仓库 AGENTS.md 与领域文档。
5. 执行对应变更所需的验证。记录实际提交、工作树补丁和外部依赖。
6. 跨项目改动先交付 scinetics 实现，再由 AI4AI 审阅更新训练锁。
7. 有完整授权与配置后，在独立输出目录运行。以保存和完成回执验收执行。
8. 使用冻结评测协议比较。诊断和训练迭代遵循各自数据隔离规则。

没有训练授权时，可以完成代码、数据审查和计划，不自动启动 GPU 工作。

## 验证入口

| 项目 | 项目规定的检查入口 | 边界 |
|---|---|---|
| scinetics | `tools/check_context.py`、`tools/format_baseline.py verify`、`tests/` | 按代码改动及 AGENTS 要求执行；格式等价不代表数值复现 |
| AI4AI | `scripts/verify_workspace.py`、`tests/` | 核对训练链接/锁及任务契约；按其开发说明选择检查 |
| docs | 相对链接、代码入口存在性、JSON/CSV 与统计口径 | 本轮仅做文档核验，不宣称训练测试通过 |

## 接入新任务的最小交付

来源与许可、权威 task_id、输入/参考/输出 schema、单位和 split。
标签依据、去重/泄露规则、实际数据规模与监督 token。
编码模板、长度政策、模型起点、训练或推理协议。
评分实现、完整分母、无效输出规则、baseline 可比性。
代码归属、版本、实验目录与已执行验证。

不能因传入通用任务 ID 成功，就认为该模态已完成语义和训练验证。

## 当前缺口

- 历史训练脚本仍有外部绝对路径。wzc 代码位置已明确，不代表依赖已全面迁移。
- 本地 LlamaFactory 与历史引擎锁版本不同，需要兼容性核验。
- 9B LoRA 和 fresh-CPT full SFT 的状态策略不同，不能互相当作任意 Wt 连续续训实现。
- 123 指标目标与 127 登记项尚未对齐；任务覆盖按 manifest 核验。
- SFT 10B 汇总与 v5 完整消费仍需回执对账，不能从参考配方推断。

完整索引指的是开发路径和职责完整。未完成实现或证据仍明确保留缺口。


## 文档结构与维护正本

主题目录统一见 [文档总入口](../../README.md)，代码职责见 [项目地图](../../development/reference/projects.md)。新实验的生命周期记录见 [实验记录](../../experiments/README.md)，旧实验继续由原正本维护。数据发布、评测协议和训练决策分别引用对应主题，不在开发入口复制。

来源证据、日期快照与冻结结果保留各自身份。AI4AI/training、RSI 等代码工作区链接及运行产物按 [工作区登记](../../development/reference/workspace.md)维护；文档目录整理不搬迁它们。

## 跨项目工作区

完整项目登记、归档恢复和待处理项见 [wzc 工作区入口](../../development/reference/workspace.md)。实验分支的正本回流及退休记录见 [AI4AI 分支收拢](/nas/nas8/users/wzc/code/AI4AI/experiments/branches.md)。
