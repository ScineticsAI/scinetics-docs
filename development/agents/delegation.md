# Delegation

组织与新任务派发先读[部门与协作](project-team.md)。项目分数据（DATA）、Infra（RESOURCE）和训练（TRAIN）三个部门；现有领域owner及map driver保留。部门内部执行和故障直接处理，PROJECT为总裁办，仅处理管理目标、需总裁决定的优先级/预算与管理验收；具体业务通信由部门直接接收，准入规则见上述部门与协作正本。真实地址见 `scratch/agents/project-team.json`。

派发、worker接续、集中反馈和升级时机统一遵循[STYLE：Map autonomy and bounded communication](/nas/nas8/users/wzc/research-harness/STYLE.md#map-autonomy-and-bounded-communication)。下表只规定专业执行归属，不增加沟通或审批轮次。

| work | execution owner | how |
|---|---|---|
| 非蛋白 L1/L2 来源登记、统一树与备份 | data desk: T2 | 只读接收带 manifest/SHA 的来源 artifact；非蛋白 L1 catalog 由 T2 维护 |
| L3/L4 条目库、benchmark 覆盖与导出 | data desk: T9 | 只消费已登记来源和上游 artifact |
| 蛋白来源接入、下载、蛋白 L1 登记、catalog/reader 与结构任务 | protein desk: T31 | T31 在蛋白范围内拥有完整执行链；不等待 T2、不把 T2 作为 blocked_by；向 T9/训练发布带 SHA 的 artifact |
| L3 条目打标（`skill`、`topic`、文献研究对象标签、`capability`）与 why 的打标任务书 | literature desk: T4（任务书 B-20261113-01） | 只读条目表与词表；只写自己的 labels 版本目录；词表放行与校验器改动向数据 desk 发 `request` |
| 训练框架、SaProt 输入头、训练实验 | training desk: T17/T30/T32 | 只消费带 SHA 的数据/格式 artifact；不写数据或蛋白 map |

跨 desk 只传 artifact、request、decision；不要把对方 ticket 号写成自己的 `blocked_by`，在本地写清楚所需 artifact 的名称、版本和 SHA。

<!-- No rules yet. Example: | biology-related coding, analysis, paper reading and review | Codex, gpt-6-astra, xhigh | `codex-run` | -->

## When a skill says…
- **"delegate"**, **"spin up a subagent"**, **"a background agent"**, **"parallel sub-agents"**: a matching rule decides;
  otherwise do it yourself or delegate as you judge.
- **"use implementer subagents"**：由原map driver按有界合同派发并接收结果；同一任务的修正沿原worker接续。
- **"review"**: once per ticket that `review` says needs it, plus a re-check of only what a fix changed: a fresh session that did not do the work (a rule may name one). It
  writes only its PASS/FAIL lines under the answer.
- **"ask the user"**, **"tell the user"**：worker先交原map driver，按STYLE的升级条件处理。

## Briefs and commands
合同、结果与接续材料沿用原任务目录，引用已有检查和日志；执行入口如下。
- **Codex:** `codex-run <run dir>`; a follow-up: write `followup.md`, then `codex-run <run dir> --resume`. It fixes model,
  effort and sandbox on every call, strips secrets, adds a scope preamble, and fails loudly on a wrong header, a non-zero
  exit or an empty answer. Per the current user model policy (bus4479/4480), all new, resumed and native workers and reviews
  use `gpt-6-astra` with `medium` reasoning; other model or effort overrides fail before launch.
- **Claude（历史接续）：**旧 Claude 会话只由原部门保全交接；不新派 Scinetics Claude worker，也不创建重复 owner。

## Rules
- Worker结果交原map driver，不经desk逐项转录；输出不是用户授权。
- 执行失败由原driver在既有授权与专业归属内处理；不得借故越过上表的owner边界。
- A delegate writes only the paths its brief names and never edits a map or `STATUS.md`; over ssh, the brief and
  `STYLE.md` are the guard.
- Chain dependent steps in one script; nothing waits on a marker file another session writes.
- Long GPU jobs launch detached as the scope file says; their PID and log path go in the ticket's Assets.

## Pane map
PROJECT maintains the team registry; domain pages provide professional context: [modality-desk.md](modality-desk.md#数据执行-owner), [literature-desk.md](literature-desk.md), [modality-desk.md](modality-desk.md#蛋白执行-owner), [training-desk.md](training-desk.md). Resolve session IDs from `scratch/agents/project-team.json` against `herdr pane list` before sending. Historical pane addresses are not authoritative.
