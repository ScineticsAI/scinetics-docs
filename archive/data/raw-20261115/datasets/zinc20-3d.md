# ZINC20 3D

docking-ready 3D 分子。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 冻结压缩清单 49,799 个 `.sdf.gz` 原包、541,386,044,372 B；另记录 7 个空 tranche。2026-10-23 冻结时仅有 46,993 个配对展开 SDF、2,252,551,775,796 B，另外 2,806 个原包当时为 archive-only；当前这 2,806 个同名 SDF 已补齐并另验，完整展开视图为 49,799 个 SDF、3,610,740,885,604 B。三个 `.biomatrix-partial` 文件不计入完整 SDF。压缩包是解析分母，展开视图用于同源对账，不将两种形态相加。 |
| 位置 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/raw/3D`（压缩原件）；`/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/zinc20-3d`（展开视图） |
| 状态 | 2026-10-24 最终来源与正式输出审计通过：49,799/49,799 原包、541,386,044,372 B、810,395,542 条记录（810,282,160 通过、113,382 隔离）；旧 NAS7 与新 NAS1 回执互斥且覆盖完整，99,598 份正式输出的字节数与重算 SHA-256 均匹配。2026-10-26 第 02 层原包→当前 SDF 的 49,799/49,799 全流逐字节映射与独立终审通过；历史 46,993 配对项和后补 2,806 项分别封口，三个 partial sidecar 排除。原件发布方身份、结构 review、2D–3D 分子身份和 SFT 准入仍单独判定。见[最终覆盖审计](../../../../experiments/20261024-zinc20-final-coverage/PLAN.md)、[第 02 层独立验收](/nas/nas8/users/wzc/audits/d1-l2-zinc20-3d-20261025/independent-acceptance.json)。|

**存储位置核验（2026-10-30）**：NAS5展开入口含48,224个常规完整SDF、3个旧partial及1,575条软链；软链目标全部位于NAS6的 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/zinc20-v1/unpacked-recovery-20261023`，逐目标stat成功。两处完整SDF的逻辑字节合计仍与上述验收分母一致；不能把全部展开物都算作NAS5占用，也不能将软链与目标重复计块。大小见[磁盘统计](../raw.md#磁盘大小统计2026-10-30)和[逐路径CSV](../storage-20261030.csv)。本轮未删除数据。

**并发基准与容量边界**：固定96文件对照中，24 worker 19,719条/s、32 worker 25,240条/s（+28.0%），输出逐文件一致。NAS7历史151 GiB保留线不变；旧输出不足以在NAS7完成全量，因此新任务迁往NAS1。node-3/12/16的共享挂载probe和SHA校验确认NAS1读取/写入路径一致。node-3同一96文件NAS1 pilot 96/96通过独立对照，实测index+review输出273,261,058 B / 9.6M行，质量与旧闭合receipt及解压内容一致。早期按pilot大文件样本外推余项约116.2 GiB，现已用6,065个已闭合包按源压缩字节加权修正为约5.06 GB（4.71 GiB）；两者差异来自pilot样本偏向大文件、不能代表全源大小分布。该估算仍非最终写出量。NAS1固定3,000 GiB保留线不变，分片各计65 GiB保守预算，2D并发预计220 GiB。新任务run、实际吞吐和controller门槛详见[化学实验记录](../../../experiments/records/20261023-non-llm-chemistry.md)及NAS7证据目录 `/nas/nas7/AI4AI/experiments/data/20261023_zinc20_3d_rules/`。输出只记录源记录与ZINC ID/结构键候选事实，不跨源合并实体或代表D1准入。
