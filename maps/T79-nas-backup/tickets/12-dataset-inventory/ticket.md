---
id: T79-12
title: data_lake 与全集群数据集存储盘点（供 500T 目录整理）
type: task
status: resolved
blocked_by: []
updated: 2026-11-24
---

## Question

wzc 名下和 Scinetics L1–L4 数据集，在 N/P/H 各池实际存在哪里、多大、文档是否登记？目标：给 500T 的 `users/wzc/datasets/{raw,level_1..4}` 提供可用的旧路径→新路径映射。

## Scope / 边界

只读元数据盘点（目录列表、表观字节、mtime、条目数）。不做内容读取、校验和、去重、split、删除或移动。输出只写 `scratch/infra/nas500-layout/inventory/`。限时约 30 分钟，未完成部分如实标注。

## Outputs

`scratch/infra/nas500-layout/inventory/`：`docs-registry.csv`、`disk-nas{2..8}.csv`、`disk-p-h.csv`、`reconcile.md`。

## Answer

2026-11-24 存储盘点完成:wzc 名下与 Scinetics L1–L4 数据在 N/P/H 三池的位置、大小、登记情况已对齐,并生成 500T 的迁移清单与预览目录。

- 清单 `scratch/infra/nas500-layout/h01-migration-list-v3.csv`,1177 行,列含来源、层、模态、目标、GB、建议与理由。建议为 migrate 896 行/15.4 TB(L1 6.6 TB、raw 6.0 TB、L4 1.2 TB、L3 0.85 TB、L2 0.63 TB),hold-layer 26 行/2.0 TB,hold-owner 153 行/0.75 TB,link-to-L1 1 行,out-of-scope 36 行。
- 旧路径到新路径 `scratch/infra/nas500-layout/_paths/old-to-new.csv`(873 行);新 NAS 预览目录 `/mnt/nfsdata/users/wzc/datasets/_layout-preview/`,只含符号链接,当前 960 条、均可解析。
- 旧盘点对账:登记表 L1 119 项中 115 项落在清单内,其余 4 项无路径;M96 盘点 912 行均已落位(清单 278、H 池 303 已补入、重复副本与已清理项 293 有记录、范围外 38 已列为 out-of-scope)。
- 登记缺口:L2 53 行、L3 62 行、L1 4 行没有路径,待 owner 补。
- 取舍:xdc 的 expression-atlas 原件(461 GB)已在 L1,不迁,用软链指向 L1;约 4.6 GB 未被 L1 覆盖。BioMatrix L3 按 task-candidate-v3 整族同迁。L4 契约无法识别的归 `level_4/unknown-contract`。
- 1123 SFT 今日训练读 H 池 `/mnt/h100t-30t`;预览链接已为 94 项建好,迁完一项重指一项。

文件与逐项依据见 `scratch/infra/nas500-layout/`。
