---
id: T16
title: 稳定最新的训练框架并给出稳定版本介绍
status: closed
outcome: 稳定提交 origin/main 35f9646 已钉住，介绍页已写；门槛只部分重跑：0.8B BF16/FP8 各 10 步 PASS（终点 loss 相对差 0.303%）、221 文件一致 PASS；CPU 测试因系统 Python 缺 numpy/torch 记 FAIL（11 errors），恢复、导出、2B 未重跑。训练框架此后以 1114（commit 4acdcc9，见 T28-05）为准，35f9646 上不再补测。
updated: 2026-11-15T09:58:00Z
---

## Destination

训练仓库（`/nas/nas8/users/wzc/code/scinetics`）有一个被钉住的稳定提交：在该提交上，门槛检查（CPU 测试、0.8B 与 2B 的 BF16/FP8 短测、恢复、原生导出）重新跑过并有记录；`tickets/03-stable-intro/intro.md` 介绍这个稳定版本的能力、配置入口、已验证范围和未覆盖范围。

## Notes

- 用户（2026-11-13）：“请你启动一个 map 来稳定我们目前最新的训练框架,并给出框架稳定版本的介绍,然后形成 commit。”
- 起点（已读 git）：本地 main `2942155` 落后 origin/main 4 个提交；origin/main 是 `35f9646`（PR #4 合入 `d377bdd`：Qwen3.5 CPT 续训、ZeRO-1 重分片、稳定性评测）。另有 `feat/tool-sft-runtime-20261028`（领先 origin/main 2 个提交，工具调用 SFT），以及 .worktrees 下几条旧分支。
- 已有记录里的验证（来自 CHANGELOG 与 experiments，未在本 map 内重跑）：0.8B 四卡 BF16/FP8 各 10 步、66 区域、step2→10 恢复、473 张量原生导出；96 项 CPU 测试（94 通过 2 跳过）。
- 已知缺口：没有 4B 实测；没有 H100 多节点实测（与任务书 B-20261113-03 相关）；PR #4 之后的门槛检查没有记录。

- 用户（2026-11-13）：贴入 AtlasFold(-M) 接入 AR 的方案汇总，要求吸收其中对序列理解与 3D 理解有用的部分，并在此基础上开发一个新分支。摘要在 \`reference/atlasfold-m-feature-injection.md\`，对应 T16-04。

## Contract

- **Benchmark**: 门槛检查清单（ticket 02 预先登记），在固定提交上跑，BF16 对 FP8 沿用 NLL 相对差 ≤0.5%。
- **Without asking**: 只读盘点、在 worktree 里跑 CPU 测试、经执行器跑短测（单票 ≤5 GPU 小时）。推送、打 tag、合并分支、改训练仓库默认分支均先问用户。

## Decisions so far

- 2026-11-15 训练 desk 关闭本 map（用户批准盘点建议，bus #507）：7/7 票 resolved。目标只部分达到：钉住 35f9646 并写 [介绍页](../../archive/experiments/maps/T16-training-framework-stable/tickets/03-stable-intro/intro.md)；[门槛重跑](../../archive/experiments/maps/T16-training-framework-stable/tickets/02-reverify-gates/ticket.md)中 0.8B BF16/FP8 与 221 文件一致通过，CPU 测试（环境缺依赖）、恢复、导出、2B 没有通过记录。不并入 T17：T17 管 tokenizer/编码器，不管框架门槛。训练框架已换为 1114，其验证见 [T28-05](../../archive/experiments/maps/T28-grad-clip-h01/tickets/05-scale-and-weights/1114.md)：H CPU 115 项（3 skip）通过，2B/9B 实模型 sm32 COMPLETE。剩余门槛在 1114 上按需补测，不在本 map。

- 2026-11-14 用户：梯度裁剪过高的排查并入新 map [T28](../T28-grad-clip-h01/map.md)（h01 集群）；T16-06/07 结论保留于此，不再在 T16 追加裁剪实验。

- DESK #82：[两小时裁剪时间线与优化策略探索](../../archive/experiments/maps/T16-training-framework-stable/tickets/07-clipping-optimizer/ticket.md) resolved：七条1000步训练完成，六优化策略0/6通过原联合门槛；冻结权重同流W0完成1000梯度批、0更新，首100/尾100 norm中位比1.025（历史训练V0为3.112），支持原下降包含参数适应，不能归因Adam或模态。独立Fair/Spec/Code PASS，全轮18.016600 GPU·h、资源已释放；仅固定子集探索，代码本地commit未push。

- 用户 2026-11-14 / DESK #62：[10B 上 1000 步梯度裁剪实验](../../archive/experiments/maps/T16-training-framework-stable/tickets/06-gradient-clipping/ticket.md) 由 T17 执行，取代 #60 的 100B 起训；T10-08-p2双seed基线及五变体均完成1000步，0/5通过预登记判据，独立Fair/Spec/Code PASS；合计15.662543 GPU·h，详见票内完整结果。结论限固定子集筛选；代码仅本地commit，未push。

- 2026-11-13 desk：[稳定对象](../../archive/experiments/maps/T16-training-framework-stable/tickets/01-pick-baseline/ticket.md)选 origin/main `35f9646`（含 PR #3、#4），不含工具调用 SFT 分支；理由：前者有验收记录，后者未验收。可由用户改。

- 2026-11-13 T16 driver：claimed map; T16-01 then T16-02 will run only in a new worktree at the pinned origin/main commit. T10 remains paused and untouched.
- 2026-11-13 T16 driver：T16-02 corrected: FP8 is PASS after reading `run/fp8-coverage.json` (66 observed / 66 checked, matching policy 24 fused MLP + 42 other linear); prior FAIL was a task.log-only lookup error. Resume/export/minimal-case/2B evidence remains unavailable in the current run; historical artifacts were not substituted.
- 2026-11-13 T16 driver：[T16-04 编码器特征接口](../../archive/experiments/maps/T16-training-framework-stable/tickets/04-encoder-feature-branch/ticket.md) resolved on `feat/encoder-features-20261113` from `35f9646`; default-off position/pair feature interface added with full-attention-only bias and CPU 4/4 unit tests. Real encoder/GPU interface smoke remains unavailable.
- 2026-11-13 desk correction：T16-02 FP8 coverage is PASS from `run/fp8-coverage.json` (66/66 matching policy); PR #5 opened for T16-04 against main, intentionally not merged/tagged.
- 2026-11-13 [T16-05 完整性盘点](../../archive/experiments/maps/T16-training-framework-stable/tickets/05-completeness-audit/ticket.md) resolved：脚本化盘点了十个领先分支与全部 worktree；65/65 等文件级 diff 证据见 `tickets/05-completeness-audit/`，未自动合并任何实验分支。

## Not yet specified

- 稳定版本的命名与是否打 tag；是否把 `feat/tool-sft-runtime` 纳入；4B 和多节点是否算稳定范围（暂不算）。

## Out of scope

- 4B 与多节点效率优化（见任务书 B-20261113-03）；数据构造；科学评测。
