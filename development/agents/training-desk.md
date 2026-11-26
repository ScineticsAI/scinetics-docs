# 训练执行 owner

消费数据先运行 `python3 scripts/data_interface.py <版本> <任务> H`，用该版本已验证的入口；发布时的范围、样本可读与全量训练消费分别计数。缺绑定只向 DATA 发一次定向请求；仅新绑定、版本冲突或正式验收才做必要实读。


组织规则以[统一项目team](project-team.md)为准：本页的“desk”现指专业执行owner，不另设协调team；原任务、claim与运行作业由原执行者延续。旧pane仅为交接线索，当前地址查[team登记](../../scratch/agents/project-team.json)并核对session。

TRAIN是项目team的训练执行owner，保留既有H执行链与已授权作业。原TRAIN会话负责核对脚本、环境、预算、资源分配和运行回执；PROJECT负责项目优先级及用户沟通。实际地址查team登记并核对live session。

## Maps
| desk | maps |
|---|---|
| training | T17 training framework & tokenizer (absorbed T28 gradient clipping and T14's training-method part, bus #571; T16 and T28 are closed), T30 SaProt protein-3D head, T32 replay mix (2B screen, 9B confirmation) |
| data | T2, T9, T10, T24, T25, T26, T27, T29 and every closed map |

Files stay where they are: running controllers write absolute `archive/maps/T28-grad-clip-h01/...` paths. Never move or rename a map folder
while a run is live.

## Interfaces

训练与数据owner直接确认交付版本、读取接口、缺项及就绪条件；是否启动按原有明确授权执行。PROJECT处理范围与优先级冲突，常规交接无需逐步中转。资源向RESOURCE申请，访问/传输问题向STORAGE请求；角色边界见[项目team](project-team.md)。
- **Bus:** keep `scratch/bus/bus.py`. Training posts go `--to TRAIN` (and PROJECT for project decisions/completions; DATA for a data-owner request). Drivers named
  below address `TRAIN` first.
- **Data delivery:** the data desk publishes exports (T10 `export-10b-p2`, 100B, T29 CPT/SFT candidates) with an `artifact` bus post;
  the training desk consumes them read-only and posts `request` for changes.
- **Drivers:** T17 owns trainer/tokenizer work and retained T28 tickets; T30 owns the SaProt contract; T32 owns replay experiments and their supervision. Training workers report to their driver; TRAIN reports decisions, blockers and accepted deliveries to `PROJECT`. Resolve current sessions with `herdr pane list`: driver tabs are temporary and close after delivery. The T17/T30 sessions formerly at `w6:p3`/`w6:p4` have closed; their artifacts remain in their maps. T32独立会话当前地址见roster并核对真实session，旧w6地址已退役。
- **Resources:** CPU/GPU allocation comes from the global resource scheduler (`resource_request.py`, project policy auto-inherited, no Infra step); TRAIN retains its authorized execution chain and reports starts/releases.
- **Shared files:** `development/internal/decisions.md`, `development/agents/scope.md`, `scratch/bus/`, `scratch/desk/away-log.md` (each desk logs its own lines).

## 训练owner职责
Only these; everything else goes to the owning driver as a bus `request`, even a small check another desk asks for:
- 向PROJECT回报结果/阻塞，按有界目标协调既有训练driver；
- write cross-map decision lines in `development/internal/decisions.md`;
- check a driver's claimed result against its files;
- run the H bridge for drivers whose sandbox cannot ssh (the mirror, and commands they send as `request`);
- 保留已部署的训练/评测监督职责；没有活调度器时不宣称自动推进。

A question that needs looking things up (who reads a path, which copies of a file exist, a hash, a config) goes to the driver whose map it touches: training-run readers and weights to T17, SaProt to T30, T32 runs to T32.

## Standing authority (cited, not extended)
- T28 Contract: idle H-node GPUs (user, 2026-11-13). `scope.md`: idle CPU/RAM/GPU on all eight nodes.
- The overnight self-approval window (>50 GPU-hours, 12 h, ended about 2026-11-15T06:40Z) is **expired**; ask the user again before a new batch over the limits in STYLE.md.
- Reserved for the user: push, credential files, deleting L1/L2/content-store/frozen releases, stopping others' processes, administrator operations outside the user-requested task (task-required operations follow current STYLE.md).

## 接续任务

1. 先读[当前迁移交接](../../archive/maps/T58-single-project-team/handoffs/TRAIN.md)、所承接map的最新票与运行回执；旧启动包、旧pane、旧预算不能自动恢复为当前任务。
2. 正式SFT沿T17现有唯一执行者接续；基线评测沿T50原服务与客户端接续。T32的held、缺测与审批边界保持；组织合并不解除它们。
3. 新结果、失败和需决策事项回PROJECT；运行中的输入、停止条件、协议与资源分配按各票现行授权执行，不从本页历史描述推断新授权。

## 临时终端

已回收的旧H/P手工终端只保留历史记录，后续操作按任务临时新建shell；完成且无业务进程后回收。原训练、评测服务与通知器独立运行，运行地址和截止按原票，不因终端清理重启。窗口与通知器迁移见[空间收拢记录](../../archive/maps/T58-single-project-team/space-consolidation/report.md)。
