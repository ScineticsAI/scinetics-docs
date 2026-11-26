---
id: T9-23
title: T9 的账本、清单和侧表里哪些列或字段写的是 L1 的文件系统路径（v2 路径），怎样用新修订追加地改成经活动目录解析、且差额仍为 0？
type: task
status: pass 1 resolved (driver, 2026-11-12; review Fair/Spec/Code PASS after one fix round; pass 2 waits for candidate3 registrations)
blocked_by: []
updated: 2026-11-12T14:4xZ
---

## Question
T9 的条目表、账本、清单和侧表引用 L1 记录。哪些是按（数据集、键、序号）或单元 id 引用、本来就经读取器/目录解析的，哪些写了 v2 的文件系统路径（单元目录、parquet 路径、目录文件路径）？写了路径的，怎样用**新修订**追加地改成经活动目录解析的位置（旧修订不改），使每条记录仍能解析、差额仍为 0？

## Acceptance
- 第一步（清点，只读）：对每个 T9 包（A 文本 a-20261111-r1、prot-pack、t9-05 化合物、t9-07/17 基因/RNA、struct、t9-09 zinc/pmc-oa、t9-10、t9-11、t9-12、t9-14、t9-15、t9-16、t9-17、t9-19..22）列出：账本/侧表/清单中含路径的列或字段名、每列的行数、路径前缀（v2 目录、`_catalog/l1-20261101` 等）、是否仍能解析；以及只靠（键，序号）的表。结果存 results/，每个数带文件指针。
- 第二步（设计）：与 T2-27 的解析器约定语义（给定数据集、单元或 v2 键，返回哪个位置；哪些 v2 路径保留到何时），写成一页；经驱动者与 desk 同意后才改任何东西。
- 第三步（新修订）：每个需要的账本/清单写新修订（加列或加字段 `resolved_via_catalog` 等，旧列保留），差额 0（每条记录一个状态，行数等于旧修订）、抽样用活动目录读回 n 条与旧路径读回逐字节相等、解析率报告（能解析/总数）。
- 全程：旧修订和 L1、L2、包主表只读；新输出放 nas6/nas5 新目录；不读 pubchemqc 凭据记录（record_id `1c7e2bc3…:v2:000000000000`）；单线程读取器；写入前备份被改的共享文件。

## Assets

| name | what it is | where | result |
|---|---|---|---|
| pass-1 revisions | new revisions of A coverage-final-r5, prot, t9-05, struct, pmc-oa, t9-22 pc ledger, t9-14 hold/held_outcome v4, t9-10 parts/src_units, t9-16 ppi (+ unit maps for t9-15 lookup and t9-16 ledger, A stats sidecar, manifest-rev per pack), catalog candidate-20261112 | `/nas/nas6/users/wzc/datasets/training-items-v1/t9-23-repoint-rev1/` | runs t9-23-A-1794495947@node-12, t9-23-units-1794496054@node-16, t9-23-t910-1794495970@node-16, t9-23-ppi-1794496062@node-16, t9-23-astats-1794495989@node-3, t9-23-unitmaps-1794495997@node-16; verification t9-23-v-counts/-c2/-extent/-rbc-*/-rbd-t905; design `results/design.md`, inventory `results/inventory.md`, checks `results/verify_*.json` |

## Log
- 2026-11-12 15:2xZ pass 1 written (not reviewed at this time): rows old = new in every revised file and old columns equal (counts verified); the n = 2,000-2,100 readbacks per pack were key-to-unit self-consistency only (catalog vs catalog), not v2 bytes and, for t9-22, they did not check the ordinal (see the next entry); pass 2 not started (waits for candidate3). Numbers in the report of the session and in `results/verify_*.json`.
- 2026-11-12 15:5xZ pass-1 review fixes (not re-reviewed): t9-22 ordinal bug fixed (new revision, old kept in `_superseded/`), ordinal-level readback n = 700 (t9-22, struct, t9-05, t9-14 hold) and 646 (held_outcome v4) all equal, v2-bytes comparison A 300/300 and pmc-oa 300/300 equal, struct not feasible (v2 packed dirs gone). Wording: counts verified; the n = 2,000-2,100 readbacks are catalog-vs-catalog self-consistency, not v2 bytes. t9-15/t9-16 completion is unit-level only. Open item for the desk in `results/design.md`. Runs (explicit candidate-20261112): t9-23-units-1794498188, t9-23-v-counts2-1794498306, t9-23-o-{t922,struct,t905,t914hold,t914held2}, t9-23-b-{A,pmc,struct}.
