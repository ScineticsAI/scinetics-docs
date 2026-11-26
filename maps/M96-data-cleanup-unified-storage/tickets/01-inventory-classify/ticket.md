---
id: M96-01
title: 范围内每个目录被谁引用、有无副本、能否再生,应归哪一类、迁到哪?
type: task
status: answered, awaiting user approval
blocked_by: []
updated: 2026-11-24T14:30:00Z
---
## Question
范围内(NAS3/H 池/nas7)每个目录:引用数、大小、h01 /mnt/nfsdata 上有无副本、能否由 L3 选择+渲染契约重建;归保留/迁移/可再生可删/不可再生需保留,并给目标路径。
## Done when
一张一行一目录的分类表、一页摘要(各类大小、预计释放、需批准项)。只读,不删不改数据。
## Log
- 2026-11-24T13:40Z 认领。
- 2026-11-24T14:30Z 阶段 1 完成,只读,未删未搬。同日修了 M90/M93/M94 里指向已删旧注册表的链接(指向 v6h)。
## Answer
分类表:[classification.csv](classification.csv)(913 行,一行一目录/子目录:pool、path、family、bytes、refs、in_v6h_transfer、h01_copy、cls、basis、target)。范围 = NAS3 555 项 + H 池 242 项(含 H 的 `scinetics/l4` 下 64 个子目录)+ nas7 `/nas/nas7/AI4AI/experiments/cpt_data` 54 项,H/NAS3 用 `du -sb`(n 全量)。

| 类 | 行数 | GB | 说明 |
|---|---|---|---|
| 迁移 | 118 | 308.1 | 在 v6h 传输清单(94 目录)或被文档引用的 T55/pdbbind/t69/L4 目录,H 侧为主;目标 level_4/<契约>/... 见表 |
| 可再生可删(重复副本) | 236 | 195.6 | NAS3 与 H 池同名且大小在 1% 内(只比大小,未比内容)。H 为消费副本;N3 副本待 H 副本迁移验收后可删 |
| 可再生可删(其他) | 55 | 8.3 | T55 followon-source-h(26)、metadata/partial/recovered、无引用的 pdbbind 旧批次 |
| 保留(待判) | 238 | 213.3 | 被文档引用但不在 v6h 清单,或再生成本高:H 的 SaProt 特征 sidecar(约 110 GB,需 GPU 重算)、sft r14 58.7 GB / r1 9.4 GB 版本 |
| 不可再生保留 | 132 | 766.5 | L3 选择记录/候选内容库,不动 |
| 待定:需用户确认 | 54 | 528.6 | nas7 10 月 D1/D2 中间产物(entity_normalization_v4 227 GB、full_entity_linking 139 GB 等),只被归档文档引用;无 L3 选择+契约可重建的证据,不判再生 |
| 范围外(T79-12) | 79 | 1845.4 | L1/L2/raw/工作目录,归 nas500-layout 会话 |

可释放(需批准后):确定部分约 204 GB(重复副本 195.6 + 其他 8.3);若 nas7 10 月产物获批再加至多 528.6 GB;SaProt 特征 / sft 旧版本另议。数字是 `du -sb` 表观大小。

T55 内容是否重叠(结构上,未做内容比对):pointer 与 followon-short 的 L4 行互不重叠;两者各带一份 `l3/`(51 份共 3.1 GB,约一半冗余)和 `first100-raw-sa/`(51 份共 6.8 GB,与 full-raw-sa 中的原始 CIF 重复);followon-source-h 与 100-200 行重复;shard04 异常(无 full-raw-sa,其 pointer 目录自带全量 raw+sidecar)。迁移时 l3 与 first100-raw-sa 只保留一份,约省 8 GB。

备份核对(h01 `/root/nfsdata`,sudo 可读;`/mnt/nfsdata` 下目前只有 level_1..4 骨架):n-pool 发布 26 目录 + backups/nas3 + rolling-n-pool-t79-08/nas3 的 514 个 datasets 子目录。表中 h01_copy 列按大小比对(1% 容差),不是内容比对。滚动镜像不完整(大量同名但大小不同)。非再生项中仅少数有同大小副本,所以删除前须逐项复核;本表不据此批准任何删除。H 冻结 10B L4 `l4-stage1-10b-p2`(42.75 GB)已在 h01 `teams/scinetics/datasets/l4`。
## 需用户批准
1. 迁移 118 项(308 GB)及目标契约命名。
2. N3 重复副本 236 项(195.6 GB)迁移验收后删。
3. 其他可再生 55 项(8.3 GB)。
4. nas7 10 月 D1/D2 产物 54 项(528.6 GB):删/迁/留。
5. SaProt 特征与 sft r1/r14:留还是重算。
## 假设与未验证
- 引用数来自对 docs 与代码仓库按目录名的文本扫描(单文件上限 3 MB),可能漏掉按前缀/glob 的引用;"无引用"不等于没人用。
- 每个 L4 的 L3 选择+渲染契约字段是否齐全尚未逐项检查(阶段 2 的检查脚本做)。
- 目标路径只给到 level_4/<契约>/<条目族>/ 级别,契约名需按 storage-layout 定。
- nas7 `AI4AI` 是共享目录,属主与他人文件未核对。
