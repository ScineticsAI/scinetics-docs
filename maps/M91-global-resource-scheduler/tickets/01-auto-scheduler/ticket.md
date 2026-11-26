---
id: M91-01
title: 自动调度服务上线
type: task
status: resolved
blocked_by: []
updated: 2026-11-23T16:42Z
---
实现项目级策略自动继承、具体原因码、冻结按范围/例外；复用vnext候选；上线后解卡 SFT-DOMAIN-EVAL-20261122-CPU、T70-73-INVERSE-CPU-1123、T70-74-UNDERSTANDING-CPU-1123、T72-21-THROUGHPUT-N04-20261123，处理 EPOCH1-EVAL-20261123-GPU、T70-r5-paired-cpu 的 REVISION_MISMATCH。证据为服务状态里的分配回执。

验收条件见 [contract.md](../../contract.md) 的 验收条件A。

## Answer
上线（16:37:44Z，PID 2207792）：项目策略 `policies/default.json` 自动继承，零授权文件即可分配；原因码具体化；freeze.json 按用户 B 解冻（原件备份于 [deploy-20261123](deploy-20261123/)）。首轮实况：T70-73、T70-74 `ALLOCATED_START_PENDING`（policy default）；T70-r5 `WAITING_CONFLICT`（与 T70-73 同 n04 CPU 4–7）；T72-21 `OVER_CAP:gpu_hours_per_request`（16 GPUh）；EPOCH1 `OWNER_READY_IDENTITY_MISMATCH`；SFT `WAITING_OWNER_READY`（用户暂停）。REVISION_MISMATCH 不再出现，过期授权落回策略。测试：5 个文件 OK（[worker-result](worker-result.md)）。剩余：四项上限为 worker 所选；后四笔需 owner 侧修正。回执 [resource-scheduler-receipt.json](../../resource-scheduler-receipt.json)。
