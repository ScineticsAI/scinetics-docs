# AlphaFold Swiss-Prot CIF v4 的来源内 mmCIF 关系解析

截至 2026-10-23 08:35 UTC，542,378/542,378 CIF全量解析完成，独立source-output finalizer判定PASS；coverage missing/extra/duplicate均为0，状态全部complete，32个源文件哈希独立抽核通过。此闭合只覆盖来源文件解析与文件→mmCIF entity/polymer/chain关系，不等于跨UniProt身份桥或全局实体接受。文件名accession→Swiss-Prot序列的后继实验见[显式桥接记录](20261023-afdb-swiss-accession-bridge.md)。

本任务与 wwPDB 的实验结构来源分开处理。原始来源登记称 AlphaFold Swiss-Prot CIF v4 为预测结构、约 542,378 个 CIF / 167G、部分集合；来源路径为 `/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/data/afdb-common/swissprot_cif_v4`。先用确定性目录扫描核验实际范围，再复用已验证的 Gemmi mmCIF 解析逻辑，分别通过样本和独立读取门槛后再决定是否全量解析。无 LLM/VLM 调用。

目标关系仅限源文件内的 `file → mmCIF entry → entity/polymer → asym chain`，并保留规范序列、文件大小、mtime、SHA256 与解析异常。AlphaFold 结构属于预测模型，不作为实验结构；entity/chain 不代表跨条目的全局蛋白身份，也不说明结构置信度已达训练要求。

冻结清单为 542,378 个 CIF，177,557,071,539 B，SHA256 `c7a8dc894a7c5267682a18cc03d010e529b1b432cc62e2cb151bc9de8734f9bf`，与原始登记的文件数一致。全局 `.cif` exact-membership 检查通过，另一次普通文件扫描未找到非 CIF 文件。256 条均 complete；20 条独立从原 CIF 核对 entry/entity/sequence/chain 关系，0 mismatch。4,096 条固定样本吞吐：1/4/8 parser workers 分别 191.83/252.61/252.89 files/s，均 0 failed/review；选择4 workers。receipt 保存在 NAS7 实验目录。

全量 executor run `afdb-swissprot-cif-v4-full-v1` 于 node-3 / `h100-nas` 执行，CPU-only、4 workers、32 GiB、8 小时上限，输出 `/nas/nas7/AI4AI/experiments/20261023_afdb_swissprot_cif_v4_v1/production-v1`。截至 07:51 UTC 状态 RUNNING，仍在启动时成员核验，应用进度暂无回报。原始计划、代码、清单、样本及托管状态保留在 NAS7 实验目录及 `/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/afdb-swissprot-cif-v4-full-v1/`。
