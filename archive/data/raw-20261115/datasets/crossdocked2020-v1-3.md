# CrossDocked2020 v1.3

蛋白—配体 docking poses。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 42 个 `.types` 文件的冻结候选范围；另记录 NAS5+NAS2 全物理目录。原始压缩包和解包视图不重复计源。 |
| 位置 | 原压缩包 `/nas/nas6/jiaxianyan/RSI-BioMatrix-data/crossdocked/CrossDocked2020-v1.3/`；展开物理文件 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked` 与 `/nas/nas2/jiaxianyan/RSI-BioMatrix-unpacked/data/crossdocked`。 |
| 状态 | `.types` 42/42 文件、328,442,523 行、656,885,046 条坐标引用已验；其引用的 22,590,982 个唯一 GNINA 文件全部通过原件解析和 SHA，双向路径差集为 0。全物理目录另有 26,316,070 个未引用 GNINA，也已全量解析并与候选零重叠；GNINA 物理总分母 48,907,052 闭合。SDF 物理总分母 3,173,657 = 同名候选 2,533,288 + 候选外 640,369，全部通过规则语法解析。2,557,821 个原候选同名 PDB/SDF 跨 NAS5+NAS2 唯一定位，24,533 个原候选受体 PDB 独立解析；未引用 GNINA 的 26,315,785 个 SDF 和 285 个受体 PDB 文件名候选也逐条定位到已审内容。两个本地原压缩包分别双读 SHA；坐标 TAR 的 52,126,979 个成员和 `.types` TAR 的 42 个成员均与展开文件路径、大小、SHA 四方零差集，原包到展开视图的第 02 层 `READY_VIEW`。本地原包与发布方原件字节同一性、文件名配对的科学身份和 docking 分数语义仍 HOLD。详见[原包至展开文件全量回执](/nas/nas8/users/wzc/audits/d1-crossdocked-archive-l2-20261025/full_archive_l2_audit.json)、[候选范围总回执](/nas/nas8/users/wzc/audits/d1-topology-crossdocked-coordinates-20261025/combined_audit.json)、[全物理 GNINA](/nas/nas8/users/wzc/audits/d1-topology-crossdocked-unreferenced-20261025/full_native_audit.json)、[全物理 SDF](/nas/nas8/users/wzc/audits/d1-topology-crossdocked-unreferenced-20261025/all_physical_sdf_audit.json)和[文件名候选](/nas/nas8/users/wzc/audits/d1-topology-crossdocked-unreferenced-20261025/extra_gnina_companion_index_audit.json)。 |

**下一步**：需要核对真实记录样例、来源版本、划分与污染隔离，再由具体[数据版本](../../training-history/README.md)决定是否纳入训练。上表的位置指来源对象或目录，并非记录样例；同一来源的压缩包、展开文件或跨盘分片不自动算作多个数据集。
