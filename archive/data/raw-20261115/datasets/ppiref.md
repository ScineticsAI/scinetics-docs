# PPIRef

蛋白—蛋白复合物。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 当前冻结清单含2,359,337个文件、115,252,683,636 B逻辑大小：2,122,193个PDB与237,144个零字节`.noppi`标记。分为6Å、10Å、PDB-REDO三个来源版本；不视为彼此无重合。旧登记 29.48 GB 是三件官方 ZIP 压缩原包，共 29,481,780,048 B；NAS5 的 115,252,683,636 B 是其 2,359,337 个 regular member 展开逻辑大小。 |
| 原件与工作视图 | NAS6 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/foundation-v1/public-batch2/raw/ppiref` 三件 ZIP；NAS5 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/ppiref` 展开路径。 |
| 状态 | 第 01 层 `READY_PUBLISHER`：三件 ZIP 当前 MD5/SHA 与 Zenodo 固定记录 14845086 的大小/MD5 及下载回执逐件吻合；[原件回执](/nas/nas8/users/wzc/audits/d1-l1-l2-ppiref-20261025/l1-receipt.json)。第 02 层 `READY_VIEW`：三件 ZIP 的 2,359,337 个 regular member、115,252,683,636 B 与 NAS5 工作文件逐字节一致，CRC/EOF、双向路径、历史 G1 SHA 和独立终审通过。[独立终审](/nas/nas8/users/wzc/audits/d1-l1-l2-ppiref-20261025/l2-independent-finalizer.json)。原源解析阶段已闭合：2,359,337/2,359,337路径覆盖通过独立finalizer与二次集合审计；2,095,549个结构complete、26,644个结构需复核（文件名链对与坐标观测链不一致）、237,144个`.noppi`负标记逐路径匹配，marker输出字段异常0。解析结果不证明实体身份、蛋白界面或生物学相互作用成立。 |

**下一步**：实体/界面关系仍需独立科学验收，尤其复核26,644条链名/坐标不一致记录，并按来源版本分别处理；再由具体[数据版本](../../training-history/README.md)决定是否纳入训练。验收证据见[PPIRef实验正本](../../../experiments/records/20261023-ppiref-source-map.md)。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
