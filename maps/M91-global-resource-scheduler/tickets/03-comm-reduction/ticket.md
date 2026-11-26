---
id: M91-03
title: 高频通信移出LLM
type: task
status: resolved
blocked_by: []
updated: 2026-11-23T16:42Z
---
资源状态零agent消息、TEAM-WATCH同事件去重、跨map读结构化摘要、worker修改合并下发；给出同窗口前后计数。

验收条件见 [contract.md](../../contract.md) 的 验收条件C、D。

## Log
- 2026-11-23 16:36Z driver: worker 结果 [worker-result.md](worker-result.md)（17/17 PASS，前计数 605 帖/11-21~23，回放 −8.9%~−11.1%）。bus.py 6h 去重已生效（备份 bus.py.before-m91）。notify hook 由 driver 改为窄版：无 RH_EVENT（gpu-idle-watch 例行 tick，42/42 TEAM-WATCH 帖来源）只写 notify.log，team-watch 的 question/silent/gave-up/slept 仍发 bus 并按类型标注（worker 原 diff 会丢 question/silent，未采用）；备份 `~/.config/research-harness/notify.before-m91`，临时 bus 副本实测通过。gpu-idle-watch episode 键 diff 属 OPS-REVIEW，未运行，保留为提议。待做：resource_notify/map_summary 随 01 部署接线。

## Answer
上线：bus.py 6 h 精确去重；notify hook 无事件调用只记 notify.log；`resource_notify` timer（15 s）只写 `notices.jsonl` 异常（首轮 3 条）；`map_summary` timer（5 min）写 91 个 `summary.json`。同窗口前计数 605 帖，反事实回放 −54/−67（8.9%/11.1%），不是实测后计数；实测待新窗口用 [replay_counts.py](replay_counts.py) 重算。D 合批规则写入 project-team.md。gpu-idle-watch 事件键 diff 归 OPS-REVIEW，仅为提案。
