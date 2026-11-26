# Scinetics 项目手册

Scinetics 将科学来源数据转为可训练资产，并以固定评测检验模型能力。先用下面六页理解目标与系统；第一次使用集群时，从服务器新人手册开始操作。

| 阅读顺序 | 这页回答什么 |
|---|---|
| 1．项目首页（本页） | 去哪里找信息，哪些内容需要权限？ |
| 2．[Framework](development/framework.md) | 存储、L1–L4、训练与评测怎样连接？ |
| 3．[阶段计划与当前周报](plan.md) | 交付目标、时间与已知进展是什么？ |
| 4．[Benchmark](benchmark/README.md) | 测哪些能力，分母和评分缺口是什么？ |
| 5．[服务器新人手册](assignment/onboarding.md) | 怎样登录服务器、使用环境和工具、连接代理与转发端口？ |
| 6．[模型与数据迭代](models/iterations.md) | 哪个模型、哪份数据，实际发布或冻结在何时？ |

## 访问与任务

维护正本为本仓库。普通账号可读的主题包括 benchmark、原始来源、历史数据 v0、模型 init/v0 和服务器用户指南；框架、阶段计划、数据加工与研发记录需要管理员范围。六页导航不扩大权限，也不表示已发布到普通文档。

新人只需发起人提供的本人任务与可读手册副本；`share-tasks/<本人账号>/` 是只读输入入口，成果写入任务授权的个人位置。维护者从[任务书入口](assignment/README.md)编写和登记，不把全员登记表作为新人必读材料。

## 按需深入

[数据湖](data_lake/README.md) · [历史数据 v0](archive/data/training-history/v0/README.md) · [模型档案](models/README.md) · [服务器指南](reference/server/README.md)保留各领域技术正本。内部 agent 的[团队职责](development/agents/project-team.md)、[执行工作流](development/agent.md)与[研究状态](STATUS.md)独立维护，不作为新人登录前置要求。

文档维护遵循 [CONTRIBUTING](CONTRIBUTING.md)。网页入口由管理员提供，使用本人已授权账号；接手人实际读取确认后才算完成分发。
