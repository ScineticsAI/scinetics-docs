---
title: Reactome 的 BioPAX 与图数据库片段（18,245,419 条）能否经 rdf-id 遍历做成蛋白条目的复合物/通路成员刻面，被表示的蛋白和行有多少？
type: task
blocked_by: []
status: DRAFT (T9-18, not published, not numbered; the driver approves)
---

## Question
T9-10 只用了 Reactome 的 SBML（23,323 条被引用），其余 18,245,419 条 BioPAX（16 个物种的 .owl）和 neo4j 图片段记为 `out_of_recipe`；T9-16 记明阻塞项是 BioPAX `Complex` → `ProteinReference` → UniProt 的遍历未写。写出该遍历后，复合物组成、反应和通路层级能给多少个蛋白条目增加刻面，渲染后多少字节？

## Expected yield (T9-18 probe `results/probes/reactome_kinds.json`; guess where stated)
- 抽样 8 个单元、n=49,396 条：BioPAX 片段均 552 B，图片段均 451 B（总计约 10 GB 原始字节）；组内 BioPAX 在 Homo_sapiens.owl 为 546,715 条，另有 15 个物种文件和 graphdb 片段。
- 被表示的内容是已有 Reactome 蛋白（T9-10：89,616 个蛋白有合并行）的复合物/通路成员关系：**猜测** ≤ 89,616 × 32 行 × 120 B ≈ 340 MB；本票第一步是一次带 n 的计时抽样来替换这个猜测。

## Acceptance
- 先做遍历的小样本（n 与耗时写明）并给出可挂接到 UniProt 的 Complex 数、反应数；再决定建或排除（排除要附样本证据）。
- 账本：18,245,419 条每条一个状态，差额 0；被引用 vs 被表示分列。
- 隔离与许可：Reactome 许可字串从 T9-13 登记读取，不手输；受保护蛋白序列检查沿用 T9-10 的方法。
- 重放、同种子真重建。

## Assets
| name | what it is | where | result |
|---|---|---|---|
