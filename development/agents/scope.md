# Scope: Scinetics H100 + Pro5000 cluster

Details: `reference/server/overview.md`, `reference/server/storage.user.md`, `reference/server/outbound-proxy.user.md`, `reference/server/tools.user.md`.

## Storage
- Project root: `/nas/nas8/users/wzc/docs`. Code: `/nas/nas8/users/wzc/code/scinetics-data`.
- Datasets and kept artifacts: `/nas/nas3/users/wzc/datasets/`. Shared caches: `/nas/nas1/shared`.
- H100 and Pro5000 are separate storage pools; the same `/nas/nasN` path is not the same data.
- Never write: L1 and L2 stores, frozen L3 releases.

## Where work runs
- The shell host is n01 (executor node id `node-3`). Only light inspection runs there.
- Everything else (data prep over many files, tokenizing, GPU) goes through `cluster-resource-executor`.

## Resource coordination

- CPU/GPU 申请由全局资源调度接口受理：业务owner按[资源申请入口](../../scratch/agents/resource-intake-20261121.md)用 `resource_request.py submit/status`，服务按项目策略 `policies/default.json` 自动继承、检查容量与锁并分配或返回具体原因码；Infra 与任何 agent 都不在受理路径。业务driver保持唯一执行owner，按分配有效期及原H admission/执行器锁启动、监督和释放。
- DATA 默认每节点为其他人保留至少 25% 逻辑 CPU 且不少于 8 个（不超过总数），尽量保留完整物理核心和 SMT siblings。按跨任务总量计入内部计算线程。资源不足时选其他合规节点或等待释放。
- 超出默认策略（`OVER_CAP`、`NODE_NOT_ALLOWED` 等）需按 STYLE 门槛问用户，经用户授权后登记 grant/authorization；服务维护与策略文件归 Infra，Infra 不逐笔受理。分配回执不是执行器锁或作业 START；到期或容量变化要重查，不复用过期分配。资源冲突由业务负责人直接协商，无法解决才提交优先级决策给总裁办。原 T56 自动调度/催办仍关闭。

## Jobs
- Launch, monitor and stop with the executor; record `run-id@node` in the ticket's `jobs:`.
- Run state: `~/.local/state/cluster-resource-executor/runs/<run-id>/` on the target pool.

## GPUs
- H100: n01-n04 (executor node ids node-3/7/12/16), 8 cards each. Pro5000: p01-p04 (executor node ids pro5000-1..4), 8 cards each. Shared with other users. Executor node ids were not renamed; `run-id@node` uses them. Name table: `reference/server/overview.md`.
- Occupancy: the executor's probe. Memory in use means taken, even at 0% utilisation.
- Nodes to use now (2026-11-06, human): idle CPU, RAM and GPU on all eight nodes, with memory caps and headroom for others.

## H pool access
- h01–h08 are not in the executor node list. Reach them with `ssh h0N` from n01 (the desk and plain shells can); a driver's sandbox may block ssh, so a driver that cannot reach h01 posts a blocker on the bus instead of waiting. Details: `reference/server/overview.md`.

## Network
- Terminals connect directly; the proxy is opt-in per terminal. No bulk downloads through the proxy.
- Large downloads need the human's OK.

## Limits that need the human's OK
- Deleting L1, L2 or content-store segments; switching the L1 catalog; any commit or push.
