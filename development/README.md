# 开发与工作区

本目录连接数据构造、模型训练和实验评测的代码职责。操作步骤和环境参考分别维护，实验事实回到实验记录。

| 需要做什么 | 类型 | 所属页 |
|---|---|---|
| 向新成员介绍存储、数据、训练与评测框架 | 知识 | [框架概览](framework.md) |
| 接收任务、固定协议、只读诊断与交付 | 操作指南 | [Agent 开发流程](agent.md) |
| 找代码仓库与实现职责 | 参考 | [项目地图](projects.md) |
| 查运行环境、依赖与资源限制 | 参考 | [环境登记](environment.md) |
| 查个人工作区与独立应用 | 参考 | [工作区](workspace.md) |
| 查分支回流与整理记录 | 记录 | 工程报告 · [历史原文](../archive/development) |

数据构造归 scinetics-data；编码与训练归 scinetics；实验编排和评测归 AI4AI。进入仓库后读取该仓库的 AGENTS.md，并执行它要求的验证。完整操作顺序由上表的开发流程维护。

新实验在 [experiments](../experiments/README.md) 登记目标、协议、证据与结论；模型成绩归 [models](../models/README.md)，任务与评分规则归 [benchmark](../benchmark/README.md)。

原开发入口记录的训练脚本路径、环境兼容、任务分母与消费回执缺口保留在[整理前的开发记录](../archive/development/development-entry-before-restructure.md#当前缺口)，本次未复测或宣告解决。
