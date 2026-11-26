---
id: M96
title: 数据清洗与统一存储:L4/sidecar/registry/构建批次按最小冗余收拢到 /mnt/nfsdata
status: claimed (claude-m96-driver, 2026-11-24)
outcome:
updated: 2026-11-24T13:40:00Z
---
## Destination
NAS3、H 池、nas7 CPT 产物中的 L4、sidecar、registry、中间产物和构建批次目录,按 [存储布局规范](../../data_lake/design/storage-layout.md) 收拢到 `/mnt/nfsdata`:同一内容只存一份;引用的文件找得到、不改路径就读通;每个可训练 L4 说得出其 L3 选择和渲染契约。可再生的旧版本和中间产物在引用链可重建后清理。

## Contract
Benchmark: none(数据整理,不评测模型;不用 GPU)。授权依据(用户原话):"我希望还是尽快整理, 效率也很重要";"Q10 我觉得可以改动旧产物,这一次我是在做大清洗";"删除历史的产物,很多我已经也备份到新的500Tnas 也可以删除";最小冗余存储原则([data-versions §0](../../data_lake/design/data-versions.md))。
- 范围内:NAS3、H 池 `/mnt/h100t-30t`、nas7 CPT 产物中的 L4/sidecar/registry/中间产物/构建批次目录。范围外(只读,只整理指向它们的引用):L1、L2、content store、冻结 L3 发布;L1/L2/raw 的搬迁归 T79-12 / nas500-layout 会话(`scratch/infra/nas500-layout/`),本图复用其映射,不重做、不改动其文件、不重复其删除。
- 删除底线:不可再生(来源原件、L1、L2、content store、L3 选择记录、冻结 L3 发布)永不自行删;可再生(L4 编码、sidecar、中间产物、被覆盖旧版本)确认引用链可由 L3 选择+渲染契约重建后可清理。
- 结构性检查默认做(引用可解析、文件存在、行数/token 数与 manifest 一致);内容性检查(去重、泄漏、来源、哈希)只在用户点名时做,本图不做哈希扫描。
- 阶段 1 只读盘点;阶段 2 须用户批准分类表后才动手。不 commit/push。
## Decisions so far
- 本图无同目标旧图(查过 maps/,M93/M94 只是被整理对象)。
## Not yet specified
阶段 2 的迁移顺序与每批大小;用户对分类表的批准范围。
## Out of scope
L1/L2/raw 搬迁(T79-12)、内容性检查、训练。
## Tickets
- [01 盘点引用图并分类](tickets/01-inventory-classify/ticket.md)
