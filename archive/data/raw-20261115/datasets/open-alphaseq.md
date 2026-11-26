# Open-AlphaSeq

蛋白结合实验。这是已登记的原始来源，尚不能直接视作 可用的训练数据。

| 项目 | 当前记录 |
|---|---|
| 范围 | 9 个公开配置；1,705,908 条实验记录。 |
| 位置 | H100-NAS1：`/nas/nas1/shared/wzc-missing-hf-raw-20261024/aalphabio__open-alphaseq/3fb6b28b3ee758a7dfeaca5f14949dc505e90fda/data/YM_*/data.parquet` |
| 状态 | 2026-10-24 新建的发布者固定版本原始快照；9 个配置、44,292,448 B、1,705,908 行。九文件本地 SHA-256 均与各自发布者 LFS 摘要一致，独立复读 Parquet 至 EOF、各文件行数与 footer 相等。此结果不证明历史 D0 所用内容相同，也不验收蛋白身份或实验质量。 |

上游：[Hugging Face 固定 commit](https://huggingface.co/datasets/aalphabio/open-alphaseq/tree/3fb6b28b3ee758a7dfeaca5f14949dc505e90fda/data)。逐文件 URL、大小和 LFS SHA 在 `/nas/nas1/shared/wzc-chem-bridge-20261024/missing-hf-source-manifest.json`；落地与独立内容审计在同目录 `missing-hf-download-complete.json`、`missing-hf-independent-audit.json`。仓库含 MIT `LICENSE` 文件，数据卡没有单独 license 字段；训练用途仍需按实验来源核对。第 04 层[独立扫描回执](/nas/nas8/users/wzc/audits/d1-topology-protein-structure-20261025/verification.json)核得全 9 个配置的两个蛋白序列字段共有 **786,408 个空角色值**（`mata_sequence` 7,479、`matalpha_sequence` 778,929）；旧记的 7,539 仅是 `YM_0005` 一个配置的分母。保留来源原值。2026-10-23 的本地旧副本搜索见[记录](../reports/source-location-search-20261023.md)。

**下一步**：用户当前暂缓蛋白来源关联，本来源只完成新快照的路径与内容验收；PPI角色、亲和力单位、重复实验及序列身份仍待后续逐项核查。
