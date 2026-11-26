---
id: M91
title: 全局资源调度接口：代码自动分配，不依赖Infra
status: closed
outcome: 资源申请由全局调度服务按项目策略自动分配并返回具体原因码，Infra 不在受理路径；资源状态改读 notices/summary 文件。
updated: 2026-11-23T16:42Z
---
## Destination
常规CPU/GPU申请由全局代码调度服务自动受理、分配：项目级策略一次登记、子申请自动继承，无agent接单、无逐笔人工授权；并削减部门间高频状态轮询与转发。
## Contract
用户2026-11-23直接要求（"资源申请由全局可访问的资源调度接口负责，不再依靠infra部门"）并要求用Claude启动新map driver。完整合同与审查证据见[contract.md](contract.md)。复用M84/RESOURCE候选 `code/research-harness-worktrees/company-runtime-vnext`（resource_grants.py，33项隔离测试）；M84原driver（01a20235）不再写本范围，避免双writer。
保留：H admission/执行器锁为最终物理判定、既有预算与分配、formal unlimited、训练作业不中断、各会话禁收设置不绕过。冻结语义（freeze.json）变更须先向用户提方案。生产部署前对比现网原件并备份。
## Tickets
- [自动调度服务](tickets/01-auto-scheduler/ticket.md)：策略继承、原因码、冻结按范围拆分、上线并解卡6个申请。
- [文档去Infra](tickets/02-docs-no-infra/ticket.md)：scope/project-team/decisions/intake改为全局接口受理。
- [通信削减](tickets/03-comm-reduction/ticket.md)：资源状态零agent、TEAM-WATCH去重、跨map读摘要。
## Decisions so far
- 审查发现与证据：见[contract.md](contract.md)。
- 2026-11-23 driver：候选合并+策略继承交 worker（[合同](tickets/01-auto-scheduler/worker-contract.md)）；通信削减交 worker（[合同](tickets/03-comm-reduction/worker-contract.md)）；部署代码不改冻结，改 freeze.json 只按用户选择。
- (human, 2026-11-23T16:26:54Z: "B") 资源服务全部解冻 + 默认策略 GPU 单笔 ≤5 GPUh；timer/备份派发不在范围。[详情](tickets/01-auto-scheduler/freeze-proposal.md#决定)
- 2026-11-23T16:37Z 上线：策略继承+原因码+B 解冻；两笔 T70 已分配，其余四笔为 owner 侧原因码；通信三项上线（回放 −8.9%~−11.1%）。[回执](resource-scheduler-receipt.json)
- 文档去 Infra 完成：[文档改为全局接口受理](tickets/02-docs-no-infra/ticket.md)；[自动调度服务](tickets/01-auto-scheduler/ticket.md)、[通信削减](tickets/03-comm-reduction/ticket.md) 见各票 Answer。
## Fog
- （无）
## Out of scope
新增desk、新增预算、停止或启动业务作业。
