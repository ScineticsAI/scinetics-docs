# STITCH

化学物—蛋白相互作用及映射。当前交付是 STITCH v5 的四件压缩原件与四张展开工作表，不直接表示实验物理结合真值或可训练样本。

| 项目 | 当前记录 |
|---|---|
| 原件 | `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/stitch`：四件 `.tsv.gz`，合计 36,017,049,909 B（36.02 十进制 GB）。下载时 URL、HTTP ETag、大小、本地 SHA-256 已留存；官网未提供独立内容哈希。 |
| 工作视图 | `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/stitch`：四件展开 TSV，合计 287,864,706,853 B。原包到视图逐字节一致，gzip EOF/CRC 和独立整文件哈希复核通过。[原件映射回执](/nas/nas8/users/wzc/audits/d1-stitch-compressed-expanded-20261025/independent-finalizer.json) |
| 第 01/02 层状态 | `READY_LOCAL` / `READY_VIEW`，只覆盖这四件已交付文件。旧 36.02 GB 与现存 287.86 GB 的差别是压缩与展开口径，不是缺失或多下载。 |
| 原生拓扑 | 四张表的来源声明行与键可定位；7,019,540,872 条 link 行的化学物、蛋白身份及物理结合语义仍需逐任务核实。 |

来源键连接只作候选关系，后续训练准入另验。[逐表 G1 字节与审计](../../../experiments/records/20261023-stitch.md)。
